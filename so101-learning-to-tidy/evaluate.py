# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 How Robots Think contributors
"""Run a trained ACT checkpoint closed-loop in MuJoCo and score each start strictly.

The policy sees only the two camera images and the six measured joints. Its joint
targets go to the position actuators; physics does the rest. A start is a success only
with two-jaw contact, a lift above 4 cm, an actual release, and, for the whole final
second (30 frames), the cube fully in the bin, slower than 1 cm/s, jaw open and untouched.
"""

import argparse
import hashlib
import json
from pathlib import Path
import time

import draccus
import mujoco
import numpy as np
import torch
from lerobot.policies import make_pre_post_processors
from lerobot.policies.act.configuration_act import ACTConfig
from lerobot.policies.act.modeling_act import ACTPolicy
from lerobot.transforms import ImageTransforms, ImageTransformsConfig

import so101_sim as sim

EPISODE_FRAMES = 390  # 13 s at 30 Hz
LIFT_M = .04
OPEN_RAD = .6


def reset_scene(model, initial_q, red_xy):
    """Cube placement, fixed initial arm pose, then one 1/30 s hold (as in the dataset)."""
    data = mujoco.MjData(model)
    sim.place_cubes(model, data, red_xy)
    qadr, actuators = sim.joint_indices(model)
    data.qpos[qadr] = initial_q
    data.ctrl[actuators] = initial_q
    mujoco.mj_forward(model, data)
    for _ in range(sim.substeps(model)):
        mujoco.mj_step(model, data)
    return data, qadr, actuators


def rollout(model, policy, pre, post, transform, initial_q, start):
    data, qadr, actuators = reset_scene(model, initial_q, start["object_xy_m"])
    cube, box = model.body("red_cube").id, model.body("box").id
    jaws = {model.body("gripper").id, model.body("moving_jaw_so101_v1").id}
    cube_dof = int(model.jnt_dofadr[model.body_jntadr[cube]])
    low, high = model.actuator_ctrlrange[actuators].T
    policy.reset()
    rows, max_rise, two_jaw, released, clipped_total = [], 0., False, False, 0
    with mujoco.Renderer(model, height=240, width=320) as renderer:
        for _ in range(EPISODE_FRAMES):
            images = sim.camera_images(renderer, data)
            state = sim.to_degrees_and_percent(model, data.qpos, qadr, actuators[-1])
            observation = {"observation.state": torch.from_numpy(state)}
            for key, pixels in images.items():
                frame = torch.from_numpy(pixels.copy()).permute(2, 0, 1).float() / 255.
                observation[f"observation.images.{key}"] = transform(frame)
            with torch.inference_mode():
                action = post(policy.select_action(pre(observation))).squeeze(0).numpy()
            command = np.deg2rad(action.astype(np.float64))
            command[5] = low[5] + action[5] / 100 * (high[5] - low[5])
            clipped = np.clip(command, low, high)
            clipped_total += int(np.count_nonzero(clipped != command))
            data.ctrl[actuators] = clipped
            touching = set()
            for _ in range(sim.substeps(model)):
                mujoco.mj_step(model, data)
                for c in data.contact:
                    b1, b2 = int(model.geom_bodyid[c.geom1]), int(model.geom_bodyid[c.geom2])
                    if cube in (b1, b2):
                        touching.add(b2 if b1 == cube else b1)
            max_rise = max(max_rise, float(data.xpos[cube, 2] - sim.CUBE_HALF))
            both = jaws.issubset(touching)
            two_jaw |= both
            jaw_open = bool(data.qpos[qadr[5]] > OPEN_RAD)
            if max_rise > LIFT_M and jaw_open and not (jaws & touching):
                released = True
            contained, _ = sim.cube_containment(data, cube, box)
            rows.append({"t": float(data.time), "qpos": data.qpos.tolist(), "ctrl": data.ctrl.tolist(),
                         "policy_action": action.tolist(), "cube_xyz": data.xpos[cube].tolist(),
                         "both_jaws_contact": both, "jaws_touch_cube": bool(jaws & touching),
                         "contained": contained, "actual_jaw_open": jaw_open,
                         "cube_speed_m_s": float(np.linalg.norm(data.qvel[cube_dof:cube_dof + 3]))})
    settled = sum(r["contained"] and r["cube_speed_m_s"] < .01 and r["actual_jaw_open"]
                  and not r["jaws_touch_cube"] for r in rows[-30:])
    result = {"index": start["index"], "start_xy": start["object_xy_m"],
              "maximum_cube_rise_m": max_rise, "two_jaw_contact_observed": two_jaw,
              "actual_release_after_lift": released, "cube_final_xyz": data.xpos[cube].tolist(),
              "contained_at_end": rows[-1]["contained"], "settled_final_frames": f"{settled}/30",
              "success": bool(max_rise > LIFT_M and two_jaw and released and settled == 30),
              "clipped_command_elements": clipped_total}
    return rows, result


