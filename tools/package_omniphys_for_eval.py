"""Copy validated PixelWorld OmniPhys outputs into the layout read by OmniPhys
`ominiprompt/evaluate/eva_imgs.py`: <out>/<model>/<query>.png (one image per query).

usage: python tools/package_omniphys_for_eval.py <model_run_dir> <inputs_root> <split.json> <out> <model_name>
  <model_run_dir> = <runs_root>/<model_key>/<track>   (contains case_*_attempt_* dirs)
"""
import json
import shutil
import sys
from pathlib import Path

runs, inputs, split, out, model = (Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]),
                                   Path(sys.argv[4]), sys.argv[5])
data = json.loads(split.read_text())
dest = out / model
dest.mkdir(parents=True, exist_ok=True)
n = skipped = 0
for run in sorted(runs.glob('case_*_attempt_*')):
    run = run.resolve()
    manifest = json.loads((run / 'run_manifest.json').read_text())
    if manifest.get('status') != 'complete' or not manifest.get('validation', {}).get('pass'):
        skipped += 1
        continue
    case = run.name.removeprefix('case_').rsplit('_attempt_', 1)[0]
    src = json.loads((inputs / case / 'source.json').read_text())
    query = data[src['index']]['query']
    shutil.copy2(run / 'workspace' / 'frames' / '00.png', dest / f'{query}.png')
    n += 1
print(f'{n} images -> {dest} ({skipped} incomplete or invalid runs skipped)')
