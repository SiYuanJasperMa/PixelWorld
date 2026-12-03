"""Build PixelWorld image_edit cases from the official PhyEditBench repo.
usage: python prepare_phyeditbench.py <bench_root> <inputs_root> <Type> [primary/sub/id ...]"""
import json, shutil, sys
from pathlib import Path
from PIL import Image

STATE = {'TypeA': ('input', 0), 'TypeB': ('intermediate_1', 1), 'TypeC': ('intermediate_2', 2),
         'TypeD': ('input', None), 'TypeE': ('input', None)}

def instruction(dp, t):
    steps, glob = dp['instruction']['steps'], dp['instruction']['global']
    if t in ('TypeA', 'TypeB', 'TypeC'):
        return steps[STATE[t][1]]
    if t == 'TypeD':  # verbatim packing from official gpt_eval.py build_type_fields
        return ("Apply the following steps sequentially to reach the FINAL output state.\n"
                f"Step 1:\n{steps[0]}\n\nStep 2:\n{steps[1]}\n\nStep 3:\n{steps[2]}")
    return glob

def main():
    bench, out, t = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    want = set(sys.argv[4:])
    made = []
    for meta in sorted(bench.glob('*/*/meta.json')):
        primary, sub = meta.parent.parent.name, meta.parent.name
        for dp in json.loads(meta.read_text()):
            key = f'{primary}/{sub}/{dp["id"]}'
            if want and key not in want:
                continue
            src = meta.parent / dp['frames'][STATE[t][0]]
            case = out / f'phyedit_{t}_{sub}_{dp["id"]}'.replace('&', 'and')
            case.mkdir(parents=True, exist_ok=False)
            shutil.copy2(src, case / 'first_frame.png')
            w, h = Image.open(src).size
            (case / 'prompt.txt').write_text(instruction(dp, t) + '\n')
            (case / 'task_spec.json').write_text(json.dumps({
                'benchmark': 'phyeditbench', 'task_type': 'image_edit', 'width': w, 'height': h,
                'frames': 1, 'fps': 1.0, 'audio': None}, indent=1))
            (case / 'source.json').write_text(json.dumps({'primary': primary, 'sub': sub, 'id': dp['id'], 'type': t}))
            made.append(case.name)
    print('\n'.join(made))

main()
