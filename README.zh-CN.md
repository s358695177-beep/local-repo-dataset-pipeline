# 本地代码仓问答数据流水线

[English](README.md) · **简体中文** · [हिन्दी](README.hi.md)

## 从这里开始

本项目是 **2025 Interview Homework D** 的交付。工具从本地 Java Git 仓库自动生成有源码依据的业务问答和设计样例，也接受新的设计需求。Kill Bill 数据包含 110 道业务题、50 道设计题，每题有英文、简体中文和印地语各一条，共 480 条记录。

先看下面的正式交付和两个样例。想亲手运行，可按顺序执行 Windows PowerShell 命令。自动生成流程无需模型权重或 API Key。

[正式交付](#formal-delivery) · [两个核心场景](#core-scenarios) · [如何复跑](#first-run-setup) · [系统设计与 Schema](docs/dataset-format.md)

<a name="formal-delivery"></a>
## 正式交付

| 材料 | 打开哪里 | 用途 |
|---|---|---|
| [正式交付](outputs/killbill-formal-release) | [业务 JSONL](outputs/killbill-formal-release/business-qa.jsonl) · [设计 JSONL](outputs/killbill-formal-release/architecture-design.jsonl) · [生成报告](outputs/killbill-formal-release/generation-report.json) · [Git 复验](outputs/killbill-formal-release/delivery-verification.json) | 发布的 LoRA 和 Astra 只用这一批训练和评测。复核了 579 处 Git 源码引用。原始训练集 384 条，测试集 96 条，来源组无交集。 |
| [逐题静态修订](outputs/killbill-reviewed-dataset) | [修订报告](outputs/killbill-reviewed-dataset/revision-report.json) · [逐题复验记录](outputs/killbill-reviewed-dataset/revision-full-review.jsonl) · [设计 JSONL](outputs/killbill-reviewed-dataset/architecture-design.jsonl) | 逐题修复 54 项问题，并复核 612 处引用。例如，迟到的不同子发票仍应计入父发票汇总，同一张子发票的重放应去重。拟议的 Java 改造尚未实施。实施后测试执行数为 0。 |
| [全量复跑对照](outputs/killbill-regeneration-reference) | [设计 JSONL](outputs/killbill-regeneration-reference/architecture-design.jsonl) · [Git 复验](outputs/killbill-regeneration-reference/delivery-verification.json) · [SHA-256 对比](outputs/killbill-regeneration-reference/evidence-migration.json) | 当前生成器独立运行两次，均复现了四份对照 JSONL 的哈希。627 处证据可直接与固定 Git 提交核对。查询可选元数据对 XML 和 JSON 顶层数组使用 `X-Lookup-Match`，对已确认的 JSON 对象使用 `lookupMeta.matchState`。 |
| [跨仓验证](outputs/spring-petclinic-validation) | [业务 JSONL](outputs/spring-petclinic-validation/business-qa.jsonl) · [设计 JSONL](outputs/spring-petclinic-validation/architecture-design.jsonl) · [生成报告](outputs/spring-petclinic-validation/generation-report.json) · [Git 复验](outputs/spring-petclinic-validation/delivery-verification.json) | 在 Spring Petclinic 提交 `6b2ad3e46f086bcafdb102314a605e837f582e1e` 上生成了 2 道业务题和 2 道设计题，验证 Spring MVC 支持。包含 12 条记录和 10 处已核验的 Git 引用。 |

[原始训练集](outputs/killbill-formal-release/dataset/train.jsonl) · [原始测试集](outputs/killbill-formal-release/dataset/test.jsonl) · [划分清单](outputs/killbill-formal-release/dataset/split-manifest.json) · [Alpaca 训练集](outputs/killbill-formal-release/dataset/train_alpaca.jsonl) · [Alpaca 测试集](outputs/killbill-formal-release/dataset/test_alpaca.jsonl) · [LLaMA-Factory 注册文件](outputs/killbill-formal-release/dataset/dataset_info.json)

原版 Qwen2.5-1.5B-Instruct、LoRA 和 Astra 在同一正式测试集上各生成 96 条答案。Codex 盲评抽取了 12 道独立题的三语版本，每组 36 份答案，共 108 份。三组均分依次为 2.50、3.14 和 3.50，满分 6 分。评审发现部分印地语设计答案截断后缺少验收条件。评分结论限于抽样。Alpaca 文件来自原样保留的正式划分，供兼容工具加载。

[训练评测运行报告](outputs/killbill-formal-release/finetuning/run-report.json) · [评分方法和结果](outputs/killbill-formal-release/finetuning/quality-evaluation.md) · [盲评分](outputs/killbill-formal-release/finetuning/quality-blind-scores.lock.jsonl) · [Base](outputs/killbill-formal-release/finetuning/base-test-answers.jsonl) · [LoRA](outputs/killbill-formal-release/finetuning/lora-test-answers.jsonl) · [Astra](outputs/killbill-formal-release/finetuning/astra-test-answers.jsonl) · [LoRA adapter](outputs/killbill-formal-release/finetuning/lora-adapter) · [Astra adapter](outputs/killbill-formal-release/finetuning/astra-converted-adapter)

原逐题修订、训练和评测报告保留当时的执行路径，供追溯使用。新运行使用下文的模块命令。

## 流程总览

```mermaid
flowchart TD
    repo(["本地仓库及固定 Git 提交"]) --> trace["解析 Java、识别入口并追踪调用<br/>(discover_flows.py)"]
    trace --> mode{"选择哪条流程？"}
    mode -->|"--auto-pilot"| select["选择题目和设计规则<br/>（automatic_question_generation.py）"]
    select --> extract["从 Git 提交读取引用行<br/>(source_evidence.py)"]
    extract --> compose["组装三语问答<br/>(compose_automatic_qa.py)"]
    compose --> validateAuto["校验并写出问答 JSONL<br/>（dataset_validation.py, run_output.py）"]
    validateAuto -->|"题量达标"| split["按来源组划分数据<br/>（split_dataset.py）"]
    split --> datasets(["训练集和测试集 JSONL"])
    mode -->|"--requirement-file"| request(["给定的需求 JSON"])
    request --> locate["定位相关源码与调用<br/>（design_source_search.py）"]
    locate --> evidence["从 Git 提交读取引用行<br/>(source_evidence.py)"]
    evidence --> design["用本地模型拟定设计方案<br/>（design_plan_content.py）"]
    design --> validateReq["校验并写出设计 JSONL<br/>（dataset_validation.py, run_output.py）"]
    validateReq --> proposal(["架构设计方案 JSONL"])
    datasets --> audit["独立运行并与 Git 原文比对<br/>(verify_release.py)"]
    proposal --> audit
```

圆角节点表示输入或产物，矩形表示执行步骤，菱形表示流程选择。

<a name="core-scenarios"></a>
## 两个核心场景

<a name="business-qa-example"></a>
### 业务问答：付款分派

在正式业务 JSONL 中找到 `repo.qa.509d700084a978c65b0b.zh-cn`。沿 `reasoning_trace` 查看 `evidence` 引用的 `PaymentResource.java`。`AUTHORIZE`、`PURCHASE` 和 `CREDIT` 各自分派到对应付款 API。不支持的交易类型走原有 HTTP 412 分支。分派完成后才组装响应。

[业务 JSONL](outputs/killbill-formal-release/business-qa.jsonl) · [源码行](https://github.com/killbill/killbill/blob/5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9/jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java#L745-L764)

<a name="external-requirement-example"></a>
### 架构设计：发票明细干跑

一次真实的本地 Qwen 运行定位到发票明细自定义字段入口和共享写入方法。方案先执行原有字段校验，再按开关分流。输入有效且 `dryRun=true` 时，拟返回 HTTP 204 且不写数据。省略开关时保留原写入和响应，无效数据沿用原错误路径。这些行为和验收条件属于设计建议。Git 复验确认的是引用的代码及位置。

[原始需求](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/input.json) · [带证据和推导的方案](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/architecture-design.jsonl) · [结构化方案](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/requirement-plan.json) · [模型运行报告](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/generation-report.json) · [Git 复验](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/delivery-verification.json)

## 如何复跑

<a name="first-run-setup"></a>
<a name="pipeline-environment"></a>
### 首次运行准备

在本项目根目录打开 **Windows PowerShell**。确认已安装 Git 和带 Windows `py` 启动器的 Python 3.14。把 `C:/repos/killbill` 替换成已有仓库路径，或者在可写的父目录下选择一个新位置。克隆、获取提交和安装依赖需要联网。保留当前窗口，后续命令会使用 `$repo`、`$commit` 和 `$flow`。

```powershell
git --version
py -3.14 -V
Get-Item -LiteralPath './requirements-flow.txt' -ErrorAction Stop
$repo = 'C:/repos/killbill'
$commit = '5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9'
if (-not (Test-Path -LiteralPath $repo)) {
    git clone --no-checkout https://github.com/killbill/killbill.git $repo
    if ($LASTEXITCODE -ne 0) { throw 'Kill Bill clone failed' }
}
$sourceOrigin = git -C $repo config --get remote.origin.url
if ($LASTEXITCODE -ne 0 -or $sourceOrigin -cne 'https://github.com/killbill/killbill.git') {
    throw 'Set $repo to the Kill Bill checkout with the expected origin'
}
git -C $repo cat-file -e "$commit^{commit}" 2>$null
if ($LASTEXITCODE -ne 0) {
    git -C $repo fetch origin
    if ($LASTEXITCODE -ne 0) { throw 'Kill Bill fetch failed' }
    git -C $repo cat-file -e "$commit^{commit}"
    if ($LASTEXITCODE -ne 0) { throw 'Pinned Kill Bill commit is missing' }
}
py -3.14 -m venv .flow-venv
if ($LASTEXITCODE -ne 0) { throw 'Could not create .flow-venv' }
$flow = '.\.flow-venv\Scripts\python.exe'
$env:PYTHONPATH = (Join-Path (Get-Location) 'src')
& $flow -m pip install -r requirements-flow.txt
if ($LASTEXITCODE -ne 0) { throw 'Pipeline dependencies failed to install' }
```

### 复验交付并生成小样例

第一条命令只读复验随附的正式批次。第二条命令生成 2 道题、6 条记录，两份文件各 3 条。打开 `Run directory:` 后打印的新时间戳目录，查看 `business-qa.jsonl`、`architecture-design.jsonl` 和 `generation-report.json`。

可以用终端打印的本次路径复验小样例，再执行划分。Petclinic 使用相同模块入口。

```powershell
$formal = 'outputs/killbill-formal-release'
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir $formal
if ($LASTEXITCODE -ne 0) { throw 'Formal release verification failed' }
& $flow -B -m data_pipeline.generate_dataset --repo $repo --commit $commit --auto-pilot 1 1
if ($LASTEXITCODE -ne 0) { throw 'Quick generation failed' }
$sampleRun = Read-Host 'Paste the new sample path from Run directory:'
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir $sampleRun
& $flow -B -m data_pipeline.split_dataset --run-dir $sampleRun
```

<a name="regenerate-the-full-kill-bill-dataset"></a>
### 复跑 Kill Bill 全量数据

先在当前 PowerShell 会话完成上面的准备。全量运行产出 160 道题、480 条记录。按提示粘贴刚打印的运行路径，复验新产物，并将四份 JSONL 与随附对照比较。预期复核 627 处 Git 源码引用，训练 384 条、测试 96 条，四项均为 `Match = True`。生成报告列出了覆盖的模块、入口类型和规则。

```powershell
$reference = 'outputs/killbill-regeneration-reference'
& $flow -B -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw 'Python regression failed' }
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir $reference
if ($LASTEXITCODE -ne 0) { throw 'Reference release verification failed' }
& $flow -B -m data_pipeline.generate_dataset --repo $repo --commit $commit --auto-pilot 110 50
if ($LASTEXITCODE -ne 0) { throw 'Generation failed. See generation-report.json.' }
$run = Read-Host 'Paste only the path after Run directory:'
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir $run
if ($LASTEXITCODE -ne 0) { throw 'New run verification failed' }
foreach ($file in 'business-qa.jsonl','architecture-design.jsonl','dataset/train.jsonl','dataset/test.jsonl') {
    $actual = (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $run $file)).Hash
    $expected = (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $reference $file)).Hash
    [pscustomobject]@{ File = $file; Match = ($actual -eq $expected); Actual = $actual; Expected = $expected }
}
```

### 题库查询和 Alpaca 导出

复用上面已定义的变量。订阅问题应命中随附题库，新的 `generation-report.json` 中显示 `question_route=corpus_hit`。导出命令核验已有划分，只重写三个 Alpaca 文件。导出保留原行顺序，并将题目放入 `instruction`、序列化的源码证据放入 `input`、完整结构化答案放入 `output`。每种语言有 128 条训练数据和 32 条测试数据。在 LLaMA-Factory 中，把 `dataset_dir` 设成正式 `dataset/` 目录，训练选 `killbill_train`，评测选 `killbill_test`。格式见官方说明。

[Qwen](https://qwen15.readthedocs.io/en/stable/training/llama_factory.html) · [LLaMA-Factory](https://github.com/hiyouga/LlamaFactory/blob/main/data/README.md)

已逐条核对导出的 JSONL 与注册配置。本机没有 LLaMA-Factory 环境，未执行框架预处理。

[题库命中实测](outputs/killbill-formal-release/examples/uncancel-question/question-answer.jsonl) · [Git 复验](outputs/killbill-formal-release/examples/uncancel-question/delivery-verification.json)

```powershell
& $flow -B -m data_pipeline.generate_dataset --repo $repo --commit $commit --question-file docs/questions/uncancel-paraphrase.json
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir (Join-Path $formal 'examples/uncancel-question')
& $flow -B -m data_pipeline.split_dataset --run-dir $formal --export-alpaca-only
```

### 复验其他对照批次

使用同一 PowerShell 环境。将 Petclinic 路径改为本机路径，仓库的 `origin` 须为 `https://github.com/spring-projects/spring-petclinic.git`。复验命令只读检查逐题修订批次和跨仓样例。三个 Kill Bill 批次共用一份调用图。复验器直接从固定 Git 提交读取所引用的行。 请将四个交付目录一同保留在 `outputs/` 下。

最后一条命令重新生成 Petclinic 样例。

```powershell
$revision = 'outputs/killbill-reviewed-dataset'
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir $revision

$petclinic = 'C:/repos/spring-petclinic'
$petclinicCommit = '6b2ad3e46f086bcafdb102314a605e837f582e1e'
if (-not (Test-Path -LiteralPath $petclinic)) {
    git clone --no-checkout https://github.com/spring-projects/spring-petclinic.git $petclinic
    if ($LASTEXITCODE -ne 0) { throw 'Spring Petclinic clone failed' }
}
git -C $petclinic cat-file -e "$petclinicCommit^{commit}" 2>$null
if ($LASTEXITCODE -ne 0) {
    git -C $petclinic fetch origin
    if ($LASTEXITCODE -ne 0) { throw 'Spring Petclinic fetch failed' }
}
& $flow -B -m data_pipeline.verify_release --repo $petclinic --run-dir outputs/spring-petclinic-validation
& $flow -B -m data_pipeline.generate_dataset --repo $petclinic --commit $petclinicCommit --auto-pilot 2 2
```

如需重做逐题静态修订，使用审查用例文件。程序会写入新的时间戳批次。

```powershell
& $flow -B -m data_pipeline.revise_dataset --repo $repo --run-dir $formal --review-cases docs/data-quality-revision-cases.json
```

<a name="local-model-and-adapter-setup"></a>
### 可选：本地模型和适配器

如果只想看现有结果或运行离线规则生成，到此即可。若要生成新需求的设计或演示适配器，还需要 Python 3.12 和兼容的 PyTorch 环境。下面复现 Windows CUDA 12.8 环境。兼容的 PyTorch 也可以用 CPU 推理。Astra 训练需要支持 BF16 的 CUDA GPU。若已下载固定模型，请把 `$model` 指向本地目录。

```powershell
py -3.12 -m venv .train-venv
$train = '.\.train-venv\Scripts\python.exe'
& $train -m pip install torch==2.9.1+cu128 --index-url https://download.pytorch.org/whl/cu128
& $train -m pip install -r requirements-train.txt
$model = Join-Path (Split-Path (Get-Location).Path -Parent) 'models/Qwen2.5-1.5B-Instruct'
if (-not (Test-Path -LiteralPath (Join-Path $model 'model.safetensors'))) {
    .\.train-venv\Scripts\hf.exe download Qwen/Qwen2.5-1.5B-Instruct --revision 989aa7980e4cf806f80c7fef2b1adb7bc71aa306 --local-dir $model --include '*.json' '*.safetensors' 'merges.txt'
    if ($LASTEXITCODE -ne 0) { throw 'Base model download failed' }
}
$expected = 'dd924a11b4c220f385b51ffa522daea7c9f3d850e31b162bb5661df483c6d3ee'
if ((Get-FileHash -Algorithm SHA256 (Join-Path $model 'model.safetensors')).Hash -ne $expected) {
    throw 'Base model weight hash mismatch'
}
$env:REQUIREMENT_MODEL_DIR = $model
```

完成两套环境准备后运行 `dryRun` 示例，到新运行目录查看 `architecture-design.jsonl` 和 `generation-report.json`。后一段先核对正式 Astra 权重哈希，再用显式路径生成一条样例，期间不训练。原模型路径不变时，批次改名后仍可匹配随附适配器。基础模型路径若与训练报告不同，请用显式路径演示。CLI 查题未命中又没有匹配适配器时，可能启动训练。

使用同一 Git 仓库可独立复验随附的需求样例。

```powershell
$inputFile = Join-Path $formal 'examples/invoice-item-field-dry-run/input.json'
& $flow -B -m data_pipeline.generate_dataset --repo $repo --commit $commit --requirement-file $inputFile
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir (Join-Path $formal 'examples/invoice-item-field-dry-run')
```

```powershell
$finetuning = Join-Path $formal 'finetuning'
$adapter = Join-Path $finetuning 'astra-converted-adapter'
$report = Get-Content -Encoding UTF8 -Raw (Join-Path $finetuning 'run-report.json') | ConvertFrom-Json
if ((Get-FileHash -Algorithm SHA256 (Join-Path $adapter 'adapter_model.safetensors')).Hash -ne $report.training.astra.adapter_sha256) {
    throw 'Astra weight hash mismatch'
}
'{"messages":[{"role":"user","content":"Summarize the role of a billing subscription."}],"max_new_tokens":32}' |
    & $train -B finetuning/local_model_backend.py $model $adapter
```

如需另行复跑原 LoRA 和 Astra 训练，使用原始 JSONL 和 smoke 报告中保留的校准样本清单。请写入新目录，保留已发布的权重和评测。

```powershell
$trainingRun = Join-Path 'outputs' ('training-' + (Get-Date -Format 'yyyyMMdd-HHmmss-ffffff'))
& $train -B finetuning/train_and_evaluate.py --model-dir $model --dataset-dir (Join-Path $formal 'dataset') --smoke-report (Join-Path $formal 'finetuning-smoke/smoke-report.json') --output-dir $trainingRun
```

Tkinter 桌面工具的启动和工作区操作见桌面说明。题库查询在本地完成。首次下载模型使用模拟测试，已有适配器推理和训练后重试在 Windows 实测过。本次交付含 Python 源码。 [桌面使用说明](docs/windows-desktop.zh-CN.md)
