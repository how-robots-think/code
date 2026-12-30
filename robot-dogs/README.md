# 23 robot dogs, and every 3D model is free 🐕🤖

![The pack of robot dogs from the video](robot-dogs.jpg)

All the robot dogs from the video, with a link to each 3D model. Free to download: open one, look inside, make it walk in
simulation.

## Build a real one

![SpotMicro in yellow and Pupper v3 in turquoise](build-one.jpg)

| Robot | Price | Start here |
|---|---|---|
| **SpotMicro** | about $800 ([one builder's total](https://github.com/MZandtheRaspberryPi/spot_micro_demo)) | [3D files to print](https://www.thingiverse.com/thing:3445283), by KDY0523 · [walking code](https://github.com/mike4192/spotMicro) |
| **Pupper v3** | about $2,000 ([the makers' price](https://pupper-v3-documentation.readthedocs.io/en/latest/)) | [Build guide](https://pupper-v3-documentation.readthedocs.io/en/latest/) · [3D model](https://github.com/G-Levine/pupper_v3_description) |

Prices read on 2026-12-30. Tools, shipping and taxes are not included.

## Make one walk in simulation

The Go2 and the Go2-W in the video move with free, already trained AI policies. They come from a community project,
[rl_sar](https://github.com/fan-ziqi/rl_sar), and are not Unitree's own controller. It has policies for the
[A1, B2, B2-W, Go2 and Go2-W](https://github.com/fan-ziqi/rl_sar/tree/main/policy).

## Open one on your computer

You need Python and Git. The simulator, [MuJoCo](https://mujoco.org), is free and runs on a normal laptop.

```bash
pip install mujoco
git clone --depth 1 https://github.com/google-deepmind/mujoco_menagerie
python -m mujoco.viewer --mjcf=mujoco_menagerie/unitree_go2/scene.xml
```

A window opens with the Go2. Double-click a leg, then hold Ctrl and drag to pull on it. For another dog, change the folder:
`boston_dynamics_spot`, `anybotics_anymal_c`, `unitree_go1`...

It will not walk yet: this is only the body. For the walking part, see `rl_sar` above.

## All 23 models

| # | Robot | Maker | 3D model | Licence |
|---|---|---|---|---|
| 1 | SpotMicro | KDY0523 | [mike4192/spotMicro](https://github.com/mike4192/spotMicro) | see the note below |
| 2 | Pupper v3 | Stanford, Hands-On Robotics | [pupper_v3_description](https://github.com/G-Levine/pupper_v3_description) | MIT |
| 3 | PuppyPi | Hiwonder | [puppypi_description](https://github.com/Hiwonder/PuppyPi-ROS/tree/HEAD/src/simulations/puppypi_description) | MIT |
| 4 | Mini Cheetah | MIT, community model | [mini_cheetah_urdf](https://github.com/Derek-TH-Wang/mini_cheetah_urdf) | BSD, as its package file says |
| 5 | Solo 12 | Open Dynamic Robot Initiative | [solo_description](https://github.com/Gepetto/example-robot-data/tree/HEAD/robots/solo_description) | BSD-3-Clause |
| 6 | HyQ | IIT | [hyq_description](https://github.com/Gepetto/example-robot-data/tree/HEAD/robots/hyq_description) | Apache-2.0 |
| 7 | Spot | Boston Dynamics | [boston_dynamics_spot](https://github.com/google-deepmind/mujoco_menagerie/tree/HEAD/boston_dynamics_spot) | BSD-3-Clause |
| 8 | ANYmal B | ANYbotics | [anybotics_anymal_b](https://github.com/google-deepmind/mujoco_menagerie/tree/HEAD/anybotics_anymal_b) | BSD-3-Clause |
| 9 | ANYmal C | ANYbotics | [anybotics_anymal_c](https://github.com/google-deepmind/mujoco_menagerie/tree/HEAD/anybotics_anymal_c) | BSD-3-Clause |
| 10 | ANYmal D | ANYbotics | [anymal_d_simple_description](https://github.com/ANYbotics/anymal_d_simple_description) | BSD-3-Clause |
| 11 | Barkour v0 | Google DeepMind | [google_barkour_v0](https://github.com/google-deepmind/mujoco_menagerie/tree/HEAD/google_barkour_v0) | Apache-2.0 |
| 12 | Barkour vB | Google DeepMind | [google_barkour_vb](https://github.com/google-deepmind/mujoco_menagerie/tree/HEAD/google_barkour_vb) | Apache-2.0 |
| 13 | A1 | Unitree | [unitree_a1](https://github.com/google-deepmind/mujoco_menagerie/tree/HEAD/unitree_a1) | BSD-3-Clause |
| 14 | A2 | Unitree | [a2](https://github.com/unitreerobotics/unitree_mujoco/tree/HEAD/unitree_robots/a2) | BSD-3-Clause |
| 15 | Aliengo | Unitree | [aliengo_description](https://github.com/unitreerobotics/unitree_ros/tree/HEAD/robots/aliengo_description) | BSD-3-Clause |
| 16 | AS2 | Unitree | [as2](https://github.com/unitreerobotics/unitree_mujoco/tree/HEAD/unitree_robots/as2) | BSD-3-Clause |
| 17 | B1 | Unitree | [b1_description](https://github.com/unitreerobotics/unitree_ros/tree/HEAD/robots/b1_description) | BSD-3-Clause |
| 18 | B2 | Unitree | [b2](https://github.com/unitreerobotics/unitree_mujoco/tree/HEAD/unitree_robots/b2) | BSD-3-Clause |
| 19 | B2-W | Unitree | [b2w](https://github.com/unitreerobotics/unitree_mujoco/tree/HEAD/unitree_robots/b2w) | BSD-3-Clause |
| 20 | Go1 | Unitree | [unitree_go1](https://github.com/google-deepmind/mujoco_menagerie/tree/HEAD/unitree_go1) | BSD-3-Clause |
| 21 | Go2 | Unitree | [unitree_go2](https://github.com/google-deepmind/mujoco_menagerie/tree/HEAD/unitree_go2) | BSD-3-Clause |
| 22 | Go2-W | Unitree | [go2w](https://github.com/unitreerobotics/unitree_mujoco/tree/HEAD/unitree_robots/go2w) | BSD-3-Clause |
| 23 | Laikago | Unitree | [laikago_description](https://github.com/unitreerobotics/unitree_ros/tree/HEAD/robots/laikago_description) | BSD-3-Clause |

**SpotMicro:** the code is MIT. The printed parts are KDY0523's design: read the licence on the
[Thingiverse page](https://www.thingiverse.com/thing:3445283) before you share or sell anything made from them.

## Good to know

A free 3D model is not a free robot. For Spot, ANYmal and the Unitree dogs you get the shape and the joints, for simulation.
Only SpotMicro and Pupper are shown in the video as robots to build at home.

The video is a simulation. The turquoise Pupper and the grey PuppyPi are our colours. We are not affiliated with these makers.
