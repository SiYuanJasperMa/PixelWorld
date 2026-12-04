# Actual cache counters and official Standard API prices

Current paper and dashboard costs use reported API cache counters and documented,
undiscounted Standard list prices. DeepSeek uses its published peak list rates.
Historical 70% scenarios remain archived and are not the current presentation.

For each call, distinguish uncached input, cached input, reported cache writes and
output. Apply the model-specific official rates to these categories; reasoning is
already part of output and is not charged again. Long-context premiums depend on
individual API requests, not the sum of many requests in a run.

A missing cache counter is unknown. An explicitly reported zero is valid.
When deduplicated request input/output totals match terminal run counters, use
the request cache counters; preserve any disagreement with legacy aggregate cache
fields as an audit note. Original manifests and API traces are never modified.

Full-cohort means require complete accounting for all designated accepted runs.
Covered-sample means remain separate and never replace a full-cohort point.
Failed attempts, tools/GPU and evaluation are outside accepted-delivery cost;
subscription quota use is distinct from an API-price equivalent.

The actual-cost exporter requires input, cached-input and output tariffs, an
official source URL, `pricing_tier: standard`, and no discount multiplier.
Reported write categories use the applicable official write tariff.
The current data release is linked from the latest writing-package update.
