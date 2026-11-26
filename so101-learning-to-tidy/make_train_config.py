# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 How Robots Think contributors
"""Write the JSON config read by the official `lerobot-train` CLI for one of the two stages.

base16:     compact ACT from ImageNet ResNet-18, 16 demos, batch 4, lr 3e-4 (1,000 steps,
            then resumed to 1,500 with `lerobot-train --resume=true --steps=1500`).
finetune50: warm start from the base16 checkpoint, 50 new demos, fresh optimizer,
            batch 8, lr 1e-4 (backbone 1e-5), 2,000 steps.
"""

import argparse
import json
from pathlib import Path

from lerobot.configs.default import DatasetConfig, WandBConfig
from lerobot.configs.train import TrainPipelineConfig
from lerobot.configs.types import FeatureType, PolicyFeature
from lerobot.policies.act.configuration_act import ACTConfig
from lerobot.transforms import ImageTransformConfig, ImageTransformsConfig

IMAGE_HW = (120, 160)  # cameras are recorded at 240x320 and resized for the policy


def compact_act():
    """ACT with a 128-wide transformer (2 encoder / 1 decoder layers), no VAE, 50-step chunks."""
    return ACTConfig(
        device="cpu", push_to_hub=False, chunk_size=50, n_action_steps=10,
        dim_model=128, n_heads=4, dim_feedforward=512, n_encoder_layers=2, n_decoder_layers=1,
        use_vae=False, dropout=0.0, optimizer_lr=3e-4, optimizer_lr_backbone=1e-5,
        input_features={
            "observation.state": PolicyFeature(FeatureType.STATE, (6,)),
            "observation.images.front": PolicyFeature(FeatureType.VISUAL, (3, *IMAGE_HW)),
            "observation.images.wrist": PolicyFeature(FeatureType.VISUAL, (3, *IMAGE_HW)),
        },
    )


def resize_transform():
    return ImageTransformsConfig(enable=True, max_num_transforms=1, random_order=False, tfs={
        "resize": ImageTransformConfig(type="Resize", kwargs={"size": list(IMAGE_HW), "antialias": True})})


STAGES = {
    "base16": dict(dataset="work/dataset-base16", repo_id="local/so101-tidy-base16", run="work/act-base16",
                   steps=1000, batch=4, log_freq=25, save_freq=500),
    "finetune50": dict(dataset="work/dataset-train50", repo_id="local/so101-tidy-train50",
                       run="work/act-finetune50", steps=2000, batch=8, log_freq=100, save_freq=2000),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--stage", choices=sorted(STAGES), default="finetune50")
    parser.add_argument("--dataset", type=Path, help="dataset root (default depends on stage)")
    parser.add_argument("--repo-id", help="dataset repo id used by make_dataset.py")
    parser.add_argument("--run", type=Path, help="training output dir; must not exist yet")
    parser.add_argument("--base-checkpoint", type=Path,
                        default=Path("work/act-base16/checkpoints/001500/pretrained_model"),
                        help="finetune50 only: the base16 model to start from")
    parser.add_argument("--steps", type=int)
    parser.add_argument("--batch-size", type=int)
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    parser.add_argument("--out", type=Path, help="config path (default: work/train-<stage>.json)")
    args = parser.parse_args()
    stage = STAGES[args.stage]

    if args.stage == "base16":
        policy = compact_act()
    else:
        policy = ACTConfig.from_pretrained(args.base_checkpoint)
        policy.pretrained_path = args.base_checkpoint
        policy.optimizer_lr = 1e-4
        policy.optimizer_lr_backbone = 1e-5
        policy.n_action_steps = 25
        policy.temporal_ensemble_coeff = None
    policy.device = args.device
    policy.push_to_hub = False
    cfg = TrainPipelineConfig(
        dataset=DatasetConfig(repo_id=args.repo_id or stage["repo_id"], root=str(args.dataset or stage["dataset"]),
                              image_transforms=resize_transform(), eval_split=0.0),
        policy=policy, output_dir=args.run or Path(stage["run"]), job_name=f"so101-tidy-{args.stage}",
        seed=1000, resume=False, num_workers=2, batch_size=args.batch_size or stage["batch"],
        steps=args.steps or stage["steps"], env_eval_freq=0, eval_steps=0, log_freq=stage["log_freq"],
        save_freq=stage["save_freq"], wandb=WandBConfig(enable=False), save_checkpoint_to_hub=False,
    )
    out = args.out or Path("work") / f"train-{args.stage}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(cfg.to_dict(), indent=2) + "\n")
    print(out)


if __name__ == "__main__":
    main()
