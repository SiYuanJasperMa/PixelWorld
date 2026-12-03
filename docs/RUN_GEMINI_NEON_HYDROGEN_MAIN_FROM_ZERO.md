# Gemini Neon / Hydrogen 与 Astra 6.2：从零运行 PixelWorld 主实验

这是本次协作者的完整任务单。代码使用
[SiYuanJasperMa/PixelWorld 的 main](https://github.com/SiYuanJasperMa/PixelWorld)。
**只按下表运行；旧文档中的四个视频 benchmark、Hydrogen thinking 分析不属于本次任务。**

| 模型与固定 native ID | Benchmark | 模式 | 全量 |
|---|---|---|---:|
| Neon：`gemini-4-neon-high` | Physics-IQ Verified | I2V，720p / 24 FPS / 5 秒 | 198 |
| Neon | PhyGenBench | T2V，720p / 24 FPS / 5 秒 | 160 |
| Neon | PCVE-RigidBench | V2V editing，720p / 24 FPS / 4 秒 | 129 |
| Neon | PhyEditBench **TypeE** | Image edit，原图分辨率，一张图 | 238 |
| Neon | OmniPhys **validation** | T2I，1024×1024，一张图 | 274 |
| Hydrogen：`gemini-4-hydrogen-high` | PhyEditBench **TypeE** | Image edit，原图分辨率，一张图 | 238 |
| Hydrogen | OmniPhys **validation** | T2I，1024×1024，一张图 | 274 |

**Neon 999 条，Hydrogen 512 条，共 1,511 个目标交付。**
另有 **Astra 6.2 的两个图片 benchmark，共 512 条**，交给同学运行，见第 15 节。
两份协作者任务合计 **2,023 条**。只做 Astra 的同学完成第 1 节基础环境及第 5.4/5.5
节图片数据准备后，直接看第 15 节；不用登录 AGY或运行 Gemini。
Hydrogen 已有的视频实验不重跑。本任务没有 Text/Vision、分辨率、FPS、thinking、
不同 harness 的 ablation，也不跑具身组 RBench、RoboJudge、WorldArena2 或 PhyGround。

生成沿用 PixelWorld 已有的 **native Antigravity ACP adapter**，不需要另写 agent
harness 或使用 Claude 分支。AGY CLI 固定 **1.5.18**，请求 **High**，track 固定
`vision-agent`。模型自己写、执行和修改 Python，直接产生 RGB；不调用图片/视频
生成模型、学习式 renderer 或外部 physics engine。实验规则由现有 runner 生成，
不要替换 prompt、增加手写场景 scaffold、目标图、答案或 evaluator feedback。

默认分工：协作者完成生成、完整记录和 ZIP/HF 交付；维护方统一验收、评分并更新
Dashboard。**不需要协作者提供付费 GPT judge key，也不要求 GPU。**

## 1. 准备一台 Linux CPU worker

生成使用 Linux x86-64 的正式 CPU Job worker；GPU 不参与像素生成。
macOS/Windows 可以用来打开登录链接，但这里的隔离运行需要 Linux/bubblewrap。
将 `PW_DATA_ROOT` 放在容量足够、worker 能实际写入的持久共享存储上，不能放 `/tmp`。

机器需有 Python 3.11、git、git-lfs、curl、ffmpeg、bubblewrap、uv。
Debian/Ubuntu 管理员可安装基础包：

```bash
sudo apt-get update
sudo apt-get install -y git git-lfs curl ffmpeg bubblewrap python3.11 python3.11-venv
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
git lfs install
```

如果机器没有安装权限，使用带这些依赖的正式 CPU Job 环境；不要移除 sandbox
或把所有任务放到开发机主节点来绕过环境问题。

```bash
git clone https://github.com/SiYuanJasperMa/PixelWorld.git
cd PixelWorld
git rev-parse HEAD
uv sync --extra dev --extra evaluation

# 这里是可用默认位置；正式使用时换成你的持久共享目录。
export PW_DATA_ROOT="$PWD/runs/gemini_assignment"
mkdir -p "$PW_DATA_ROOT"/{inputs,data,configs,control,logs,provenance,deliveries,clients,private}
export PIXELWORLD_PERSIST_STORAGE_WAIT=1
export AGY_CLI_DISABLE_AUTO_UPDATE=1
```

保存代码 commit。`PW_DATA_ROOT` 中的输入、config、结果、记录全部是运行数据，
不能提交到代码 Git。以下命令均从 PixelWorld 仓库根目录运行。

在需要 HTTP CONNECT 代理的网络里，在**操作员父进程**设置代理；内场可以使用：

```bash
export HTTP_PROXY=http://bj-rd-proxy.byted.org:8118
export HTTPS_PROXY=http://bj-rd-proxy.byted.org:8118
export http_proxy="$HTTP_PROXY"
export https_proxy="$HTTPS_PROXY"
export NO_PROXY=127.0.0.1,localhost
export no_proxy="$NO_PROXY"
export HF_HUB_DISABLE_XET=1
```

这是下载、原生模型 transport 和上传使用的代理，不是给 agent 开放联网。

## 2. 固定安装 AGY 1.5.18，不用 latest

官方通用 installer 会安装当时的最新版；本实验需要 1.5.18，不能悄悄升级。
下面是现有实验使用的官方 Linux x64 release 与校验值：

```bash
export AGY_BINARY="$PW_DATA_ROOT/clients/agy"
curl -fL --retry 3 \
  https://storage.googleapis.com/antigravity-public/antigravity-cli/1.5.18-6386224290725888/linux-x64/cli_linux_x64.tar.gz \
  -o "$PW_DATA_ROOT/clients/agy-1.5.18-linux-x64.tar.gz"
uv run python - <<'PY'
from pathlib import Path
import hashlib, os, shutil, tarfile
root = Path(os.environ['PW_DATA_ROOT'])/'clients'
archive = root/'agy-1.5.18-linux-x64.tar.gz'
expected = 'ef379ec869719112f696e8c7cfddf776618712e58fc38e53df80801d6528abb4677782c7c8778f9c09c9123fa44c2c32675d228c06f2a8f7a8f4214e75f5bb26'
with archive.open('rb') as f:
    assert hashlib.file_digest(f, 'sha512').hexdigest() == expected
target = Path(os.environ['AGY_BINARY'])
with tarfile.open(archive) as tar:
    members = [m for m in tar.getmembers()
               if m.isfile() and Path(m.name).name in ('antigravity', 'agy')]
    assert len(members) == 1
    with tar.extractfile(members[0]) as src, target.open('wb') as dst:
        shutil.copyfileobj(src, dst)
target.chmod(0o755)
with target.open('rb') as f:
    assert hashlib.file_digest(f, 'sha256').hexdigest() == '7c96ad8c944c1a8d195ca34d2041a3d74d5166c96662b52183b748a3c455d52f'
print('Pinned AGY verified')
PY
"$AGY_BINARY" --version
# 必须为 1.5.18
```

官方安装说明：https://antigravity.google/docs/cli/install 。不要运行 `agy update`。

PixelWorld 的基础 `doctor` 还会检查 Codex。即便 Gemini 使用 AGY，也需让
`codex` 命令可用。安装 **0.169.0**；不需要登录 Codex或使用 OpenAI 订阅额度。
已有正确版本可以直接复用。没有 Node 时可先用 nvm 安装 Node 24：

```bash
curl -fsSL https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.4/install.sh \
  -o "$PW_DATA_ROOT/clients/install_nvm.sh"
bash "$PW_DATA_ROOT/clients/install_nvm.sh"
. "$HOME/.nvm/nvm.sh"
nvm install 24
npm install -g @openai/codex@0.169.0
export PIXELWORLD_CODEX="$(command -v codex)"
codex --version
```

## 3. 准备 agent 可用的 Python runtime 与 CLI lock

运行环境分为操作员的 `uv` 环境和 agent 的只读 Python runtime。不要把整个操作员
HOME、其他实验或模型权重挂进 agent。下面构造可重定位的 `bin/ + lib/`；普通
venv 的 Python symlink/缺少标准库可能在 namespace 内找不到，不能只复制一个 symlink。

```bash
export PIXELWORLD_CONTROLLED_RUNTIME="$PW_DATA_ROOT/runtime"
export PIXELWORLD_CONTROLLED_LOCKS="$PW_DATA_ROOT/control/locks.local.json"
export PIXELWORLD_AGY_PRIVATE_ROOT="$PW_DATA_ROOT/private/agy-clients"
/usr/bin/python3.11 - <<'PY'
from pathlib import Path
import hashlib, json, os, shutil, sys, sysconfig
r = Path(os.environ['PIXELWORLD_CONTROLLED_RUNTIME'])
(r/'bin').mkdir(parents=True, exist_ok=True)
(r/'lib').mkdir(exist_ok=True)
stdlib = Path(sysconfig.get_path('stdlib'))
target = r/'lib'/f'python{sys.version_info.major}.{sys.version_info.minor}'
if not target.exists():
    shutil.copytree(stdlib, target,
                   ignore=shutil.ignore_patterns('site-packages', 'dist-packages', '__pycache__', 'test'))
for name in ['python', 'python3']:
    shutil.copy2(Path(sys.executable).resolve(), r/'bin'/name)
for name in ['bwrap', 'ffmpeg', 'git']:
    source = shutil.which(name)
    assert source, name
    shutil.copy2(Path(source).resolve(), r/'bin'/name)
client = Path(os.environ['AGY_BINARY']).resolve()
with client.open('rb') as f:
    digest = hashlib.file_digest(f, 'sha256').hexdigest()
locks = {'harnesses': {'antigravity': {
    'binary': str(client), 'version': '1.5.18', 'sha256': digest}}}
Path(os.environ['PIXELWORLD_CONTROLLED_LOCKS']).write_text(json.dumps(locks, indent=2)+'\n')
PY
uv pip install --python "$PIXELWORLD_CONTROLLED_RUNTIME/bin/python" \
  --target "$PIXELWORLD_CONTROLLED_RUNTIME/lib/python3.11/site-packages" \
  numpy==2.4.6 Pillow==11.3.0 scipy==1.17.1 matplotlib==3.11.2 opencv-python-headless==4.13.0.92
"$PIXELWORLD_CONTROLLED_RUNTIME/bin/python" -I -c 'import numpy,PIL,scipy,matplotlib,cv2; print("runtime OK")'
```

这些是已用 generation runtime 的包版本。保存实际版本信息；如果复用维护方给的
已验证 runtime，则不需要重新安装。实际 namespace 的可运行性仍需下面的 smoke
证明，不能只凭操作员环境能 `import` 就认为 agent 环境正确。

## 4. Google 登录与唯一的 canonical state

```bash
"$AGY_BINARY"
```

按原生客户端提示登录 Google：SSH 上打开它给出的授权链接，将一次性 code 填回
登录终端。使用准备跑这批实验的账号；不要把密码、OAuth code 或 token 发到 Git/HF。
登录结束后退出交互界面。

确认原生模型列表包含两个精确 ID：

```bash
"$AGY_BINARY" models
# gemini-4-neon-high
# gemini-4-hydrogen-high
```

为了可在多个 CPU worker 上共享同一外部登录，将登录 state 移到私有共享入口。
**只保留这一份作为后续运行/刷新入口，不在每个 case HOME 复制真实凭据。**

```bash
mkdir -p "$PW_DATA_ROOT/private/operator_home/.gemini"
cp -a "$HOME/.gemini/antigravity-cli" \
  "$PW_DATA_ROOT/private/operator_home/.gemini/antigravity-cli"
chmod -R go-rwx "$PW_DATA_ROOT/private/operator_home"
export PIXELWORLD_AGY_STATE="$PW_DATA_ROOT/private/operator_home/.gemini/antigravity-cli"
```

后续 quota probe 和 PixelWorld relay 都使用 `PIXELWORLD_AGY_STATE`。不要再用另一份
登录 state 同时刷新 token。已有同样账号的 canonical state 时直接复用。
本仓库 adapter 给 agent HOME 放的是非秘密 placeholder，真实凭据由 sandbox 外
的 relay 注入；不要改成旧原型的“复制真实 OAuth 到每个 client HOME”。

## 5. 准备五个固定 benchmark 输入

### 5.1 Physics-IQ：198，原生源帧缩放到 720p

需要时先登录 HF，并在官方 dataset 页面获得读取权限：
[Anates-Labs-Research/Physics-IQ-Verified](https://huggingface.co/datasets/Anates-Labs-Research/Physics-IQ-Verified)。
HF token 只放操作员环境或 HF 登录缓存。

```bash
hf auth login
uv run pixelworld physics-iq setup-inputs \
  --inputs-root "$PW_DATA_ROOT/inputs/physics_iq_base" \
  --cache-root "$PW_DATA_ROOT/data/physics_iq_source_download" \
  --upstream vendor/physics-IQ-benchmark

# 将已下载的原生 switch-frame 按原文件名集中，供 native-source preparer 使用。
uv run python - <<'PY'
from pathlib import Path
import hashlib, json, os, shutil
root = Path(os.environ['PW_DATA_ROOT'])
dest = root/'data/physics_iq_source_frames'
dest.mkdir(parents=True, exist_ok=True)
cases = json.loads(Path('data/physics_iq_verified_i2v.json').read_text())['cases']
assert len(cases) == 198
for case in cases:
    source = root/'data/physics_iq_source_download'/case['source_file']
    with source.open('rb') as f:
        assert hashlib.file_digest(f, 'sha256').hexdigest() == case['source_sha256']
    shutil.copyfile(source, dest/Path(case['source_file']).name)
PY
uv run python tools/prepare_physics_iq_4k.py \
  --source-frames "$PW_DATA_ROOT/data/physics_iq_source_frames" \
  --base-inputs "$PW_DATA_ROOT/inputs/physics_iq_base" \
  --inputs "$PW_DATA_ROOT/inputs/physics_iq" --width 1280 --height 720
```

`setup-inputs` 的 base 输出是旧 256×144 验证中间数据，**不能拿它直接跑正式实验**。
名字含 `4k` 的 preparer 同时支持 720p；本任务显式使用 1280×720，120 帧、24 FPS。
源数据 revision 与官方 evaluator commit 由仓库 `pixelworld/constants.py` 固定，不改。

### 5.2 PhyGenBench：160 官方 caption，120 帧 / 24 FPS

```bash
git clone https://github.com/OpenGVLab/PhyGenBench.git vendor/phygenbench-official-source
git -C vendor/phygenbench-official-source checkout f8642cb796f3bcb01f0b7c1b2ec53b75d357c739
uv run python tools/prepare_phygenbench.py \
  --source vendor/phygenbench-official-source/PhyGenBench/prompts.json \
  --output "$PW_DATA_ROOT/inputs/phygenbench" \
  --provenance "$PW_DATA_ROOT/provenance/phygenbench.json" \
  --width 1280 --height 720 --frames 120 --fps 24
```

不要使用 explicit/rewrite prompts，不改写官方 caption。该脚本默认是低分辨率旧
实验，必须显式传上面的媒体参数；160 个 prompt 全部保留。

### 5.3 PCVE：完整 129 条，包含 DELETE

```bash
uv run python tools/setup_pcve.py prepare \
  --data-root "$PW_DATA_ROOT/data/pcve_rigid" \
  --inputs-root "$PW_DATA_ROOT/inputs/pcve" --long-edge 1280
```

该命令按固定 `ccmoony/PCVE-RigidBench` revision 获取 manifest 与 source 视频，
只准备合法生成输入；没有把未来 target/mask/score 交给 agent。
完整范围是 129，不排除 30 条 DELETE。96 帧、24 FPS、4 秒；不改编辑时间或帧编号。

### 5.4 PhyEditBench：238 条 TypeE

```bash
git clone https://github.com/Previsior/PhyEditBench.git vendor/PhyEditBench
git -C vendor/PhyEditBench checkout e5de0a128d0f8fcc1ce0fcbd3e0c5cc780733514
git -C vendor/PhyEditBench lfs pull
uv run python tools/prepare_phyeditbench.py \
  vendor/PhyEditBench/bench "$PW_DATA_ROOT/inputs/phyeditbench" TypeE
```

只跑 TypeE 的官方 global 指令；输出一张图，分辨率与输入原图一致。
不要改跑 TypeA–D，也不要把 intermediate/target 图片放进生成目录。

### 5.5 OmniPhys：274 条 validation

```bash
git clone https://github.com/zjukg/OmniPhys.git vendor/OmniPhys
git -C vendor/OmniPhys checkout 69c8fe323f11ee3a20fd5a599a11e584c900eb21
uv run python tools/prepare_omniphys.py \
  vendor/OmniPhys/data/splits/valid.json "$PW_DATA_ROOT/inputs/omniphys_valid"
```

只使用官方 `query`；不把 `generated_questions`、答案或评分给 agent。
这是 validation **274**，不是 test **839**。无输入图片，输出 1024×1024、一帧。

准备脚本拒绝覆盖已有不可变输入。已有完整输入可验证后复用，不能因一次下载失败
删除全部 inputs 并重新改写。两个模型共享相同输入文件与哈希。

## 6. 一次生成七个正式 local config

视频以仓库已有 Hydrogen 主实验模板为基础，保留固定 case IDs 和协议，只换成 Neon。
图片生成两个模型各两份 config。下面的 `max_concurrency=4` 是保守起始值；
这是每个 matrix 的限制，**不是七个 matrix 合计的全局限制**。

```bash
uv run python - <<'PY'
from pathlib import Path
import json, os
root = Path(os.environ['PW_DATA_ROOT']).resolve()
control = root/'control/scheduling_limits.local.json'
control.write_text(json.dumps({'paused_models_by_config': {},
    'min_cgroup_memory_headroom_bytes': 2*1024**3}, indent=2)+'\n')
def model(key):
    return {'key': key, 'model': key, 'reasoning_effort': 'high',
            'cli_backend': 'antigravity', 'cli_version': '1.5.18',
            'tracks': ['vision-agent'], 'provider': {
                'type': 'google_subscription', 'id': 'google_subscription',
                'name': 'Native Antigravity Google subscription'}}
jobs = []
def write(bench, key, cfg, total):
    inputs = root/'inputs'/bench
    ids = sorted(p.name for p in inputs.iterdir() if (p/'task_spec.json').is_file())
    assert len(ids) == total, (bench, len(ids), total)
    if cfg.get('case_ids'):
        assert set(ids) == set(cfg['case_ids'])
    cfg.update(inputs_root=str(inputs), runs_root=str(root/'runs'/key/bench),
               case_ids=ids, models=[model(key)], max_concurrency=4, max_per_config=4,
               filesystem_policy='case-only-v1', harness_variant='baseline',
               output_token_budget=1000000, output_token_budget_scope='attempt',
               scheduling_limits_file=str(control))
    path = root/'configs'/(key+'__'+bench+'.local.json')
    path.write_text(json.dumps(cfg, indent=2)+'\n')
    jobs.append({'benchmark':bench, 'model':key, 'config':str(path), 'expected':total})
neon = 'gemini-4-neon-high'
for bench,total in [('physics_iq',198),('phygenbench',160),('pcve',129)]:
    cfg = json.loads(Path('configs/gemini-hydrogen',bench+'_main.json').read_text())
    write(bench, neon, cfg, total)
for key in [neon,'gemini-4-hydrogen-high']:
    for bench,total,protocol in [('phyeditbench',238,'phyeditbench-typeE-image-edit-smoke-v1'),
                                 ('omniphys_valid',274,'omniphys-valid-t2i-v1')]:
        write(bench,key,{'protocol':protocol,'max_attempts':1,'max_total_attempts':1},total)
(root/'control/assignment.local.json').write_text(json.dumps({'jobs':jobs,'total':1511},indent=2)+'\n')
assert len(jobs)==7 and sum(j['expected'] for j in jobs)==1511
print([(j['model'],j['benchmark'],j['expected']) for j in jobs])
PY
```

视频沿用标准模板的最多 5 次真实 attempt；图片只有 1 次真实 attempt。
每次真实 attempt 均为 1M output tokens。`max_total_attempts` 是记录/恢复窗口，
不等于可以采样 12 个有效结果。成功后停止，不能 reroll 成功结果或做 Best-of-N。
图片 PhyEdit protocol 的历史名含 `smoke`，全量由 238 个 case ID 决定。

## 7. 读取真正的 Gemini 额度

在 `PW_DATA_ROOT/control/quota_probe.py` 保存以下脚本。它只查 quota，不生成。
它从 native `loadCodeAssist` 取得同一账号 project 后再请求 quota；不带 project
可能读到错误的 Claude/GPT bucket。输出仅保留 quota 字段，不写 opaque project ID
或 credentials。

```python
from pathlib import Path
import json, os, sys, datetime, urllib.request
from pixelworld.antigravity_harness import login_state_root, operator_access_token
from pixelworld.controlled_harness import pinned_client
from pixelworld.cloudcode_relay import UPSTREAM
from pixelworld.util import atomic_json
client,_ = pinned_client(Path(os.environ['PIXELWORLD_CONTROLLED_LOCKS']), 'antigravity')
token = operator_access_token(login_state_root(), client)
proxy = os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
opener = urllib.request.build_opener(urllib.request.ProxyHandler({'https':proxy} if proxy else {}))
ua = 'antigravity/cli/1.5.18 (aidev_client; os_type=linux; arch=amd64; cl=1030252320; auth_method=consumer; datacollection_opt_in=false; host_path=unknown/unknown)'
def post(method, body):
    req = urllib.request.Request(UPSTREAM+'/v1internal:'+method,
        data=json.dumps(body).encode(), headers={'Authorization':'Bearer '+token,
        'Content-Type':'application/json','User-Agent':ua})
    return json.load(opener.open(req, timeout=30))
assist = post('loadCodeAssist', {})
project = assist.get('cloudaicompanionProject') or assist.get('project')
if isinstance(project, dict): project = project.get('id')
assert isinstance(project, str), 'Native project unavailable'
raw = post('retrieveUserQuotaSummary', {'project':project})
groups = [{'name':g.get('displayName'), 'buckets':[
    {k:b[k] for k in ['bucketId','window','remainingFraction','resetTime'] if k in b}
    for b in g.get('buckets',[])]} for g in raw.get('groups',[])]
buckets = {b['bucketId']:b for g in groups for b in g['buckets']}
assert 'gemini-weekly' in buckets, 'Gemini quota not returned; do not infer from another model bucket'
result = {'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
          'source':'native retrieveUserQuotaSummary with account project','groups':groups}
output = Path(sys.argv[1]) if len(sys.argv)>1 else Path(os.environ['PW_DATA_ROOT'])/'control/quota_current.json'
atomic_json(output,result)
print(json.dumps(result,indent=2))
```

```bash
uv run python "$PW_DATA_ROOT/control/quota_probe.py" "$PW_DATA_ROOT/control/quota_before_smokes.json"
```

`remainingFraction` 是**剩余**，例如 0.31 表示剩余 31%。同时记录 `gemini-weekly`、
`gemini-5h` 与 resetTime。Ultra/Pro 的商品名称不是额度测量；以实际 native 返回为准。
零或小于 1% 的四舍五入变化不能证明 1,511 条无成本。额度跨 reset 的读数不能直接相减。

## 8. 七项各 smoke 一条，再续上全量

安装验证与基本契约检查：

```bash
uv run pytest -q tests/test_antigravity_route.py tests/test_image_task_types.py
uv run pixelworld doctor --require-sandbox
```

用以下固定 case 各做一次；保持同一 config/run root，成功 smoke 会被 matrix 复用：

| Benchmark | Smoke case |
|---|---|
| Physics-IQ | `0001` |
| PhyGenBench | `phygen_001` |
| PCVE | `pcve_0000` |
| PhyEditBench | `phyedit_TypeE_Collision_and_Chain_120` |
| OmniPhys validation | `omniphys_valid_0000` |

```bash
export BENCH_CONFIG="$PW_DATA_ROOT/configs/gemini-4-neon-high__physics_iq.local.json"
uv run pixelworld doctor --config "$BENCH_CONFIG" --require-sandbox
uv run pixelworld run-case --config "$BENCH_CONFIG" \
  --model gemini-4-neon-high --track vision-agent --case 0001
uv run python "$PW_DATA_ROOT/control/quota_probe.py" "$PW_DATA_ROOT/control/quota_after_neon_physics_smoke.json"
```

按表替换其余四个 Neon 与两个 Hydrogen case。每条检查：

- `run_manifest.json` 的 `status: complete`、`validation.pass: true`，不能只看 CLI exit 0。
- 真实 requested model、返回的 `modelVersion`、High、AGY 1.5.18、输入哈希和媒体契约。
- I2V/image-edit 确有合法原图，PCVE 有源视频；T2V/T2I 没有额外初始图。
- 无损 `workspace/pixels.npz`、最终 `generate.py`；视频 120/96 帧，图片恰好 1 帧。
- `logs/full_rollout.jsonl`、`logs/native/cloudcode_wire`、recording index、候选与原生 usage 存在。
- Input/cache/output/thinking tokens、耗时、额度前后读数。重叠并发只支持合计额度变化，
  不能编造每条精确 quota charge。

Native output 是 `candidatesTokenCount + thoughtsTokenCount`；ACP 的 output 已含
thinking 时不再重复加。缺失用量保持 unknown，不填 0。不把返回的基础 modelVersion
缺少 `-high` 后缀直接当成换模型，结合原始请求 model/effort 共同核验。

Smoke 验收依据输出、工具、隔离、用量与身份，不要求物理分或画面分好看。
通过后直接启动对应全量，不能为了更好的效果重跑 smoke。

## 9. 全量、并发与续跑

每个 matrix 只有一个 owner。下例分别放在 tmux/session 或 Job 管理的进程中：

```bash
uv run pixelworld matrix run \
  --config "$PW_DATA_ROOT/configs/gemini-4-neon-high__physics_iq.local.json"
uv run pixelworld matrix status \
  --config "$PW_DATA_ROOT/configs/gemini-4-neon-high__physics_iq.local.json"
```

对其他六份 config 做同样操作。起始总并发 2–4，观察 worker 的实际内存、
provider latency、quota，再逐步到 8/16/32；不要把“每份 config 4 并发”误当成
七份一起只有 4。多 worker 可各负责一份 config；若需要分 case，保证 case IDs
互不重叠且保持原始身份，所有分片最终合并交付。

每个 worker 必须能读取相同的共享 inputs、CLI、runtime、canonical 登录 state，
并使用独立 case workspace。以 Job/cgroup 配额限制内存，不用节点总内存估算：

```bash
# 仅当你的 worker 实际配额是 12 GiB 时用这个值；其他规格按实际配额填写。
export PIXELWORLD_WORKER_MEMORY_LIMIT_BYTES=12884901888
```

账号 quota 每分钟或每批读取，保留至少 2% 的派发余量来覆盖在途任务。
若 weekly 或 5h 没有剩余额度，停止**新派发**，让已运行记录自然闭合。
本指南 configs 已引用统一 scheduling file，可写入暂停名单：

```bash
uv run python - <<'PY'
from pathlib import Path
import json,os
from pixelworld.util import atomic_json
root=Path(os.environ['PW_DATA_ROOT']);p=root/'control/scheduling_limits.local.json'
d=json.loads(p.read_text());jobs=json.loads((root/'control/assignment.local.json').read_text())['jobs']
d['paused_models_by_config']={Path(j['config']).name:[j['model']] for j in jobs}
atomic_json(p,d)
PY
```

读到真实 quota reset 且可用后，将 `paused_models_by_config` 设回 `{}`，原 matrix
继续。不要用 `matrix stop` 代替 quota 暂停去杀所有在途 case，也不在 run 中途换
账号、模型或 thinking 档。上传重试只上传原文件，不再调用模型。

机器重启后先在 owning worker 核对进程，再用原 config 恢复；成功 artifacts 不重跑。
失败保留 manifest、原文、用量和候选。明确的网络/额度/登录/存储/隐藏 runtime 问题
按 [基础设施恢复](PROVIDER_FAILURE_RECOVERY.md) 和 [重试规则](RETRY_POLICY.md) 处理，
不消耗真实模型 allowance；只有缺文件或模型没交付，不能直接认定是 infra。

## 10. 防止写盘失败导致额外模型消耗

启动前和每批派发前，对 results、private state、native wire、archive 所在的盘做
真实 create/write/flush/fsync/remove。`df` 的空闲值可能不是账户 quota。

```bash
uv run python - <<'PY'
from pathlib import Path
import os
r=Path(os.environ['PW_DATA_ROOT'])
for name in ['runs','private','control','deliveries']:
    d=r/name;d.mkdir(parents=True,exist_ok=True);p=d/'.write_probe'
    with p.open('wb') as f:f.write(b'x'*1048576);f.flush();os.fsync(f.fileno())
    assert p.stat().st_size==1048576;p.unlink()
print('Durable write probes passed')
PY
```

遇到 `Disk quota exceeded`/`No space left` 先恢复写盘。持久化等待重试不能触发新的
generation request。不要因为日志没写成功重跑一个已有最终图片/视频的 case。
不要清理正在运行的 wire、候选或原始会话。只在独立备份、哈希读回和 run-call
对应均核验后清理明确重复的派生产物；本次交付前不做自动原文删除。

## 11. 每条结果需要保存什么

```text
cohort-run-root/<model>/vision-agent/case_<id>_attempt_<ordinal>/
  run_manifest.json
  input_snapshot/                 原始指令、合法输入和实际输入资产
  workspace/generate.py           最终程序及自定义依赖
  workspace/pixels.npz            原始无损 RGB；不从 MP4 反解替代
  workspace/frames/               已保存的输出帧
  logs/full_rollout.jsonl         完整模型/工具会话
  logs/native/cloudcode_wire/     可获得的原生模型请求、响应和 usage
  trace/                         已记录的修订与候选
  recording/                     case/attempt/call 对应、用量、资产索引
```

这是示意，保留实际 runner 输出的目录结构。所有关闭的失败 attempt 也交付其记录、
错误、用量及已存在的产物。保留实际返回的 input/output/reasoning/cache 用量；
不能把累计 snapshot 相加当作单次调用，也不能补造未返回的内部 reasoning。
身份包括 repo commit、model ID、CLI version/hash、case/attempt、task/input/media
hashes、结束状态、native response IDs、调用顺序与时间。

原始未脱敏档案在你的私有持久存储保留。公开 ZIP 由 exporter 脱敏，不能包含
OAuth token、登录目录、认证头、cookie、账号 bootstrap 内容或私有主机路径。
脱敏不应删除实质 prompt、assistant/tool 文本、代码或用量。只交几个统计数、
缩略图、MP4 或最后一条答案都不算完整交付。

## 12. 按 benchmark 打 ZIP 并上传 HF

结束在途 case 后再打包。原 `pixels.npz`、工具图像及候选记录都要在 ZIP 中。
下面已有 packager 按 `media_contract` 校验 RGB，可以打包 native 视频或图片；
工具名/schema 保留历史 image 名称，实际任务类型由每条 manifest 指明。

```bash
uv run python tools/package_image_delivery.py \
  --config "$PW_DATA_ROOT/configs/gemini-4-neon-high__physics_iq.local.json" \
  --output "$PW_DATA_ROOT/deliveries/neon-physics_iq.zip"
```

对七份 config 分别打包，或用多次 `--config` 合并同模型的 benchmark。
工具输出 ZIP、`.sha256`，包内有 `delivery_manifest.json` 和逐文件校验清单，
区分 accepted、failed/unrun 与 missing cases。失败不能用原图或空视频填充。

大视频包建议每个 ZIP 控制在 10 GiB 内。需要分片时，只在**打包专用 config**中
将 `case_ids` 分成互不重叠的块；保持原 runs_root、model、protocol，不能用这些
打包 config 再启动 generation。每个 case 的全部 attempts 留在同一块。交付时
附上完整七项 expected 数与所有分片合并后的覆盖清单。

目标 dataset：[HuggingFriends/PixelWorld](https://huggingface.co/datasets/HuggingFriends/PixelWorld)。
需要写权限时由维护方授予；凭据私下登录 HF 或设置 `HF_TOKEN`，不要发在仓库里。

```bash
hf auth login
hf upload HuggingFriends/PixelWorld "$PW_DATA_ROOT/deliveries/neon-physics_iq.zip" \
  deliveries/gemini/gemini-4-neon-high/physics_iq/neon-physics_iq.zip --repo-type dataset
hf upload HuggingFriends/PixelWorld "$PW_DATA_ROOT/deliveries/neon-physics_iq.zip.sha256" \
  deliveries/gemini/gemini-4-neon-high/physics_iq/neon-physics_iq.zip.sha256 --repo-type dataset
```

其他项使用同一层级 `deliveries/gemini/<model>/<benchmark>/<zip>`。没有目标 dataset
写权限时，上传到自己的 HF dataset 并给维护方链接，不能因此只交 metadata。
上传后按固定 repo revision 下载读回并核对 SHA256。上传中断复用同一个 ZIP，
不重新生成结果；给原始私有档案另外保留副本。

## 13. 评分与网页登记

维护方验收 ZIP 后统一跑：

| Benchmark | 物理评测 |
|---|---|
| Physics-IQ | 固定官方 Verified evaluator、198 个输入 |
| PhyGenBench | 当前三阶段 GPT-6.1-Sol MCQ adaptation、160 个 prompt |
| PCVE | 官方完整 129-case PES 与补充指标 |
| PhyEditBench | TypeE 官方 evaluator、四维评分与官方加权 |
| OmniPhys | validation 对应的官方 diagnostic-question evaluator |

图片 judge/runtime 由维护方冻结，不能擅自替换 judge 后当作同一口径。
原始 target/diagnostic question 只进入 evaluation 环境，不能进入生成。
视频主实验再做 GPT-6.1-Sol 真实度、FVD、MUSIQ、CLIP-IQA+、JEDi；PCVE 的帧级
画质报告编辑前后 Δ，分布指标保持 unpaired。图片不冒用视频 FVD/JEDi。

如果需要给官方图片 evaluator 打格式：

```bash
uv run python tools/package_phyeditbench_for_eval.py \
  "$PW_DATA_ROOT/runs/gemini-4-neon-high/phyeditbench/gemini-4-neon-high/vision-agent" \
  "$PW_DATA_ROOT/inputs/phyeditbench" "$PW_DATA_ROOT/evaluation_outputs/phyedit-neon" gemini-4-neon-high
uv run python tools/package_omniphys_for_eval.py \
  "$PW_DATA_ROOT/runs/gemini-4-neon-high/omniphys_valid/gemini-4-neon-high/vision-agent" \
  "$PW_DATA_ROOT/inputs/omniphys_valid" vendor/OmniPhys/data/splits/valid.json \
  "$PW_DATA_ROOT/evaluation_outputs/omniphys-neon" gemini-4-neon-high
```

改 model/path 可导出 Hydrogen。OmniPhys 只导出 validation，不混入旧 test。

上传 ZIP 本身**不会自动把新模型加到网页**。维护方须导入、验收、登记 model key、
输入/输出身份和评测来源，再由现有 publisher 发布到
[Dashboard](https://huggingfriends-pixelworld-dashboard.static.hf.space/index.html)。
网页读取 HF 已发布的 catalogue/status；生成、评分、上传、网页同步是不同阶段。

## 14. 最终交付消息模板

```text
PixelWorld Gemini main delivery
Repo commit:
AGY version / executable SHA256: 1.5.18 / ...
Runtime package versions:
Model IDs: gemini-4-neon-high; gemini-4-hydrogen-high
Track / effort / budget: vision-agent / high / 1M output per real attempt

Neon:
  Physics-IQ 198: accepted / failed / unrun
  PhyGenBench 160: accepted / failed / unrun
  PCVE 129: accepted / failed / unrun
  PhyEditBench TypeE 238: accepted / failed / unrun
  OmniPhys validation 274: accepted / failed / unrun
Hydrogen:
  PhyEditBench TypeE 238: accepted / failed / unrun
  OmniPhys validation 274: accepted / failed / unrun

ZIP URLs + revisions + SHA256:
All available native requests/responses, tool records and lossless RGB included:
Known missing records / failed attempts:
Quota before/after + reset windows; usage/cache/reasoning coverage:
Private original/archive location (send privately):
Evaluator results: maintainer pending / exact protocol if independently run
```

交付前再次确认：**只跑这七项；Neon 999，Hydrogen 图片 512；无 RBench、无 ablation、
无具身实验；保持原始输入和成功结果，完整记录可按 model/benchmark/case/attempt/call
还原，所有实际文件已上传并能读回。**

## 15. Astra 6.2 同学：只跑两个 image benchmark

固定模型 key `gpt62-astra-native`，实际 OpenAI model ID `gpt-6.2-astra`，
`high`、`vision-agent`、每真实 attempt 1M output tokens、图片一次真实 attempt。
范围仍是 **PhyEditBench TypeE 238 + OmniPhys validation 274 = 512**。
使用自己的 Codex 订阅账号；不使用 TRAEX，也不把 Astra 接到 AGY。

### 15.1 安装独立的 Codex 0.172.0 与登录

先有 Node 24（可用第 2 节的 nvm 步骤安装），然后隔离安装本实验使用的版本：

```bash
export PW_ASTRA_ROOT="$PW_DATA_ROOT/astra62_images"
mkdir -p "$PW_ASTRA_ROOT"/{cli,control,private,configs,deliveries}
npm install --prefix "$PW_ASTRA_ROOT/cli" @openai/codex@0.172.0

# 找到 npm 包中的真实 ELF，避免依赖不在 namespace 内的 Node launcher。
uv run python - <<'PY'
from pathlib import Path
import os,shutil,subprocess,hashlib,json
root=Path(os.environ['PW_ASTRA_ROOT'])
matches=[]
for p in (root/'cli/node_modules').rglob('codex'):
    if p.is_file():
        with p.open('rb') as f:magic=f.read(4)
        if magic==b'\x7fELF':matches.append(p)
assert len(matches)==1, matches
target=root/'cli/codex-native';shutil.copy2(matches[0],target);target.chmod(0o755)
version=subprocess.check_output([str(target),'--version'],text=True).strip()
assert '0.172.0' in version,version
with target.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
(root/'control/codex_pin.local.json').write_text(json.dumps({'version':version,'sha256':digest},indent=2)+'\n')
print(version)
PY
export PW_NATIVE_CODEX="$PW_ASTRA_ROOT/cli/codex-native"
"$PW_NATIVE_CODEX" -c 'cli_auth_credentials_store="file"' login --device-auth
export PIXELWORLD_NATIVE_AUTH_FILE="$HOME/.codex/auth.json"
chmod 600 "$PIXELWORLD_NATIVE_AUTH_FILE"
```

打开原生 device 授权链接完成登录，账号需要实际支持 `gpt-6.2-astra`。
不要将 auth.json 放到 case workspace、Git或交付 ZIP。不要把新同学的账号覆盖到
维护方的 profile 中；此处只使用同学自己的 canonical 登录。

### 15.2 复用现有 native wrapper 的相同行为

PixelWorld runner 会创建 case-private 的 `empty-codex-home`。下面的入口与已验证
0.172 native 路径相同：仅向该私有认证目录供应登录，强制 OpenAI provider，
避免继承机器上其他网关配置。生成仍使用仓库 runner、相同 task、隔离和 RGB 验收。

在 `$PW_ASTRA_ROOT/control/codex_native_entry.py` 保存：

```python
#!/usr/bin/env python3
import os,sys,shutil
from pathlib import Path
real=Path(os.environ['PW_NATIVE_CODEX']).resolve(strict=True)
args=sys.argv[1:]
if 'exec' in args:
    home=Path(os.environ['CODEX_HOME']).resolve(strict=True)
    root=Path(os.environ['PIXELWORLD_NATIVE_SMOKE_ROOT']).resolve(strict=True)
    if not home.is_relative_to(root/'runs') or home.name!='empty-codex-home':
        raise RuntimeError('Unexpected native auth destination')
    source=Path(os.environ['PIXELWORLD_NATIVE_AUTH_FILE']).resolve(strict=True)
    home.chmod(0o700);tmp=home/'.auth.json.tmp'
    shutil.copy2(source,tmp);tmp.chmod(0o600);tmp.replace(home/'auth.json')
    for key in ('OPENAI_API_KEY','CODEX_API_KEY','CODEX_ACCESS_TOKEN','OPENAI_BASE_URL'):
        os.environ.pop(key,None)
    args=['-c','model_provider="openai"','-c','cli_auth_credentials_store="file"']+args
os.execv(str(real),[str(real),*args])
```

```bash
chmod 755 "$PW_ASTRA_ROOT/control/codex_native_entry.py"
export PIXELWORLD_CODEX="$PW_ASTRA_ROOT/control/codex_native_entry.py"
export PIXELWORLD_NATIVE_SMOKE_ROOT="$PW_ASTRA_ROOT"
"$PIXELWORLD_CODEX" --version
```

保持自己的 canonical profile 可刷新。401/登录过期先修复同一账号的认证，再恢复
未完成记录，不重新生成成功 case。

### 15.3 两份全量 config、smoke 与全量

```bash
uv run python - <<'PY'
from pathlib import Path
import json,os
data=Path(os.environ['PW_DATA_ROOT']).resolve();root=Path(os.environ['PW_ASTRA_ROOT']).resolve()
model={'key':'gpt62-astra-native','model':'gpt-6.2-astra','reasoning_effort':'high',
       'cli_backend':'codex','tracks':['vision-agent'],'provider':{'type':'builtin'}}
for bench,n,protocol in [('phyeditbench',238,'phyeditbench-typeE-image-edit-smoke-v1'),
                          ('omniphys_valid',274,'omniphys-valid-t2i-smoke-v1')]:
    inputs=data/'inputs'/bench
    ids=sorted(p.name for p in inputs.iterdir() if (p/'task_spec.json').is_file());assert len(ids)==n
    cfg={'protocol':protocol,'inputs_root':str(inputs),'runs_root':str(root/'runs'/bench),
         'case_ids':ids,'models':[model],'filesystem_policy':'case-only-v1','harness_variant':'baseline',
         'max_concurrency':4,'max_per_config':4,'max_attempts':1,'max_total_attempts':1,
         'output_token_budget':1000000,'output_token_budget_scope':'attempt'}
    (root/'configs'/(bench+'.local.json')).write_text(json.dumps(cfg,indent=2)+'\n')
PY
uv run pixelworld doctor --config "$PW_ASTRA_ROOT/configs/phyeditbench.local.json" --require-sandbox
uv run pixelworld run-case --config "$PW_ASTRA_ROOT/configs/phyeditbench.local.json" \
  --model gpt62-astra-native --track vision-agent --case phyedit_TypeE_Collision_and_Chain_120
uv run pixelworld doctor --config "$PW_ASTRA_ROOT/configs/omniphys_valid.local.json" --require-sandbox
uv run pixelworld run-case --config "$PW_ASTRA_ROOT/configs/omniphys_valid.local.json" \
  --model gpt62-astra-native --track vision-agent --case omniphys_valid_0000
```

Smoke 通过后，使用同两份 config 调用 `pixelworld matrix run`，成功 smoke 自动复用。
两组可在不同 CPU worker 上并行，前提是各 worker 都能读取同一个私有 auth 源、
原生二进制和共享输入；各自 case HOME 不能混用。

额度用原生 Codex 交互 `/status`：生成前、每批和结束后记录真实 reset window 与
剩余/使用百分比。可先启动 `"$PW_NATIVE_CODEX" -m gpt-6.2-astra` 查询状态后退出。
不要把订阅 quota 差值冒充 API token 价格；token 仍取每条 run 的原生 usage。
额度耗尽时暂停新任务、保留在途记录，reset 后续跑；不降低 High 或改模型。

打包同第 12 节，对两个 Astra config 使用现有 packager，保留全部失败、候选、
原生 rollout 和所有可获得的模型输入输出。未由服务返回的内部 reasoning 不重建。
上传到 `deliveries/astra62-images/gpt62-astra-native/<benchmark>/<zip>`，附 SHA256、
版本、quota 和 238/274 的完整覆盖清单。最终由维护方统一评分并登记网页。
