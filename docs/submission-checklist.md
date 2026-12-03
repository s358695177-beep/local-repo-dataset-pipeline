# 2025 Interview Homework D 交付核对

主验收仓库为 Kill Bill，固定提交 `5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9`。主批次为 `outputs/20261202-200009-889082/`。命令从项目根目录用 PowerShell 执行，示例中的 `$repo` 换成对应仓库的本地路径。[复跑入口](../README.zh-CN.md#复跑-kill-bill-全量数据) · [系统设计与数据格式](dataset-format.md)

代码格式标出的历史报告和测试输出路径当前未随工作区提供。主批次的相对链接指向已恢复文件。

| 验收项 | 状态 | 核对结果 |
|---|---|---|
| 系统设计文档和两类记录结构 | 已通过 | 字段、元数据、证据与推导、自动设计、三语、去重和按组划分均已记录。[数据格式](dataset-format.md) |
| 场景 1 自动出题和源码推导 | 已通过 | 110 道独立题、330 条三语记录，见本页付款分支核对。[业务 JSONL](../outputs/20261202-200009-889082/business-qa.jsonl) |
| 场景 2 批量设计和规则对应 | 已通过 | 50 道独立题、150 条三语记录。50 道题均绑定本次规则。[设计 JSONL](../outputs/20261202-200009-889082/architecture-design.jsonl) · [动态规则](../outputs/20261202-200009-889082/design-rules.json) |
| 场景 2 自然语言需求和三语覆盖 | 已通过，本次复跑产物随附 | 简中、英文、印地语按原语言分别输出。目录同一分支由 Accept 协商改为查询参数开关后，方案以三语输出。[输入、方案与报告](requirement-validation.md#本次复跑-自然语言与三语覆盖) |
| 外部需求定位范围 | 已通过，本次复跑产物随附 | 插件指纹与套餐封装各有原题和改写的两次结果，另有名称专用约束、发票干跑、标签响应头及歧义候选。[输入与验证记录](requirement-validation.md#本次复跑-外部需求定位范围) |
| 三语证据、固定提交和分组划分 | 已通过 | 160 组同题三语，579 处源码证据通过 Git 原文复核；训练和测试的来源组、题目和记录标识互斥。[复验报告](../outputs/20261202-200009-889082/delivery-verification.json) · [划分清单](../outputs/20261202-200009-889082/dataset/split-manifest.json) |
| 模块、入口及规则覆盖 | 已通过，Petclinic 本次复跑产物随附 | Kill Bill 统计见下文。Spring Petclinic 对固定提交复跑 2 道业务题和 2 道设计题，12 条三语记录及 9 处源码证据通过核验。[Kill Bill 报告](../outputs/20261202-200009-889082/generation-report.json) · [Petclinic 生成报告](../outputs/20261203-072710-575956/generation-report.json) · [Petclinic 业务题](../outputs/20261203-072710-575956/business-qa.jsonl) · [Petclinic 设计题](../outputs/20261203-072710-575956/architecture-design.jsonl) |
| 全批语义质量和设计可行性 | 数据质量与设计方案静态评审已通过 | 修订 10 道业务题面和 44 道设计题，54 项定向问题已解决，待核实 0 项。复验 160 道题、480 条三语记录、612 处固定提交证据和原来源组划分。设计实施后测试实际执行 0 条。[原评审](semantic-review.md) · [修订与复验说明](data-quality-revision.md) · [业务数据](../outputs/20261203-081908-448784/business-qa.jsonl) · [设计数据](../outputs/20261203-081908-448784/architecture-design.jsonl) · [复验报告](../outputs/20261203-081908-448784/revision-report.json) |
| 生成器回归 | 已通过 | 当前代码的 57 项 Python 测试通过。历史 `--auto-pilot 1 1` 生成两题六条记录，并正常划分。小批报告 `outputs/20261203-013636-138538/generation-report.json` |
| 查询元数据按响应格式首次自动生成 | 已通过生成与独立复验 | 固定提交上直接运行 `--auto-pilot 110 50`。目录的 XML 和 JSON 数组入口均保留正文并用响应头返回命中状态，账户 JSON 对象入口在正文追加元数据。复验 160 道题、480 条三语记录和 627 处 Git 证据。[样例与命令](submission-guide.md#xmljson-首次自动生成验证) · [设计 JSONL](../outputs/20261203-085409-537854/architecture-design.jsonl) · [独立复验报告](../outputs/20261203-085409-537854/delivery-verification.json) |
| 可选微调与同集评测 | 已通过 | 两组适配器权重哈希与报告相符。三组答案各 96 条，与原测试记录的 ID 和顺序一致。[微调运行报告](../outputs/20261202-200009-889082/finetuning/run-report.json) · [抽样盲评](../outputs/20261202-200009-889082/finetuning/quality-evaluation.md) |

## 外部需求实跑

本节保留首次交付记录。[本次外部需求复跑](requirement-validation.md#本次复跑-自然语言与三语覆盖)随附输入快照、方案和运行报告。

使用 [README 的四条需求命令](../README.zh-CN.md#为一条外部需求生成设计)。每次均在时间目录中保存原输入、候选、绑定方案、JSONL 和校验报告。以下行号均指固定提交。

| 输入 | 定位和主要决策 | 实际产物 |
|---|---|---|
| 简体中文，目录查询无匹配事件 | `CatalogResource.java:391–393`。在 `lastEventBeforeRequestedDate == null` 时保留纯文本 400，新增显式 Accept 协商选项。 | 中文 JSONL `outputs/20261203-013635-124105/architecture-design.jsonl` · 报告 `outputs/20261203-013635-124105/generation-report.json` |
| 英文，账户按 ID 查询的命中元数据 | `AccountResource.java:212–215`。在 `getAccountById` 命中的成功响应加 `lookupMeta.matchState=FOUND`，以 `includeLookupMeta=true` 启用，保留原响应和既有错误。 | 英文 JSONL `outputs/20261203-013635-385551/architecture-design.jsonl` · 报告 `outputs/20261203-013635-385551/generation-report.json` |
| 印地语，已取消订阅的套餐查询 | `CatalogResource.java:396–399`。先经过事件检查，再在 `getNextPlan()` 返回空的分支新增诊断，保留原 400。 | 印地语 JSONL `outputs/20261203-013635-755044/architecture-design.jsonl` · 报告 `outputs/20261203-013635-755044/generation-report.json` |
| 简体中文，目录无匹配事件改用查询参数，输出三语 | 同为 `CatalogResource.java:391–393`。按 `diagnostics=true` 启用 `application/json` 和 `code=NO_MATCHING_EVENT`。三版共享 `repo.qa.d916640680c99c9e0300` 及五处 Git 证据。 | 三语 JSONL `outputs/20261203-013636-450406/architecture-design.jsonl` · 方案 `outputs/20261203-013636-450406/design-rules.json` · 报告 `outputs/20261203-013636-450406/generation-report.json` |
| 简体中文，未说明查哪一种目录对象 | 返回 4 个并列候选，加上套餐、阶段、产品或价目表中的具体对象即可缩小范围。 | [歧义输入](requirements/ambiguous-catalog.json) · 失败报告 `outputs/20261203-013701-650664/generation-report.json` |

目录同一分支的验收从“省略和显式发送 Accept 选项”改为“固定普通 Accept，只有第二次带 `diagnostics=true`”。两版都断言原默认纯文本 400，改写后三语均断言启用时收到 JSON 和 `NO_MATCHING_EVENT`。两版都给了取消分支和成功分支的隔离回归预期。

```powershell
$repo = 'C:/repos/killbill'
$commit = '5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9'
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --requirement-file docs/requirements/ambiguous-catalog.json
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --auto-pilot 1 1
.\.flow-venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

## 主批次复验

```powershell
$repo = 'C:/repos/killbill'
.\.flow-venv\Scripts\python.exe -B src/verify_release.py --repo $repo --run-dir outputs/20261202-200009-889082
```

两份原始问答的 SHA-256 与划分清单相同。逐条校验原始行及其划分去向。105 个来源组分到训练侧 86 个、测试侧 19 个，三种粒度的标识均无交集。

| 集合 | 业务题 | 设计题 | 简中／英文／印地语 | 总记录 |
|---|---:|---:|---:|---:|
| 原批次 | 110 | 50 | 160／160／160 | 480 |
| 训练 | 88 | 40 | 128／128／128 | 384 |
| 测试 | 22 | 10 | 32／32／32 | 96 |

[复验报告](../outputs/20261202-200009-889082/delivery-verification.json) · [训练集](../outputs/20261202-200009-889082/dataset/train.jsonl) · [测试集](../outputs/20261202-200009-889082/dataset/test.jsonl)

### 各核对一道真实题

- **业务 `repo.qa.509d700084a978c65b0b.en`。** `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java:745` 按 `transactionType` 分派。`AUTHORIZE` 在 747 行调用 `createAuthorizationWithPaymentControl`，`PURCHASE` 在 752 行调用 `createPurchaseWithPaymentControl`，`CREDIT` 在 757 行调用 `createCreditWithPaymentControl`。三个分支分别在 750、755、760 行退出 switch。761–762 行的 default 提前返回 412，选中的业务调用结果则交给 764 行的响应组装。记录中的有序 trace 把 412 明确限定在 default。[业务 JSONL](../outputs/20261202-200009-889082/business-qa.jsonl)
- **设计 `repo.qa.3c072531438af21309df.en`。** `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java:212–215` 先查账户，再读审计日志并组装 `AccountJson` 返回 200。379–382 行的外部键变体也先查再组装。203–205 行列明成功和原错误契约。由此把新增字段放到命中后的响应组装处，启用时保留原数据并加 `lookupMeta.matchState=FOUND`。验收对比开关、ID 与外部键、缺失及依赖失败；缺失和失败保留原状态及错误体。[设计 JSONL](../outputs/20261202-200009-889082/architecture-design.jsonl)

### 多样性和代表范围

扫描 2,079 个文件、4,187 段索引。调用图发现 285 个 HTTP、42 个事件总线和 6 个通知队列入口，共 1,174 个跟踪状态。候选包括 31 个分支主题和 415 个调用站点，规范化为 209 个流程，得到 160 条设计候选规则。排除了 202 个非主调用和 56 个语义重复设计。

业务选题覆盖 20 个组件，按入口模块计为 JAX-RS 108、支付 1、发票 1。HTTP 108、事件总线 2。题数较多的组件包括账户 14、发票 12、目录 10、服务包 9、支付和订阅各 8。证据还涉及 `usage`、`catalog`、`invoice`、`overdue`、`payment` 和 `entitlement`。

设计选题覆盖 15 个组件，按入口模块计为 JAX-RS 48、支付 1、发票 1。HTTP 48、事件总线 2。19 类设计中，投影 7、版本和重试各 6、审计和排序各 5，另有校验、分页、对账、预览、幂等、预约取消和诊断等。样本主要代表 HTTP 业务规则，通知队列虽经发现，最终入选数为 0。[完整覆盖和逐题入口](../outputs/20261202-200009-889082/generation-report.json)

### Spring Petclinic

使用本地 Spring Petclinic checkout 固定提交 `6b2ad3e46f086bcafdb102314a605e837f582e1e`。以下命令中的 `$repo` 可替换成本地同一提交的 checkout 路径。

```powershell
$repo = 'C:/repos/spring-petclinic'
$commit = '6b2ad3e46f086bcafdb102314a605e837f582e1e'
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --auto-pilot 2 2
```

原始批次 `outputs/20261203-011926-123619/` 未找到。**本次复跑**识别 17 个 HTTP 入口和 42 个跟踪状态。业务覆盖 `OwnerController.showOwner` 的读取和 `PetController.processCreationForm` 的写入。设计为 `OwnerController.showOwner` 的查询投影及 `OwnerController.processCreationForm` 的提交重试。共 12 条三语记录和 9 处 Git 证据，划分 9／3。这里验证的是源码生成和证据，Spring 应用与 Java 业务测试留作运行验证。[生成报告](../outputs/20261203-072710-575956/generation-report.json) · [业务 JSONL](../outputs/20261203-072710-575956/business-qa.jsonl) · [设计 JSONL](../outputs/20261203-072710-575956/architecture-design.jsonl) · [复验报告](../outputs/20261203-072710-575956/delivery-verification.json)

## 可选微调与评估

基础模型为本地 Qwen2.5-1.5B-Instruct。标准 LoRA 和 Astra 对 384 条三语记录各训练两轮、各完成 96 次优化器更新。训练 rank 均为 4，导出分别为 4 和 8。三组用同一测试集产生 96／96 条答案。原版、LoRA、Astra 的 JSON 可解析数分别为 0／96、58／96、45／96，截断数为 7／96、18／96、24／96。[运行配置](../outputs/20261202-200009-889082/finetuning/run-report.json) · [原版答案](../outputs/20261202-200009-889082/finetuning/base-test-answers.jsonl) · [LoRA 答案](../outputs/20261202-200009-889082/finetuning/lora-test-answers.jsonl) · [Astra 答案](../outputs/20261202-200009-889082/finetuning/astra-test-answers.jsonl)

Codex 抽取 12 道独立题，业务和设计各 6 道，保留三语共 36 条记录、108 份匿名答案。评分锁定后揭晓模型。原版、LoRA、Astra 分别为 2.50、3.14、3.50 分，满分 6。Astra 相比原版在 36 条语言记录上为 23 胜、10 平、3 负。单评审小样本的分数与 96 条全量自动指标分开计算。[质量报告](../outputs/20261202-200009-889082/finetuning/quality-evaluation.md) · [逐题分](../outputs/20261202-200009-889082/finetuning/quality-scores.jsonl)

10 条印地语设计题在 768、1536 前缀、2304 三档的可验证验收均为 2／20 分，完整验收 0／10。延长降低了截断次数，验收得分持平。监督审计确认 120 条设计训练记录的验收字段全部进入 loss，原参考中有 9 条验收不够具体。在 8 道独立题、24 条三语验证记录上的参考改写对照，验收从 5／48 到 6／48，完整验收仍为 0／24，源码落点从 22／48 到 21／48，分支判断从 11／48 到 10／48，未达到采用条件。[长度诊断](../outputs/20261202-200009-889082/finetuning/astra-length-diagnostic/report.md) · [监督与提示诊断](../outputs/20261202-200009-889082/finetuning/astra-design-diagnostic/report.md) · [改写对照](../outputs/20261202-200009-889082/finetuning/astra-design-v2-pilot/report.md)

[LoRA 权重](../outputs/20261202-200009-889082/finetuning/lora-adapter/adapter_model.safetensors) · [LoRA 配置](../outputs/20261202-200009-889082/finetuning/lora-adapter/adapter_config.json) · [Astra 转换权重](../outputs/20261202-200009-889082/finetuning/astra-converted-adapter/adapter_model.safetensors) · [Astra 配置](../outputs/20261202-200009-889082/finetuning/astra-converted-adapter/adapter_config.json)

### Astra 实验复跑

从项目根目录运行，把 `$run` 指向待复跑的批次副本。脚本从副本的 `dataset/` 和 `finetuning/` 读取数据、正式运行报告及适配器，并写入副本的实验子目录。历史报告中的命令记录当时的执行路径。[长度诊断脚本](../finetuning/experiments/diagnose_astra_length.py) · [监督与提示诊断脚本](../finetuning/experiments/diagnose_astra_design.py) · [改写对照脚本](../finetuning/experiments/astra_design_v2_pilot.py)

两项诊断用输入的绝对路径核对续跑状态。使用新副本时，从空的诊断输出目录开始。监督与提示诊断还读取 `astra-length-diagnostic/design-scores.jsonl`，请在运行前提供长度诊断的逐题评分。改写对照依赖监督审计。启动新的对照前，使用尚未锁定验证清单的副本，并在其 `finetuning/astra-design-v2-pilot/` 中提供已审阅的 `reference-rewrite-spec.jsonl`。

```powershell
$run = 'outputs/astra-experiment-replay'  # 替换为已准备的批次副本
$repo = 'C:/repos/killbill'
.\.train-venv\Scripts\python.exe -B -u finetuning/experiments/diagnose_astra_length.py --run-dir $run
.\.train-venv\Scripts\python.exe -B -u finetuning/experiments/diagnose_astra_design.py --run-dir $run

$pilot = 'finetuning/experiments/astra_design_v2_pilot.py'
.\.train-venv\Scripts\python.exe -B -u $pilot --run-dir $run --stage prepare
.\.train-venv\Scripts\python.exe -B -u $pilot --run-dir $run --stage rewrite --source-repo $repo
foreach ($arm in @('control', 'improved')) {
    .\.train-venv\Scripts\python.exe -B -u $pilot --run-dir $run --stage train --arm $arm
    .\.train-venv\Scripts\python.exe -B -u $pilot --run-dir $run --stage evaluate --arm $arm
}
```
