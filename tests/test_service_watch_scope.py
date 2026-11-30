import json

from tools import watch_benchmark_services as watcher


def test_missing_scope_keeps_watching_explicit_services(tmp_path, monkeypatch):
    root = tmp_path / 'watch'
    path = tmp_path / 'spec.json'
    path.write_text(json.dumps({
        'state_root': str(root),
        'services': [{'name': 'generation_proxy'}],
        'interval': 0,
    }))
    monkeypatch.setattr(watcher, 'service_pid', lambda *a, **k: 123)
    monkeypatch.setattr(watcher, 'recover_stale_output', lambda *a, **k: False)
    observations = []

    def observe(_):
        observations.append(json.loads((root / 'health.json').read_text()))
        if len(observations) == 2:
            (root / 'STOP').touch()

    monkeypatch.setattr(watcher.time, 'sleep', observe)
    watcher.run(path)
    assert len(observations) == 2
    assert all(row['services']['generation_proxy']['phase'] == 'active'
               for row in observations)
    assert observations[-1]['scope']['service_names'] == ['generation_proxy']
    assert observations[-1]['generation_rules_modified'] is False


def test_reload_without_scope_preserves_service_supervision(tmp_path, monkeypatch):
    root = tmp_path / 'watch'
    path = tmp_path / 'spec.json'
    config = {'state_root': str(root), 'scope': 'initial',
              'services': [{'name': 'generation_proxy'}], 'interval': 0}
    path.write_text(json.dumps(config))
    monkeypatch.setattr(watcher, 'service_pid', lambda *a, **k: 123)
    monkeypatch.setattr(watcher, 'recover_stale_output', lambda *a, **k: False)
    observations = []

    def observe(_):
        observations.append(json.loads((root / 'health.json').read_text()))
        if len(observations) == 1:
            config.pop('scope')
            path.write_text(json.dumps(config))
        else:
            (root / 'STOP').touch()

    monkeypatch.setattr(watcher.time, 'sleep', observe)
    watcher.run(path)
    assert observations[0]['scope'] == 'initial'
    assert observations[1]['scope']['service_names'] == ['generation_proxy']
    assert observations[1]['services']['generation_proxy']['phase'] == 'active'
