# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 How Robots Think contributors
"""Write verified demonstrations as a LeRobot dataset (official LeRobotDataset writer).

Each frame: two 320x240 RGB cameras (front, wrist), six measured joints (state) and
the six joint targets sent next (action). Arm joints in degrees, gripper 0-100 %.
"""

import argparse
import json
from pathlib import Path

import mujoco
from lerobot.datasets.lerobot_dataset import LeRobotDataset

import so101_sim as sim


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--demos", type=Path, default=Path("work/demos-train50"),
                        help="folder written by collect_demos.py")
    parser.add_argument("--out", type=Path, default=Path("work/dataset-train50"),
                        help="dataset root (must not exist)")
    parser.add_argument("--repo-id", default="local/so101-tidy-train50")
    parser.add_argument("--width", type=int, default=320)
    parser.add_argument("--height", type=int, default=240)
    parser.add_argument("--scene", type=Path, default=sim.DEFAULT_SCENE)
    parser.add_argument("--physics", type=Path, default=sim.DEFAULT_PHYSICS)
    args = parser.parse_args()

    summary = sim.load_json(args.demos / "summary.json")
    model = sim.build_model(args.scene, args.physics)
    model.vis.global_.offwidth = max(args.width, model.vis.global_.offwidth)
    model.vis.global_.offheight = max(args.height, model.vis.global_.offheight)
    data = mujoco.MjData(model)
    vector = {"dtype": "float32", "shape": (6,), "names": list(sim.JOINTS)}
    image = {"dtype": "image", "shape": (args.height, args.width, 3), "names": ["height", "width", "channels"]}
    features = {"observation.state": vector, "action": vector,
                **{f"observation.images.{key}": image for key, _ in sim.CAMERAS}}
    dataset = LeRobotDataset.create(repo_id=args.repo_id, root=args.out, fps=sim.CONTROL_HZ,
                                    robot_type="so101_mujoco", features=features, use_videos=False,
                                    image_writer_threads=4)
    with mujoco.Renderer(model, height=args.height, width=args.width) as renderer:
        for demo in summary["demos"]:
            rows = sim.load_json(args.demos / demo["trace"])
            for row, following in zip(rows, rows[1:]):  # N snapshots -> N-1 (state, next action) pairs
                sim.replay_row(model, data, row)
                state, action = sim.to_lerobot_features(model, row, following)
                frame = {"observation.state": state, "action": action, "task": sim.TASK}
                for key, pixels in sim.camera_images(renderer, data).items():
                    frame[f"observation.images.{key}"] = pixels
                dataset.add_frame(frame)
            dataset.save_episode()
            print(json.dumps({"episode_from_demo": demo["index"], "frames": len(rows) - 1}), flush=True)
    dataset.finalize()
    reloaded = LeRobotDataset(repo_id=args.repo_id, root=args.out)
    print(json.dumps({"dataset": str(args.out), "episodes": reloaded.meta.total_episodes,
                      "frames": len(reloaded)}))


if __name__ == "__main__":
    main()
