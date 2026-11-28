"""Publish closed case details and their playable media in one atomic HF commit."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import time

from tools.prepare_hf_delivery import public_case,export_trace_run,TRACE_FORMAT_VERSION,sanitize
from pixelworld.util import atomic_json

DATA_BASE = 'https://huggingface.co/datasets/HuggingFriends/PixelWorld/resolve/main/data/'


def trace_cache_root(source):
    """Keep reproducible upload packages on operator-selected writable storage."""
    configured = os.environ.get('PIXELWORLD_HF_TRACE_CACHE_ROOT')
    return Path(configured).resolve() if configured else source.parent.parent/'hf_incremental_traces'


def read(path):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return {}


def package_case(source, relative):
    path = (source / relative).resolve()
    if not path.is_relative_to(source.resolve()) or path.suffix != '.json':
        raise ValueError('Invalid public detail path')
    raw = path.read_bytes()
    original = json.loads(raw)
    if original.get('status') == 'running':
        return None
    if original.get('media_refresh_pending'):
        return None
    if original.get('delivery_status') == 'complete' and not original.get('candidates'):
        return None  # Native delivery is complete, but its playable preview is not ready.
    data = public_case(original)
    media = {}
    for candidate in data.get('candidates', []):
        for field in ('preview_mp4', 'poster'):
            name = candidate.get(field)
            if not name:
                continue
            asset = (source / name).resolve()
            if not asset.is_relative_to(source.resolve()) or not asset.is_file():
                return None
            if asset.suffix not in ('.png', '.jpg', '.mp4', '.webp'):
                raise ValueError('Unexpected media format')
            media['data/' + name] = asset
            candidate[field] = DATA_BASE + name
    for candidate in data.get('candidates', []):
        name = candidate.get('code')
        if isinstance(name, str) and name and not name.startswith(('http:', 'https:')):
            # Exported candidates may contain the Python source itself.
            # Never resolve inline code as a filename (ENAMETOOLONG).
            if '\n' in name or not name.endswith('.py'):
                candidate['code_text'] = sanitize(name)
            elif len(name) <= 512:
                code_path = (source/name).resolve()
                if code_path.is_relative_to(source.resolve()) and code_path.is_file():
                    candidate['code_text'] = sanitize(code_path.read_text())
    data['publication'] = {'backend': 'huggingface', 'media_ready': True}
    bundle=source.parent.parent
    registry=read(bundle/'live_sources.json')
    suite=relative.split('/',1)[0]
    record=next((r for r in registry.get('sources',[]) if r['key']==suite),None)
    if record:
        from pixelworld.reuse import run_sources
        folder=Path(record['runs_root'])/original['model_key']/original['track']
        cache_key=Path(relative).stem
        run=next((run for run,key,_ in run_sources(folder,original['case_id']) if key==cache_key),None)
        if run:
            trace=trace_cache_root(source)/Path(relative).with_suffix('.tar.gz')
            export_trace_run(run,trace)
            remote='live/'+str(Path(relative).with_suffix('.trace.tar.gz'))
            media[remote]=trace
            data['trace_archive']='https://huggingface.co/datasets/HuggingFriends/PixelWorld/resolve/main/'+remote
            data['publication']['trace_ready']=True
            data['publication']['trace_format_version']=TRACE_FORMAT_VERSION
    return {'source_sha256': hashlib.sha256(raw).hexdigest(), 'media': media,
            'trace_ready':data.get('publication',{}).get('trace_ready',False),
            'trace_format_version':data.get('publication',{}).get('trace_format_version'),
            'detail': json.dumps(data, ensure_ascii=False, separators=(',', ':')).encode()}


def publish_cycle(source, state_path, api, batch_size=2, *, priority_groups=(), priority_cases_per_group=8,
                  cases_per_group=1):
    from huggingface_hub import CommitOperationAdd
    state = read(state_path)
    if batch_size<1:raise ValueError('Positive publication batch size required')
    if priority_cases_per_group<1:raise ValueError('Positive priority group batch size required')
    if cases_per_group<1:raise ValueError('Positive per-group publication limit required')
    ready = state.setdefault('ready', {})
    catalogue = read(source / 'catalogue.json')
    groups = catalogue.get('groups', [])
    if not groups:
        return state
    cursor = state.get('cursor', 0) % len(groups)
    selected = []
    delivery_priority=state.get('publication_round',0)%2==0
    priority_groups=set(priority_groups)
    ordered_groups=groups[cursor:]+groups[:cursor]
    if delivery_priority and priority_groups:
        ordered_groups.sort(key=lambda group:str(Path(group['path']).parent) not in priority_groups)
    checked = 0
    for group in ordered_groups:
        checked += 1
        priority=delivery_priority and str(Path(group['path']).parent) in priority_groups
        group_limit=priority_cases_per_group if priority else cases_per_group
        group_selected=0
        index = read(source / group['path'])
        histories = index.get('cases') or {}
        latest = (group.get('latest_completion') or ['', ''])[1]
        ids = ([latest] if latest in histories else []) + [k for k in sorted(histories, reverse=True) if k != latest]
        for case in ids:
            if delivery_priority:
                ordered=sorted(histories[case],key=lambda a:(a.get('status')!='complete',not a.get('reused',False),
                    a['attempt'] if a.get('status')=='complete' else -a['attempt']))
            else:
                ordered=sorted(histories[case],key=lambda a:-a['attempt'])
            for attempt in ordered:
                if priority and attempt.get('status')!='complete':
                    continue  # Failed histories retain their normal alternating rounds.
                relative = attempt['detail']
                path = source / relative
                if not path.is_file() or attempt.get('status') == 'running':
                    continue
                raw_hash = hashlib.sha256(path.read_bytes()).hexdigest()
                acknowledged=ready.get(relative,{})
                trace_required=(source.parent.parent/'live_sources.json').is_file()
                if acknowledged.get('source_sha256') == raw_hash and (not trace_required or
                        acknowledged.get('trace_ready') and acknowledged.get('trace_format_version',0)>=TRACE_FORMAT_VERSION):
                    continue
                package = package_case(source, relative)
                if package is None:
                    continue
                selected.append((relative, package))
                group_selected+=1
                break
            if group_selected>=group_limit or len(selected)>=batch_size:
                break
        if len(selected) >= batch_size:
            break
    state['cursor'] = (cursor + checked) % len(groups)
    state['publication_round']=state.get('publication_round',0)+1
    state['last_batch_count']=len(selected)
    state['last_batch_counts_by_group']={str(Path(relative).parent):sum(
        str(Path(name).parent)==str(Path(relative).parent) for name,_ in selected) for relative,_ in selected}
    if selected:
        assets = {}
        for _, package in selected:
            assets.update(package['media'])
        operations = [CommitOperationAdd(path_in_repo=name, path_or_fileobj=path) for name, path in assets.items()]
        operations += [CommitOperationAdd(path_in_repo='live/' + relative, path_or_fileobj=package['detail'])
                       for relative, package in selected]
        from tools.hf_commit_budget import commit as dataset_commit
        commit = dataset_commit(api, repo_id='HuggingFriends/PixelWorld', repo_type='dataset',
            operations=operations, commit_message='Publish ready case videos and detailed traces together')
        now = time.time()
        for relative, package in selected:
            ready[relative] = {'source_sha256': package['source_sha256'],
                              'uploaded_unix': now, 'commit': commit.oid,
                              'media_files': len(package['media']), 'trace_ready':package['trace_ready'],
                              'trace_format_version':package.get('trace_format_version')}
        state['last_commit'] = commit.oid
        state['last_uploaded_unix'] = now
    state['checked_unix'] = time.time()
    # Persist the same commit receipt through a configured storage wait rather
    # than retrying the upload after it has already reached the Hub.
    atomic_json(state_path,state)
    # These are reproducible upload packages, not original agent traces.
    # Drop only after both the HF commit and the local receipt are durable.
    cache_root=trace_cache_root(source).resolve()
    for _,package in selected:
        for remote,path in package['media'].items():
            path=Path(path)
            if remote.endswith('.trace.tar.gz') and path.resolve().is_relative_to(cache_root):
                path.unlink(missing_ok=True)
    return state


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--state', type=Path, required=True)
    parser.add_argument('--token-file', type=Path, required=True)
    parser.add_argument('--interval', type=int, default=60)
    parser.add_argument('--batch-size',type=int,default=2)
    parser.add_argument('--cases-per-group',type=int,default=1,
                        help='Ready records per ordinary group, within the overall batch limit')
    parser.add_argument('--priority-group',action='append',default=[],
                        help='Exact suite/model/track group to batch on accepted-delivery rounds')
    parser.add_argument('--priority-cases-per-group',type=int,default=8)
    args = parser.parse_args()
    if args.batch_size<1 or args.priority_cases_per_group<1 or args.cases_per_group<1:
        parser.error('Publication batch sizes must be positive')
    import os
    os.environ['HF_HUB_DISABLE_XET'] = '1'
    os.environ['HF_HUB_DISABLE_PROGRESS_BARS'] = '1'
    from huggingface_hub import HfApi
    api = HfApi(token=args.token_file.read_text().strip())
    with args.state.with_suffix('.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        while True:
            try:
                result = publish_cycle(args.source, args.state, api,args.batch_size,
                                       priority_groups=args.priority_group,
                                       priority_cases_per_group=args.priority_cases_per_group,
                                       cases_per_group=args.cases_per_group)
                print(json.dumps({'checked_unix': result.get('checked_unix'),
                                  'ready_details': len(result.get('ready', {})),
                                  'uploaded_this_cycle': result.get('last_batch_count',0),
                                  'uploaded_by_group': result.get('last_batch_counts_by_group',{}),
                                  'last_commit': result.get('last_commit')}), flush=True)
            except Exception as error:
                print(type(error).__name__, str(error), flush=True)
            time.sleep(args.interval)
