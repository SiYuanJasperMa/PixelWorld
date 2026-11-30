"""Versioned, local exports for trajectory analysis and later agentic SFT.

The raw CLI archive remains authoritative. Normalized events do not claim to
reconstruct unexposed provider context or hidden reasoning.
"""
from __future__ import annotations

import base64
from collections import Counter
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re

from .util import atomic_json, sha256

SCHEMA = 'pixelworld-recording-v1'
FIELDS = ('input_tokens', 'cached_input_tokens', 'cache_creation_input_tokens',
          'output_tokens', 'reasoning_output_tokens', 'total_tokens')


def _json(path, default=None):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return {} if default is None else default


def _jsonl(path):
    rows, malformed = [], 0
    if path.is_file():
        for index, line in enumerate(path.open()):
            try:
                value = json.loads(line)
                if not isinstance(value, dict):
                    raise ValueError('Not an event')
                rows.append((index, value))
            except ValueError:
                malformed += 1
    return rows, malformed


def _write_jsonl(path, rows):
    path.write_text(''.join(json.dumps(row, ensure_ascii=False) + '\n' for row in rows))

def refresh_audit_recovered_status(run: Path) -> dict:
    """Refresh only derived status flags after an independently verified recovery."""
    run = run.resolve()
    manifest_path, index_path = run/'run_manifest.json', run/'recording/index.json'
    if not index_path.is_file():
        return {'status': 'recording_index_unavailable'}
    manifest_bytes, index_bytes = manifest_path.read_bytes(), index_path.read_bytes()
    manifest, index = json.loads(manifest_bytes), json.loads(index_bytes)
    proof = manifest.get('audit_revalidation') or {}
    hashes = proof.get('source_hashes') or {}
    if (manifest.get('status') != 'complete' or not manifest.get('validation', {}).get('pass')
            or proof.get('pixels_or_code_changed') is not False
            or not all(hashes.get(name) and hashes[name] == manifest.get(field)
                       for name, field in [('generate.py', 'generate_sha256'), ('pixels.npz', 'pixels_sha256')])):
        return {'status': 'not_a_verified_audit_recovery'}
    if index.get('schema') != SCHEMA or any(index.get('provenance', {}).get(key) != manifest.get(key)
                                          for key in ('model_key', 'case_id', 'track')):
        raise ValueError('Recording index belongs to a different run')
    raw_path = (index_path.parent/index['raw_rollout']).resolve()
    if run not in raw_path.parents or sha256(raw_path) != index.get('raw_rollout_sha256'):
        raise ValueError('Original recorded rollout changed; derived status retained')
    issues = index.get('completeness_issues')
    if not isinstance(issues, list) or any(not isinstance(v, str) for v in issues):
        raise ValueError('Recording completeness flags are malformed')
    stale = {'generation_or_audit_not_passed'}
    if (not manifest.get('stop_reason') and not manifest.get('watchdog')
            and 'turn.completed' in manifest.get('validation', {}).get('terminal_events', [])):
        stale.add('interrupted_trajectory')
    removed = [v for v in issues if v in stale]
    index.update(status='complete', stop_reason=manifest.get('stop_reason'),
                 completeness_issues=[v for v in issues if v not in stale], training_ready=False)
    index['sft_full_trajectory_candidate'] = not index['completeness_issues']
    summary = {k:index[k] for k in ('schema', 'sft_full_trajectory_candidate', 'training_ready',
                                  'completeness_issues', 'api_usage_records', 'conversation_event_count', 'candidate_count')}
    if json.loads(index_bytes) == index and manifest.get('recording_bundle') == summary:
        return {'status': 'unchanged'}
    logs = run/'logs'
    index_backup = logs/('recording_index_before_status_refresh_'+hashlib.sha256(index_bytes).hexdigest()[:16]+'.json')
    manifest_backup = logs/('run_manifest_before_recording_status_refresh_'+hashlib.sha256(manifest_bytes).hexdigest()[:16]+'.json')
    for path, data in ((index_backup, index_bytes), (manifest_backup, manifest_bytes)):
        if not path.exists():
            with path.open('xb') as f:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
        if path.read_bytes() != data:
            raise ValueError('A different recording status backup already exists')
    if manifest_path.read_bytes() != manifest_bytes or index_path.read_bytes() != index_bytes:
        raise ValueError('Recording producer changed during status refresh')
    atomic_json(index_path, index)
    refresh = {'status': 'refreshed', 'removed_stale_flags': removed,
               'original_index': str(index_backup.relative_to(run)),
               'original_index_sha256': hashlib.sha256(index_bytes).hexdigest(),
               'original_manifest': str(manifest_backup.relative_to(run)),
               'raw_rollout_changed': False, 'code_or_pixels_changed': False,
               'training_ready_granted': False}
    manifest.update(recording_bundle=summary, recording_status_refresh=refresh)
    atomic_json(manifest_path, manifest)
    return refresh


