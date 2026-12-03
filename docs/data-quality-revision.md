# 数据质量修订与复验

[English](data-quality-revision.en.md) · **简体中文** · [हिन्दी](data-quality-revision.hi.md)

修订批次为 `outputs/20261203-081908-448784/`。基于正式批次 `20261202-200009-889082` 和 Kill Bill 固定提交 `5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9`。已核对原批次 84 个文件的修订前后 SHA-256。原来的微调和评测继续使用原批次。 [原始静态评审](semantic-review.md) · [复验报告](../outputs/20261203-081908-448784/revision-report.json)

| 检查项 | 实际结果 | 复验依据 |
|---|---|---|
| 定向问题 | 业务题面 10 道，设计契约、证据或验收 44 道。已解决 54 项，待核实 0 项 | [逐题修订日志](../outputs/20261203-081908-448784/revision-progress.jsonl) |
| 全量输出 | 110 道业务题、50 道设计题，三语各 160 条。106 道沿用原来已经评审的内容，记录字段逐条比对一致 | [全量复验索引](../outputs/20261203-081908-448784/revision-full-review.jsonl) · [业务 JSONL](../outputs/20261203-081908-448784/business-qa.jsonl) · [设计 JSONL](../outputs/20261203-081908-448784/architecture-design.jsonl) |
| 证据与三语 | 480 条记录通过 Schema 和引用校验。核验 612 处源码，较原批次增加 33 处。50 道设计题均映射到规则。同题三语引用同一证据，修订方案的 API、错误和关键状态字面量一致 | [固定提交校验](../outputs/20261203-081908-448784/delivery-verification.json) · [设计规则](../outputs/20261203-081908-448784/design-rules.json) |
| 数据划分 | 105 个来源组。训练集 128 道、384 条，测试集 32 道、96 条。两侧 `group_id`、`question_id`、`record_id` 互斥，记录归属与原批次完全相同 | [划分清单](../outputs/20261203-081908-448784/dataset/split-manifest.json) · [训练集](../outputs/20261203-081908-448784/dataset/train.jsonl) · [测试集](../outputs/20261203-081908-448784/dataset/test.jsonl) |
| 验收与回归 | 50 道设计题共写明 127 条独立拟议验收。Kill Bill 设计实施后测试实际执行 **0 条**。Python 回归 55 项通过，自动出题回归另生成 16 道、48 条 | [复验报告](../outputs/20261203-081908-448784/revision-report.json) |

全量复验索引也保留原评审的 26 条业务范围或调用边界提示。这些提示说明题目涵盖的分支、未展开的分支及静态调用解析的限制，供使用数据时核对。设计方案静态复验以固定提交、设计落点、兼容约束及可观察验收为准。实际 HTTP 协商、事务回滚、插件调用和竞争结果需要在实现后运行上述验收。

## 对照示例

| 题目 ID | 修订及源码依据 |
|---|---|
| `repo.qa.a179cfe41dda6978aa87` | 题面询问指定日期的价目表。沿用原答复中对 `CatalogResource.getPriceListForSubscriptionAndDate` 的核心调用及前置分支说明。源码位置见逐题日志。 |
| `repo.qa.3a784ab8c298c94e8491` | 目录 XML 经 JAXB 流式输出，启用元数据时保留原 XML，使用 `X-Lookup-Match`。JSON 为正文增加 `lookupMeta`。验收分别检查两种媒体、缺省请求和依赖错误。依据为 `CatalogResource.java:145,182–186`。 |
| `repo.qa.a733a0e0bba432581097` | `CatalogResource.java:382,391–398` 说明响应声明与两条 400。显式接受问题详情时仅为找不到前序事件的分支返回结构化诊断。另一条 400 和旧客户端的 `text/plain` 保持原行为。 |
| `repo.qa.946e33f1ba346e3f004e` | 父发票保留单条子账户汇总行。按父账户和子发票 ID 去重，保留迟到但不同的子发票。验收比较汇总金额、重放和失败结果。依据为 `InvoiceListener.java:150–156` 和 `InvoiceDispatcher.java:1342–1348,1367–1375`。 |

## 复跑

从项目根目录执行。把 `$repo` 替换为有该提交对象的 Kill Bill 本地路径。

```powershell
$repo = 'D:/Helltravel/HSBCDREAM/source-repos/killbill'
.\.flow-venv\Scripts\python.exe -B src/revise_dataset.py --run-dir outputs/20261202-200009-889082 --repo $repo --review-cases docs/data-quality-revision-cases.json
.\.flow-venv\Scripts\python.exe -B src/verify_release.py --run-dir outputs/20261203-081908-448784 --repo $repo
.\.flow-venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

修订命令会打印新目录。每道题通过其逐题检查后即写入 `revision-progress.jsonl`，包括原问题、修改、三语记录 ID、源码跨度和检查结果。修订失败时用新目录的检查点确认进度，再按相同命令运行。共用的题面动作、业务对象和选择器验收复用组装模块，逐题合同来自修订清单。 [修订入口](../src/revise_dataset.py) · [共用组装](../src/compose_automatic_qa.py) · [修订清单](data-quality-revision-cases.json)
