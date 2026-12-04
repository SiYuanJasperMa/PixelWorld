"""Price recorded API token categories using documented standard tariffs."""
from __future__ import annotations
import math

def count(value):
    return type(value) is int and value >= 0

def cached(value):
    direct = value.get('cached_input_tokens')
    if count(direct):
        return direct
    details = value.get('input_tokens_details') or {}
    nested = details.get('cached_tokens')
    return nested if count(nested) else None

def actual_cost(record, tariff):
    if not tariff:
        return None, {'reason': 'official standard tariff unavailable'}
    if any(type(tariff.get(k)) not in (int, float) or not math.isfinite(tariff[k]) or tariff[k] < 0
           for k in ['input', 'cached_input', 'output']):
        raise ValueError('Invalid standard tariff')
    if not tariff.get('source', '').startswith('https://'):
        raise ValueError('Official price source required')
    if tariff.get('discount_multiplier', 1) != 1 or tariff.get('pricing_tier') != 'standard':
        raise ValueError('Discounted tariffs are not admitted')
    if record.get('usage_complete') is False or not all(count(record.get(k)) for k in ['input_tokens', 'output_tokens']):
        return None, {'reason': 'terminal input/output usage incomplete'}
    requests = record.get('request_usages') or []
    matched = bool(requests) and all(all(count(r.get(k)) for k in ['input_tokens', 'output_tokens']) for r in requests)
    matched = matched and all(sum(r[k] for r in requests) == record[k] for k in ['input_tokens', 'output_tokens'])
    per_cache = matched and all(cached(r) is not None and cached(r) <= r['input_tokens'] for r in requests)
    threshold = tariff.get('long_context_input_tokens')
    possible_premium = threshold is not None and record['input_tokens'] > threshold
    if possible_premium and not matched:
        return None, {'reason': 'per-request long-context eligibility unverified'}
    any_premium = matched and threshold is not None and any(r['input_tokens'] > threshold for r in requests)
    if any_premium and not per_cache:
        return None, {'reason': 'per-request cache counts missing for premium-priced calls'}
    values = requests if per_cache else [record]
    if not per_cache and (cached(record) is None or cached(record) > record['input_tokens']):
        return None, {'reason': 'recorded cache count unavailable'}
    total = 0.; cache_total = 0; writes_total = 0; premium_calls = 0
    for row in values:
        c = cached(row); cache_total += c
        writes = row.get('cache_creation_input_tokens', 0)
        if not count(writes) or c + writes > row['input_tokens']:
            return None, {'reason': 'cache-write categories disagree with input total'}
        writes_total += writes
        long = bool(per_cache and threshold is not None and row['input_tokens'] > threshold)
        premium_calls += long
        im = tariff.get('long_context_input_multiplier', 1) if long else 1
        om = tariff.get('long_context_output_multiplier', 1) if long else 1
        write_rate = tariff.get('cache_write', tariff['input'])
        if row.get('cache_retention') in ('12h', '1h'):
            write_rate = tariff.get('cache_write_long')
            if write_rate is None:
                return None, {'reason': 'long-retention cache-write tariff unavailable'}
        total += ((row['input_tokens'] - c - writes) * tariff['input'] * im
                  + c * tariff['cached_input'] * im + writes * write_rate * im
                  + row['output_tokens'] * tariff['output'] * om) / 1e6
    return total, {'cached_input_tokens': cache_total, 'input_tokens': record['input_tokens'],
                   'output_tokens': record['output_tokens'], 'cache_creation_input_tokens': writes_total,
                   'reported_cache_hit_rate': cache_total / record['input_tokens'] if record['input_tokens'] else None,
                   'cache_source': 'matched per-request API records' if per_cache else 'recorded terminal counters',
                   'aggregate_cache_disagreement': per_cache and cached(record) is not None and cached(record) != cache_total,
                   'per_request_verified': matched, 'premium_requests': premium_calls,
                   'pricing_tier': 'standard', 'discount_multiplier': 1}