def _recorded_archives(run: Path):
    """Use complete resumed history when it covers the original archive exactly.

    Preserve all raw files. Otherwise retain the ordered union with maximum
    occurrence counts, so copied history is not counted twice and new events
    are not silently omitted.
    """
    paths=[run/'logs/full_rollout.jsonl']+sorted(run.glob('recovery_*/logs/full_rollout.jsonl'))
    if len(paths)==1:
        raw,malformed=_jsonl(paths[0])
        source='../logs/full_rollout.jsonl'
        sources=[{'path':source,'sha256':sha256(paths[0]),'events':len(raw),'malformed_events':malformed}] if paths[0].is_file() else []
        return [(i,{**event,'_recording_source_archive':source,'_recording_source_event_index':i})
                for i,event in raw],malformed,sources,paths[0]
    raw=[];counts=Counter();sources=[];malformed=0;selected=paths[0]
    for path in paths:
        if not path.is_file():continue
        entries,errors=_jsonl(path);malformed+=errors
        fingerprint=lambda event:json.dumps(event,sort_keys=True,ensure_ascii=False)
        present=Counter(fingerprint(event) for _,event in entries)
        sources.append({'path':'../'+str(path.relative_to(run)),'sha256':sha256(path),
                        'events':len(entries),'malformed_events':errors})
        annotate=lambda event,index:{**event,'_recording_source_archive':'../'+str(path.relative_to(run)),
                                      '_recording_source_event_index':index}
        if not (counts-present):
            raw=[(i,annotate(event,index)) for i,(index,event) in enumerate(entries)]
            counts=present;selected=path
        else:
            observed=Counter()
            for index,event in entries:
                key=fingerprint(event);observed[key]+=1
                if observed[key]>counts[key]:raw.append((len(raw),annotate(event,index)))
            counts |= present
    return raw,malformed,sources,selected


