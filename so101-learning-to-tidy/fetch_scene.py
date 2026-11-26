# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 How Robots Think contributors
"""Download LeRobot's SO-101 tabletop MuJoCo scene at a pinned revision and check SHA-256.

Source: https://huggingface.co/lerobot/so101-tabletop-mujoco (Apache-2.0). The SO-101
model inside it is MuJoCo Menagerie's, derived from TheRobotStudio's SO-ARM100
(Apache-2.0, licence text in robotstudio_so101/LICENSE). Nothing is redistributed here.
"""

import argparse
import hashlib
from pathlib import Path
import urllib.request

REPO = "lerobot/so101-tabletop-mujoco"
REVISION = "844dee6c058960c2ef42b65e2c68b47a5cf7c4f3"
FILES = {
    "README.md": "35a2cd62592b35cbf5a15e33c21f3d3cf4a60e4c937a76183ce58b0e0c06303f",
    "so101_tabletop.xml": "473aa8ee86261597f2f0dc9b33f7989a242074b64ee8c811441bb2e4acc53e2c",
    "textures/wood.png": "b7368b1a407b6b0ece4e4a2fa38528e364444c601ac718a523a267d27fc147e2",
    "robotstudio_so101/LICENSE": "c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4",
    "robotstudio_so101/so101.xml": "982c02c027ec0c62d3459d0a6eb00dfb7dc13a451992e72ce99addc71f209805",
    "robotstudio_so101/assets/base_motor_holder_so101_v1.stl": "8cd2f241037ea377af1191fffe0dd9d9006beea6dcc48543660ed41647072424",
    "robotstudio_so101/assets/base_so101_v2.stl": "bb12b7026575e1f70ccc7240051f9d943553bf34e5128537de6cd86fae33924d",
    "robotstudio_so101/assets/motor_holder_so101_base_v1.stl": "31242ae6fb59d8b15c66617b88ad8e9bded62d57c35d11c0c43a70d2f4caa95b",
    "robotstudio_so101/assets/motor_holder_so101_wrist_v1.stl": "887f92e6013cb64ea3a1ab8675e92da1e0beacfd5e001f972523540545e08011",
    "robotstudio_so101/assets/moving_jaw_so101_gripper_part0_v1.stl": "3a92e115d1934d4c45cff808c4eff2ea10361a137a7f89940033a1f8a821b88c",
    "robotstudio_so101/assets/moving_jaw_so101_gripper_part1_v1.stl": "d10f6c671d26f62988ec95efee9370a0657b5833b3c5f8aad59fd69a87ef2aee",
    "robotstudio_so101/assets/moving_jaw_so101_gripper_v1.stl": "e8a5dc040b98e27453a5b74f9087d1dbca14589cf9a17c4de7868d5ab98413cd",
    "robotstudio_so101/assets/moving_jaw_so101_v1.stl": "785a9dded2f474bc1d869e0d3dae398a3dcd9c0c345640040472210d2861fa9d",
    "robotstudio_so101/assets/rotation_pitch_so101_v1.stl": "9be900cc2a2bf718102841ef82ef8d2873842427648092c8ed2ca1e2ef4ffa34",
    "robotstudio_so101/assets/sts3215_03a_no_horn_v1.stl": "75ef3781b752e4065891aea855e34dc161a38a549549cd0970cedd07eae6f887",
    "robotstudio_so101/assets/sts3215_03a_v1.stl": "a37c871fb502483ab96c256baf457d36f2e97afc9205313d9c5ab275ef941cd0",
    "robotstudio_so101/assets/under_arm_so101_v1.stl": "d01d1f2de365651dcad9d6669e94ff87ff7652b5bb2d10752a66a456a86dbc71",
    "robotstudio_so101/assets/upper_arm_so101_v1.stl": "475056e03a17e71919b82fd88ab9a0b898ab50164f2a7943652a6b2941bb2d4f",
    "robotstudio_so101/assets/waveshare_mounting_plate_so101_v2.stl": "e197e24005a07d01bbc06a8c42311664eaeda415bf859f68fa247884d0f1a6e9",
    "robotstudio_so101/assets/wrist_roll_follower_so101_camera_mount.stl": "58c457b33a26d9c9bb337aa351173e7123f84719a93f486541adef6eba57ae21",
    "robotstudio_so101/assets/wrist_roll_follower_so101_gripper_part0_v1.stl": "370eb470a6ab48b08febcaeb5274d2bcc91246692532ce12c795fb82977def72",
    "robotstudio_so101/assets/wrist_roll_follower_so101_gripper_v1.stl": "65f32debcf265420c0160afe004f8befc5df4b3e578fd59ebaa62eade0371224",
    "robotstudio_so101/assets/wrist_roll_follower_so101_v1.stl": "4b17b410a12d64ec39554abc3e8054d8a97384b2dc4a8d95a5ecb2a93670f5f4",
    "robotstudio_so101/assets/wrist_roll_pitch_so101_v2.stl": "6c7ec5525b4d8b9e397a30ab4bb0037156a5d5f38a4adf2c7d943d6c56eda5ae",
}


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dest", type=Path, default=Path(__file__).resolve().parent / "assets" / "so101-tabletop-mujoco",
                        help="where to put the scene (default: assets/so101-tabletop-mujoco)")
    args = parser.parse_args()
    for name, expected in FILES.items():
        target = args.dest / name
        if target.is_file() and sha256(target) == expected:
            continue
        url = f"https://huggingface.co/{REPO}/resolve/{REVISION}/{name}"
        target.parent.mkdir(parents=True, exist_ok=True)
        partial = target.with_name(target.name + ".part")
        with urllib.request.urlopen(url, timeout=60) as response:
            partial.write_bytes(response.read())
        if sha256(partial) != expected:
            partial.unlink()
            raise SystemExit(f"SHA-256 mismatch for {name} from {url}")
        partial.replace(target)
        print(f"downloaded {name}")
    print(f"{len(FILES)} files verified in {args.dest}")


if __name__ == "__main__":
    main()
