"""Refresh and publish measured plots when their source snapshots change."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import time

from tools.build_cost_score_plots import build
from tools.hf_commit_budget import commit


def source_digest(web_root, main_status):
    paths = [web_root / 'cost_effect_progress.json', main_status]
    analysis = web_root / 'analysis_progress.json'
    if analysis.is_file():
        paths.append(analysis)
    value = hashlib.sha256()
    for path in paths:
        snapshot = json.loads(path.read_text())
        if path == main_status:
            snapshot = {'protocol': snapshot.get('protocol'), 'models': {
                model: {benchmark: {key: cell.get(key) for key in ('score', 'scored', 'expected', 'counts')}
                        for benchmark, cell in cells.items()}
                for model, cells in snapshot.get('models', {}).items()}}
        elif path == analysis:
            snapshot = {'conditions': [{
                'id': condition['id'], 'cases': condition.get('cases'), 'track': condition.get('track'),
                'models': [{'key': model['key'], 'complete': model.get('complete'), 'total': model.get('total'),
                            'evaluation': {key: (model.get('evaluation') or {}).get(key)
                                           for key in ('full_scope_scored', 'metrics')}}
                           for model in condition.get('models', [])]}
                for condition in snapshot.get('conditions', [])]}
        # Poll timestamps alone do not change a measured point. Keep counters,
        # scores, usage, prices and provenance in the source identity.
        snapshot = {key: item for key, item in snapshot.items()
                    if key not in ('updated_at', 'updated_utc')}
        body = json.dumps(snapshot, sort_keys=True, separators=(',', ':')).encode()
        value.update(path.name.encode() + b'\0' + body + b'\0')
    return value.hexdigest()


def main():
    from huggingface_hub import HfApi, CommitOperationAdd
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--web-root', type=Path, required=True)
    parser.add_argument('--main-status', type=Path, required=True)
    parser.add_argument('--token-file', type=Path, required=True)
    parser.add_argument('--interval', type=float, default=60)
    args = parser.parse_args()
    if args.interval < 60:
        parser.error('Publish no more than once per minute')
    api = HfApi(token=args.token_file.read_text().strip())
    previous = None
    while True:
        try:
            digest = source_digest(args.web_root, args.main_status)
            if digest != previous:
                proof = build(args.web_root, args.main_status)
                files = [args.web_root / 'cost_score_plots.html', args.web_root / 'cost_effects.html',
                         *sorted((args.web_root / 'cost_score_charts').glob('*'))]
                operations = []
                for path in files:
                    body = path.read_bytes()
                    if path.suffix in ('.json', '.html', '.svg') and any(x in body for x in (b'/mnt/', b'/home/tiger/', b'hf_', b'ghp_')):
                        raise ValueError('Private data in chart publication')
                    operations.append(CommitOperationAdd(path_in_repo=path.relative_to(args.web_root).as_posix(), path_or_fileobj=body))
                receipt = commit(api, repo_id='HuggingFriends/PixelWorld-dashboard', repo_type='space',
                    operations=operations, commit_message='Refresh measured cost-score plots and analysis settings')
                commit(api, repo_id='HuggingFriends/PixelWorld', repo_type='dataset', operations=[
                    CommitOperationAdd(path_in_repo='dashboard/' + p.relative_to(args.web_root).as_posix(), path_or_fileobj=p.read_bytes()) for p in files],
                    commit_message='Archive measured cost-score plot snapshot')
                previous = digest
                print({'commit': receipt.oid, 'points': len(proof['rows'])}, flush=True)
        except Exception as exc:
            print({'error': type(exc).__name__}, flush=True)
        time.sleep(args.interval)


if __name__ == '__main__':
    main()
