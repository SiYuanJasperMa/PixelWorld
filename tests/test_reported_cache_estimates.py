from tools.build_cost_score_plots import collect


def inputs():
    row = {'benchmark': 'physics_iq', 'model': 'gpt61-sol',
           'condition': 'main720p24fps', 'complete': 198, 'expected': 198,
           'actual_cache_cost_usd': 1.260, 'reported_cache_hit_rate': .0683}
    main = {'models': {'gpt61-sol': {'physics_iq': {
        'counts': {'complete': 198}, 'scored': 198, 'score': 48.39}}}}
    return row, main


def test_explicit_estimate_does_not_replace_observed_counter_or_original_cost():
    row, main = inputs()
    row.update(reported_cost_usd=.301, reported_cost_basis='assumed_cache',
               reported_assumed_cache_hit_rate=.95,
               cost_estimate_note='Owner-authorized estimate for anomalous telemetry')
    before = dict(row)
    rows, excluded = collect({'rows': [row]}, main)
    assert not excluded and rows[0]['cost_usd'] == .301
    assert rows[0]['cost_basis'] == 'assumed_cache'
    assert rows[0]['actual_cache_cost_usd'] == 1.260
    assert rows[0]['reported_cache_hit_rate'] == .0683
    assert row == before


def test_changed_cost_cannot_be_labeled_recorded_cache():
    row, main = inputs()
    row.update(reported_cost_usd=.301, reported_cost_basis='recorded_cache')
    rows, excluded = collect({'rows': [row]}, main)
    assert not rows and excluded


def test_estimate_requires_documented_assumption_and_complete_token_coverage():
    row, main = inputs()
    row.update(reported_cost_usd=.301, reported_cost_basis='assumed_cache')
    assert not collect({'rows': [row]}, main)[0]
    row.update(reported_assumed_cache_hit_rate=.95, cost_estimate_note='Explicit estimate',
               usage_missing_cases=1)
    assert not collect({'rows': [row]}, main)[0]
