# 本地代码仓问答数据流水线

[English](README.md) · **简体中文** · [हिन्दी](README.hi.md)

<a name="从这里开始"></a>
本项目把本地 Java Git 仓库转成有源码依据的业务问答和架构设计记录，也能根据给定需求拟定设计方案。**2025 Interview Homework D** 的交付使用 Kill Bill，共 160 道题，每道题各有英文、简体中文和印地语记录。

[场景与示例](#core-scenarios) · [交付文件](#formal-delivery) · [快速开始](#first-run-setup)

## 1. 目标仓库

[Kill Bill](https://github.com/killbill/killbill) 是开源 Java 计费和付款平台。本次分析业务入口及源码中可追踪的 Java 调用，覆盖付款、发票、账户、订阅、服务包和产品目录等操作。程序从[固定提交](https://github.com/killbill/killbill/tree/5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9) `5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9` 读取源码，分析过程对本地源码仓库只读。

<a name="core-scenarios"></a>
<a name="两个核心场景"></a>
## 2. 支持的场景

<a name="business-qa-example"></a>
### 业务问答：付款分派

**问题。** `PaymentResource.createComboPayment` 怎样处理不同交易类型？

**答案。** `AUTHORIZE`、`PURCHASE` 和 `CREDIT` 分别调用 `paymentApi` 上的 `createAuthorizationWithPaymentControl`、`createPurchaseWithPaymentControl` 和 `createCreditWithPaymentControl`。不支持的类型返回 HTTP 412。对于这三种支持的类型，方法在调用付款 API 后组装付款响应。

**证据。** 在业务 JSONL 中找到题目 `repo.qa.509d700084a978c65b0b`。沿 `reasoning_trace` 查看引用的 `evidence` 和 `PaymentResource.java` 第 745–764 行。[业务 JSONL](outputs/killbill-formal-release/business-qa.jsonl) · [固定提交源码](https://github.com/killbill/killbill/blob/5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9/jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java#L745-L764)

<a name="external-requirement-example"></a>
<a name="架构设计发票明细干跑"></a>
### 架构设计：发票明细自定义字段干跑

**需求。** 发票明细自定义字段更新支持 `dryRun=true`，让调用方能校验输入而不写入数据。

**方案与验收。** 先执行原有字段校验，再按开关分支。输入有效且 `dryRun=true` 时返回 HTTP 204，不写入数据。省略开关时保留原有写入和响应。输入无效时继续走原有错误路径。这份方案由本地 Qwen 模型实跑生成，引用已通过独立 Git 复验。验收条件描述的是拟议行为，仍待人工评审。Java 改动尚未实施，也未执行实施后的测试。

**证据。** `InvoiceItemResource.java` 第 144–158 行是入口，`JaxRsResourceBase.java` 第 277–289 行显示校验、持久化和现有响应。设计 JSONL 用 `design_trace` 把这些引文与决策关联起来。[需求输入](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/input.json) · [设计与推导](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/architecture-design.jsonl) · [结构化方案](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/requirement-plan.json) · [模型运行报告](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/generation-report.json) · [Git 复验](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/delivery-verification.json)

## 3. 核心设计原则

1. **用调用图定位相关代码。** 用 Tree-sitter 解析完整 Java 文件，识别入口、追踪可解析的调用，并保留无法继续追踪的位置，明确证据能支持到哪里。
2. **用固定 Git 提交复核引文。** 按仓库相对路径和起止行号读取原文（含首尾两行），校验记录结构与证据引用，再独立运行复验器，把引用内容与 Git 原文比对。
3. **按来源组划分。** 用 `group_id` 确保共用底层业务操作和证据的题目及其所有语言版本，一起进入训练集或测试集。

<a name="流程总览"></a>
## 4. 端到端流程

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

圆角节点表示输入和输出，矩形表示处理步骤，菱形表示流程选择。

## 5. 文档导览

| 文档 | 用途 |
| --- | --- |
| [系统设计与数据格式](docs/dataset-format.md) | 程序内部流程、记录字段、业务推导、设计决策和覆盖范围。 |
| [JSON Schema](schemas/record.schema.json) | 用于校验两类记录的机器可读规则。 |
| [Windows 桌面指南](docs/windows-desktop.zh-CN.md) | Tkinter 启动方式、工作区、本地题库查询和可选模型配置。 |

## 6. 流程步骤

| 步骤 | 脚本或模块入口 | 用途 |
| --- | --- | --- |
| 1 | [`python -m source_analysis.discover_flows`](src/source_analysis/discover_flows.py) | 识别 Java 业务入口并构建调用图。生成器会在内部调用这一步。 |
| 2 | [`python -m data_pipeline.generate_dataset`](src/data_pipeline/generate_dataset.py) `--auto-pilot` | 选择业务题与设计题，组装三语版本并校验记录，达到请求的题量后再划分数据。自动流程无需模型或 API Key。 |
| 3 | [`python -m data_pipeline.generate_dataset`](src/data_pipeline/generate_dataset.py) `--requirement-file` | 定位相关代码，用本地模型生成设计与推导。 |
| 4 | [`python -m data_pipeline.generate_dataset`](src/data_pipeline/generate_dataset.py) `--question-file` | 在同一仓库和提交的题库中查询答案。未命中时需要本地模型和匹配的 Astra 适配器。CLI 可用匹配且通过验证的训练集训练适配器。 |
| 5 | [`python -m data_pipeline.verify_release`](src/data_pipeline/verify_release.py) | 按固定源码复验随附交付或新运行结果，如有划分也一并核对。 |
| 6 | [`python -m data_pipeline.split_dataset`](src/data_pipeline/split_dataset.py) | 划分已有数据，或仅重新导出 Alpaca 文件。 |

<a name="formal-delivery"></a>
<a name="正式交付"></a>
## 7. 交付产物

| 产物 | 打开哪里 | 用途 |
| --- | --- | --- |
| [正式交付](outputs/killbill-formal-release) | [业务 JSONL](outputs/killbill-formal-release/business-qa.jsonl) · [设计 JSONL](outputs/killbill-formal-release/architecture-design.jsonl) · [生成报告](outputs/killbill-formal-release/generation-report.json) · [Git 复验](outputs/killbill-formal-release/delivery-verification.json) | 用于正式训练和评测。110 道业务题、50 道设计题，共 480 条记录，复验了 579 处 Git 源码引文。 |
| 正式训练集与测试集 | [原始训练集](outputs/killbill-formal-release/dataset/train.jsonl) · [原始测试集](outputs/killbill-formal-release/dataset/test.jsonl) · [划分清单](outputs/killbill-formal-release/dataset/split-manifest.json) | 训练集 384 条，测试集 96 条，来源组互不重叠。 |
| Alpaca 兼容导出 | [Alpaca 训练集](outputs/killbill-formal-release/dataset/train_alpaca.jsonl) · [Alpaca 测试集](outputs/killbill-formal-release/dataset/test_alpaca.jsonl) · [LLaMA-Factory 注册配置](outputs/killbill-formal-release/dataset/dataset_info.json) | 从原始划分导出的兼容文件。正式训练使用原始 JSONL。 |
| [逐题静态修订](outputs/killbill-reviewed-dataset) | [修订报告](outputs/killbill-reviewed-dataset/revision-report.json) · [全量静态评审](outputs/killbill-reviewed-dataset/revision-full-review.jsonl) · [业务 JSONL](outputs/killbill-reviewed-dataset/business-qa.jsonl) · [设计 JSONL](outputs/killbill-reviewed-dataset/architecture-design.jsonl) · [生成报告](outputs/killbill-reviewed-dataset/generation-report.json) · [Git 复验](outputs/killbill-reviewed-dataset/delivery-verification.json) | 54 道定向复查题中的问题已解决，复验 612 处 Git 源码引文。拟议改动实施后的测试实际执行 0 项。 |
| [全量复跑对照](outputs/killbill-regeneration-reference) | [哈希对比](outputs/killbill-regeneration-reference/evidence-migration.json) · [业务 JSONL](outputs/killbill-regeneration-reference/business-qa.jsonl) · [设计 JSONL](outputs/killbill-regeneration-reference/architecture-design.jsonl) · [生成报告](outputs/killbill-regeneration-reference/generation-report.json) · [Git 复验](outputs/killbill-regeneration-reference/delivery-verification.json) | 复验 627 处 Git 源码引文。报告记录的两次运行中，四份 JSONL 的 SHA-256 全部一致。 |
| [Spring Petclinic 跨仓验证](outputs/spring-petclinic-validation) | [业务 JSONL](outputs/spring-petclinic-validation/business-qa.jsonl) · [设计 JSONL](outputs/spring-petclinic-validation/architecture-design.jsonl) · [生成报告](outputs/spring-petclinic-validation/generation-report.json) · [Git 复验](outputs/spring-petclinic-validation/delivery-verification.json) | 在提交 `6b2ad3e46f086bcafdb102314a605e837f582e1e` 上验证 Spring MVC，生成 2 道业务题和 2 道设计题，共 12 条记录，复验了 10 处 Git 源码引文。 |

<a name="如何复跑"></a>
## 8. 如何运行

<a name="first-run-setup"></a>
<a name="pipeline-environment"></a>
<a name="首次运行准备"></a>
### 环境准备

在项目根目录打开 **Windows PowerShell**。准备 Git 和带 Windows `py` 启动器的 Python 3.14。把 `$repo` 设为本地 Kill Bill 仓库，或者填写已有可写父目录下的新路径。克隆、拉取和安装依赖需要联网。准备命令会检查 `origin` 是否为 `https://github.com/killbill/killbill.git`，并确认固定提交可用。后续命令继续使用这个会话。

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

<a name="复验交付并生成小样例"></a>
### 复验正式交付

这条命令只读。预期复验 160 道题、480 条记录和 579 处 Git 源码引文，训练集和测试集没有重叠的来源组。

```powershell
$formal = 'outputs/killbill-formal-release'
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir $formal
if ($LASTEXITCODE -ne 0) { throw 'Formal release verification failed' }
```

### 生成最小样例

预期生成 2 道题、6 条记录，业务题和设计题各一道，每道有三个语言版本。终端会在 `Run directory:` 后打印本次的时间戳目录。打开其中的 `business-qa.jsonl`、`architecture-design.jsonl` 和 `generation-report.json`。

```powershell
& $flow -B -m data_pipeline.generate_dataset --repo $repo --commit $commit --auto-pilot 1 1
if ($LASTEXITCODE -ne 0) { throw 'Quick generation failed' }
```

<a name="regenerate-the-full-kill-bill-dataset"></a>
<a name="复跑-kill-bill-全量数据"></a>
<details>
<summary>Kill Bill 全量复跑和哈希对比</summary>

先完成[环境准备](#first-run-setup)。预期全量生成的题量、记录数以及训练集和测试集的大小与正式批次相同。按提示粘贴本次新目录，把其中四份 JSONL 与随附的全量复跑对照比较。使用报告记录的对照配置时，预期复验 627 处引文，四项都显示 `Match = True`。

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

</details>

<a name="题库查询和-alpaca-导出"></a>
<details>
<summary>题库查询和 Alpaca 导出</summary>

先完成[环境准备](#first-run-setup)。撤销订阅取消的问题应直接命中题库，无需模型。新目录的 `generation-report.json` 中，`question_route` 应为 `corpus_hit`。下一条命令复验随附示例。仅导出模式校验现有划分并更新两份 Alpaca JSONL 和 `dataset_info.json`，保持原始划分和行序，将问题、序列化证据和序列化结构化答案分别写入 `instruction`、`input` 和 `output`。

```powershell
$formal = 'outputs/killbill-formal-release'
& $flow -B -m data_pipeline.generate_dataset --repo $repo --commit $commit --question-file docs/questions/uncancel-paraphrase.json
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir (Join-Path $formal 'examples/uncancel-question')
& $flow -B -m data_pipeline.split_dataset --run-dir $formal --export-alpaca-only
```

在 LLaMA-Factory 中将 `dataset_dir` 指向正式批次的 `dataset/`，选择 `killbill_train` 和 `killbill_test`。每种语言有 128 条训练记录和 32 条测试记录。JSONL 逐行及注册配置已在本地核验，尚未运行 LLaMA-Factory 预处理。[Qwen 格式](https://qwen15.readthedocs.io/en/stable/training/llama_factory.html) · [LLaMA-Factory 格式](https://github.com/hiyouga/LlamaFactory/blob/main/data/README.md) · [题库命中实跑](outputs/killbill-formal-release/examples/uncancel-question/question-answer.jsonl) · [Git 复验](outputs/killbill-formal-release/examples/uncancel-question/delivery-verification.json)

</details>

<a name="复验其他对照批次"></a>
<details>
<summary>复验静态修订和 Spring Petclinic</summary>

先完成[环境准备](#first-run-setup)。将 `$petclinic` 设为 `origin` 是 `https://github.com/spring-projects/spring-petclinic.git` 的本地仓库，或填写已有可写父目录下的新路径。复验器使用各批次对应的固定提交。请把四个交付目录保留在 `outputs/` 下，以便找到共用文件。最后一条命令重新生成 Petclinic 小样例。

```powershell
$revision = 'outputs/killbill-reviewed-dataset'
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir $revision

$petclinic = 'C:/repos/spring-petclinic'
$petclinicCommit = '6b2ad3e46f086bcafdb102314a605e837f582e1e'
if (-not (Test-Path -LiteralPath $petclinic)) {
    git clone --no-checkout https://github.com/spring-projects/spring-petclinic.git $petclinic
    if ($LASTEXITCODE -ne 0) { throw 'Spring Petclinic clone failed' }
}
$petclinicOrigin = git -C $petclinic config --get remote.origin.url
if ($LASTEXITCODE -ne 0 -or $petclinicOrigin -cne 'https://github.com/spring-projects/spring-petclinic.git') {
    throw 'Set $petclinic to the Spring Petclinic checkout with the expected origin'
}
git -C $petclinic cat-file -e "$petclinicCommit^{commit}" 2>$null
if ($LASTEXITCODE -ne 0) {
    git -C $petclinic fetch origin
    if ($LASTEXITCODE -ne 0) { throw 'Spring Petclinic fetch failed' }
    git -C $petclinic cat-file -e "$petclinicCommit^{commit}"
    if ($LASTEXITCODE -ne 0) { throw 'Pinned Spring Petclinic commit is missing' }
}
& $flow -B -m data_pipeline.verify_release --repo $petclinic --run-dir outputs/spring-petclinic-validation
& $flow -B -m data_pipeline.generate_dataset --repo $petclinic --commit $petclinicCommit --auto-pilot 2 2
```

下面的命令对正式批次应用同一份评审用例，写出独立的时间戳修订目录。

```powershell
$formal = 'outputs/killbill-formal-release'
& $flow -B -m data_pipeline.revise_dataset --repo $repo --run-dir $formal --review-cases docs/data-quality-revision-cases.json
```

</details>

<a name="local-model-and-adapter-setup"></a>
<a name="可选本地模型和适配器"></a>
## 9. 可选微调与评测

正式划分用于在本地对 **Qwen2.5-1.5B-Instruct** 做 LoRA 和 Astra 微调。原版和两种适配器各在完整测试集生成 96 份答案。Codex 抽取 12 道独立题（业务和设计各 6 道）进行三语盲评，每组 36 份答案，共 108 份。样本均分按原版、LoRA、Astra 顺序为 2.50、3.14、3.50，满分 6 分。部分印地语设计答案截断后缺少验收条件。

[训练与评测报告](outputs/killbill-formal-release/finetuning/run-report.json) · [盲评方法和结果](outputs/killbill-formal-release/finetuning/quality-evaluation.md) · [盲评分数](outputs/killbill-formal-release/finetuning/quality-blind-scores.lock.jsonl) · [原版答案](outputs/killbill-formal-release/finetuning/base-test-answers.jsonl) · [LoRA 答案](outputs/killbill-formal-release/finetuning/lora-test-answers.jsonl) · [Astra 答案](outputs/killbill-formal-release/finetuning/astra-test-answers.jsonl) · [LoRA 适配器](outputs/killbill-formal-release/finetuning/lora-adapter) · [Astra 适配器](outputs/killbill-formal-release/finetuning/astra-converted-adapter)

<details>
<summary>模型准备、本地设计与推理演示、训练</summary>

先完成[数据流水线的环境准备](#first-run-setup)，再用带 Windows `py` 启动器的 Python 3.12 安装独立的模型环境。安装依赖或下载权重需要联网。下面的命令使用已记录的 Windows CUDA 12.8 配置。推理也可使用兼容的 CPU 版 PyTorch。Astra 训练需要支持 BF16 的 CUDA GPU。如果已经下载基础模型，把 `$model` 改成现有权重的目录。

```powershell
py -3.12 -m venv .train-venv
if ($LASTEXITCODE -ne 0) { throw 'Could not create .train-venv' }
$train = '.\.train-venv\Scripts\python.exe'
& $train -m pip install torch==2.9.1+cu128 --index-url https://download.pytorch.org/whl/cu128
if ($LASTEXITCODE -ne 0) { throw 'PyTorch installation failed' }
& $train -m pip install -r requirements-train.txt
if ($LASTEXITCODE -ne 0) { throw 'Model dependencies failed to install' }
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

用本地模型处理随附的 `dryRun` 输入，打开新生成的设计和运行报告。按提示粘贴新目录，复验其 Git 引文。

```powershell
$formal = 'outputs/killbill-formal-release'
$inputFile = Join-Path $formal 'examples/invoice-item-field-dry-run/input.json'
& $flow -B -m data_pipeline.generate_dataset --repo $repo --commit $commit --requirement-file $inputFile
if ($LASTEXITCODE -ne 0) { throw 'Design generation failed. See generation-report.json.' }
$designRun = Read-Host 'Paste only the path after Run directory:'
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir $designRun
```

显式路径演示先核对随附 Astra 权重的哈希，再运行推理。如果基础模型路径与训练记录不同，自动匹配会受影响，可使用这条显式路径命令。CLI 在题库未命中、找不到可复用适配器时，只有本地模型、它的 Python 环境和匹配且通过验证的训练集都可用，才会启动训练。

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

下面的命令使用原始 JSONL 和保留的校准样本清单，把新权重和评测文件写到独立目录。

```powershell
$trainingRun = Join-Path 'outputs' ('training-' + (Get-Date -Format 'yyyyMMdd-HHmmss-ffffff'))
& $train -B finetuning/train_and_evaluate.py --model-dir $model --dataset-dir (Join-Path $formal 'dataset') --smoke-report (Join-Path $formal 'finetuning-smoke/smoke-report.json') --output-dir $trainingRun
```

</details>
