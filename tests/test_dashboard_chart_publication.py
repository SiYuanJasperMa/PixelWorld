import sys
import json
from types import SimpleNamespace

from tools import watch_dashboard_publication as publisher
from tools import watch_cost_score_plots as cost_publisher


def test_frontend_publication_includes_svg_and_downloadable_png(tmp_path, monkeypatch):
    bundle = tmp_path / 'bundle'; source = bundle / 'live_preview/pixelworld'
    source.mkdir(parents=True); (bundle / 'state').mkdir()
    (source / 'index.html').write_text('<body></body>')
    charts = source / 'charts'; charts.mkdir()
    (charts / 'pcve_scale.svg').write_text('<svg>updated score chart</svg>')
    (charts / 'pcve_scale.png').write_bytes(b'chart-fixture')
    operations = []

    def create_commit(*args, **kwargs):
        operations.extend(kwargs['operations'])
        return SimpleNamespace(oid='test')

    monkeypatch.setattr(publisher, 'SHELLS', ('index.html',))
    monkeypatch.setattr(publisher, 'validate_script_syntax', lambda _: None)
    monkeypatch.setitem(sys.modules, 'huggingface_hub', SimpleNamespace(
        HfApi=lambda **kwargs: SimpleNamespace(create_commit=create_commit),
        CommitOperationAdd=lambda **kwargs: SimpleNamespace(**kwargs)))
    publisher.hf_frontend(source, None)
    # The main-suite publisher owns index.html; the legacy producer owns charts.
    assert {item.path_in_repo for item in operations} == {'charts/pcve_scale.svg', 'charts/pcve_scale.png'}
    assert b'updated score chart' in next(item.path_or_fileobj for item in operations if item.path_in_repo.endswith('.svg'))


def test_cost_plot_poll_timestamps_do_not_republish_but_new_results_do(tmp_path):
    web = tmp_path / 'web'; web.mkdir()
    main = tmp_path / 'main.json'
    costs = web / 'cost_effect_progress.json'
    analysis = web / 'analysis_progress.json'
    costs.write_text(json.dumps({'updated_at': 1, 'rows': [{'cost': 0.5}]}))
    def main_snapshot(time, score=0.7, uploaded=0):
        return {'updated_utc': time, 'models': {'sol': {'physics_iq': {'score': score, 'scored': 198}}},
                'publication_coverage': {'updated_utc': time, 'uploaded': uploaded}}
    def analysis_snapshot(time, complete=197):
        return {'updated_utc': time, 'conditions': [{'id': 'text', 'updated_utc': time,
                'models': [{'key': 'sol', 'complete': complete, 'total': 198,
                            'evaluation': {'full_scope_scored': complete == 198, 'metrics': {'Verified': 40}}}]}]}
    main.write_text(json.dumps(main_snapshot('old')))
    analysis.write_text(json.dumps(analysis_snapshot('old')))
    original = cost_publisher.source_digest(web, main)
    costs.write_text(json.dumps({'updated_at': 2, 'rows': [{'cost': 0.5}]}))
    main.write_text(json.dumps(main_snapshot('new', uploaded=64)))
    analysis.write_text(json.dumps(analysis_snapshot('new')))
    assert cost_publisher.source_digest(web, main) == original
    analysis.write_text(json.dumps(analysis_snapshot('new', complete=198)))
    completed = cost_publisher.source_digest(web, main)
    assert completed != original
    main.write_text(json.dumps(main_snapshot('new', score=0.8)))
    assert cost_publisher.source_digest(web, main) != completed


def test_cost_plot_both_repositories_use_shared_commit_budget(tmp_path, monkeypatch):
    web = tmp_path / 'web'; web.mkdir()
    charts = web / 'cost_score_charts'; charts.mkdir()
    for name in ['cost_score_plots.html', 'cost_effects.html']:
        (web / name).write_text('<body>measured scores</body>')
    (charts / 'plot.svg').write_text('<svg/>')
    token = tmp_path / 'token'; token.write_text('test-credential')
    calls = []
    monkeypatch.setattr(sys, 'argv', ['watch', '--web-root', str(web), '--main-status', str(tmp_path / 'main.json'),
                                     '--token-file', str(token)])
    monkeypatch.setitem(sys.modules, 'huggingface_hub', SimpleNamespace(
        HfApi=lambda **kwargs: SimpleNamespace(),
        CommitOperationAdd=lambda **kwargs: SimpleNamespace(**kwargs)))
    monkeypatch.setattr(cost_publisher, 'source_digest', lambda *args: 'measured-change')
    monkeypatch.setattr(cost_publisher, 'build', lambda *args: {'rows': [1]})
    def coordinated_commit(api, **kwargs):
        calls.append((kwargs['repo_id'], kwargs['repo_type']))
        return SimpleNamespace(oid='fixture-commit')
    monkeypatch.setattr(cost_publisher, 'commit', coordinated_commit)
    class FinishedIteration(BaseException): pass
    def stop(_): raise FinishedIteration()
    monkeypatch.setattr(cost_publisher.time, 'sleep', stop)
    import pytest
    with pytest.raises(FinishedIteration): cost_publisher.main()
    assert calls == [('HuggingFriends/PixelWorld-dashboard', 'space'), ('HuggingFriends/PixelWorld', 'dataset')]
