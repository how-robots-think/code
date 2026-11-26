# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 How Robots Think contributors
"""Shared MuJoCo pieces: scene, contact settings, scripted teacher, cameras, success test.

The scene is LeRobot's `lerobot/so101-tabletop-mujoco` (Apache-2.0), downloaded by
`fetch_scene.py`. Contact parameters are changed in memory only; the downloaded files
are never modified.
"""

from pathlib import Path
import json
import warnings

import mujoco
import numpy as np
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
DEFAULT_SCENE = HERE / "assets" / "so101-tabletop-mujoco"
DEFAULT_PHYSICS = HERE / "config" / "physics.json"
DEFAULT_SPLITS = HERE / "config" / "splits.json"

TASK = "Put the red cube in the green box."
JOINTS = ("shoulder_pan", "shoulder_lift", "elbow_flex", "wrist_flex", "wrist_roll", "gripper")
CAMERAS = (("front", "front"), ("wrist", "wrist_cam"))  # dataset key, MuJoCo camera
CONTROL_HZ = 30
CUBE_HALF = 0.015  # the cubes are 3 cm wide
OTHER_CUBES = {"green_cube": (.48, -.24, .015), "blue_cube": (.48, -.14, .015),
               "yellow_cube": (.48, -.04, .015)}  # parked far from the task area

# Scripted demonstration: gripper-point waypoints (m) and phase durations (s).
BIN_XY = (.22, .125)
PHASE_SECONDS = {"hover": .5, "descend": 2., "close": 1., "lift": 2., "carry": 2.5,
                 "lower": 1.5, "release": 1., "retreat": 1.5, "settle": 1.}
CLOSED_PHASES = ("close", "lift", "carry", "lower")
CARRY_PHASES = ("lift", "carry", "lower")
GRIP_POINT = np.array([.0075, 0, -.0982])  # point between the jaws, gripper frame
IK_SEED = np.array([0., -.7, 1.1, .8, 0.])
FIXED_START_HOVER_XY = (.24, -.055)
OPEN_JAW_RAD = 1.0


def load_json(path):
    return json.loads(Path(path).read_text())


def build_model(scene_dir=DEFAULT_SCENE, physics=DEFAULT_PHYSICS):
    """Attach the SO-101 to the tabletop scene and apply the stiffer contact settings."""
    scene_dir = Path(scene_dir)
    if not (scene_dir / "so101_tabletop.xml").is_file():
        raise FileNotFoundError(f"{scene_dir} has no scene; run: python fetch_scene.py")
    scene = mujoco.MjSpec.from_file(str(scene_dir / "so101_tabletop.xml"))
    arm = mujoco.MjSpec.from_file(str(scene_dir / "robotstudio_so101" / "so101.xml"))
    for field in ("integrator", "timestep", "cone", "iterations", "ls_iterations", "impratio"):
        setattr(scene.option, field, getattr(arm.option, field))
    scene.attach(arm, site="so101_mount", prefix="")
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Attaching a spec with an empty prefix")
        model = scene.compile()
    model.opt.timestep = 1 / 510
    config = load_json(physics)
    model.opt.timestep = config["physics_timestep_s"]
    model.opt.iterations = config["iterations"]
    colliding = np.flatnonzero(model.geom_contype > 0)
    model.geom_solref[colliding] = config["geom_solref"]
    model.geom_solimp[colliding] = config["geom_solimp"]
    return model


def substeps(model):
    return round(1 / (CONTROL_HZ * model.opt.timestep))


def joint_indices(model):
    qadr = np.array([model.joint(name).qposadr[0] for name in JOINTS])
    actuators = np.array([model.actuator(name).id for name in JOINTS])
    return qadr, actuators


def place_cubes(model, data, red_xy):
    """Set the cube poses. This is the only time object poses are written."""
    for name, xyz in {"red_cube": (*red_xy, CUBE_HALF), **OTHER_CUBES}.items():
        body = model.body(name).id
        address = int(model.jnt_qposadr[model.body_jntadr[body]])
        data.qpos[address:address + 7] = [*xyz, 1, 0, 0, 0]


