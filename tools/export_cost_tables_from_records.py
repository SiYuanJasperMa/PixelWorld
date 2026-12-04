"""Export cost tables from accepted token records and explicitly cited tariffs."""
from __future__ import annotations
import argparse
from collections import defaultdict
import csv
import json
import math
from pathlib import Path
import statistics
from tools.actual_token_cost import actual_cost


def count(value):
    return type(value) is int and value >= 0


def cost(record, tariff, hit_rate=None):
    if hit_rate is None:
        result,audit=actual_cost(record,tariff)
        return result,audit.get("reason", "actual cache counters and official Standard rates")
    if not tariff or not all(count(record.get(k)) for k in ('input_tokens', 'output_tokens')):
        return None, 'missing tariff or terminal token totals'
    a, o = record['input_tokens'], record['output_tokens']
    requests = record.get('request_usages') or []
    matched = bool(requests) and all(all(count(r.get(k)) for k in ('input_tokens', 'output_tokens')) for r in requests)
    matched = matched and all(sum(r[k] for r in requests) == record[k] for k in ('input_tokens', 'output_tokens'))
    values = requests if matched else [record]
    total = 0.0
    for row in values:
        long = matched and tariff.get('long_context_input_tokens') is not None and row['input_tokens'] > tariff['long_context_input_tokens']
        im = tariff.get('long_context_input_multiplier', 1) if long else 1
        om = tariff.get('long_context_output_multiplier', 1) if long else 1
        total += (row['input_tokens'] * ((1-hit_rate)*tariff['input'] + hit_rate*tariff['cached_input']) * im
                  + row['output_tokens'] * tariff['output'] * om) / 1e6
    return total, 'matched per-request sums; context premiums applied' if matched else 'base-rate reference; per-request context premiums unverified'


def summarize(records, tariffs, hit_rate=None):
    if hit_rate is not None and not 0 <= hit_rate <= 1:
        raise ValueError('Cache assumption must be a fraction')
    for tariff in tariffs.values():
        if not tariff.get('source', '').startswith('https://'):
            raise ValueError('Every tariff needs its public source URL')
        if any(type(tariff.get(k)) not in (int, float) or not math.isfinite(tariff[k]) or tariff[k] < 0 for k in ('input', 'cached_input', 'output')):
            raise ValueError('Explicit nonnegative rates per million tokens required')
    groups = defaultdict(list)
    seen = set()
    for record in records:
        if not record.get('designated_accepted', True):
            continue
        key = (record['benchmark'], record['model'], record['condition'], record['case'])
        if key in seen:
            raise ValueError('Duplicate accepted case identity')
        seen.add(key); groups[key[:3]].append(record)
    rows = []
    for (bench, model, condition), group in sorted(groups.items()):
        tariff = tariffs.get(model) or tariffs.get('claude-opus-5-5' if model.startswith('claude-opus-5-5') else model)
        known = [r for r in group if all(count(r.get(k)) for k in ('input_tokens', 'output_tokens'))]
        measured = [(r, *cost(r, tariff, hit_rate)) for r in known]
        values = [v for _, v, _ in measured if v is not None]
        cache = [r for r in known if count(r.get('cached_input_tokens')) and r['cached_input_tokens'] <= r['input_tokens']]
        cached_input = sum(r['cached_input_tokens'] for r in cache)
        cache_total = sum(r['input_tokens'] for r in cache)
        observed = [((r['input_tokens']-r['cached_input_tokens'])*tariff['input'] + r['cached_input_tokens']*tariff['cached_input'] + r['output_tokens']*tariff['output'])/1e6 for r in cache] if tariff else []
        rows.append({'benchmark':bench, 'model':model, 'condition':condition,
            'accepted_cases':len(group), 'accounted_cases':len(known), 'missing_token_cases':len(group)-len(known),
            'mean_input_tokens':statistics.fmean(r['input_tokens'] for r in known) if known else None,
            'mean_output_tokens':statistics.fmean(r['output_tokens'] for r in known) if known else None,
            'actual_cache_cost_usd':statistics.fmean(values) if hit_rate is None and len(values)==len(group) else None,
            'covered_mean_actual_cost_usd':statistics.fmean(values) if hit_rate is None and values else None,
            'standardized_cache70_cost_usd':statistics.fmean(values) if hit_rate==.7 and len(values)==len(group) else None,
            'covered_mean_cache70_cost_usd':statistics.fmean(values) if hit_rate==.7 and values else None,
            'covered_median_cache70_cost_usd':statistics.median(values) if hit_rate==.7 and values else None,
            'covered_cost_std_usd':statistics.stdev(values) if len(values)>1 else None,
            'cached_counter_cases':len(cache), 'reported_cache_hit_rate':cached_input/cache_total if cache_total else None,
            'covered_reported_cache_base_rate_cost_usd':statistics.fmean(observed) if observed else None,
            'per_request_verified_cases':sum('matched per-request' in audit for _, _, audit in measured),
            'assumed_cache_hit_rate':hit_rate, 'price_source':tariff.get('source') if tariff else None,
            'pricing_basis':tariff.get('pricing_basis') if tariff else 'tariff unavailable',
            'cost_scope':'accepted delivery only; failed attempts, tools/GPU and judges excluded; reported cache writes included',
            'coverage_status':'complete token coverage' if len(known)==len(group) else 'partial token coverage; covered mean is not the complete-cohort mean',
            'context_premium_status':('not applicable to the cited tariff' if tariff and tariff.get('long_context_input_tokens') is None else
                'fully verified' if known and all('matched per-request' in audit for _,_,audit in measured) else 'base-rate fallback exists; not an invoice')})
    return rows


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--records',type=Path,required=True)
    parser.add_argument('--tariffs',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    rows=summarize([json.loads(line) for line in args.records.read_text().splitlines() if line.strip()],json.loads(args.tariffs.read_text()))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]) if rows else []);writer.writeheader();writer.writerows(rows)
    print(json.dumps({'cohorts':len(rows),'partial_token_cohorts':sum(r['missing_token_cases']>0 for r in rows),'source_records_modified':False}))


if __name__=='__main__':main()
