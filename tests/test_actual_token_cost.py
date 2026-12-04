import pytest
from tools.actual_token_cost import actual_cost

PRICE = dict(input=2, cached_input=.1, cache_write=2.5, output=10,
             source='https://example.org/official-price', pricing_tier='standard',
             long_context_input_tokens=272000, long_context_input_multiplier=2,
             long_context_output_multiplier=1.5)

def test_actual_cache_and_writes_without_double_charging_reasoning():
    r=dict(input_tokens=100000, cached_input_tokens=80000, cache_creation_input_tokens=1000,
           output_tokens=10000, reasoning_output_tokens=8000)
    cost, _ = actual_cost(r, PRICE)
    assert cost == pytest.approx((19000*2+80000*.1+1000*2.5+10000*10)/1e6)

def test_missing_cache_does_not_become_zero_or_seventy_percent():
    assert actual_cost(dict(input_tokens=100000,output_tokens=1000),PRICE)[0] is None
    assert actual_cost(dict(input_tokens=100000,cached_input_tokens=0,output_tokens=1000),PRICE)[0] == .21

def test_request_tiers_and_cache_use_actual_matching_receipts():
    calls=[dict(input_tokens=200000,cached_input_tokens=190000,output_tokens=1000),
           dict(input_tokens=300000,cached_input_tokens=290000,output_tokens=2000)]
    r=dict(input_tokens=500000,cached_input_tokens=290000,output_tokens=3000,request_usages=calls)
    value,audit=actual_cost(r,PRICE)
    assert value == pytest.approx(.049+.098+.03)
    assert audit['aggregate_cache_disagreement'] and audit['cached_input_tokens']==480000
    assert audit['premium_requests']==1

def test_unverified_tier_and_discount_are_not_admitted():
    r=dict(input_tokens=500000,cached_input_tokens=450000,output_tokens=1000)
    assert actual_cost(r,PRICE)[0] is None
    with pytest.raises(ValueError): actual_cost(r,dict(PRICE,discount_multiplier=.5))
