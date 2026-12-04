# 通用外部需求实跑

[English](requirement-validation.en.md) · **简体中文** · [हिन्दी](requirement-validation.hi.md)

Kill Bill 使用提交 `5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9`。参照题来自已验收的 `outputs/20261202-200009-889082/architecture-design.jsonl`。以下方案的验收条目描述拟议功能实现后要执行的测试。

本次复跑使用当前代码、同一固定提交和随附输入。下方的本次复跑表链接实际产物，历史路径另见本页末尾。

## 命令与后端

从项目根目录运行，将 `$repo` 换成评审机器上 Kill Bill 仓库的根目录。每个文件单独生成一个时间戳目录。

```powershell
$repo = 'C:/repos/killbill'
$commit = '5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9'
$cases = @(
    'plugin-fingerprint-original', 'plugin-fingerprint-paraphrase', 'plugin-fingerprint-name-only',
    'base-plans-envelope-original', 'base-plans-envelope-paraphrase',
    'invoice-item-field-dry-run', 'tag-definition-name-header',
    'account-lookup-metadata', 'before-subscription-start', 'after-subscription-cancel',
    'catalog-diagnostics-query', 'ambiguous-catalog'
)
foreach ($case in $cases) {
    .\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --requirement-file "docs/requirements/$case.json"
}
```