def load_policy(checkpoint, device, temporal_ensemble, action_steps):
    config = ACTConfig.from_pretrained(checkpoint)
    config.device = device
    config.pretrained_backbone_weights = None  # every weight comes from the checkpoint
    if temporal_ensemble is not None:
        config.temporal_ensemble_coeff = temporal_ensemble
        config.n_action_steps = 1
    elif action_steps is not None:
        config.n_action_steps = action_steps
    policy = ACTPolicy.from_pretrained(checkpoint, config=config).to(device).eval()
    pre, post = make_pre_post_processors(policy.config, pretrained_path=checkpoint,
                                         preprocessor_overrides={"device_processor": {"device": device}},
                                         postprocessor_overrides={"device_processor": {"device": "cpu"}})
    train_cfg = sim.load_json(checkpoint / "train_config.json")
    transform = ImageTransforms(draccus.decode(ImageTransformsConfig, train_cfg["dataset"]["image_transforms"]))
    return policy, pre, post, transform


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--checkpoint", type=Path,
                        default=Path("work/act-finetune50/checkpoints/002000/pretrained_model"))
    parser.add_argument("--split", choices=("validation", "heldout", "train50"), default="validation")
    parser.add_argument("--out", type=Path, help="results folder, must not exist (default: work/eval-<split>)")
    parser.add_argument("--temporal-ensemble", type=float, default=0.01,
                        help="ACT temporal ensembling coefficient (re-plan every frame); the measured setting")
    parser.add_argument("--action-steps", type=int,
                        help="instead of ensembling, execute N actions of each chunk (disables --temporal-ensemble)")
    parser.add_argument("--limit", type=int, help="first N starts only (not allowed on heldout)")
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--no-states", action="store_true", help="do not save per-frame traces")
    parser.add_argument("--scene", type=Path, default=sim.DEFAULT_SCENE)
    parser.add_argument("--physics", type=Path, default=sim.DEFAULT_PHYSICS)
    parser.add_argument("--splits", type=Path, default=sim.DEFAULT_SPLITS)
    args = parser.parse_args()
    if args.limit and args.split == "heldout":
        parser.error("the held-out score is reported on all twelve starts")
    ensemble = None if args.action_steps else args.temporal_ensemble
    out = args.out or Path("work") / f"eval-{args.split}"
    out.mkdir(parents=True, exist_ok=False)

    torch.set_num_threads(4)
    torch.set_num_interop_threads(2)
    torch.manual_seed(1000)
    splits = sim.load_json(args.splits)
    starts = splits[args.split][:args.limit]
    model = sim.build_model(args.scene, args.physics)
    policy, pre, post, transform = load_policy(args.checkpoint, args.device, ensemble, args.action_steps)
    weights_sha = hashlib.sha256((args.checkpoint / "model.safetensors").read_bytes()).hexdigest()
    results = []
    for start in starts:
        tic = time.monotonic()
        rows, result = rollout(model, policy, pre, post, transform, splits["fixed_robot_initial_q_rad"], start)
        result["wall_seconds"] = round(time.monotonic() - tic, 1)
        results.append(result)
        if not args.no_states:
            (out / f"rollout-{start['index']}-states.json").write_text(json.dumps(rows))
        print(json.dumps(result), flush=True)
    summary = {"split": args.split, "successes": sum(r["success"] for r in results), "trials": len(results),
               "model_sha256": weights_sha, "n_action_steps": policy.config.n_action_steps,
               "temporal_ensemble_coeff": policy.config.temporal_ensemble_coeff, "results": results}
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(f"{summary['successes']}/{summary['trials']} strict successes ({args.split}); details in {out}")


if __name__ == "__main__":
    main()
