import hashlib
import json

import pytest

from pixelworld.recording import refresh_audit_recovered_status


def fixture_run(tmp_path, extra_issues=(), stop_reason=None):
    run = tmp_path/'run'
    (run/'logs').mkdir(parents=True)
    (run/'recording').mkdir()
    raw = run/'logs/full_rollout.jsonl'
    raw.write_text('{"type":"response_item","payload":{"type":"message"}}\n')
    manifest = {'status':'complete', 'model_key':'m', 'case_id':'c', 'track':'text',
                'stop_reason':stop_reason, 'validation':{'pass':True, 'terminal_events':['turn.completed']},
                'generate_sha256':'code', 'pixels_sha256':'rgb',
                'audit_revalidation':{'pixels_or_code_changed':False,
                    'source_hashes':{'generate.py':'code', 'pixels.npz':'rgb'}}}
    index = {'schema':'pixelworld-recording-v1', 'provenance':{'model_key':'m','case_id':'c','track':'text'},
             'raw_rollout':'../logs/full_rollout.jsonl', 'raw_rollout_sha256':hashlib.sha256(raw.read_bytes()).hexdigest(),
             'status':'failed','stop_reason':'storage_infrastructure_failure',
             'completeness_issues':['generation_or_audit_not_passed','interrupted_trajectory',*extra_issues],
             'sft_full_trajectory_candidate':False, 'training_ready':False,
             'api_usage_records':7,'conversation_event_count':15,'candidate_count':2}
    (run/'run_manifest.json').write_text(json.dumps(manifest))
    (run/'recording/index.json').write_text(json.dumps(index))
    return run


def test_recovered_status_preserves_original_records_and_usage(tmp_path):
    run = fixture_run(tmp_path)
    old = (run/'recording/index.json').read_bytes()
    raw = (run/'logs/full_rollout.jsonl').read_bytes()
    result = refresh_audit_recovered_status(run)
    after = json.loads((run/'recording/index.json').read_text())
    assert after['status']=='complete' and after['completeness_issues']==[]
    assert after['sft_full_trajectory_candidate'] and not after['training_ready']
    assert after['api_usage_records']==7 and after['conversation_event_count']==15
    assert (run/result['original_index']).read_bytes()==old
    assert (run/'logs/full_rollout.jsonl').read_bytes()==raw
    assert refresh_audit_recovered_status(run)['status']=='unchanged'


def test_actual_data_integrity_issues_are_not_cleared(tmp_path):
    run = fixture_run(tmp_path, ['unmatched_tool_calls'])
    refresh_audit_recovered_status(run)
    index = json.loads((run/'recording/index.json').read_text())
    assert index['completeness_issues']==['unmatched_tool_calls']
    assert not index['sft_full_trajectory_candidate']


def test_real_interruption_remains_an_incomplete_trajectory(tmp_path):
    run = fixture_run(tmp_path, stop_reason='verified_submission_boundary')
    refresh_audit_recovered_status(run)
    index = json.loads((run/'recording/index.json').read_text())
    assert index['completeness_issues']==['interrupted_trajectory']


def test_changed_original_rollout_blocks_refresh(tmp_path):
    run = fixture_run(tmp_path)
    before = (run/'recording/index.json').read_bytes()
    (run/'logs/full_rollout.jsonl').write_text('changed\n')
    with pytest.raises(ValueError, match='rollout changed'):
        refresh_audit_recovered_status(run)
    assert (run/'recording/index.json').read_bytes()==before
