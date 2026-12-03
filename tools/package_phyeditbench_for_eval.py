"""Copy validated PixelWorld PhyEditBench outputs into the official gpt_eval.py layout.
usage: python package_phyeditbench_for_eval.py <runs_root>/<model_key>/vision-agent <inputs_root> <out> <model_name>"""
import json, shutil, sys
from pathlib import Path
runs = Path(sys.argv[1]); inputs = Path(sys.argv[2]); out = Path(sys.argv[3]); model = sys.argv[4]
n = 0
for run in sorted(runs.glob('case_*_attempt_*')):
    m = json.loads((run / 'run_manifest.json').read_text())
    if m.get('status') != 'complete' or not m.get('validation', {}).get('pass'):
        continue
    case = run.name.removeprefix('case_').rsplit('_attempt_', 1)[0]
    src = json.loads((inputs / case / 'source.json').read_text())
    dst = out / model / src['primary'] / src['sub'] / src['type'] / f"{src['id']}.png"
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(run / 'workspace' / 'frames' / '00.png', dst); n += 1
print(n, 'images ->', out / model)
