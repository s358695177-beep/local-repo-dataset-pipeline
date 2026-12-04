# 代码仓问答数据生成

[English](README.md) · **简体中文** · [हिन्दी](README.hi.md)

## 从这里开始

| 评审目的 | 入口 | 预期结果 |
|---|---|---|
| 只读复验正式批次，再快速生成 | 运行下方两条 PowerShell 命令。 | 核对 160 道题、480 条记录和 579 处源码引用。快速运行生成两道题，共中英印三语 6 条记录。 |
| 从业务答案追到源码 | [付款分派和推导](docs/submission-guide.md#业务样题) · [源码第 745–764 行](https://github.com/killbill/killbill/blob/5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9/jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java#L745-L764) · [业务 JSONL](outputs/20261202-200009-889082/business-qa.jsonl) | 找到 `repo.qa.509d700084a978c65b0b`。沿 `reasoning_trace` 核对 `AUTHORIZE`、`PURCHASE` 和 `CREDIT` 各自的支付 API，以及默认分支的 HTTP 412。 |
| 从外部需求追到方案 | [发票明细 `dryRun` 输入](outputs/20261203-070929-286989/requirement-input.json) · [设计、源码证据和 `design_trace`](outputs/20261203-070929-286989/architecture-design.jsonl) · [运行报告](outputs/20261203-070929-286989/generation-report.json) | 拟议方案复用原校验。有效输入启用 `dryRun=true` 时返回 HTTP 204，写入调用为零。默认沿用原写入路径。 |
| 核对全部交付物 | [评审指南](docs/submission-guide.md) · [验收清单](docs/submission-checklist.md) · [全量复跑](#复跑-kill-bill-全量数据) | 查找全量题目索引、覆盖情况、源码与划分校验，以及模型评测细节。 |

克隆仓库或解开 GitHub 下载的源码归档后，在项目根目录打开 PowerShell。将 `$repo` 改为本机 Kill Bill 仓库路径。[准备固定提交与 Python](#复跑-kill-bill-全量数据)。如复用现有流水线环境，将 `$flow` 设为其 Python 的绝对路径。

```powershell
$repo = 'C:/repos/killbill'
$commit = '5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9'
$flow = '.\.flow-venv\Scripts\python.exe'
& $flow -B src/verify_release.py --repo $repo --run-dir 'outputs/20261202-200009-889082'
& $flow -B src/generate_dataset.py --repo $repo --commit $commit --auto-pilot 1 1
```

### 三个批次的用途

| 批次 | 用途 | Git 源码引用 |
|---|---|---:|
| `20261202-200009-889082` | 正式训练和评测。[训练集](outputs/20261202-200009-889082/dataset/train.jsonl) · [测试集](outputs/20261202-200009-889082/dataset/test.jsonl) · [LoRA](outputs/20261202-200009-889082/finetuning/lora-adapter/adapter_model.safetensors) · [Astra](outputs/20261202-200009-889082/finetuning/astra-converted-adapter/adapter_model.safetensors) · [运行报告](outputs/20261202-200009-889082/finetuning/run-report.json) · [原版答复](outputs/20261202-200009-889082/finetuning/base-test-answers.jsonl) · [LoRA 答复](outputs/20261202-200009-889082/finetuning/lora-test-answers.jsonl) · [Astra 答复](outputs/20261202-200009-889082/finetuning/astra-test-answers.jsonl) · [抽样盲评](docs/reports/quality-evaluation.zh-CN.md) | 579 |
| `20261203-081908-448784` | 逐题静态修订。父子发票汇总保留迟到的不同子发票，同一子发票的重放去重。[设计样例 `repo.qa.946e33f1ba346e3f004e`](docs/data-quality-revision.md#对照示例) · [修订报告](outputs/20261203-081908-448784/revision-report.json) | 612 |
| `20261203-085409-537854` | 全量自动生成对照批次。按[全量复跑](#复跑-kill-bill-全量数据)比较四份 JSONL 哈希。[XML／JSON 契约](docs/submission-guide.md#xmljson-首次自动生成验证) · [设计 JSONL](outputs/20261203-085409-537854/architecture-design.jsonl) · [复验报告](outputs/20261203-085409-537854/delivery-verification.json) | 627 |

Git 复验核对源码原文、位置及记录关联。验收条件是拟议 Java 改造的设计产物，静态修订记录的实施后测试为 0 项。正式测试集上，原版、LoRA 和 Astra 各生成 96 条答案。Codex 对抽取的 12 道独立题做三语盲评，覆盖 36 条测试记录和 108 份答案。[抽样和评分方法](docs/reports/quality-evaluation.zh-CN.md)

Windows 复验通过 65 项 Python 测试。全量复跑的四份 JSONL SHA-256 与自动生成对照批次一致。本地模型生成的 `dryRun` 设计通过 Git 证据核验。两组正式适配器均在正式批次中。迁移后自动匹配因原绝对路径失效，[显式路径 Astra 演示](#跨机器加载正式-astra)通过。[固定版本基础模型](#本地模型与适配器准备)单独下载。

从本地 Java Git 仓库的源码自动生成业务问答和架构设计题，每道题输出简体中文、英文和印地语。入口发现支持 Java 的 JAX-RS、Spring MVC 组合路由注解和已识别的事件订阅。新产物写入输出目录，源码从固定提交的 Git 对象读取。

首次评审请从[评审操作与交付物指南](docs/submission-guide.md)开始，可按题干查找交付文件、复跑命令、流程图和全量题目索引。

[三语页面对照清单](docs/documentation-languages.json)列出所有说明页和对应的原始报告。

《2025 Interview Homework D》的提交材料见[验收清单](docs/submission-checklist.md)和[系统设计与数据格式](docs/dataset-format.md)。[Kill Bill 验收批次](outputs/20261202-200009-889082/generation-report.json)含 110 道业务题和 50 道设计题，共 480 条三语记录，按来源组划分为 384 条训练记录和 96 条测试记录。

验收清单包含[付款分派业务样题和账户查询设计样题](docs/submission-checklist.md#各核对一道真实题)。[业务数据](outputs/20261202-200009-889082/business-qa.jsonl) · [设计数据](outputs/20261202-200009-889082/architecture-design.jsonl) · [划分清单](outputs/20261202-200009-889082/dataset/split-manifest.json)

## Windows 桌面工具

在项目根目录启动 Tkinter 界面。首次启动默认英文，右上角可切换 English、简体中文和 हिन्दी。程序会记住工作区和语言。

```powershell
.\.flow-venv\Scripts\python.exe -B src/desktop_app.py
```

在工作区添加本地 Git 仓库或公开的 GitHub 链接。桌面工具按项目与固定提交生成并复用三语题库。先查题库，未命中时可用匹配的 Astra 适配器，或由用户选择是否准备模型。Windows 上已验证复用现有模型和适配器的推理，以及训练后自动重试。首次下载由模拟测试覆盖。本次交付 Python 源码，暂未打包 EXE。 [桌面端启动、工作区与模型设置](docs/windows-desktop.zh-CN.md)

## 复跑 Kill Bill 全量数据

从项目根目录使用 PowerShell。将各示例中的 `C:/repos/killbill` 替换为评审机器上 Kill Bill Git 仓库的根目录，路径可以用单引号包住。复验提交批次或命中题库需要仓库包含下文固定提交，且 `origin` 为 `https://github.com/killbill/killbill.git`。

首次准备源码时，把 `C:/repos/killbill` 换成项目外的目标路径，执行以下命令。已有仓库可直接执行最后两条核对 URL 与提交，缺少该提交时先 `git -C $repo fetch origin`。工具直接读取固定提交中的 Git 对象。

```powershell
$repo = 'C:/repos/killbill'
$commit = '5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9'
git clone --no-checkout https://github.com/killbill/killbill.git $repo
git -C $repo remote get-url origin
git -C $repo cat-file -e "$commit^{commit}"
```

使用 Python 3.14 建立 `.flow-venv`。[数据流水线依赖](requirements-flow.txt)

```powershell
py -3.14 -m venv .flow-venv
$flow = '.\.flow-venv\Scripts\python.exe'
& $flow -m pip install -r requirements-flow.txt
```

全量运行生成 110 道业务题和 50 道设计题。复验终端打印的新目录，再与随附对照批次比较两份问答和训练、测试文件。预期为 480 条记录、627 处 Git 源码引用、训练与测试来源组互斥，训练 384 条、测试 96 条。

```powershell
& $flow -B src/generate_dataset.py --repo $repo --commit $commit --auto-pilot 110 50
$run = Read-Host 'Paste the Run directory printed above'
& $flow -B src/verify_release.py --repo $repo --run-dir $run
$baseline = 'outputs/20261203-085409-537854'
foreach ($file in 'business-qa.jsonl','architecture-design.jsonl','dataset/train.jsonl','dataset/test.jsonl') {
    $actual = (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $run $file)).Hash
    $expected = (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $baseline $file)).Hash
    [pscustomobject]@{ File = $file; Match = ($actual -eq $expected); Actual = $actual; Expected = $expected }
}
```

每次运行按系统本地时间在项目的 `outputs/` 下创建新的 `YYYYMMDD-HHMMSS-ffffff` 目录，并在终端打印实际路径。`source-scan/` 和 `flow-discovery/` 保存本次索引、调用图和各阶段报告。两份问答 JSONL 分别包含 330 和 150 条记录。问答校验通过后，程序自动划分训练集和测试集。`design-rules.json` 保存动态设计候选及证据，`generation-report.json` 记录题目覆盖、校验结果和缺额。流程失败时保留已经写出的文件，终端和报告会注明失败阶段及原因。

## 为一条外部需求生成设计

把需求保存为 UTF-8 JSON。`requirement` 是唯一必填字段，可以用简体中文、英文或印地语写一次，默认以原语言返回。

```json
{
  "requirement": "查询目录中某个订阅在指定日期的套餐时，如果找不到匹配事件，允许调用方选择获取结构化诊断。默认响应保持兼容。"
}
```

可以通过 `output_languages` 指定语言。下例同时指定查询参数、媒体类型和诊断码。

```json
{
  "requirement": "查询目录中某个订阅在指定日期的套餐时，如果找不到匹配事件，仅在查询参数 `diagnostics=true` 时以 `application/json` 返回结构化诊断 `code=NO_MATCHING_EVENT`。默认响应保持兼容。",
  "output_languages": ["zh-CN", "en", "hi"]
}
```

从项目根目录执行。命令所用的 JSON 文件都在 [docs/requirements](docs/requirements) 中。

```powershell
$repo = 'C:/repos/killbill'
$commit = '5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9'

.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --requirement-file docs/requirements/before-subscription-start.json
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --requirement-file docs/requirements/account-lookup-metadata.json
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --requirement-file docs/requirements/after-subscription-cancel.json
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --requirement-file docs/requirements/catalog-diagnostics-query.json
```

每次输出一份设计的单语或多语 JSONL。各版本共享 `question_id`、来源组、Git 原文证据和同一份结构化方案。工具从源码索引和调用图检索业务入口及下游实现，使用本地 Qwen2.5-1.5B-Instruct 按需求生成现状、变更、取舍和验收。调用图无法确认绑定时，报告标出阅读候选及缺口。只说“目录查询找不到匹配事件”会同时匹配套餐、阶段、产品和价目表，工具会列出位置以便补充所查对象。

题库之外也可以直接提出需求，例如给发票明细自定义字段更新增加只校验的试运行。示例只含一个自然语言字段。

```json
{
  "requirement": "For invoice item custom-field updates, support `dryRun=true`. Validate the same fields as the normal request and return HTTP 204 for valid input without calling the persistence operation. With the flag omitted, preserve the usual write and response. Show an invalid field still follows the existing error path."
}
```

```powershell
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --requirement-file docs/requirements/invoice-item-field-dry-run.json
```

外部需求默认从项目同级的 `models/Qwen2.5-1.5B-Instruct` 加载权重，并使用 `.train-venv` 的 PyTorch 和 Transformers。模型离线运行，无需 API Key。源码现状引用固定提交的语句。工具会结合请求中明确的开关、状态和兼容性约束校核方案，并把原模型建议留在报告中。结果目录包含需求快照、`requirement-plan.json`、`design-rules.json` 和 `architecture-design.jsonl`。生成报告记录源码候选、实际后端、设备、阶段、校验和失败原因。自动出题继续使用本地规则，运行 `--auto-pilot` 时无需训练环境或模型。[本地模型与适配器准备](#本地模型与适配器准备)

原题、改写、变更约束和题库外功能的历史结果及复跑命令见[通用外部需求实跑](docs/requirement-validation.md)。

## 用本地题库和 Astra 回答问题

`--question-file` 受理业务问答和设计问答。输入是 UTF-8 JSON，只有一个非空 `question` 字符串，默认用提问所用的简体中文、英文或印地语作答。实现见[离线问答](src/question_answer.py)和[Astra 适配器管理](src/astra_adapter_manager.py)。

```json
{"question": "网络超时后，客户端可能重发取消订阅请求，怎样保证只生效一次？"}
```

从项目根目录复跑下面两条 Kill Bill 实例。

```powershell
$repo = 'C:/repos/killbill'
$commit = '5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9'
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --question-file docs/questions/uncancel-paraphrase.json
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --question-file docs/questions/tag-header-constraint.json
```

题库查找限定于同仓库、同 Git 提交和同语言。同义命中使用保守的短语归一化，保留目标、操作对象和完整约束。命中时 Git 证据重新核验，原记录写进新目录的 `question-answer.jsonl`。无法确认等价或问题新增约束时，流程继续尝试本地生成。

未命中时，默认基础模型为项目同级的 `models/Qwen2.5-1.5B-Instruct`。下载目标为 `Qwen/Qwen2.5-1.5B-Instruct` 的 safetensors 权重及 tokenizer，也可用 `REQUIREMENT_MODEL_DIR` 指定本地目录。适配器必须通过运行报告核对基础模型路径、源码提交、训练批次、训练文件及划分清单的哈希，以及转换后权重哈希。Kill Bill 当前正式适配器位于 `outputs/20261202-200009-889082/finetuning/astra-converted-adapter`。

当前自动复用还匹配原运行报告记录的模型、数据集及适配器绝对路径。评审机器上的项目或模型路径变化时，现有流程可能转入适配器训练。只读复验和题库命中只需要匹配源码仓库与提交。跨机器试用正式权重时，可显式指定本地模型和适配器路径。[跨机器加载正式 Astra](#跨机器加载正式-astra)

只有匹配训练集可用时才为缺失的适配器启动 Astra。训练、导出和重载复用已有流程，新适配器保存在本次时间目录的 `astra-training/astra-converted-adapter/`，同一训练来源的后续请求可以复用。 `--question-data-root` 可指定独立的已生成批次集合，用于隔离验证。缺模型或缺数据时，报告给出路径或缺失项及原命令。

每次运行在打印的时间目录中保存 `question-input.json` 和 `generation-report.json`。成功时还有 `question-answer.jsonl`。 `question_route` 区分题库命中、已有适配器生成、训练后生成和依赖缺失。生成报告列出实际加载的适配器、Git 证据和模型阶段。

以下表格中的链接指向当前可用产物。以代码格式保留的 `outputs/` 路径是历史运行记录，对应文件当前未随工作区提供。

| 实跑 | 结果 | 产物或历史路径 |
|---|---|---|
| 同义业务题，模型路径指向不存在的隔离目录 | 命中原英文题和固定提交的证据，未调用模型 | 答复 `outputs/20261203-031519-439314/question-answer.jsonl` · 报告 `outputs/20261203-031519-439314/generation-report.json` |
| 新增名称响应头约束 | 题库未命中，加载正式 Astra 并核对 112 个张量。设计约束覆盖启用、默认关闭和原错误响应 | 答复 `outputs/20261203-031659-141828/question-answer.jsonl` · 报告 `outputs/20261203-031659-141828/generation-report.json` |
| 业务题追加上下文顺序和成功状态 | 题库未命中，加载正式 Astra。用其识别的取消撤回调用及逐行核验的源码，确认两次上下文创建的顺序和 HTTP 204 | 答复 `outputs/20261203-032416-136454/question-answer.jsonl` · 报告 `outputs/20261203-032416-136454/generation-report.json` |
| 缺基础模型／缺匹配数据 | 两次均以退出码 1 报告实际缺口 | 缺模型 `outputs/20261203-031048-408959/generation-report.json` · 缺数据 `outputs/20261203-031049-931112/generation-report.json` |
| 缺适配器，隔离小批 | 6 条训练记录跑两轮，真实更新 2 次，重载后回答；再次运行复用新适配器 | [隔离批次](outputs/question-astra-isolation-c23ef42cb3c2490ea31804149f36f017/isolation.json) · 训练报告 `outputs/20261203-031405-875864/astra-training/run-report.json` · 训练后答复 `outputs/20261203-031405-875864/question-answer.jsonl` · 复用报告 `outputs/20261203-031638-469015/generation-report.json` |
| 原生成入口回归 | `--requirement-file` 生成 3 条，`--auto-pilot 1 1` 生成 6 条 | 需求报告 `outputs/20261203-031756-938458/generation-report.json` · 自动报告 `outputs/20261203-031045-089621/generation-report.json` |

隔离训练用下面的命令复跑。缓存已存在时会直接复用本次导出的适配器。

```powershell
$isolation = 'outputs/question-astra-isolation-c23ef42cb3c2490ea31804149f36f017'
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --question-file docs/questions/tag-header-constraint.json --question-data-root $isolation
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --question-file docs/questions/uncancel-context.json
```

## 划分已有批次

从项目根目录运行以下命令。命令直接读取该批次的两份原始问答 JSONL。

```powershell
.\.flow-venv\Scripts\python.exe -B src/split_dataset.py --run-dir outputs/20261202-200009-889082
```

训练和评估分别读取批次 `dataset/` 下的 `train.jsonl` 和 `test.jsonl`。`split-manifest.json` 记录输入哈希、源码提交、随机种子、目标与实际统计，以及两侧的来源组。默认种子为 `20261202`。分组时按独立题数取最接近 80/20 的整组方案，再尽量贴合各题型的目标比例。两种任务和三语记录按 `group_id` 一起分配。重复运行更新同一个 `dataset/`，原始问答可按输入哈希核对。

只读复验已有批次时，使用下面的命令。它重新检查 JSONL、固定提交证据和既有划分。

```powershell
$repo = 'C:/repos/killbill'
.\.flow-venv\Scripts\python.exe -B src/verify_release.py --repo $repo --run-dir outputs/20261202-200009-889082
```

## 切换仓库

`--commit` 省略时解析输入仓库的 `HEAD`。每次运行从同一固定提交重新扫描和构建调用图，各阶段读取本次目录里的上游文件。源码仓保持只读。

Spring Petclinic 在 `6b2ad3e46f086bcafdb102314a605e837f582e1e` 本次复跑了 `--auto-pilot 2 2`，覆盖 Spring MVC 的读取和写入。[命令和范围](docs/submission-checklist.md#spring-petclinic) · [本次生成报告](outputs/20261203-072710-575956/generation-report.json)

## 可选的本地微调

正式训练和评测使用验收批次 `20261202-200009-889082`。原版 Qwen2.5-1.5B-Instruct、标准 LoRA 和 Astra 分别对同一份测试集生成了 96 条答案。三语 Codex 抽样盲评选取 12 道独立题，平均分分别为 2.50、3.14 和 3.50，满分 6。运行配置、逐条结果、Astra 的验收局限和改写对照详见[验收清单](docs/submission-checklist.md)。[正式运行报告](outputs/20261202-200009-889082/finetuning/run-report.json) · [抽样盲评](docs/reports/quality-evaluation.zh-CN.md) · [标准 LoRA](outputs/20261202-200009-889082/finetuning/lora-adapter/adapter_model.safetensors) · [Astra 转换权重](outputs/20261202-200009-889082/finetuning/astra-converted-adapter/adapter_model.safetensors)

Astra 的长度诊断、监督与提示诊断及参考答案改写对照使用 `finetuning/experiments/` 下的脚本。[当前复跑命令](docs/submission-checklist.md#astra-实验复跑)

### 本地模型与适配器准备

以下是正式运行使用的 Windows Python 3.12 和 CUDA 12.8 PyTorch 配置。补训需要 CUDA BF16。基础模型保存到项目目录外，已下载的模型可直接指向包含 `config.json`、tokenizer 文件和 `model.safetensors` 的目录，也支持带索引的分片权重。可用 `REQUIREMENT_PYTHON` 指定其他符合依赖的 Python。[模型页面](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/tree/989aa7980e4cf806f80c7fef2b1adb7bc71aa306) · [训练与推理依赖](requirements-train.txt)

基础模型单独下载。使用下方固定版本，推理前核对权重哈希。

```powershell
py -3.12 -m venv .train-venv
.\.train-venv\Scripts\python.exe -m pip install torch==2.9.1+cu128 --index-url https://download.pytorch.org/whl/cu128
.\.train-venv\Scripts\python.exe -m pip install -r requirements-train.txt
$model = Join-Path (Split-Path (Get-Location).Path -Parent) 'models/Qwen2.5-1.5B-Instruct'
# Download only if needed. Otherwise set $model to the existing model directory.
.\.train-venv\Scripts\hf.exe download Qwen/Qwen2.5-1.5B-Instruct --revision 989aa7980e4cf806f80c7fef2b1adb7bc71aa306 --local-dir $model --include '*.json' '*.safetensors' 'merges.txt'
$expected = 'dd924a11b4c220f385b51ffa522daea7c9f3d850e31b162bb5661df483c6d3ee'
if ((Get-FileHash -Algorithm SHA256 (Join-Path $model 'model.safetensors')).Hash -ne $expected) {
    throw 'Base model weight hash mismatch'
}
$env:REQUIREMENT_MODEL_DIR = $model
```

### 跨机器加载正式 Astra

核对既有结果时，直接打开正式运行报告和评测答案。要在新路径试用正式权重，可先对照原报告核验哈希，再向本地后端传入两个显式路径。以下命令只做一次独立推理，保留原报告及评测文件。输出的第一条 JSON 含 `adapter_path` 和已核对的 `adapter_reload` 张量数，第二条是示例回答。[原运行报告](outputs/20261202-200009-889082/finetuning/run-report.json) · [本地后端](finetuning/local_model_backend.py)

```powershell
$formal = 'outputs/20261202-200009-889082/finetuning'
$adapter = Join-Path $formal 'astra-converted-adapter'
$report = Get-Content -Encoding UTF8 -Raw (Join-Path $formal 'run-report.json') | ConvertFrom-Json
$actual = (Get-FileHash -Algorithm SHA256 (Join-Path $adapter 'adapter_model.safetensors')).Hash
if ($actual -ne $report.training.astra.adapter_sha256) { throw 'Astra weight hash mismatch' }
'{"messages":[{"role":"user","content":"Summarize the role of a billing subscription."}],"max_new_tokens":32}' |
    .\.train-venv\Scripts\python.exe -B finetuning/local_model_backend.py $env:REQUIREMENT_MODEL_DIR $adapter
```

回归测试使用 `.\.flow-venv\Scripts\python.exe -B -m unittest discover -s tests -v`。

字段和证据校验规则见[数据格式](docs/dataset-format.md)。