def cube_containment(data, cube_id, box_id):
    """Whole cube (all eight corners) inside the bin footprint and below its rim."""
    rotation = data.xmat[cube_id].reshape(3, 3)
    h = CUBE_HALF
    corners = np.array([[x, y, z] for x in (-h, h) for y in (-h, h) for z in (-h, h)]) @ rotation.T + data.xpos[cube_id]
    contained = bool(np.all(np.abs(corners[:, :2] - data.xpos[box_id, :2]) < .045)
                     and np.min(corners[:, 2]) > .002 and np.max(corners[:, 2]) < .065)
    return contained, corners


def camera_images(renderer, data):
    images = {}
    for key, camera in CAMERAS:
        renderer.update_scene(data, camera=camera)
        images[key] = renderer.render().copy()
    return images


def to_degrees_and_percent(model, qpos_or_ctrl, indices, gripper_index):
    """Five arm joints in degrees, gripper as 0-100 % of its actuator range (LeRobot units)."""
    values = np.rad2deg(np.asarray(qpos_or_ctrl)[indices])
    low, high = model.actuator_ctrlrange[gripper_index]
    values[5] = (qpos_or_ctrl[indices[-1]] - low) / (high - low) * 100
    return values.astype(np.float32)


def replay_row(model, data, row):
    """Restore a recorded snapshot for rendering (no physics step)."""
    data.qpos[:] = row["qpos"]
    data.qvel[:] = row["qvel"]
    data.ctrl[:] = row["ctrl"]
    data.time = row["t"]
    mujoco.mj_forward(model, data)


def to_lerobot_features(model, observation_row, action_row):
    """Observation = joints after step i; action = the command sent at step i+1."""
    qadr, actuators = joint_indices(model)
    state = to_degrees_and_percent(model, observation_row["qpos"], qadr, actuators[-1])
    action = to_degrees_and_percent(model, action_row["ctrl"], actuators, actuators[-1])
    return state, action


