# 本地代码仓问答数据流水线

[English](README.md) · **简体中文** · [हिन्दी](README.hi.md)

<a name="从这里开始"></a>
本项目把本地 Java Git 仓库转成有源码依据的业务问答和架构设计记录，也能根据给定需求拟定设计方案。**2025 Interview Homework D** 的交付使用 Kill Bill，共 160 道题，每道题各有英文、简体中文和印地语记录。

[支持的场景](#core-scenarios) · [交付文件](#formal-delivery) · [快速开始](#first-run-setup)

## 1. 目标仓库

[Kill Bill](https://github.com/killbill/killbill) 是开源 Java 计费和付款平台。本次分析业务入口及源码中可追踪的 Java 调用，覆盖付款、发票、账户、订阅、服务包和产品目录等操作。程序从[固定提交](https://github.com/killbill/killbill/tree/5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9) `5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9` 读取源码，分析过程对本地源码仓库只读。

<a name="core-scenarios"></a>
<a name="两个核心场景"></a>
## 2. 支持的场景（与作业要求对齐）

### 场景 1：根据代码仓自动生成业务问答

**生成依据**

- 从本地代码仓识别业务流程和规则。
- 依据这些流程和规则，自动生成关于现有行为的问答。

**产物包含**

- 指定 Git 提交中的原始代码片段、文件路径和行号。
- 结构化追踪，说明答案依据了哪些代码和业务规则。

---

### 场景 2：根据给定需求生成架构设计方案

**生成依据**

- 从用户给出的新需求出发，查找相关源码。
- 结合代码仓现有的架构分层、业务规则和执行流程拟定方案。

**产物包含**

- 设计方案及相关代码片段。
- 结构化设计追踪，说明现有实现如何影响设计决策，并给出可验证的验收条件。

## 3. 核心设计原则

1. **用调用图定位相关代码。** 用 Tree-sitter 解析完整 Java 文件，识别入口、追踪可解析的调用，并保留无法继续追踪的位置，明确证据能支持到哪里。
2. **用固定 Git 提交复核引文。** 按仓库相对路径和起止行号读取原文（含首尾两行），校验记录结构与证据引用，再独立运行复验器，把引用内容与 Git 原文比对。
3. **按来源组划分。** 用 `group_id` 确保共用底层业务操作和证据的题目及其所有语言版本，一起进入训练集或测试集。

<a name="流程总览"></a>
## 4. 端到端流程

```
读取本地代码仓指定 Git 提交的 Java 源码
↓
解析 Java，索引类、方法和调用位置
↓
解析调用目标，构建调用图
↓
追踪业务入口的调用，从指定提交取证
↓
依据业务流程和证据生成业务与设计问答
↓
校验三语记录与引文，写出原始问答和生成报告
↓
按来源组划分训练／测试集，导出划分及 Alpaca
↓
（可选）微调小模型，生成并评估测试集答案
```

## 5. 文档导览

| 文档 | 用途 |
| --- | --- |
| [系统设计与数据格式](docs/dataset-format.md) | 程序内部流程、记录字段、业务推导、设计决策和覆盖范围。 |
| [JSON Schema](schemas/record.schema.json) | 用于校验两类记录的机器可读规则。 |
| [Windows 桌面指南](docs/windows-desktop.zh-CN.md) | Tkinter 启动方式、工作区、本地题库查询和可选模型配置。 |

## 6. 流程步骤

- **自动批量出题。** 按规则生成（3-1）、校验（4-1）、写出（1-2），达到目标题量后划分数据（4-2）。
- **按需求设计。** 先定位相关源码（2-4），再生成方案（3-5、3-6）。
- **题库查答。** 按当前仓库和提交查询（3-7）。命中并核验后直接返回，跳过调用图构建（2-2）。未命中时先准备匹配的 Astra 适配器（5-4），再分析源码（2）并做本地推理（3-8）。

<table>
  <thead>
    <tr>
      <th width="245" scope="col">步⁠骤</th>
      <th scope="col">Python 包或文件</th>
      <th scope="col">用途</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>1 入口与任务分派</strong></td>
      <td><code>src/data_pipeline/</code></td>
      <td>接收输入、分派任务，并管理每次运行的目录和输出文件。</td>
    </tr>
    <tr>
      <td>1-1</td>
      <td><code>src/data_pipeline/generate_dataset.py</code></td>
      <td>读取输入并分派到选定的流程。</td>
    </tr>
    <tr>
      <td>1-2</td>
      <td><code>src/data_pipeline/run_output.py</code></td>
      <td>创建带时间戳的运行目录，处理输出路径，写出记录和生成报告。</td>
    </tr>
    <tr>
      <td><strong>2 分析代码仓</strong></td>
      <td><code>src/source_analysis/</code></td>
      <td>读取固定提交，构建 Java 调用图，定位源码证据。</td>
    </tr>
    <tr>
      <td>2-1</td>
      <td><code>src/source_analysis/git_source.py</code></td>
      <td>识别仓库，读取 Git 中保存的文件原始字节。</td>
    </tr>
    <tr>
      <td>2-2</td>
      <td><code>src/source_analysis/discover_flows.py</code></td>
      <td>解析 Java，索引类和方法，解析调用目标，从业务入口追踪可达代码。</td>
    </tr>
    <tr>
      <td>2-3</td>
      <td><code>src/source_analysis/source_evidence.py</code></td>
      <td>按文件和行号从固定提交提取源码，比对引文与 Git 原文。</td>
    </tr>
    <tr>
      <td>2-4</td>
      <td><code>src/source_analysis/design_source_search.py</code></td>
      <td>按相关程度查找入口并追踪调用，为需求或问题定位实现证据。</td>
    </tr>
    <tr>
      <td><strong>3 生成问答与设计方案</strong></td>
      <td><code>src/qa_generation/</code><br><code>src/model_runtime/</code><br><code>finetuning/</code></td>
      <td>按规则批量出题，根据给定需求拟定设计，从题库查答，并在需要时使用本地推理。</td>
    </tr>
    <tr>
      <td>3-1</td>
      <td><code>src/qa_generation/automatic_question_generation.py</code></td>
      <td>从调用图筛选业务流程和设计案例，去重后按规则组装记录。自动批量出题无需调用本地模型。</td>
    </tr>
    <tr>
      <td>3-2</td>
      <td><code>src/qa_generation/lookup_response.py</code></td>
      <td>识别 Java 查询响应的状态码、媒体类型和响应体结构，为可选元数据设计规则提供依据。</td>
    </tr>
    <tr>
      <td>3-3</td>
      <td><code>src/qa_generation/design_rules.py</code></td>
      <td>根据源码流程中的操作和条件推断设计方案的机制和适用范围。</td>
    </tr>
    <tr>
      <td>3-4</td>
      <td><code>src/qa_generation/compose_automatic_qa.py</code></td>
      <td>用同一组有源码支持的事实、规则和证据，组装三语业务答案和设计方案。</td>
    </tr>
    <tr>
      <td>3-5</td>
      <td><code>src/qa_generation/requirement_design.py</code></td>
      <td>读取需求，调用 2-4 定位相关源码，再把证据交给 3-6 生成设计。需要推理时，通过 3-8 调用 3-9。</td>
    </tr>
    <tr>
      <td>3-6</td>
      <td><code>src/qa_generation/design_plan_content.py</code></td>
      <td>生成并校验一份共用的设计方案，再按请求的语言写出方案及源码引用。</td>
    </tr>
    <tr>
      <td>3-7</td>
      <td><code>src/qa_generation/question_answer.py</code></td>
      <td>在当前仓库和 Git 提交对应的题库中查答，并核验匹配答案的源码证据。命中时由 1-1 返回已有答案，跳过调用图构建（2-2）。未命中时，1-1 先通过 5-4 准备适配器，再完成源码分析（2），然后由本步骤通过 3-8 生成回答。</td>
    </tr>
    <tr>
      <td>3-8</td>
      <td><code>src/model_runtime/local_model_client.py</code></td>
      <td>启动 3-9 本地子进程，按行用 JSON 发送模型请求和接收结果。</td>
    </tr>
    <tr>
      <td>3-9</td>
      <td><code>finetuning/local_model_backend.py</code></td>
      <td>加载本地基础模型以及传入的 Astra 适配器，执行推理并返回生成文本。</td>
    </tr>
    <tr>
      <td><strong>4 数据交付</strong></td>
      <td><code>src/data_pipeline/</code></td>
      <td>负责数据校验、划分、导出、复验和修订，复用 1-2 写出运行产物。</td>
    </tr>
    <tr>
      <td>4-1</td>
      <td><code>src/data_pipeline/dataset_validation.py</code></td>
      <td>校验记录 Schema、源码证据引用和各语言版本之间的一致性。</td>
    </tr>
    <tr>
      <td>4-2</td>
      <td><code>src/data_pipeline/split_dataset.py</code></td>
      <td>确保同一来源组只进入一侧，写出训练集和测试集 JSONL、划分清单以及 Alpaca 文件。</td>
    </tr>
    <tr>
      <td>4-3</td>
      <td><code>src/data_pipeline/release_layout.py</code></td>
      <td>交付目录移动后，仍能找到历史批次标识和共用文件。</td>
    </tr>
    <tr>
      <td>4-4</td>
      <td><code>src/data_pipeline/verify_release.py</code></td>
      <td>提供独立复验入口，用固定源码复核记录和证据，如有划分则一并核对。</td>
    </tr>
    <tr>
      <td>4-5</td>
      <td><code>src/data_pipeline/revise_dataset.py</code></td>
      <td>提供独立修订入口，应用人工复核后的修正，重新核对数据并写出新批次。</td>
    </tr>
    <tr>
      <td><strong>5 可选微调与评估</strong></td>
      <td><code>finetuning/</code><br><code>src/model_runtime/</code></td>
      <td>训练和评估模型适配器，并为本地查答准备匹配的 Astra 适配器。</td>
    </tr>
    <tr>
      <td>5-1</td>
      <td><code>finetuning/train_and_evaluate.py</code></td>
      <td>用 LoRA 和 Astra 微调 Qwen，并组织基础模型和两个适配器的评估。</td>
    </tr>
    <tr>
      <td>5-2</td>
      <td><code>finetuning/smoke_test.py</code></td>
      <td>运行小规模 CUDA 训练和重载检查，并提供数据编码、Astra 校准和适配器导出的共用函数。</td>
    </tr>
    <tr>
      <td>5-3</td>
      <td><code>finetuning/evaluation.py</code></td>
      <td>在测试集生成答案，执行确定性检查，并导出供人工评审的材料。</td>
    </tr>
    <tr>
      <td>5-4</td>
      <td><code>src/model_runtime/astra_adapter_manager.py</code></td>
      <td>核对训练批次和适配器兼容性。复用匹配的适配器，或在需要训练且前提满足时调用 5-5。</td>
    </tr>
    <tr>
      <td>5-5</td>
      <td><code>finetuning/train_question_astra.py</code></td>
      <td>用匹配数据为离线问答训练 Astra，导出适配器并验证可以重载。</td>
    </tr>
  </tbody>
</table>

### 配套测试

| 对&#8288;应&#8288;步&#8288;骤 | Python 文件 | 覆盖内容 |
| --- | --- | --- |
| 1-1 | `tests/test_generate_dataset.py` | 生成入口，包括先校验再写出和划分。 |
| 2-2 | `tests/test_discover_flows.py` | 调用目标解析、回调和未确认的候选。 |
| 3-1 | `tests/test_automatic_question_generation.py` | 业务和设计规则、去重和三语证据对齐。 |
| 3-5 | `tests/test_requirement_design.py` | 需求输入、源码检索和设计约定。 |
| 3-7 | `tests/test_question_answer.py` | 题库命中、证据核验和未命中后的适配器准备。 |
| 4-1 | `tests/test_dataset_format.py` | 记录 Schema、语言覆盖和引用校验。 |
| 4-2 | `tests/test_split_dataset.py` | 来源组划分、划分可复现性和 Alpaca 导出。 |

<a name="formal-delivery"></a>
<a name="正式交付"></a>
## 7. 交付产物

<table>
  <thead>
    <tr>
      <th width="345" scope="col">产物</th>
      <th scope="col">路径</th>
      <th scope="col">用途</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td nowrap><a href="outputs/killbill-formal-release">正式交付</a></td>
      <td nowrap><a href="outputs/killbill-formal-release/business-qa.jsonl">业务 JSONL</a><br><a href="outputs/killbill-formal-release/architecture-design.jsonl">设计 JSONL</a><br><a href="outputs/killbill-formal-release/generation-report.json">生成报告</a><br><a href="outputs/killbill-formal-release/delivery-verification.json">Git 复验</a></td>
      <td>用于正式训练和评测。110 道业务题、50 道设计题，共 480 条记录，复验了 579 处 Git 源码引文。</td>
    </tr>
    <tr>
      <td nowrap>正式训练集与测试集</td>
      <td nowrap><a href="outputs/killbill-formal-release/dataset/train.jsonl">原始训练集</a><br><a href="outputs/killbill-formal-release/dataset/test.jsonl">原始测试集</a><br><a href="outputs/killbill-formal-release/dataset/split-manifest.json">划分清单</a></td>
      <td>训练集 384 条，测试集 96 条，来源组互不重叠。</td>
    </tr>
    <tr>
      <td nowrap>Alpaca 兼容导出</td>
      <td nowrap><a href="outputs/killbill-formal-release/dataset/train_alpaca.jsonl">Alpaca 训练集</a><br><a href="outputs/killbill-formal-release/dataset/test_alpaca.jsonl">Alpaca 测试集</a><br><a href="outputs/killbill-formal-release/dataset/dataset_info.json">LLaMA-Factory 注册配置</a></td>
      <td>从原始划分导出的兼容文件。正式训练使用原始 JSONL。</td>
    </tr>
    <tr>
      <td nowrap><a href="outputs/killbill-reviewed-dataset">逐题静态修订</a></td>
      <td nowrap><a href="outputs/killbill-reviewed-dataset/revision-report.json">修订报告</a><br><a href="outputs/killbill-reviewed-dataset/revision-full-review.jsonl">全量静态评审</a><br><a href="outputs/killbill-reviewed-dataset/business-qa.jsonl">业务 JSONL</a><br><a href="outputs/killbill-reviewed-dataset/architecture-design.jsonl">设计 JSONL</a><br><a href="outputs/killbill-reviewed-dataset/generation-report.json">生成报告</a><br><a href="outputs/killbill-reviewed-dataset/delivery-verification.json">Git 复验</a></td>
      <td>54 道定向复查题中的问题已解决，复验 612 处 Git 源码引文。拟议改动实施后的测试实际执行 0 项。</td>
    </tr>
    <tr>
      <td nowrap><a href="outputs/killbill-regeneration-reference">全量复跑对照</a></td>
      <td nowrap><a href="outputs/killbill-regeneration-reference/evidence-migration.json">哈希对比</a><br><a href="outputs/killbill-regeneration-reference/business-qa.jsonl">业务 JSONL</a><br><a href="outputs/killbill-regeneration-reference/architecture-design.jsonl">设计 JSONL</a><br><a href="outputs/killbill-regeneration-reference/generation-report.json">生成报告</a><br><a href="outputs/killbill-regeneration-reference/delivery-verification.json">Git 复验</a></td>
      <td>复验 627 处 Git 源码引文。报告记录的两次运行中，四份 JSONL 的 SHA-256 全部一致。</td>
    </tr>
    <tr>
      <td nowrap><a href="outputs/spring-petclinic-validation">Spring Petclinic 跨仓验证</a></td>
      <td nowrap><a href="outputs/spring-petclinic-validation/business-qa.jsonl">业务 JSONL</a><br><a href="outputs/spring-petclinic-validation/architecture-design.jsonl">设计 JSONL</a><br><a href="outputs/spring-petclinic-validation/generation-report.json">生成报告</a><br><a href="outputs/spring-petclinic-validation/delivery-verification.json">Git 复验</a></td>
      <td>在提交 <code>6b2ad3e46f086bcafdb102314a605e837f582e1e</code> 上验证 Spring MVC，生成 2 道业务题和 2 道设计题，共 12 条记录，复验了 10 处 Git 源码引文。</td>
    </tr>
  </tbody>
</table>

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

## 10. Windows 桌面应用

桌面应用提供一个图形界面，用来导入代码仓、生成示例问答和查看源码证据。可以添加本地 Git 仓库，也可以通过公开的 GitHub 链接导入仓库。应用固定导入时的 Git 提交。若新项目还没有题库，应用会生成 2 道业务题和 2 道架构设计题，每道题都有简体中文、英文和印地语版本。

选择项目后，可以从题库选择示例提问，查看答案及其引用的源码片段和行号。已有题库可以直接查询。遇到题库中没有的问题，可以配置本地模型和匹配的 Astra 适配器来生成回答。

[Windows 桌面应用使用指南](docs/windows-desktop.zh-CN.md)
