# 13 robot hands, free 3D models

Every hand from the video, with the page where its simulation model is published. Licences were read in each repository
on 2026-12-23. They differ: check the one you pick before you sell anything.

## Simulation models

| Hand | Maker | Model | Licence of the model |
|---|---|---|---|
| Shadow Hand | Shadow Robot | https://github.com/google-deepmind/mujoco_menagerie/tree/main/shadow_hand | Apache-2.0 |
| DEX-EE | Shadow Robot | https://github.com/google-deepmind/mujoco_menagerie/tree/main/shadow_dexee | Apache-2.0 |
| Allegro Hand | Wonik Robotics | https://github.com/google-deepmind/mujoco_menagerie/tree/main/wonik_allegro | BSD-2-Clause |
| LEAP Hand | Carnegie Mellon University | https://github.com/google-deepmind/mujoco_menagerie/tree/main/leap_hand | MIT |
| Aero Hand Open | TetherIA | https://github.com/google-deepmind/mujoco_menagerie/tree/main/tetheria_aero_hand_open | Apache-2.0 |
| Sharpa Wave | Sharpa | https://github.com/google-deepmind/mujoco_menagerie/tree/main/sharpa_wave | Apache-2.0 |
| AmazingHand | Pollen Robotics | https://github.com/pollen-robotics/AmazingHand | Apache-2.0 (code), CC BY 4.0 (design) |
| ORCA Hand | ORCA Dexterity | https://github.com/orcahand/orcahand_description | MIT |
| RUKA | New York University | https://github.com/ruka-hand/RUKA | MIT |
| Ability Hand | PSYONIC | https://github.com/psyonicinc/ability-hand-api | MIT |
| Wuji Hand | Wuji Technology | https://github.com/wuji-technology/wuji-hand-description | MIT |
| SVH | SCHUNK | https://github.com/dexsuite/dex-urdf/tree/main/robots/hands/schunk_hand | GPL-3.0 |
| BarrettHand (community model) | Barrett Technology | https://github.com/jhu-lcsr-attic/bhand_model | BSD (declared in its package file) |

## Five you can build yourself, cheapest first

Prices are the makers' own published figures, read on 2026-12-23. Shipping and taxes may be added.
Euro and franc prices are converted at the European Central Bank rates of that day, rounded up.
The Aero Hand kit is on https://shop.tetheria.ai/products/aero-hand-open-complete-kit

| Hand | Price | Build files | Licence of the build files |
|---|---|---|---|
| AmazingHand | under $215 | https://github.com/pollen-robotics/AmazingHand | CC BY 4.0 |
| Aero Hand Open | $529, complete kit from its shop | https://github.com/TetherIA/aero-hand-open | CC BY-NC-SA 4.0 (non-commercial) |
| RUKA | under $1,300 | https://ruka-hand.github.io/ | not stated, ask the authors |
| LEAP Hand | under $2,000 | https://v1.leaphand.com/ | CC BY-NC-SA (non-commercial) |
| ORCA Hand (version 1) | under $2,310 in parts | https://github.com/orcahand/orcahand_hardware/tree/main/orca_v1 | CC BY 4.0 |

## Try one in two minutes

```bash
pip install mujoco
git clone --depth 1 https://github.com/google-deepmind/mujoco_menagerie
python -m mujoco.viewer --mjcf=mujoco_menagerie/shadow_hand/scene_right.xml
```

Open the Control panel on the right and drag the sliders: each one moves a joint.
