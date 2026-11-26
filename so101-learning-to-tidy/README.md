# SO-101 episode 2: learning to tidy

*How Robots Think.* This is the code behind the Reel: scripted demonstrations in MuJoCo, a LeRobot dataset, an
ACT policy trained with LeRobot, and the closed-loop test that scored **11/12**.

## What the video shows

A simulated [SO-101](https://github.com/TheRobotStudio/SO-ARM100) arm learns one job: put the red 3 cm cube in the
green bin. We wrote a scripted controller that does the job 50 times (the "programmed demos"). Those 50 demos fine-tune
an [ACT](https://arxiv.org/abs/2304.13705) policy with [LeRobot](https://huggingface.co/docs/lerobot/en/il_robots).
Then the trained model runs alone, from camera images and joint angles only, on 12 cube positions it never trained
on. It put the cube in the bin on 11 of the 12.

## Measured result

| split | starts | strict successes | when it was run |
|---|---|---|---|
| validation | 6 | 5/6 | used to pick the checkpoint and the inference setting |
| **held-out** | **12** | **11/12** | once, after that choice was frozen |

Source: [`results/heldout-result.json`](results/heldout-result.json), a compact copy of our evaluation summary
(per-start outcome, model SHA-256 `f487511b…`, settings). Start 9005 is the failure: the cube ends up in the bin, but
the policy let go late (about 12.4 s into a 13 s episode), so only 21 of the final 30 frames count as settled.

Success is strict: both jaws touch the cube, the cube rises above 4 cm and is actually released, then for the whole
final second (30 frames) all eight corners of the cube are inside the bin, it moves slower than 1 cm/s, the jaw is
open and no jaw touches it. A cube that is only lifted, or dropped near the bin, fails.

## Pipeline

```
scripted demos (MuJoCo)  ->  LeRobot dataset  ->  ACT training (lerobot-train)  ->  held-out closed-loop evaluation
collect_demos.py             make_dataset.py      make_train_config.py               evaluate.py
```

- **Scene**: LeRobot's [`lerobot/so101-tabletop-mujoco`](https://huggingface.co/lerobot/so101-tabletop-mujoco)
  at a pinned revision, downloaded by `fetch_scene.py` (SHA-256 checked, not redistributed here). Contacts are
  stiffened in memory ([`config/physics.json`](config/physics.json): 1,020 Hz physics, 34 substeps per 30 Hz
  control step, 50 solver iterations, `solref`/`solimp` on colliding geoms). Masses, friction and force limits are
  unchanged.
- **Demos** (`collect_demos.py`): least-squares IK along smooth waypoints (hover, descend, close, lift, carry,
  lower, release, retreat), sent to the position actuators. The cube moves only through jaw contact: no weld, no
  teleport. Each demo must pass the same strict test before it can enter the dataset.
- **Dataset** (`make_dataset.py`): official `LeRobotDataset` writer, 30 fps. Inputs: front and wrist RGB cameras
  (320×240) and six measured joints. Action: the next six joint targets (five arm joints in degrees, gripper 0–100 %,
  the units of LeRobot's `so101_follower`). 50 demos give 50 × 389 = 19,450 frames.
- **Policy**: LeRobot's ACT, compact settings: ResNet-18 backbone, 128-wide transformer, 2 encoder and 1 decoder
  layers, 4 heads, no VAE, chunks of 50 actions, images resized to 160×120. The policy never sees the cube or bin
  position.
- **Training, two stages** (the exact lineage of the model in the video):
  1. *base16*: 16 earlier programmed demos, ImageNet ResNet-18 start, batch 4, lr 3e-4, 1,000 steps, then resumed to
     1,500. On its own this model did not finish the task: it grasped and lifted, then stalled (0 of 8 test cubes in
     the bin).
  2. *finetune50*: warm start from base16, 50 new demos, fresh optimizer, batch 8, lr 1e-4 (backbone 1e-5), 2,000
     steps. Seed 1000.
- **Choice on validation** (6 starts, before any held-out run): checkpoint 2,000 with ACT temporal ensembling
  (coefficient 0.01, re-plan every frame) scored 5/6; the same checkpoint executing 50 or 25 actions per chunk scored
  4/6 and 1/6; 4,000 steps of fine-tuning scored 2/6 and 1/6. The held-out set was run once, with the first setting.
- **Evaluation** (`evaluate.py`): 13 s episodes (390 frames) in full contact physics. The cube pose is set once at
  reset and never written again; the policy's joint targets (clipped to the actuator ranges) are the only commands.

## Run it

Tested on Ubuntu 24.04 x86_64 with Python 3.12.3. Install into a fresh virtual environment:

```bash
sudo apt-get install python3.12-venv libegl1 libosmesa6    # EGL (GPU) or OSMesa (CPU) offscreen rendering
python3.12 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt                            # exact pins; CPU PyTorch from download.pytorch.org
# with uv instead: uv pip install -r requirements.txt --index-strategy unsafe-best-match
export MUJOCO_GL=egl        # or: export MUJOCO_GL=osmesa PYOPENGL_PLATFORM=osmesa (no GPU, much slower)
export HF_HUB_OFFLINE=1 WANDB_MODE=disabled
python fetch_scene.py                                      # 24 files, about 18 MB, into assets/
```

Run everything from this folder; outputs go to `work/`. `lerobot-train` refuses an output folder that already exists.

```bash
# Stage 1: 16 programmed demos -> base model (needs internet once for the ImageNet ResNet-18 weights)
python collect_demos.py --split base16
python make_dataset.py --demos work/demos-base16 --out work/dataset-base16 --repo-id local/so101-tidy-base16
python make_train_config.py --stage base16
lerobot-train --config_path=work/train-base16.json
lerobot-train --config_path=work/act-base16/checkpoints/001000/pretrained_model/train_config.json --resume=true --steps=1500

# Stage 2: 50 programmed demos -> fine-tuned model
python collect_demos.py --split train50
python make_dataset.py
python make_train_config.py --stage finetune50
lerobot-train --config_path=work/train-finetune50.json

# Evaluation: pick settings on validation, then run held-out once
python evaluate.py --split validation
python evaluate.py --split heldout
```

Every script has `--help`. Useful options: `collect_demos.py --limit 1` (one demo), `evaluate.py --limit 1` on
validation, `evaluate.py --action-steps 50` (chunked execution instead of temporal ensembling), `--device cuda`
for training and evaluation. To browse a dataset: `lerobot-dataset-viz --repo-id local/so101-tidy-train50 --root
work/dataset-train50 --episode-index 0`.

### Hardware and timings (what we measured)

One laptop: Intel Core i7-13620H (16 threads), 32 GB RAM, NVIDIA RTX 4060 Laptop GPU. Training and policy inference
ran on the **CPU**; the GPU was only used for MuJoCo's EGL camera rendering.

| step | time |
|---|---|
| one programmed demo | about 2.3 s (50 demos: about 2 min) |
| dataset export | about 2 s per episode (50 episodes: 108 s, 850 MB of PNG frames) |
| base16 training, 1,000 + 500 steps | 4 min 31 s + 2 min 11 s |
| finetune50 training, 2,000 steps | 20 min |
| one 13 s evaluation episode | about 10–12 s with EGL; about 2 min with OSMesa |

### What to expect when you rerun it

The demos are deterministic: on our machine `collect_demos.py` reproduces the original demonstration traces exactly
(checked on train50 demos 0 and 1 and base16 demo 0). Camera frames are not: MuJoCo's EGL rendering of the front
camera differs by one intensity level on some pixels from run to run, so two evaluations of the same checkpoint
diverge slightly from the first frame. Training is not bit-reproducible either (data-loader workers, CPU kernels,
different hardware). Expect a model that does the task on most held-out starts, not exactly 11/12 or the same
failing start. Do not tune on the held-out starts and then report that score as held-out.

## Honest limits

- **Simulation only.** Nothing here was run on a physical SO-101. The real arm adds backlash, calibration error,
  lighting and a real camera; this policy is not expected to transfer as is.
- **Scripted demos, not human teleoperation.** The demonstrations are smooth and identical in style, which makes them
  easier to imitate than human ones. The final model also saw 16 earlier scripted demos through its warm start.
- **Small evaluation.** 12 held-out starts, one cube, one fixed bin, one table. All held-out starts lie inside a
  2 cm × 2 cm square already covered by the training grid, so this measures interpolation, not generalisation to new
  objects, layouts or tasks. With 12 trials, 11/12 is a rough estimate (a 95 % interval for the success rate spans
  roughly 0.6 to 1.0).
- **Compact model, short training.** Not the full ACT model of the paper and not a converged benchmark run.

## Official resources

- LeRobot SO-101 guide (assembly, calibration, teleoperation): https://huggingface.co/docs/lerobot/en/so101
- LeRobot imitation learning on real robots (record, train, evaluate): https://huggingface.co/docs/lerobot/en/il_robots
- ACT: T. Z. Zhao, V. Kumar, S. Levine, C. Finn, *Learning Fine-Grained Bimanual Manipulation with Low-Cost
  Hardware*, RSS 2023, [arXiv:2304.13705](https://arxiv.org/abs/2304.13705)
- SO-ARM100 / SO-101 hardware: https://github.com/TheRobotStudio/SO-ARM100

## Files

| file | role |
|---|---|
| `fetch_scene.py` | downloads the pinned LeRobot scene and checks every file's SHA-256 |
| `so101_sim.py` | scene + contact settings, scripted teacher, cameras, unit conversions, containment test |
| `collect_demos.py` | programmed demonstrations for `base16` or `train50`, each checked before export |
| `make_dataset.py` | LeRobot dataset from verified demos |
| `make_train_config.py` | `lerobot-train` config for each stage |
| `evaluate.py` | closed-loop rollouts and strict scoring on `validation`, `heldout` or `train50` |
| `config/splits.json` | every start position (base16, train50, validation, held-out) and the fixed initial arm pose |
| `config/physics.json` | the contact and solver settings |
| `results/heldout-result.json` | the measured held-out result and the validation selection |
| `requirements.txt` | exact package versions of the environment that produced the result |

## Credits and licence

- Scene: [`lerobot/so101-tabletop-mujoco`](https://huggingface.co/lerobot/so101-tabletop-mujoco), revision
  `844dee6c058960c2ef42b65e2c68b47a5cf7c4f3`, Apache-2.0, by Hugging Face / LeRobot. Its SO-101 model is MuJoCo
  Menagerie's, derived from TheRobotStudio's SO-ARM100, Apache-2.0 (licence text in
  `assets/so101-tabletop-mujoco/robotstudio_so101/LICENSE` after download). Not redistributed here.
- [LeRobot](https://github.com/huggingface/lerobot) 0.6.1 (Apache-2.0) provides the dataset format, ACT, the
  trainer and the processors. [MuJoCo](https://github.com/google-deepmind/mujoco) 3.17.0 (Apache-2.0) runs the
  physics.
- This code: Apache-2.0.
