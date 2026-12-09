# Hunyuan HY4：补跑 Physics-IQ / PhyGenBench 与完整数据交付

这是给已经跑通 Hunyuan PCVE 的合作者的补充任务单。继续使用 **PCVE 已验证的 HY4 / WorkBuddy 生成控制器与隔离环境**，补齐下面两个视频主实验。PCVE 保留现有成功、失败和 trace，不从头重跑。

代码：[SiYuanJasperMa/PixelWorld main](https://github.com/SiYuanJasperMa/PixelWorld)。
数据：[HuggingFriends/PixelWorld](https://huggingface.co/datasets/HuggingFriends/PixelWorld)。
通用原文：[合作者交接模板](COLLABORATOR_HANDOFF.md)、[完整 ZIP 交付指南](KIMI_QWEN_HF_ZIP_DELIVERY.md)、[数据记录契约](DATA_RECORDING_CONTRACT.md)。本任务的模型和范围以下表为准。

## 1. 本轮必须完成的范围

| Benchmark | 目标数量 | 模式 | 固定输出协议 |
|---|---:|---|---|
| Physics-IQ Verified | 198 | I2V，`vision-agent` | 1280×720、24 FPS、120 帧 / 5 秒；满足任务的首帧约束 |
| PhyGenBench | 160 | T2V，`vision-agent` | 1280×720、24 FPS、120 帧 / 5 秒；官方原始 caption |
| 本轮合计 | **358** | 两个视频主实验 | 每个 case 分别保留全部尝试 |

沿用已交付 PCVE 的实际模型 `hy4`、model key `workbuddy-hy4-tokenlink`、High effort 和 WorkBuddy CLI **2.188.1**；保存实际 CLI 版本、二进制哈希、仓库 commit 和服务返回的模型身份。客户端或模型有变动时，单独记录版本，不能混入同一实验身份。

生成仍是模型直接编写、执行和修改代码，产出 RGB。保留 PixelWorld 原有任务文本、工具和隔离边界；不要接入视频生成模型、学习式 renderer、外部物理引擎或评测答案。I2V 按任务提供首帧，T2V 不提供初始图片，两者都保留输出视觉检查工具，由模型自主决定是否检查/修改。

只补这 358 个主实验；Text、FPS/分辨率/thinking ablation、图片任务和具身任务不在本轮范围内。

## 2. 复用环境并准备正确输入

在正式 Linux CPU Job worker 上运行生成，结果放可持久写入的共享目录。先验证创建、写入、flush/fsync 和删除小文件确实成功；空间或账户配额不足时停止派发新任务，恢复存储后再保存结果，避免重新调用模型。

```bash
git clone https://github.com/SiYuanJasperMa/PixelWorld.git
cd PixelWorld
git rev-parse HEAD
uv sync --extra dev --extra evaluation
export PW_DATA_ROOT="$PWD/runs/hunyuan_hy4_video_completion"
mkdir -p "$PW_DATA_ROOT"/{inputs,data,configs,control,logs,provenance,deliveries}
export PIXELWORLD_PERSIST_STORAGE_WAIT=1
```

如果已有从维护方取得的冻结主实验任务包，直接复用并校验输入哈希；不要重新改写任务。需要自行准备时，Physics-IQ 使用 [现有指南第 5.1 节](RUN_GEMINI_NEON_HYDROGEN_MAIN_FROM_ZERO.md) 的 `physics-iq setup-inputs` 和 `prepare_physics_iq_4k.py` 两步，显式指定 **1280×720**。旧的 256×144 base 输入只是准备过程中的中间文件，不能用于正式运行。

PhyGenBench 使用同一份官方原始提示词：

```bash
git clone https://github.com/OpenGVLab/PhyGenBench.git vendor/phygenbench-official-source
git -C vendor/phygenbench-official-source checkout f8642cb796f3bcb01f0b7c1b2ec53b75d357c739
uv run python tools/prepare_phygenbench.py \
  --source vendor/phygenbench-official-source/PhyGenBench/prompts.json \
  --output "$PW_DATA_ROOT/inputs/phygenbench" \
  --provenance "$PW_DATA_ROOT/provenance/phygenbench.json" \
  --width 1280 --height 720 --frames 120 --fps 24
```

已有 `vendor` 或输入目录时先检查其版本、数量和哈希，复用匹配的文件，不覆盖。Physics-IQ 保留 198 个任务，PhyGenBench 保留 `phygen_001` 至 `phygen_160`。物理标签、未来参考视频、mask 和 evaluator 输出留在评测侧，不进入生成 workspace。

## 3. 按已跑通的 PCVE 控制器派发

保留现有 WorkBuddy 适配器；替换 benchmark 的输入清单、媒体协议和指定输出目录。不要因为通用模板写了 Codex 就换掉已经验证的 HY4 客户端，也不要重新设计 agent harness。

保持原生调用的以下参数，`WORKBUDDY_BIN` 指向你已跑通 PCVE 的实际客户端：

```bash
"$WORKBUDDY_BIN" --version
# 每个 case 由已有控制器建立独立 workspace 并生成精确 task_prompt.txt：
"$WORKBUDDY_BIN" -p --output-format stream-json \
  --model hy4 --effort high \
  --tools Bash,Read,Write,Edit,Glob,Grep,ViewImage \
  --strict-mcp-config --mcp-config '{"mcpServers":{}}' \
  --setting-sources '' --no-session-persistence -y < task_prompt.txt
```

上面的原生命令是已验证参数的说明，正式派发仍必须经过现有 PixelWorld/WorkBuddy 控制器，保存预算、工具事件和产物校验，不能只运行裸 CLI 并以 exit 0 当作成功。

每个 benchmark 先跑一条 smoke，核对首帧/视觉工具、RGB、完整 trace、逐请求 usage 和隔离边界。通过后直接全量派发，smoke 成功结果复用。标准预算为每次真实模型尝试 **1,000,000 reported output tokens**，每个 case 最多五次真实尝试；记录实际生效的服务限制，不能把较小的客户端上限冒充该预算。成功后停止该 case，不重跑成功视频或挑 Best-of-N。

用 smoke 实测峰值内存，按正式 CPU worker 的配额开并发；跨 worker 使用 case 锁和明确的任务分片，防止重复派发。大矩阵使用正式 CPU Job worker，不堆到开发机主节点。

API 限流、服务拒绝派发、网络和写盘错误分别记为基础设施问题。先修调用/存储链路；写盘恢复只保存已经收到的响应，不能因保存失败再次调用模型。保留每次失败的证据，不把所有未交付都写成模型失败。

## 4. 每个 attempt 必须保留完整 trace 和真实产物

目录可沿用已交付 PCVE 的布局。以下内容是必须交的，不只是成功 case：

```text
<benchmark>/workbuddy-hy4-tokenlink/vision-agent/case_<id>_attempt_<n>/
├── run_manifest.json       # case/model/CLI/commit/预算/结束原因/验收结果
├── task_prompt.txt         # 实际送入模型的完整任务文本
├── media_contract.json
├── input_snapshot/         # 实际合法输入、规则、helper 和输入哈希
├── workspace/
│   ├── generate.py         # 最终程序及其自定义模块
│   ├── pixels.npz          # 原始无损 RGB，记录 dtype/shape/layout
│   └── ...                 # 预览、检查图、HTML、已生成的帧等
├── logs/
│   ├── events.raw.jsonl    # 完整原生 stdout，保持顺序
│   ├── stderr.log
│   ├── full_rollout.jsonl  # 模型输入/输出、工具参数及完整工具反馈
│   ├── token_usage.json
│   └── validation.json
├── trace/                  # 已记录的代码修订和中间候选
└── recording/              # request/response/turn 对应、usage、图片/blob索引
```

- 保存全部公开的模型输入和输出，包括工具返回后的下一轮输入、服务公开的 reasoning 内容、工具 stdout/stderr、返回图像及其时间/身份。不能只交最后一条回答、events 计数或最终代码。
- 工具图像、输入图片和大文本/blob 的引用必须指向 ZIP 内真实文件。临时文件清理前冻结被 trace 引用的内容；不能留只有路径的失效引用。
- 成功 case 必须交原始无损 RGB、完整代码和预览。不能从有损 MP4 反解后冒充原始 RGB。RGB/PNG 与记录哈希保持一致。
- 失败 case 也交全部尝试、错误、原生会话、usage 和已产生的代码/候选。没有产物时如实说明；不能用黑视频或原图复制填充。
- 成功判定以产物验收为准：`validation.pass`、媒体合同和必需文件同时满足。`status=complete`、`turn.completed` 或 CLI exit 0 单独不能证明成功。

## 5. 输入/输出 token 和缓存必须逐请求记录

每个实际模型响应至少保留以下字段，并保存原始 usage 报文：

```json
{
  "case_id": "phygen_001",
  "attempt": 1,
  "response_id": "服务返回的真实ID",
  "turn_index": 1,
  "usage_kind": "per_request",
  "input_tokens": null,
  "uncached_input_tokens": null,
  "cached_input_tokens": null,
  "cache_creation_input_tokens": null,
  "output_tokens": null,
  "reasoning_output_tokens": null,
  "raw_usage": {}
}
```

实际必须填服务返回值；没有返回的字段填 **null** 并说明缺失，不能补零。`usage_kind` 明确区分逐请求、累计快照、终端总量或未知。

按唯一 response/turn ID 去重后，生成每 attempt、每 case 和每 benchmark 的总 input/output/cache 统计。缓存命中率用实际计数：`sum(cached_input_tokens) / sum(input_tokens)`，只对统计口径一致且完整的记录计算；保留覆盖数和未知项，不使用固定 70%/95% 假设。累计快照不能直接相加，也不能把终端总量再次叠加到逐轮用量上。cache creation 与 cache read 分开记录。

保留总耗时、真实模型调用数、工具调用数、真实尝试数、基础设施重试数、是否预算中断，以及原始账单/服务计费字段。成本分析由维护方结合官方标准价格完成，协作者不需要编造价格或用量。

## 6. 按 benchmark 打包成完整 ZIP 并上传 HF

沿用已成功交付 PCVE 的 exporter 和 ZIP64 分片方式，但必须加入上面的完整 trace、输入/输出 token 和缓存明细。参考 [现有 ZIP 指南](KIMI_QWEN_HF_ZIP_DELIVERY.md)。通用 `package_image_delivery.py` 虽支持视频，但 main 的原生 config parser 不支持 `workbuddy_cli`；不要伪装成 Codex backend 绕过，继续使用你已验证的 WorkBuddy exporter。

每个 ZIP 都带 `delivery_manifest.json`、逐文件 SHA256 清单和 ZIP 的 `.sha256`。顶层清单列出 **198/160 的完整预期范围**及所有分片，分别统计成功、失败、未运行和缺失记录；同一个 case 的全部 attempts 尽量放在同一分片。上传前固定快照、检查 ZIP CRC、SHA 和所有 trace 引用，避免上传时文件继续变化。

上传位置固定为：

```text
HuggingFriends/PixelWorld
└── deliveries/workbuddy/hy4-tokenlink/
    ├── physics_iq/<zip、zip.sha256、完整覆盖清单>
    └── phygenbench/<zip、zip.sha256、完整覆盖清单>
```

```bash
hf auth login
hf upload HuggingFriends/PixelWorld "$PW_DATA_ROOT/deliveries/hy4-physics_iq-part001.zip" \
  deliveries/workbuddy/hy4-tokenlink/physics_iq/hy4-physics_iq-part001.zip --repo-type dataset
hf upload HuggingFriends/PixelWorld "$PW_DATA_ROOT/deliveries/hy4-physics_iq-part001.zip.sha256" \
  deliveries/workbuddy/hy4-tokenlink/physics_iq/hy4-physics_iq-part001.zip.sha256 --repo-type dataset
```

PhyGenBench 使用对应 `phygenbench/` 路径；所有分片与覆盖清单都要上传。写权限或上传暂不可用时，保留完整 ZIP，可先上传自己的 HF dataset 并提供链接，不能只交 metadata。上传后按固定 HF commit 下载读回核对 SHA256；上传失败只恢复上传，不重新生成视频。

公开包移除凭据、认证头、cookie、登录账户目录和私有主机路径；模型/工具文本、代码、usage 和资产不能因脱敏而被删掉。原始未脱敏档案在私有持久存储保留。代码 Git 不放实验视频、RGB、参考数据、评分或原始 API 档案。

## 7. 完成后返回这份交接信息

```text
模型实际ID / model key / CLI版本及hash / Git commit：
Physics-IQ：成功 __/198；失败 __；未运行 __；缺记录 __
PhyGenBench：成功 __/160；失败 __；未运行 __；缺记录 __
逐请求usage覆盖：__；缺失字段及原因：__
实际input/output/cache read/cache creation总量及去重口径：
HF仓库、固定commit、两个benchmark路径、全部ZIP与SHA256：
完整trace/工具图像/code revisions/candidates是否都可读回：
基础设施异常、预算/服务截断和未验收案例清单：
```

维护方收到交付后统一验收，运行 Physics-IQ 的固定官方 evaluator、PhyGenBench 的官方 GPT-4o Closed 评分，再更新结果表和网页。合作者只负责生成与完整交付，不需要支付 GPT-4o judge 或把评测结果反馈给生成模型。
