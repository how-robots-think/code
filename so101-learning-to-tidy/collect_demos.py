# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 How Robots Think contributors
"""Generate programmed (scripted) demonstrations in MuJoCo for one training split.

Each demo is checked before it can enter a dataset: lift above 4 cm, two-jaw contact
while carrying, and for the whole final second the cube inside the bin, nearly still,
jaw open and not touching it. Validation and held-out starts are never collected.
"""

import argparse
import hashlib
import json
from pathlib import Path
import time

import so101_sim as sim


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--split", choices=("base16", "train50"), default="train50",
                        help="base16: the 16 starts of the first model; train50: the 50 fine-tuning starts")
    parser.add_argument("--out", type=Path, default=None, help="output folder (default: work/demos-<split>)")
    parser.add_argument("--limit", type=int, help="only the first N starts (smoke test)")
    parser.add_argument("--scene", type=Path, default=sim.DEFAULT_SCENE)
    parser.add_argument("--physics", type=Path, default=sim.DEFAULT_PHYSICS)
    parser.add_argument("--splits", type=Path, default=sim.DEFAULT_SPLITS)
    args = parser.parse_args()
    out = args.out or Path("work") / f"demos-{args.split}"
    out.mkdir(parents=True, exist_ok=True)

    starts = sim.load_json(args.splits)[args.split][:args.limit]
    teacher = sim.ScriptedTeacher(sim.build_model(args.scene, args.physics))
    records, began = [], time.monotonic()
    for start in starts:
        index = start["index"]
        trace = out / f"demo-{index}-states.json"
        tic = time.monotonic()
        rows, result = teacher.run(start["object_xy_m"])
        result["settled_final_second"] = teacher.settled_at_end(rows)
        trace.write_text(json.dumps(rows))
        (out / f"demo-{index}-result.json").write_text(json.dumps(result, indent=2) + "\n")
        if not (result["success"] and result["settled_final_second"]):
            raise SystemExit(f"demo {index} did not complete a settled placement; not exported")
        records.append({"index": index, "start_xy": start["object_xy_m"], "trace": trace.name,
                        "sha256": hashlib.sha256(trace.read_bytes()).hexdigest(), "frames": len(rows)})
        print(json.dumps({"demo": index, "ok": True, "max_rise_m": round(result["maximum_cube_rise_m"], 4),
                          "seconds": round(time.monotonic() - tic, 1)}), flush=True)
    summary = {"split": args.split, "episodes": len(records), "source": "programmed MuJoCo demonstrations",
               "teleoperated": False, "wall_seconds": time.monotonic() - began, "demos": records}
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(f"{len(records)} verified demonstrations in {out}")


if __name__ == "__main__":
    main()