实际后端为本地 Qwen2.5-1.5B-Instruct。模型由 `.train-venv` 离线加载，使用 CUDA，PyTorch `2.9.1+cu128`、Transformers `5.17.0`。报告保存模型调用、设备、源码选择及未确认绑定。外部路径先取固定提交证据，再用模型生成草案。对于有明确选项和源码证据的请求，已有行为由原文锁定，开关、兼容性与可观察结果依据请求校核进同一份方案。原模型建议保存在运行报告。自动出题沿用原规则。[使用说明](../README.zh-CN.md#为一条外部需求生成设计)

## 本次复跑 自然语言与三语覆盖

| 用例与复跑输入 | 核对结果 | 本次复跑产物 |
|---|---|---|
| [简中输入，目录无匹配事件](requirements/before-subscription-start.json) | `CatalogResource.getPlanForSubscriptionAndDate` 391–393 行。原分支为纯文本 HTTP 400。方案以 `Accept: application/problem+json` 选择诊断。 | [输入快照](../outputs/20261203-070754-628663/requirement-input.json) · [方案 JSONL](../outputs/20261203-070754-628663/architecture-design.jsonl) · [运行报告](../outputs/20261203-070754-628663/generation-report.json) |
| [英文输入，账户命中元数据](requirements/account-lookup-metadata.json) | `AccountResource.getAccount` 第 212 行取账户。命中后在 `includeLookupMeta=true` 时追加 `lookupMeta.matchState=FOUND`，保留默认响应和既有错误。 | [输入快照](../outputs/20261203-070754-661122/requirement-input.json) · [方案 JSONL](../outputs/20261203-070754-661122/architecture-design.jsonl) · [运行报告](../outputs/20261203-070754-661122/generation-report.json) |
| [印地语输入，已取消订阅](requirements/after-subscription-cancel.json) | `CatalogResource.getPlanForSubscriptionAndDate` 396–399 行。先检查匹配事件，再进入 `plan == null` 的独立 400 分支。 | [输入快照](../outputs/20261203-070814-320147/requirement-input.json) · [方案 JSONL](../outputs/20261203-070814-320147/architecture-design.jsonl) · [运行报告](../outputs/20261203-070814-320147/generation-report.json) |
| [改变触发约束，输出三语](requirements/catalog-diagnostics-query.json) | 与简中输入同为 391–393 行。开关改为 `diagnostics=true`，使用 `application/json` 返回 `code=NO_MATCHING_EVENT`。三语验收均在相同普通 Accept 请求头下对比开关开启和缺省。 | [输入快照](../outputs/20261203-070814-290915/requirement-input.json) · [方案 JSONL](../outputs/20261203-070814-290915/architecture-design.jsonl) · [运行报告](../outputs/20261203-070814-290915/generation-report.json) |

## 本次复跑 外部需求定位范围

| 用例与复跑输入 | 核对结果 | 本次复跑产物 |
|---|---|---|
| [插件指纹原题](requirements/plugin-fingerprint-original.json) | `PluginInfoResource.getPluginsInfo` 84–89 行。拟新增 `X-Content-Fingerprint`，对完整响应内容哈希。 | [输入快照](../outputs/20261203-070831-755466/requirement-input.json) · [方案 JSONL](../outputs/20261203-070831-755466/architecture-design.jsonl) · [运行报告](../outputs/20261203-070831-755466/generation-report.json) |
| [插件指纹改写](requirements/plugin-fingerprint-paraphrase.json) | 与原题的入口、证据和验收数组一致。 | [输入快照](../outputs/20261203-070831-607896/requirement-input.json) · [方案 JSONL](../outputs/20261203-070831-607896/architecture-design.jsonl) · [运行报告](../outputs/20261203-070831-607896/generation-report.json) |
| [插件指纹改为名称专用](requirements/plugin-fingerprint-name-only.json) | 同一入口。仅在 `includeFingerprint=true` 时返回 `X-Plugin-Fingerprint`，只哈希排序后的 `pluginName`。版本变化不改指纹，改名则变化。 | [输入快照](../outputs/20261203-070929-400503/requirement-input.json) · [方案 JSONL](../outputs/20261203-070929-400503/architecture-design.jsonl) · [运行报告](../outputs/20261203-070929-400503/generation-report.json) |
| [套餐响应封装原题](requirements/base-plans-envelope-original.json) | `CatalogResource.getAvailableBasePlans` 361–377 行。`includeCount=true` 时返回 `items` 与 `count`，验收覆盖正常 2 项、空列表和默认数组。 | [输入快照](../outputs/20261203-070859-511826/requirement-input.json) · [方案 JSONL](../outputs/20261203-070859-511826/architecture-design.jsonl) · [运行报告](../outputs/20261203-070859-511826/generation-report.json) |
| [套餐响应封装改写](requirements/base-plans-envelope-paraphrase.json) | 与原题的入口、证据和验收数组一致。 | [输入快照](../outputs/20261203-070858-684067/requirement-input.json) · [方案 JSONL](../outputs/20261203-070858-684067/architecture-design.jsonl) · [运行报告](../outputs/20261203-070858-684067/generation-report.json) |
| [发票明细自定义字段干跑](requirements/invoice-item-field-dry-run.json) | `InvoiceItemResource.modifyInvoiceItemCustomFields` 委托 `JaxRsResourceBase.modifyCustomFields`。拟议方案在原校验通过后、第 287 行写入前分流。有效输入启用 `dryRun=true` 时返回 HTTP 204，写入调用为零。缺省保留写入，非法输入沿用原错误。 | [输入快照](../outputs/20261203-070929-286989/requirement-input.json) · [方案 JSONL](../outputs/20261203-070929-286989/architecture-design.jsonl) · [运行报告](../outputs/20261203-070929-286989/generation-report.json) |
| [标签名称响应头](requirements/tag-definition-name-header.json) | `TagDefinitionResource.getTagDefinition` 119–127 行。启用 `includeNameHeader=true` 后，在成功响应中用 `tagDefinition.getName()` 生成 `X-Tag-Definition-Name`。共三语记录，`DefaultTagUserApi` 仍是运行时绑定未确认的候选。 | [输入快照](../outputs/20261203-070957-253149/requirement-input.json) · [方案 JSONL](../outputs/20261203-070957-253149/architecture-design.jsonl) · [运行报告](../outputs/20261203-070957-253149/generation-report.json) |
| [目录歧义](requirements/ambiguous-catalog.json) | 在 `source_retrieval` 阶段退出。失败理由给出四个并列位置，`CatalogResource.java` 的套餐 391、阶段 417、产品 443、价目表 469 行。报告保留完整候选列表。 | [输入快照](../outputs/20261203-070957-469740/requirement-input.json) · [运行报告](../outputs/20261203-070957-469740/generation-report.json) |

12 次复跑中，11 次生成设计，共 15 条记录。逐次通过 Schema、同题证据和规则引用核验，52 处证据与固定提交 Git 原文一致。歧义用例按预期退出码 1，报告保留候选。设计验收条目描述实现后的测试。

## 历史记录

以下原始运行目录在本次提交工作区缺失。保留历史路径供追溯。

### 题库原题、改写及关键约束

| 用例 | 核对的核心源码与结果 | 实际产物 |
|---|---|---|
| 插件信息指纹原题 `repo.qa.c704f9ed975d6eed48d4.en` 与改写 | 两次均命中 `PluginInfoResource.java:84–89`。85–87 行读列表并映射为 `PluginInfoJson`，88 行返回原 JSON。拟在现有响应处增加完整内容指纹，只在计算时规范顺序。 | 原题 JSONL `outputs/20261203-023456-322263/architecture-design.jsonl` · 改写 JSONL `outputs/20261203-023603-827262/architecture-design.jsonl` |
| 同一插件功能增加名称专用约束 | 同一入口。DTO `PluginInfoJson.java:31–71` 同时提供 `pluginName` 和 `version`。改为仅在 `includeFingerprint=true` 返回 `X-Plugin-Fingerprint`，只哈希排序后的名称。验收明确版本单独变化时指纹不变，改名时变化，默认无该头。 | JSONL `outputs/20261203-023653-548899/architecture-design.jsonl` · 结构化方案 `outputs/20261203-023653-548899/requirement-plan.json` · 报告 `outputs/20261203-023653-548899/generation-report.json` |
| 可用套餐响应封装原题 `repo.qa.0a9c4b8fe5df66559d14.en` 与改写 | 两次均命中 `CatalogResource.java:355–377`，覆盖 368–369 行的空数组和 371–376 行的正常列表。开关启用时返回 `items` 和本次 `count`，缺省保持原数组。验收比较 2 条与 0 条两个分支。 | 原题 JSONL `outputs/20261203-023807-203992/architecture-design.jsonl` · 改写 JSONL `outputs/20261203-023927-840089/architecture-design.jsonl` |

为账户添加邮件地址的幂等原题保存在验收批次的规则 `design.5691683568050b8e294d` 中。对应记录 `repo.qa.fbd572e52700f2c0acb0.en` 要求并发及超时重试最多写入一次，省略幂等键时沿用原流程。[验收规则](../outputs/20261202-200009-889082/design-rules.json) · [设计记录](../outputs/20261202-200009-889082/architecture-design.jsonl)

### 两个题库外需求

| 用例 | 源码证据与验收 | 实际产物 |
|---|---|---|
| 发票明细自定义字段更新的干跑 | `InvoiceItemResource.java:156–157` 经图确认到 `JaxRsResourceBase.modifyCustomFields`。在 282–283 行校验后、287 行 `customFieldUserApi.updateCustomFields` 之前加分支。有效干跑为 204 且调用次数为零；缺少字段 ID 对齐原错误；省略开关执行原写入。 | 英语 JSONL `outputs/20261203-023700-753538/architecture-design.jsonl` · 报告 `outputs/20261203-023700-753538/generation-report.json` |
| 单条标签定义的名称响应头 | `TagDefinitionResource.java:119–126` 按 ID 查询并组装成功 JSON，`TagDefinitionJson.java:65` 使用 `tagDefinition.getName()`。在成功响应构造处增加显式开关和 `X-Tag-Definition-Name`，关闭和未命中仍沿用原契约。 `DefaultTagUserApi.java:102–107` 标为尚无运行时绑定证明的源码候选。 | 三语 JSONL `outputs/20261203-023835-356849/architecture-design.jsonl` · 结构化方案 `outputs/20261203-023835-356849/requirement-plan.json` · 报告 `outputs/20261203-023835-356849/generation-report.json` |

### 旧入口与异常路径

| 验证 | 结果 | 实际报告 |
|---|---|---|
| 账户元数据 | 查询命中按 `includeLookupMeta=true` 返回 `FOUND`，原错误保留。 | 报告 `outputs/20261203-023157-147858/generation-report.json` |
| 目录无事件 | 简中，`CatalogResource.java:391–393`，默认纯文本 400。 | 报告 `outputs/20261203-023241-728563/generation-report.json` |
| 目录已取消 | 印地语，`CatalogResource.java:396–399`，默认纯文本 400。 | 报告 `outputs/20261203-023329-249938/generation-report.json` |
| 目录查询参数诊断 | 三语，保持默认 400，仅在 `diagnostics=true` 返回结构化内容。 | 报告 `outputs/20261203-023405-123117/generation-report.json` |
| 歧义输入 | 退出码 1，列出套餐、阶段、产品和价目表四个候选。 | 报告 `outputs/20261203-022027-760397/generation-report.json` |
| 模型配置缺失 | 指向不存在的临时模型路径后，退出码 1，阶段为 `model_startup`，明确缺少可加载的 `REQUIREMENT_MODEL_DIR`。 | 报告 `outputs/20261203-020813-542686/generation-report.json` |
| 自动出题回归 | `--auto-pilot 1 1` 生成两题和六条三语记录，报告附划分。 | 报告 `outputs/20261203-020750-364893/generation-report.json` |

回归测试 48 项通过。选用的 11 次外部运行共 15 条记录，逐项通过 Schema、引用和同题证据核验。52 处证据已逐字节对照固定提交的 Git 原文。两组原题和改写分别共享相同入口、证据和验收数组。模型在早期尝试中曾输出无效结构、未核实的现状或丢失译文中的字面量。最终抽查覆盖两个原设计类型和两个题库外功能。其他自由需求的模型草案仍需按源码审阅。