def write_bundle(run: Path) -> dict:
    """Export already-recorded data outside the model workspace; no model calls."""
    manifest = _json(run/'run_manifest.json')
    target = run/'recording';target.mkdir(exist_ok=True)
    logs = run/'logs'
    raw, malformed, raw_archives, selected_archive = _recorded_archives(run)
    events, event_errors = _jsonl(logs/'events.jsonl')
    workspace = run/'workspace'
    problems = []
    missing_blobs = set()

    def resolve(value):
        if isinstance(value, dict):
            return {k: resolve(v) for k, v in value.items()}
        if isinstance(value, list):
            return [resolve(v) for v in value]
        if isinstance(value, str):
            match = re.fullmatch(r'traex-rollout-blob:v1:sha256:([0-9a-f]{64}):(\d+)', value)
            if match:
                digest, count = match[1], int(match[2])
                candidates=[logs/'rollout-blobs/sha256'/digest[:2]/digest]+[
                    p/'rollout-blobs/sha256'/digest[:2]/digest for p in sorted(run.glob('recovery_*/logs'))]
                file=next((p for p in candidates if p.is_file()),candidates[0])
                if not file.is_file():
                    missing_blobs.add(value);return {'unavailable_blob': value}
                data = file.read_bytes()
                if len(data) != count or hashlib.sha256(data).hexdigest() != digest:
                    missing_blobs.add(value);return {'invalid_blob': value}
                return data.decode('utf-8')
        return value

    def portable(value):
        if isinstance(value, str):
            return value.replace(str(workspace), '{WORKSPACE}')
        if isinstance(value, list):
            return [portable(v) for v in value]
        if isinstance(value, dict):
            return {k: portable(v) for k, v in value.items()}
        return value

    def image_block(block):
        if not isinstance(block, dict):
            return block
        if block.get('type') not in ('input_image', 'image', 'image_url'):
            return portable(block)
        url = block.get('image_url', block.get('url'))
        if isinstance(url, dict):url = url.get('url')
        if isinstance(url, str) and url.startswith('data:image/'):
            head, encoded = url.split(',', 1)
            content = base64.b64decode(encoded, validate=True)
            digest = hashlib.sha256(content).hexdigest()
            extension = '.jpg' if 'jpeg' in head else '.webp' if 'webp' in head else '.png'
            image = target/'media'/(digest+extension);image.parent.mkdir(exist_ok=True)
            if not image.exists():image.write_bytes(content)
            return {'type': 'image', 'path': 'media/'+image.name, 'sha256': digest,
                    'mime_type': head.split(';')[0][5:], 'native_type': block['type']}
        return portable(block)

    # Keep the latest contents of each stable item id at its first-seen position.
    # Exact history mutations remain in full_rollout.jsonl for context replay.
    items = {};order = []
    for index, event in raw:
        payload = event.get('payload') or {}
        values = payload.get('items', []) if event.get('type') == 'history_mutation' else (
            [payload] if event.get('type') == 'response_item' else [])
        for offset, item in enumerate(values):
            kind = item.get('type')
            if kind not in ('message', 'function_call', 'custom_tool_call',
                            'function_call_output', 'custom_tool_call_output', 'reasoning'):
                continue
            key = item.get('id') or (kind, item.get('call_id')) if item.get('id') or item.get('call_id') else ('position', index, offset)
            if key not in items:order.append(key)
            first = items.get(key) or {'source_event_index': index, 'source_utc': event.get('timestamp'),
                                      'source_archive':event.get('_recording_source_archive'),
                                      'source_archive_event_index':event.get('_recording_source_event_index')}
            items[key] = {'item': item, 'source_event_index': first['source_event_index'],
                          'source_utc': first['source_utc'], 'last_update_event_index': index,
                          'source_archive':first['source_archive'],
                          'source_archive_event_index':first['source_archive_event_index']}
    conversation = []
    for key in order:
        original = items[key];item = resolve(original['item']);kind = item['type']
        common = {'native_type': kind, 'source_item_id': item.get('id'),
                  'source_event_index': original['source_event_index'], 'source_utc': original['source_utc'],
                  'last_update_event_index': original['last_update_event_index']}
        common.update(source_archive=original['source_archive'],source_archive_event_index=original['source_archive_event_index'])
        if kind == 'message':
            common.update({'kind': 'message', 'role': item['role'],
                           'content': [image_block(b) for b in item.get('content', [])],
                           'phase': item.get('phase'),
                           'supervision_candidate': item['role'] == 'assistant'})
        elif kind in ('function_call', 'custom_tool_call'):
            common.update({'kind': 'tool_call', 'role': 'assistant', 'call_id': item.get('call_id'),
                           'name': item.get('name'), 'input': portable(item.get('input', item.get('arguments'))),
                           'input_format': 'freeform' if kind == 'custom_tool_call' else 'json',
                           'supervision_candidate': True})
        elif kind in ('function_call_output', 'custom_tool_call_output'):
            output = item.get('output')
            common.update({'kind': 'tool_result', 'role': 'tool', 'call_id': item.get('call_id'),
                           'content': [image_block(b) for b in output] if isinstance(output, list) else portable(output),
                           'supervision_candidate': False})
        else:
            common.update({'kind': 'visible_reasoning', 'role': 'assistant',
                           'content': portable(item.get('content') or []), 'summary': portable(item.get('summary') or []),
                           'encrypted_content_present': bool(item.get('encrypted_content')),
                           'supervision_candidate': False})
        conversation.append(common)

    ledger = [];seen = set();totals = {k: 0 for k in FIELDS}
    api_rows = [(i,e) for i,e in raw if e.get('type') == 'token_usage_record']
    for index, event in api_rows:
        payload = event['payload'];identity = (payload.get('session_id'), payload.get('turn_id'), payload.get('response_id'))
        if identity in seen:continue
        seen.add(identity);usage = dict(payload.get('usage') or {})
        if usage.get('cache_creation_input_tokens') is None:
            usage['cache_creation_input_tokens']=usage.get('cache_write_input_tokens')
        for field in FIELDS:
            amount = usage.get(field)
            if isinstance(amount, int):totals[field] += amount
        cumulative = payload.get('thread_token_usage') or payload.get('turn_token_usage') or totals.copy()
        if cumulative.get('cache_creation_input_tokens') is None and cumulative.get('cache_write_input_tokens') is not None:
            cumulative={**cumulative,'cache_creation_input_tokens':cumulative['cache_write_input_tokens']}
        ledger.append({'record_kind': 'api_request_usage', 'response_id': payload.get('response_id'),
                       'utc': event.get('timestamp'), 'source_event_index': index,
                       'source_archive':event.get('_recording_source_archive'),
                       'source_archive_event_index':event.get('_recording_source_event_index'),
                       'usage': {k: usage.get(k) for k in FIELDS},
                       'cumulative': {k: cumulative.get(k) for k in FIELDS}})
    if not ledger:
        for index, event in raw:
            payload = event.get('payload') or {}
            if event.get('type') == 'event_msg' and payload.get('type') == 'token_count':
                cumulative = (payload.get('info') or {}).get('total_token_usage') or {}
                ledger.append({'record_kind': 'cumulative_usage_observation', 'response_id': None,
                               'utc': event.get('timestamp'), 'source_event_index': index,
                               'usage': None, 'cumulative': {k: cumulative.get(k) for k in FIELDS}})
    if not ledger:
        for index, event in events:
            if event.get('type') in ('turn.completed', 'turn.failed', 'turn.cancelled') and event.get('usage'):
                ledger.append({'record_kind': 'terminal_turn_usage', 'response_id': None,
                               'utc': (event.get('_harness_received') or {}).get('utc'),
                               'source_event_index': index, 'usage': event['usage'], 'cumulative': None})

    candidates = []
    folders=sorted((run/'trace').glob('round_*'))+sorted(run.glob('recovery_*/trace/round_*'))
    for folder in folders:
        record = _json(folder/'snapshot.json')
        if not record:continue
        stamp = record.get('utc');prior = []
        if stamp:
            for item in ledger:
                if item.get('utc') and dt.datetime.fromisoformat(item['utc']) <= dt.datetime.fromisoformat(stamp):
                    prior.append(item)
        water = prior[-1].get('cumulative') if prior else None
        candidates.append({'snapshot': folder.name, 'path': '../'+str(folder.relative_to(run)),
                           'utc': stamp, 'code_sha256': record.get('generate_sha256'),
                           'rgb_sha256': record.get('canonical_rgb_sha256'),
                           'tensor_sha256': record.get('pixels_sha256'),
                           'media_contract': record.get('media_contract'),
                           'reported_usage_at_snapshot': water,
                           'timing_note': 'Usage watermark at observer snapshot time, not a render-completion claim'})

    assets = []
    initial = run/'input_snapshot'
    asset_root = initial if initial.is_dir() else workspace
    for file in sorted(asset_root.rglob('*')):
        if not file.is_file() or '.tmp' in file.relative_to(asset_root).parts:
            continue
        if asset_root == workspace and len(file.relative_to(asset_root).parts) != 1:
            continue  # Legacy fallback must not pretend generated files were initial inputs.
        if asset_root == workspace and file.name not in ('first_frame.png','prompt.txt','GENERATION_RULES.md',
                                                         'artifact_io.py','player_template.html','task_spec.json'):
            continue
        relative = str(file.relative_to(asset_root))
        assets.append({'name':relative,'path':'../'+asset_root.name+'/'+relative,'sha256':sha256(file)})
    if (run/'task_prompt.txt').is_file():
        assets.append({'name':'task_prompt.txt','path':'../task_prompt.txt','sha256':sha256(run/'task_prompt.txt')})
    for name, expected in (manifest.get('initial_input_hashes') or {}).items():
        file = initial/name
        if not file.is_file() or sha256(file) != expected:
            problems.append('initial_snapshot_missing_or_changed:'+name)
    for name, field in [('first_frame.png','input_image_sha256'),('prompt.txt','input_prompt_sha256'),
                        ('GENERATION_RULES.md','rules_sha256')]:
        expected = manifest.get(field)
        if expected and (not (workspace/name).is_file() or sha256(workspace/name) != expected):
            problems.append('initial_asset_changed:'+name)
    terminal = manifest.get('token_usage') or {}
    if api_rows and isinstance(terminal.get('output_tokens'), int) and totals['output_tokens'] != terminal['output_tokens']:
        problems.append('api_usage_sum_differs_from_terminal')
    if not raw:problems.append('full_rollout_unavailable')
    if malformed or event_errors:problems.append('malformed_recorded_events')
    if missing_blobs:problems.append('unavailable_blob_content')
    calls = {e['call_id'] for e in conversation if e['kind']=='tool_call'}
    returned = {e['call_id'] for e in conversation if e['kind']=='tool_result'}
    unmatched = sorted(calls-returned)
    if unmatched:problems.append('unmatched_tool_calls')
    orphan_returns = sorted(returned-calls)
    if orphan_returns:problems.append('tool_returns_without_calls')
    interrupted = bool(manifest.get('stop_reason'))
    if interrupted:problems.append('interrupted_trajectory')
    if (manifest.get('recording_coverage') or {}).get('stdout_stream_finished') is False:
        problems.append('stdout_stream_not_finished')
    if manifest.get('status') != 'complete' or not (manifest.get('validation') or {}).get('pass'):
        problems.append('generation_or_audit_not_passed')
    if not conversation:problems.append('no_conversation_events')
    provenance = {k:manifest.get(k) for k in ('model','model_key','cli_backend','reasoning_effort','track',
        'case_id','case_id_external','protocol','generation_contract','input_image_sha256',
        'input_prompt_sha256','task_sha256','rules_sha256','artifact_io_sha256','output_token_budget')}
    provenance.update({'source_split':'unassigned','quality_review':'unreviewed',
                       'source_usage':'prepared-task trajectory; benchmark test origins must remain distinguishable'})
    index = {'schema':SCHEMA,'provenance':provenance,'initial_assets':assets,
             'initial_image_attachment_configured':bool(manifest.get('initial_image_attached')),
             'raw_rollout':'../'+str(selected_archive.relative_to(run)),'raw_archives':raw_archives,
             'conversation_events':'conversation_events.jsonl',
             'api_usage':'api_usage.jsonl','candidates':'candidates.jsonl','media_files':len(list((target/'media').glob('*'))),
             'status':manifest.get('status'),'stop_reason':manifest.get('stop_reason'),
             'sft_full_trajectory_candidate':not problems,'training_ready':False,
             'training_gate':'Requires quality selection, split assignment and target tool/chat-template adapter',
             'completeness_issues':problems,'unmatched_tool_calls':unmatched,
             'tool_returns_without_calls':orphan_returns,
             'initial_asset_coverage':'immutable_before_run' if initial.is_dir() else 'legacy_workspace_fallback',
             'analysis_eligible':True,'candidate_history_coverage':'observed saved snapshots, not every file write',
             'raw_rollout_sha256':sha256(selected_archive) if selected_archive.is_file() else None,
             'api_usage_records':len(ledger),'conversation_event_count':len(conversation),
             'candidate_count':len(candidates)}
    index['usage_coverage'] = 'per_request' if api_rows else (
        'cumulative_observations' if ledger and ledger[0]['record_kind']=='cumulative_usage_observation' else
        'terminal_only' if ledger else 'missing')
    index['api_request_count'] = len(ledger) if api_rows else None
    index['normalization_scope'] = 'Native types and freeform inputs retained; latest item contents at first-seen position. Exact history and request context remain in the raw archive.'
    _write_jsonl(target/'conversation_events.jsonl',conversation)
    _write_jsonl(target/'api_usage.jsonl',ledger)
    _write_jsonl(target/'candidates.jsonl',candidates)
    atomic_json(target/'index.json',index)
    return {k:index[k] for k in ('schema','sft_full_trajectory_candidate','training_ready',
                               'completeness_issues','api_usage_records','conversation_event_count','candidate_count')}
