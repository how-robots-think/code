# Turn a $40 IKEA cart into a robot 🛒🤖

![A plain cart, its wheel base, and the finished robot with two arms and a camera](ikea-cart-robot.jpg)

Two arms, three motor wheels, one camera, 17 motors. The robot from the video is **XLeRobot**, by Vector Wang and
contributors. It is open source (Apache-2.0): the 3D files, the parts list and the code are free.

**No parts yet?** [Try it in your browser](https://vector-wangel.github.io/MuJoCo-GS-Web/) first.

## Build it in 4 steps

| Step | What you get |
|---|---|
| 1. [Buy the parts](https://xlerobot.readthedocs.io/en/latest/hardware/getting_started/material.html) | Every part with its price and a shop link (US, EU, China, India) |
| 2. [Print the 3D files](https://xlerobot.readthedocs.io/en/latest/hardware/getting_started/3d.html) | Print advice, and the files in the [hardware folder](https://github.com/Vector-Wangel/XLeRobot/tree/main/hardware) |
| 3. [Build it](https://xlerobot.readthedocs.io/en/latest/hardware/getting_started/assemble.html) | Step-by-step guide with pictures, and a [build video](https://www.youtube.com/watch?v=upB1CEFeOlk) |
| 4. [Make it move](https://xlerobot.readthedocs.io/en/latest/software/index.html) | The code to drive it with a keyboard, an Xbox controller, a Switch Joy-Con or a VR headset |

## What it really costs

| Item | Price |
|---|---|
| Basic version, all parts (IKEA cart included) | about **$660** |
| The depth camera you see in the video | about $220 more |
| 3D printing | $15 to $25 of filament, or usually under $50 with a printing service |

You also need your own laptop. Tools, shipping and taxes are not included. These are the makers' prices, read on 2026-12-29.

## Where the 17 motors go

| Where | Motors |
|---|---|
| Wheels under the cart | 3 |
| Two arms | 12 (6 each) |
| Camera neck | 2 |

They are all the same model (STS3215, 12 V), about $14 each.

## 5 tips before you start

1. **First robot? Build one arm first:** the [SO-101](https://github.com/TheRobotStudio/SO-ARM100). Two of them go on this
   cart, so nothing is wasted.
2. **Print two follower arms only.** You don't need the leader arms if you drive with a keyboard or a game controller.
3. **Write the number on each motor** when you set its ID. The build guide gives every ID.
4. **Check that all the wheels touch the floor,** the three motor wheels and the four cart wheels. If they don't, change
   the height of the base connector before you print it again.
5. **Keep the battery low,** on the middle or bottom tray, so the cart doesn't tip.

The makers announce less than 4 hours of assembly. If it is your first robot, plan for more.

## Does it tidy up by itself?

Not out of the box: you drive it. To make it do a task alone, you record demonstrations and train a model. The
[software page](https://xlerobot.readthedocs.io/en/latest/software/index.html) links the tutorials, and one that uses a
language model with voice or text commands.

---

Built one? Show us on Instagram: [@how.robots.think](https://www.instagram.com/how.robots.think/). More robots you can
build: [20 open-source robots](../build-your-own-robots/) and [13 robot hands](../robot-hands/).

The pictures are a 3D simulation of ours, and we programmed the moves in the video. The wheel base comes from
[LeKiwi](https://github.com/SIGRobotics-UIUC/LeKiwi) (Apache-2.0). Not affiliated with IKEA.
