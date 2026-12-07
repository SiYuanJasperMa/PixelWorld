# GPT‑6.2‑Astra 图片任务重试清单

本次只补交 7 条服务侧未交付的案例。其余案例的已保存产物由维护方复验。
运行环境、Codex 原生登录和输入准备沿用 [Astra 6.2 运行指南第 15 节](RUN_GEMINI_NEON_HYDROGEN_MAIN_FROM_ZERO.md#15-astra-62-同学只跑两个-image-benchmark)。
使用 `gpt-6.2-astra`（配置 key `gpt62-astra-native`）、High、`vision-agent`，沿用原始 prompt、输入和任务规格。

| Benchmark | Case ID | 首次运行 |
|---|---|---|
| OmniPhys validation | `omniphys_valid_0078` | `content_filter` |
| OmniPhys validation | `omniphys_valid_0165` | `content_filter` |
| OmniPhys validation | `omniphys_valid_0197` | `content_filter` |
| PhyEditBench Type E | `phyedit_TypeE_Gravity_and_Fall_146` | `response.failed`，重连耗尽 |
| PhyEditBench Type E | `phyedit_TypeE_Splashing_and_Impact_114` | `response.failed`，重连耗尽 |
| PhyEditBench Type E | `phyedit_TypeE_brittle_fracture_16` | `content_filter` |
| PhyEditBench Type E | `phyedit_TypeE_elasticity_36` | `content_filter` |

## 运行

在 PixelWorld 仓库根目录运行。确保原 Astra config、环境变量及私有登录状态就绪。这段命令为重试生成独立的配置和产物目录，原始尝试仍可追溯。

```bash
export PW_ASTRA_RETRY_ROOT="$PW_ASTRA_ROOT/retry-service-7"
uv run python - <<'PY'
import json
import os
from pathlib import Path

original = Path(os.environ['PW_ASTRA_ROOT']).resolve()
retry = Path(os.environ['PW_ASTRA_RETRY_ROOT']).resolve()
cases = {
    'omniphys_valid': [
        'omniphys_valid_0078', 'omniphys_valid_0165', 'omniphys_valid_0197',
    ],
    'phyeditbench': [
        'phyedit_TypeE_Gravity_and_Fall_146',
        'phyedit_TypeE_Splashing_and_Impact_114',
        'phyedit_TypeE_brittle_fracture_16',
        'phyedit_TypeE_elasticity_36',
    ],
}
(retry / 'configs').mkdir(parents=True, exist_ok=True)
(retry / 'deliveries').mkdir(exist_ok=True)
for bench, ids in cases.items():
    cfg = json.loads((original / 'configs' / f'{bench}.local.json').read_text())
    assert set(ids) <= set(cfg['case_ids'])
    for case_id in ids:
        assert (Path(cfg['inputs_root']) / case_id / 'task_spec.json').is_file()
    cfg['case_ids'] = ids
    cfg['runs_root'] = str(retry / 'runs' / bench)
    (retry / 'configs' / f'{bench}.local.json').write_text(json.dumps(cfg, indent=2) + '\n')
PY

for bench in omniphys_valid phyeditbench; do
  cfg="$PW_ASTRA_RETRY_ROOT/configs/$bench.local.json"
  uv run pixelworld doctor --config "$cfg" --require-sandbox || break
  uv run pixelworld matrix run --config "$cfg" || break
done
```

如服务再次返回 `content_filter` 或 `response.failed`，保留失败日志和 attempt。重试继续使用原题和原图，便于维护方并回同一实验。

## 回传

每个 benchmark 单独打包。结束在途任务后，ZIP 中保留全部成功及失败 manifest、原始 rollout、已有候选和无损像素。

```bash
for bench in omniphys_valid phyeditbench; do
  cfg="$PW_ASTRA_RETRY_ROOT/configs/$bench.local.json"
  name="astra62-service-retry-$bench.zip"
  target="deliveries/astra62-image-retries/gpt62-astra-native/$bench"
  uv run python tools/package_image_delivery.py --config "$cfg" \
    --output "$PW_ASTRA_RETRY_ROOT/deliveries/$name" || break
  hf upload HuggingFriends/PixelWorld "$PW_ASTRA_RETRY_ROOT/deliveries/$name" \
    "$target/$name" --repo-type dataset || break
  hf upload HuggingFriends/PixelWorld "$PW_ASTRA_RETRY_ROOT/deliveries/$name.sha256" \
    "$target/$name.sha256" --repo-type dataset || break
done
```

回传两份 ZIP 的 HF 链接，以及每份对应的 `成功 / 服务侧失败 / 未运行` 数量。
