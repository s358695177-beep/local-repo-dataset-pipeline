# Astra 设计参考答案改进的小规模验证集对照

[English](astra-design-v2-pilot.en.md) · **简体中文** · [हिन्दी](astra-design-v2-pilot.hi.md)

[查看原始报告](../../outputs/20261202-200009-889082/finetuning/astra-design-v2-pilot/report.md) · [当前实验复跑命令](../submission-checklist.md#astra-实验复跑)。下文保留历史执行命令。

**两组训练与评测均已完成。本轮未达到采用改进版的条件。** 盲评验收合计从 **5/48** 提高到 **6/48**，完整验收为 **0/24 → 0/24**。源码落点 **22/48 → 21/48**，分支判断 **11/48 → 10/48**。印地语验收维持 **0/16**。样本范围为 8 道独立设计题及其三语版本。

## 验证集与参考改写

用种子 `20261202` 从按 ID 排序的 40 个设计来源组中抽取 8 个组。验证集保留每题三语共 24 条。组内另有 42 条业务记录，也从两组训练和校准候选中一起移出。验证清单在训练和改写开始前锁定，SHA-256 为 `408a47c90f0494d23aa4bfb939193650c0815b2e4a15418dc5de8ad882ed3855`。原测试集和此前诊断的 10 条印地语记录继续作为历史评测，本轮仅对锁定验证集做了推理和评分。[锁定验证清单](../../outputs/20261202-200009-889082/finetuning/astra-design-v2-pilot/validation-manifest.json) · [验证数据](../../outputs/20261202-200009-889082/finetuning/astra-design-v2-pilot/validation.jsonl)

两组共用剩余 318 条记录，每语言 106 条。其中业务 222 条，设计 96 条。改进组只更新设计记录的 `output`，保留原 JSON 字段及其顺序。对全部 32 道设计题逐条核对题面、现有调用、三语触发和预期，实测校验了固定提交的 240 处三语源码片段，涉及 11 个 Java 文件。文本改写把验收落实为可观测行为。三组原审计缺口还同步补足了拟议规则和对应的设计推导，避免验收引用未定义规则。两组训练记录通过 schema、配对 ID、组隔离和字段对照核验。[改写前后及理由](../../outputs/20261202-200009-889082/finetuning/astra-design-v2-pilot/reference-rewrites.jsonl) · [源码核验记录](../../outputs/20261202-200009-889082/finetuning/astra-design-v2-pilot/rewrite-report.json) · [上一轮监督审计](../../outputs/20261202-200009-889082/finetuning/astra-design-diagnostic/report.md)

- 授权捕获和完成交易显式比较正文 `paymentId` 与解析后的付款，并验证允许的插件名。测试分别断言 `400 PAYMENT_ID_MISMATCH` 和 `400 PLUGIN_NOT_ALLOWED`，以及失败时没有交易写入。保留 ID 和外部键的现有委派。
- 刷新付款方式以账户租户启用的插件作为拟议规则。无 `pluginName` 继续走原无名重载，合法插件走命名重载，异租户插件返回 `400 PLUGIN_NOT_AVAILABLE` 且不调用两种重载。默认成功仍返回 `204`。
- 其余设计题按需求加上可断言的返回和值变化。例如用同键变金额核对迁移发票是否返回 409 且只创建一张。查询有合法空返回时，明确区分空列表、命中和依赖异常。

## 两组实际运行

两组均从同一原始 Qwen2.5-1.5B-Instruct 离线加载。每组使用相同次序、种子、AdamW、学习率 `2e-4`、BF16、batch size 1、梯度累积 8、训练 rank 4 和目标层 `q_proj`、`v_proj`。均运行 1 个 epoch，前 39 次更新各累积 8 条，最后一次 6 条。校准使用共享训练顺序中的前 8 条业务记录及其原始助手文本。初始 Astra 权重文件的 SHA-256 两组相同。转换后的两个 rank 8 适配器均用重新加载的原始权重核对了 112 个张量。推理沿用原题与源码证据的聊天模板、贪婪解码、左填充和 batch size 8，两个组均使用 `max_new_tokens=1536`。[对照组实跑报告](../../outputs/20261202-200009-889082/finetuning/astra-design-v2-pilot/control/run-report.json) · [改进组实跑报告](../../outputs/20261202-200009-889082/finetuning/astra-design-v2-pilot/improved/run-report.json)

| 训练指标 | 对照组 | 改进组 |
|---|---:|---:|
| 完成记录与更新次数 | 318 · 40 | 318 · 40 |
| 简体中文有效监督 token | 42,657 | 42,772 |
| 英文有效监督 token | 40,820 | 40,834 |
| 印地语有效监督 token | 90,284 | 91,419 |
| 训练最长完整序列 | 2,677 | 2,329 |
| 训练截断 | 0/318 | 0/318 |
| 训练、校准及导出用时 | 270.24 秒 | 309.37 秒 |
| 训练阶段峰值，PyTorch 已分配 / 已保留 MiB | 4,607 / 7,334 | 4,246 / 6,634 |
| 重新加载及验证集推理用时 | 147.83 秒 | 213.44 秒 |

在项目根目录执行的命令如下。各训练和评测命令均退出为 0。

```powershell
$run = 'outputs/20261202-200009-889082'
$script = 'finetuning/astra_design_v2_pilot.py'
.\.train-venv\Scripts\python.exe -B -u $script --run-dir $run --stage prepare
.\.train-venv\Scripts\python.exe -B -u $script --run-dir $run --stage train --arm control
.\.train-venv\Scripts\python.exe -B -u $script --run-dir $run --stage evaluate --arm control
.\.train-venv\Scripts\python.exe -B -u $script --run-dir $run --stage rewrite --source-repo D:/Helltravel/HSBCDREAM/source-repos/killbill
.\.train-venv\Scripts\python.exe -B -u $script --run-dir $run --stage train --arm improved
.\.train-venv\Scripts\python.exe -B -u $script --run-dir $run --stage evaluate --arm improved
```

## 盲评结果

两组各生成 24/24 份答案，截断均为 0/24。每条记录用种子和 record_id 派生的独立序列打乱两组答案，呈现为 A/B。48 条评分按已有设计细则和事先列出的源码指标完成并锁定，再打开组别映射。源码落点和分支判断均按 0–2 分记录，和 6 分制设计总分分开。JSON 解析率按完整答案是对象计算，也接受单个 JSON 代码围栏。[盲评细则](../../outputs/20261202-200009-889082/finetuning/astra-design-v2-pilot/validation-scoring-rubric.md) · [盲评锁定文件](../../outputs/20261202-200009-889082/finetuning/astra-design-v2-pilot/blind-scores.lock.jsonl) · [解盲映射](../../outputs/20261202-200009-889082/finetuning/astra-design-v2-pilot/blind-manifest.json) · [逐题评分](../../outputs/20261202-200009-889082/finetuning/astra-design-v2-pilot/validation-scores.jsonl)

| 语言或范围 | 每组分母 | 验收合计 | 完整验收 | 设计总分 | 源码落点 | 分支判断 | JSON 可解析 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 总计 | 24 | 5/48 → 6/48 | 0/24 → 0/24 | 39/144 → 41/144 | 22/48 → 21/48 | 11/48 → 10/48 | 11/24 → 12/24 |
| 简体中文 | 8 | 4/16 → 3/16 | 0/8 → 0/8 | 17/48 → 18/48 | 9/16 → 9/16 | 4/16 → 5/16 | 4/8 → 4/8 |
| 英文 | 8 | 1/16 → 3/16 | 0/8 → 0/8 | 14/48 → 15/48 | 10/16 → 9/16 | 4/16 → 3/16 | 3/8 → 3/8 |
| 印地语 | 8 | 0/16 → 0/16 | 0/8 → 0/8 | 8/48 → 8/48 | 3/16 → 3/16 | 3/16 → 2/16 | 4/8 → 5/8 |

箭头表示对照组到改进组。下表依次为改进组相对对照组的胜、平、负。独立题行按每题三语总和比较。

| 范围 | 对数 | 验收 | 设计总分 | 源码落点 | 分支判断 |
|---|---:|---:|---:|---:|---:|
| 全部同语种记录 | 24 | 3 / 19 / 2 | 6 / 12 / 6 | 3 / 17 / 4 | 4 / 15 / 5 |
| 简体中文 | 8 | 1 / 5 / 2 | 3 / 2 / 3 | 1 / 6 / 1 | 1 / 7 / 0 |
| 英文 | 8 | 2 / 6 / 0 | 3 / 2 / 3 | 1 / 5 / 2 | 2 / 3 / 3 |
| 印地语 | 8 | 0 / 8 / 0 | 0 / 8 / 0 | 1 / 6 / 1 | 1 / 5 / 2 |
| 独立题合计 | 8 | 2 / 5 / 1 | 4 / 2 / 2 | 2 / 3 / 3 | 2 / 3 / 3 |

### 代表性进退步

- **进步，英文账户读取 `repo.qa.3c072531438af21309df.en`。** 验收 0 → 1，设计 1 → 4。改进组指出命中时构建并保留 `AccountJson`，再加 `FOUND`，与 `AccountResource.java:212–215` 的成功落点相符。它同时虚构查找失败后调用 `auditUserApi.getAccountByKey`，原实现的外部键入口使用 `accountUserApi`，且缺失账户沿用失败路径。
- **进步，中文服务包字段读取 `repo.qa.6a134b5baaa0e508604f.zh-cn`。** 验收 0 → 1，设计 1 → 4。改进组为命中返回原数据加 `FOUND` 提供具体预期，并辨认基类与 `ObjectType.BUNDLE` 的读取链。默认响应、合法空列表和失败对照仍未覆盖。
- **退步，中文插件信息指纹 `repo.qa.c704f9ed975d6eed48d4.zh-cn`。** 验收 1 → 0，设计 4 → 1。对照组至少比较内容不变与改变的两次读取。改进组只把 `PluginInfoResource.java:85–87` 已有的不可变列表映射当成改动，遗漏指纹与验收。
- **源码退步，英文税项对账 `repo.qa.54d3b8de26215b2008b0.en`。** 验收仍为 0，设计 3 → 1。对照组把对账安排在插入和提交前。改进组预期成功 201 及插入异常统一为 400，而 `InvoiceResource.java:650–655` 的可见成功路径返回 200，异常预期也无证据。

小样本中验收合计只增加 1 分，新增得分为部分验收。源码落点和分支判断均下降，所以未通过预先约定的采用门槛。[机器汇总与门槛判定](../../outputs/20261202-200009-889082/finetuning/astra-design-v2-pilot/validation-summary.json) · [对照组答案](../../outputs/20261202-200009-889082/finetuning/astra-design-v2-pilot/control/astra-test-answers.jsonl) · [改进组答案](../../outputs/20261202-200009-889082/finetuning/astra-design-v2-pilot/improved/astra-test-answers.jsonl)