class ScriptedTeacher:
    """Programmed pick-and-place: least-squares IK on smooth Cartesian waypoints.

    Every command goes through the position actuators; the cube moves only through
    contact with the jaws (no weld, no teleport, no attachment).
    """

    def __init__(self, model):
        self.m = model
        self.ik_data = mujoco.MjData(model)
        self.qa, self.ac = joint_indices(model)
        self.lo, self.hi = model.actuator_ctrlrange[self.ac].T
        self.grip = model.body("gripper").id
        self.moving = model.body("moving_jaw_so101_v1").id
        self.cube = model.body("red_cube").id
        self.box = model.body("box").id
        self.cube_dof = int(model.jnt_dofadr[model.body_jntadr[self.cube]])

    def ik(self, target, seed):
        m, d, qa = self.m, self.ik_data, self.qa

        def residual(q):
            d.qpos[qa[:5]] = q
            d.qpos[qa[5]] = .2
            mujoco.mj_forward(m, d)
            r = d.xmat[self.grip].reshape(3, 3)
            p = d.xpos[self.grip] + r @ GRIP_POINT
            # position error, jaw axis pointing down, small pull toward the previous pose
            return np.r_[30 * (p - target), r[:, 2] - [0, 0, 1], .0005 * (q - seed)]

        s = least_squares(residual, seed, bounds=(self.lo[:5] + .001, self.hi[:5] - .001),
                          max_nfev=35, ftol=1e-8, xtol=1e-8, gtol=1e-8)
        res = residual(s.x)
        return s.x, float(np.linalg.norm(res[:3]) / 30), float(np.linalg.norm(res[3:6]))

    def run(self, xy, fixed_initial_xy=FIXED_START_HOVER_XY):
        """Return (rows, result) for one demonstration with the red cube at `xy`."""
        m, qa, ac = self.m, self.qa, self.ac
        d = mujoco.MjData(m)
        place_cubes(m, d, xy)
        initial_hover = np.array([*(xy if fixed_initial_xy is None else fixed_initial_xy), .10])
        q, err, axis = self.ik(initial_hover, IK_SEED)
        d.qpos[qa] = np.r_[q, OPEN_JAW_RAD]
        d.ctrl[ac] = d.qpos[qa]
        mujoco.mj_forward(m, d)
        waypoints = {"hover": [*xy, .10], "descend": [*xy, .019], "close": [*xy, .019],
                     "lift": [*xy, .12], "carry": [*BIN_XY, .12], "lower": [*BIN_XY, .065],
                     "release": [*BIN_XY, .065], "retreat": [*BIN_XY, .15], "settle": [*BIN_XY, .15]}
        rows = []
        last, last_q = initial_hover.copy(), q.copy()
        max_err, max_axis, max_rise, two_sided, carry = err, axis, 0., 0, 0
        for phase, target in waypoints.items():
            target = np.array(target)
            count = round(PHASE_SECONDS[phase] * CONTROL_HZ)
            for k in range(count):
                a = (k + 1) / count
                a = a * a * (3 - 2 * a)  # smoothstep
                last_q, e, axis = self.ik(last + (target - last) * a, last_q)
                max_err, max_axis = max(max_err, e), max(max_axis, axis)
                jaw = self.lo[5] if phase in CLOSED_PHASES else OPEN_JAW_RAD
                d.ctrl[ac] = np.r_[last_q, jaw]
                contacts = []
                for _ in range(substeps(m)):
                    mujoco.mj_step(m, d)
                    for c in d.contact:
                        b1, b2 = int(m.geom_bodyid[c.geom1]), int(m.geom_bodyid[c.geom2])
                        if self.cube in (b1, b2):
                            contacts.append({"other_body": b2 if b1 == self.cube else b1,
                                             "distance": float(c.dist), "geom1": int(c.geom1),
                                             "geom2": int(c.geom2)})
                cube_xyz = d.xpos[self.cube].copy()
                max_rise = max(max_rise, float(cube_xyz[2] - CUBE_HALF))
                bodies = {c["other_body"] for c in contacts}
                both = self.grip in bodies and self.moving in bodies
                if phase in CARRY_PHASES:
                    carry += 1
                    two_sided += both
                rows.append({"t": float(d.time), "phase": phase, "qpos": d.qpos.copy().tolist(),
                             "qvel": d.qvel.copy().tolist(), "ctrl": d.ctrl.copy().tolist(),
                             "cube_xyz": cube_xyz.tolist(), "both_jaws_contact": both,
                             "contacts": contacts,
                             "max_actual_force_nm": float(np.max(np.abs(d.actuator_force[ac]))),
                             "ik_error_m": e, "approach_axis_error": axis})
            last = target.copy()
        contained, _ = cube_containment(d, self.cube, self.box)
        speed = float(np.linalg.norm(d.qvel[self.cube_dof:self.cube_dof + 3]))
        opened = bool(d.qpos[qa[5]] > .6)
        result = {"start_xy": list(xy), "programmed_demonstration": True, "policy_trained": False,
                  "maximum_cube_rise_m": max_rise,
                  "two_jaw_contact_carry_fraction": two_sided / max(carry, 1),
                  "cube_final_xyz": d.xpos[self.cube].tolist(), "final_speed_m_s": speed,
                  "contained": contained, "actual_jaw_open": opened, "max_ik_error_m": max_err,
                  "max_approach_axis_error": max_axis,
                  "success": bool(max_rise > .04 and two_sided > 5 and contained and opened and speed < .01),
                  "frames": len(rows), "control_hz": CONTROL_HZ, "model_timestep_s": m.opt.timestep,
                  "initial_robot_q_rad": np.r_[q, OPEN_JAW_RAD].tolist()}
        return rows, result

    def settled_at_end(self, rows, window=30):
        """Final second: cube in bin, nearly still, jaw open, no jaw touching the cube."""
        data = mujoco.MjData(self.m)
        ok = []
        for row in rows[-window:]:
            replay_row(self.m, data, row)
            contained, _ = cube_containment(data, self.cube, self.box)
            touched = any(c["other_body"] in (self.grip, self.moving) for c in row["contacts"])
            ok.append(contained and np.linalg.norm(data.qvel[self.cube_dof:self.cube_dof + 3]) < .01
                      and data.qpos[self.qa[5]] > .6 and not touched)
        return all(ok)
