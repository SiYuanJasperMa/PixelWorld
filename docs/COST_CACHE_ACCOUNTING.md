# Actual cache counters and the 70% comparison scenario

The 70% cache-hit estimate is a standardized comparison scenario. It is not the
measured cache-hit rate and should not be labeled actual API expenditure.
Where complete reported cache counters are available, an additional estimate
uses those counters and the same cited input, cached-input and output tariffs.

DeepSeek's original accepted-run manifests and native trajectories do contain
`cached_input_tokens`. The older writing index copied input/output totals but
omitted the cache field. That export omission must not be described as an API
that never reports cache use. The cache recovery matches the original manifest
hash and terminal counts before adding a field; original runs remain unchanged.

The verified correction and reproducible record inputs are under
[the writing release's actual-cache supplement](https://huggingface.co/datasets/HuggingFriends/PixelWorld/tree/main/paper_writing/pixelworld-paper-20261201/actual_cache).
Read `deepseek_actual_cache_costs.csv` and the recovery report. The CSV preserves
both the standardized 70% comparison and the estimate using reported cache use.
Counts for accepted videos, complete input/output totals and verified cache
totals are separate. A covered-sample average is not a full-cohort average.

For a run with reported input total I, cached input C and output O, the estimate
is `(I-C)*input_rate + C*cached_input_rate + O*output_rate`, with rates converted
from per-million-token prices. The cohort hit rate is `sum(C)/sum(I)` over the
same covered runs. Missing cache fields are unknown; an explicitly reported
zero is valid. Reported reasoning tokens are not charged a second time.

The supplement retains the previously cited DeepSeek off-peak reference.
Failed attempts, tools/GPU and evaluation remain outside the accepted-delivery
cost scope. Subscription quota usage and an API-price equivalent are distinct
from a billed invoice. For models with long-context premiums, verify individual
request totals before applying the corresponding tariff; a base-rate estimate
must not be presented as a fully verified premium-adjusted total.
