"""Stage only pinned Last Exam images/prompts for PixelWorld generation."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from PIL import Image

from pixelworld.media import contract, task_rules

OFFICIAL_COMMIT = "9af43dc004e40a18137801481fb07a19da533742"
PROTOCOL = "pixelworld-world-models-last-exam-i2v-v1"


def stage(source: Path, output: Path) -> dict:
    source = source.resolve()
    output = output.absolute()
    head = subprocess.check_output(["git", "-C", str(source), "rev-parse", "HEAD"], text=True).strip()
    if head != OFFICIAL_COMMIT:
        raise ValueError(f"Expected official evaluator/data commit {OFFICIAL_COMMIT}; got {head}")
    if output.exists() or output.is_symlink() or output.is_relative_to(source):
        raise ValueError("Use a fresh output directory outside the official repository")
    names = subprocess.check_output(["git", "-C", str(source), "ls-tree", "-r", "--name-only", head], text=True).splitlines()
    tasks = sorted((name.rsplit("/", 1)[0] for name in names if name.endswith("/first_frame.png")),
                   key=lambda name: int(name.rsplit("/", 1)[-1][1:]))
    if len(tasks) != 40 or {name.rsplit("/", 1)[-1] for name in tasks} != {f"P{i}" for i in range(1, 41)}:
        raise ValueError("The pinned source must contain exactly P1 through P40")
    output.mkdir(parents=True)
    rows = []
    for task in tasks:
        task_id = task.rsplit("/", 1)[-1]
        case_id = task_id + "_seed42"
        folder = output / case_id
        folder.mkdir()
        hashes = {}
        for name in ("first_frame.png", "prompt.txt"):
            raw = subprocess.check_output(["git", "-C", str(source), "show", head + ":" + task + "/" + name])
            (folder / name).write_bytes(raw)
            hashes[name] = hashlib.sha256(raw).hexdigest()
        with Image.open(folder / "first_frame.png") as image:
            original_width, original_height = image.size
        width, height = ((1344, 768) if task_id in ("P3", "P14") else
                         (round(original_width / original_height * 720 / 2) * 2, 720))
        spec = {"benchmark": "world-models-last-exam-in-physics", "task_type": "i2v",
                "width": width, "height": height, "frames": 120, "fps": 24,
                "audio": None, "conditioning_resize_filter": "lanczos"}
        (folder / "task_spec.json").write_text(json.dumps(spec, indent=2) + "\n")
        contract(folder)
        (folder / "GENERATION_RULES.md").write_text(task_rules(spec))
        rows.append({"case_id": case_id, "task_id": task_id, "source_task": task,
                     "sample_label": 42, "seed_sent_to_model_api": False,
                     "input_sha256": hashes, "media_contract": spec})
    manifest = {"protocol": PROTOCOL, "official_repo": "https://github.com/Einsia/phys-last-exam",
                "official_commit": head, "cases_per_model": 40, "samples_per_task": 1,
                "selection": "one predeclared first sample; no best-of selection",
                "primary_track": "vision-agent", "evaluator_assets_excluded": True,
                "cases": rows}
    (output / "input_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    manifest = stage(args.source, args.output)
    print(json.dumps({"protocol": manifest["protocol"], "cases": len(manifest["cases"]),
                      "samples_per_task": 1, "official_commit": manifest["official_commit"]}))


if __name__ == "__main__":
    main()
