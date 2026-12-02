"""Build PixelWorld t2i cases from the official OmniPhys test split.
usage: python prepare_omniphys.py <test.json> <inputs_root> [index ...]"""
import json, sys
from pathlib import Path
data = json.loads(Path(sys.argv[1]).read_text())
out = Path(sys.argv[2]); idx = [int(i) for i in sys.argv[3:]] or range(len(data))
for i in idx:
    item = data[i]
    case = out / f'omniphys_test_{i:04d}'
    case.mkdir(parents=True, exist_ok=False)
    (case / 'prompt.txt').write_text(item['query'] + '\n')
    (case / 'task_spec.json').write_text(json.dumps({'benchmark': 'omniphys', 'task_type': 't2i', 'width': 1024,
        'height': 1024, 'frames': 1, 'fps': 1.0, 'audio': None}, indent=1))
    (case / 'source.json').write_text(json.dumps({'split': 'test', 'index': i, 'phy_know': item['phy_know']}))
    print(case.name, '|', item['phy_know'], '|', item['query'])
