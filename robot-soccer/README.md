# Train your own soccer robot, for free ⚽🤖

Tesla's Optimus plays soccer, but Tesla has not published how it was trained. These five projects did publish their code. Nothing to buy:
the robots run in simulation, on your computer.

![The four levels from the video, in simulation](levels.jpg)

## Start here

| You have | Start with |
|---|---|
| A normal laptop, no graphics card | **Project 1** (simple players) or **Project 2** (real humanoid models) |
| An NVIDIA graphics card | **Project 3**, the one behind levels 1 and 2 of the video |

## Try it in 5 minutes, on a laptop

You need Python. This opens Google DeepMind's soccer field (project 1) with two teams of two:

```bash
pip install dm_control
curl -O https://raw.githubusercontent.com/how-robots-think/code/main/robot-soccer/play.py
python play.py
```

The players move at random: they have not learned anything yet. In [`play.py`](play.py), the function `random_players` decides every
move. Training means replacing it with a policy that has learned to score.

Checked with dm_control 1.0.41 on Linux.

## The five projects

| # | Project | What you get | Robot | You need | Licence |
|---|---|---|---|---|---|
| 1 | [dm_control soccer](https://github.com/google-deepmind/dm_control/tree/main/dm_control/locomotion/soccer) | Google DeepMind's soccer field for teams of simulated players. Train yours from zero | Simple simulated players | Python | Apache-2.0 |
| 2 | [3by3-soccer1](https://github.com/pai-maty0505/3by3-soccer1) | A full 3 vs 3 humanoid match, with trained players. Instructions in Japanese | Booster T1 | Python 3.12 on Ubuntu, no graphics card. Slow: 2 to 3 hours of computing for a 2-minute match | BSD-3-Clause |
| 3 | [HumanoidSoccer](https://github.com/TeleHuman/HumanoidSoccer) | Training code, human kick motions and a trained player | Unitree G1 | Isaac Lab and an NVIDIA card to train | Non-commercial use only |
| 4 | [RoboNaldo](https://github.com/OpenDriveLab/RoboNaldo) | Five training stages, from copying a kick to shooting a moving ball. No trained player included | Unitree G1 | Isaac Lab and an NVIDIA card | MIT |
| 5 | [humanoid-soccer](https://github.com/Daffan/humanoid-soccer) | Four training stages. The robot learns to chase and kick with a noisy view of the ball | Booster T1 | Isaac Gym and an NVIDIA card | see its LICENSE file |

Read on 2027-01-01. Each project belongs to its authors: thank them with a star, and check the licence before you use it at work.

## What we measured for the video

| Level | Test in the MuJoCo simulator | Result |
|---|---|---|
| 1. Blind | G1, ball rolling slowly, the robot only knows where the ball was at the start | 17 goals out of 100 |
| 2. Tracking | Same robot, same starts, ball position given 50 times a second | 91 goals out of 100 |
| 3. A rival | Two T1, each trained alone, one ball | 26 of 32 games end with a crash |

The simulator gives the robot the exact position of the ball. A real robot must find it with its cameras, which is harder.

The final level, playing against copies of yourself, is called **self-play**. Google DeepMind explains how it trained small soccer robots with it in
[this paper](https://arxiv.org/abs/2304.13653). We did not train that level ourselves.

## Words to know

- **Policy**: the small neural network that decides how every joint moves.
- **Reinforcement learning**: the robot tries, gets points, and tries again, thousands of copies at a time.
- **Simulation**: a physics engine where falling costs nothing.

New to all this? Start with our [free path to learn robotics](https://github.com/how-robots-think/learn-robotics).

Not affiliated with Tesla, Unitree, Booster Robotics or Google DeepMind.
