"""Compose source-backed business answers and design proposals in three languages."""


import re
from typing import NamedTuple

from dataset_validation import LANGUAGES


EFFECTS = {
    "view": ("此处返回视图名 `{0}`。", "The handler returns the view name `{0}`.",
             "हैंडलर दृश्य का नाम `{0}` लौटाता है।"),
    "response": ("该分支返回 HTTP {0}（{1}）。", "The branch returns HTTP {0} ({1}).",
                 "यह शाखा HTTP {0} ({1}) लौटाती है।"),
    "empty": ("返回 HTTP 200，响应体为空列表。", "The response is HTTP 200 with an empty list.",
              "जवाब में HTTP 200 और एक खाली सूची मिलती है।"),
    "throw": ("抛出 `{0}`，错误码为 `{1}`。", "It throws `{0}` with error code `{1}`.",
              "यह त्रुटि कोड `{1}` के साथ `{0}` उठाती है।"),
    "select": ("调用 `{0}` 并使用其返回值。", "It calls `{0}` and uses the result.",
               "यह `{0}` को कॉल करके उसके परिणाम का उपयोग करती है।"),
    "call": ("此分支调用 `{0}`。", "The branch calls `{0}`.", "यह शाखा `{0}` को कॉल करती है।"),
}

QA = {
    "zh-CN": (
        "在 `{entry}` 处理请求时，若{condition}，系统会怎样处理？",
        "在 `{entry}` 处理查询时，系统会怎样根据{condition}选择数据来源？",
        " 且 ", "{check} 成立", "执行进入 {check}",
        "依次检查条件：{condition}。", "当执行到这些判断且条件都满足时，进入所问分支。",
        "执行条件成立一侧的语句。", "当{condition}时，{effect}",
    ),
    "en": (
        "When `{entry}` handles a request and {condition}, what does the system do?",
        "When handling a query in `{entry}`, how does the system choose a data source based on whether {condition}?",
        " and ", "{check} is true", "execution reaches {check}",
        "Check the conditions in order: {condition}.", "If execution reaches these checks and all conditions hold, the branch is taken.",
        "Execute the statement on the true path.",
        "When {condition}, execution takes the true branch. {effect}",
    ),
    "hi": (
        "`{entry}` में अनुरोध संसाधित करते समय यदि {condition}, तो सिस्टम क्या करता है?",
        "`{entry}` में क्वेरी संसाधित करते समय {condition} या नहीं, इसके आधार पर सिस्टम डेटा का स्रोत कैसे चुनता है?",
        " और ", "{check} सत्य है", "निष्पादन {check} में पहुँचता है",
        "शर्तों को क्रम से जाँचें: {condition}।", "निष्पादन इन जाँचों तक पहुँचे और सभी शर्तें पूरी हों, तो संबंधित शाखा चलती है।",
        "शर्त पूरी होने वाली शाखा का निर्देश चलाएँ।",
        "जब {condition}, तब संबंधित शाखा चलती है। {effect}",
    ),
}

ELSE_BRANCH = {
    "zh-CN": "条件为假时，执行 `else` 分支。",
    "en": "If the condition is false, execution takes the `else` branch.",
    "hi": "शर्त असत्य होने पर `else` शाखा चलती है।",
}

def claim(statement, *ids):
    return {"statement": statement, "evidence_ids": list(ids or ("rule",))}


def reasoning(check, result, *ids):
    return {"condition_or_call": check, "conclusion": result, "evidence_ids": list(ids or ("rule",))}


def condition_text(topic, language, conditions=None):
    _, _, joiner, check, handler, *_ = QA[language]
    return joiner.join((handler if item.startswith("catch (") else check).format(check=f"`{item}`")
                       for item in (topic.conditions if conditions is None else conditions))


def effect_text(effect, language):
    kind, *args = effect
    return EFFECTS[kind][LANGUAGES.index(language)].format(*args)


def compose_business(facts, trace):
    return {"answer": " ".join(fact["statement"] for fact in facts), "facts": facts, "reasoning_trace": trace}


def qa_content(topic, language):
    question, selection, _, _, _, check, conclusion, true_path, result = QA[language]
    condition = condition_text(topic, language)
    effects = [effect_text(effect, language) for effect in topic.effects]
    ask = (selection if len(effects) == 2 else question).format(entry=topic.label, condition=condition)
    trace = [reasoning(check.format(condition=condition), conclusion), reasoning(true_path, effects[0])]
    facts = [claim(result.format(condition=condition, effect=effects[0]))]
    if len(effects) == 2:
        false_path = ELSE_BRANCH[language]
        alternative = f"{false_path} {effects[1]}"
        facts.append(claim(alternative))
        trace.append(reasoning(false_path, effects[1]))
    return ask, compose_business(facts, trace)


SUBJECTS = {
    "PaymentMethod": ("付款方式", "payment method", "भुगतान विधि"),
    "PaymentTransaction": ("付款交易", "payment transaction", "भुगतान लेनदेन"),
    "Subscription": ("订阅", "subscription", "सदस्यता"),
    "Bundle": ("服务包", "bundle", "सेवा बंडल"),
    "InvoiceItem": ("发票明细", "invoice item", "बिल मद"),
    "InvoicePayment": ("发票付款", "invoice payment", "बिल भुगतान"),
    "Invoice": ("发票", "invoice", "बिल"),
    "Payment": ("付款", "payment", "भुगतान"),
    "Credit": ("账户信用额", "credit", "खाता क्रेडिट"),
    "CBA": ("账户信用余额", "credit balance", "खाते का क्रेडिट शेष"),
    "Catalog": ("产品目录", "catalog", "उत्पाद कैटलॉग"),
    "Plan": ("套餐", "plan", "प्लान"),
    "PriceList": ("价目表", "price list", "मूल्य सूची"),
    "Phase": ("套餐阶段", "plan phase", "प्लान चरण"),
    "Product": ("产品", "product", "उत्पाद"),
    "Overdue": ("逾期账务", "overdue billing", "बकाया बिलिंग"),
    "OverdueConfig": ("逾期配置", "overdue configuration", "बकाया नीति का कॉन्फ़िगरेशन"),
    "ExternalCharges": ("外部费用项", "external invoice charges", "बिल के बाहरी शुल्क"),
    "TaxItems": ("税费项", "invoice tax items", "बिल की कर मदें"),
    "Usage": ("计费用量", "billable usage", "बिल योग्य उपयोग"),
    "Email": ("账户电子邮箱", "account email", "खाते का ईमेल"),
    "Account": ("账户", "account", "खाता"),
    "TagDefinition": ("标签定义", "tag definition", "टैग परिभाषा"),
    "CustomField": ("自定义字段", "custom field", "कस्टम फ़ील्ड"),
    "Tags": ("业务标签", "tags", "टैग"),
    "BlockingState": ("阻断状态", "blocking state", "ब्लॉकिंग स्टेटस"),
    "AuditLogsWithHistory": ("审计历史", "audit history", "ऑडिट इतिहास"),
    "AuditLogs": ("审计日志", "audit logs", "ऑडिट लॉग"),
    "Block": ("服务阻断", "service block", "सेवा रोक"),
    "Authorization": ("付款授权", "payment authorization", "भुगतान प्राधिकरण"),
    "Chargeback": ("拒付", "chargeback", "चार्जबैक"),
    "ChargebackReversal": ("拒付撤销", "chargeback reversal", "चार्जबैक रिवर्सल"),
    "Gateway": ("支付网关", "payment gateway", "भुगतान गेटवे"),
    "Transaction": ("交易", "transaction", "लेनदेन"),
}
OPERATIONS = {
    "save": ("保存", "save", "सहेजना"),
    "get": ("读取", "read", "पढ़ना"), "search": ("搜索", "search", "खोजना"),
    "create": ("创建", "create", "बनाना"), "add": ("新增", "add", "जोड़ना"),
    "delete": ("删除", "delete", "हटाना"), "remove": ("移除", "remove", "हटाना"),
    "modify": ("修改", "modify", "बदलना"), "update": ("更新", "update", "अपडेट करना"),
    "rename": ("重命名", "rename", "नाम बदलना"),
    "close": ("关闭", "close", "बंद करना"), "transfer": ("转移", "transfer", "स्थानांतरित करना"),
    "rebalance": ("重新分配", "rebalance", "फिर से बाँटना"), "pay": ("结算", "pay", "चुकाना"),
    "pause": ("暂停", "pause", "रोकना"), "resume": ("恢复", "resume", "फिर शुरू करना"),
    "commit": ("确认", "commit", "पक्का करना"), "void": ("撤销", "void", "रद्द करना"),
    "record": ("记录", "record", "दर्ज करना"), "generate": ("生成", "generate", "तैयार करना"),
    "refresh": ("刷新", "refresh", "रीफ़्रेश करना"), "set": ("设置", "set", "सेट करना"),
    "build": ("构建", "build", "बनाना"), "upload": ("上传", "upload", "अपलोड करना"),
    "validate": ("验证", "validate", "सत्यापित करना"), "capture": ("请款", "capture", "कैप्चर करना"),
    "refund": ("退款", "refund", "रिफंड करना"), "chargeback": ("处理拒付", "handle a chargeback for", "चार्जबैक संभालना"),
    "cancel": ("取消", "cancel", "रद्द करना"), "uncancel": ("撤回取消", "withdraw the cancellation of", "रद्दीकरण वापस लेना"),
    "undo": ("撤销变更", "undo a change to", "बदलाव वापस लेना"), "change": ("变更", "change", "बदलना"),
    "adjust": ("调整", "adjust", "समायोजित करना"), "notify": ("通知", "notify about", "सूचना देना"),
    "process": ("处理", "process", "संसाधित करना"), "complete": ("完成", "complete", "पूरा करना"),
}


def words(value):
    return re.findall(r"[A-Z]+(?=[A-Z][a-z]|$)|[A-Z]?[a-z]+|\d+", value)


def caller_scenario(entry, operations, index):
    operation = operations[index]
    return (f"业务人员要{operation}，调用了 `{entry}`。",
            f"A caller wants to {operation} and sends the request to `{entry}`.",
            f"कॉलर {operation} चाहता है और `{entry}` को अनुरोध भेजता है।")[index]


def localized_scenario(topic, idx):
    method = topic.method["name"]
    verb = topic.action_hint or words(method)[0].lower()
    # Compound operations name a changed/read facet as well as the entity that owns it.
    subject_keys = sorted((key for key in SUBJECTS if key in method),
                          key=lambda key: (method.index(key), -len(key)))
    resource = re.sub(r"(?:Resource|Controller|Listener|Handler)$", "", topic.resource)
    call_text = topic.effects[0][1] if topic.call else ""
    if verb == "create" and "ChargebackReversal" in subject_keys:
        return caller_scenario(topic.label, ("撤销已有拒付", "reverse an existing chargeback",
                                            "मौजूदा चार्जबैक को उलटना"), idx)
    facet = next((key for key in ("AuditLogsWithHistory", "AuditLogs", "BlockingState", "Tags", "CustomField")
                  if key in method or key in call_text), None)
    qualifier = next((key for key in subject_keys if key != facet and (not facet or key not in facet
                     and facet not in key)), None) or resource
    if facet and qualifier in SUBJECTS and qualifier != facet:
        owner = SUBJECTS[qualifier]
        field = SUBJECTS[facet]
        if facet == "Tags":
            field = ("标签", "tags", "टैग")
        hindi_owner = {"खाता": "खाते", "बिल मद": "बिल मद", "सेवा बंडल": "सेवा बंडल"}.get(owner[2], owner[2])
        subject = (owner[0] + field[0], f"{owner[1]} {field[1]}", f"{hindi_owner} के {field[2]}")[idx]
        if verb == "add" and facet == "BlockingState":
            return caller_scenario(topic.label, (f"给已有{owner[0]}添加{field[0]}",
                                                   f"add a {field[1]} to an existing {owner[1]}",
                                                   f"मौजूदा {hindi_owner} में {field[2]} जोड़ना"), idx)
    else:
        key = subject_keys[0] if subject_keys else resource
        # A selector suffix identifies the lookup input, not the returned object.
        subject = SUBJECTS.get(key,
                               (f"`{resource}` 相关记录", f"`{resource}` records", f"`{resource}` के रिकॉर्ड"))[idx]
        if key in {"Plan", "Phase", "Product", "PriceList"} and "ForSubscriptionAndDate" in method:
            subject = (f"指定日期的订阅对应的{subject}", f"the subscription's {subject} for a specified date",
                       f"निर्दिष्ट तारीख पर सदस्यता से संबंधित {subject}")[idx]
        if verb == "upload" and "Xml" in method:
            subject = f"{subject} XML"
    action = OPERATIONS.get(verb, OPERATIONS["process"])[idx]
    if topic.event:
        event = f"`{topic.event}`"
        return (f"系统收到 {event} 业务事件。", f"The system receives the {event} business event.",
                f"सिस्टम को {event} व्यावसायिक इवेंट मिलता है।")[idx]
    zh_action = f"撤回{subject}的取消" if verb == "uncancel" and idx == 0 else action + subject
    return (f"业务人员要{zh_action}，调用了 `{topic.label}`。",
            f"A caller wants to {action} {subject} and sends the request to `{topic.label}`.",
            f"कॉलर {subject} पर यह कार्रवाई करना चाहता है — {action}। वह `{topic.label}` को अनुरोध भेजता है।")[idx]


def switch_qa(topic, language):
    idx = LANGUAGES.index(language)
    selector, arms, default = topic.dispatch
    question, check, route, other = (
        (f"根据 `{selector}` 的取值，实际执行业务操作的调用分别是什么？",
         f"按 `{selector}` 选择分支。", "`{value}` 分支调用 `{call}`。", "其他值若进入 `default`，执行默认分支。"),
        (f"Which call performs the operation for each value of `{selector}`?",
         f"Select the branch using `{selector}`.", "The `{value}` branch calls `{call}`.",
         "Any other value that reaches `default` follows the default branch."),
        (f"`{selector}` के हर मान पर व्यावसायिक कार्रवाई कौन-सी कॉल करती है?",
         f"`{selector}` से शाखा चुनें।", "`{value}` शाखा `{call}` को कॉल करती है।",
         "`default` तक पहुँचने वाले बाकी मान डिफ़ॉल्ट शाखा में जाते हैं।"),
    )[idx]
    effects = [route.format(value=value, call=call) for value, call in arms]
    facts = [claim(effect) for effect in effects]
    trace = [reasoning(check, effect) for effect in effects]
    if default:
        effect = effect_text(default, language)
        facts.append(claim(f"{other} {effect}"))
        trace.append(reasoning(other, effect))
    return f"{localized_scenario(topic, idx)} {question}", compose_business(facts, trace)


def workflow_qa(topic, language):
    idx = LANGUAGES.index(language)
    guard = condition_text(topic, language)
    scenario = localized_scenario(topic, idx)
    call = f"`{topic.effects[0][1]}`"
    name = f"`{topic.call['name']}`"
    entry = f"`{topic.label}`"
    question, invoke, premise, dispatch = (
        ("处理这项业务时，哪一调用承担实际读取或提交，它接收什么？", "此处调用 {call}。",
         "请求或事件进入 {entry}。", "执行到该语句时，把下列业务输入交给 {name}：{args}。"),
        ("Which dependency call handles the operation, and which inputs does it receive?", "This site invokes {call}.",
         "The request or event enters {entry}.", "At this statement the following inputs are passed to {name}: {args}."),
        ("इस कार्रवाई के लिए किस निर्भरता को कौन-से इनपुट दिए जाते हैं?", "इस बिंदु पर {call} को कॉल किया जाता है।",
         "अनुरोध या इवेंट {entry} में आता है।", "इस निर्देश पर {name} को ये इनपुट दिए जाते हैं: {args}।"),
    )[idx]
    outcome = invoke.format(call=call)
    premise = premise.format(entry=entry)
    scope = ("该入口处理所述业务请求。", "This handler is the entry point for the scenario.",
             "यह हैंडलर इस मामले का प्रवेश बिंदु है।")[idx]
    trace = [reasoning(premise, scope, "entry")]
    facts = []
    for index, (kind, _, _, detail, operation, _) in enumerate(topic.context, 1):
        evidence_id = f"context-{index}"
        if kind == "setup":
            setup = (f"先执行 `{operation}`，将结果绑定到 `{detail}`。",
                     f"First evaluate `{operation}` and bind the result to `{detail}`.",
                     f"पहले `{operation}` चलाकर नतीजा `{detail}` में रखें।")[idx]
            prepared = (f"实际操作使用 `{detail}`。", f"The operation uses `{detail}`.",
                        f"कार्रवाई `{detail}` का उपयोग करती है।")[idx]
            trace.append(reasoning(setup, prepared, evidence_id, "rule"))
        else:
            condition = condition_text(topic, language, detail)
            effect = effect_text(operation, language)
            blocked = (f"如果{condition}，先在前置检查处中止。{effect}",
                       f"If {condition}, the earlier check stops the request. {effect}",
                       f"अगर {condition}, तो पहले की जाँच अनुरोध रोक देती है। {effect}")[idx]
            trace.append(reasoning(condition, blocked, evidence_id))
            facts.append(claim(blocked, evidence_id))
    if facts:
        outcome = (
            f"若执行越过前面的提前返回，则{outcome}",
            f"If execution proceeds past those earlier returns, it invokes {call}.",
            f"यदि निष्पादन पहले के रिटर्न से आगे बढ़े, तो {call} को कॉल किया जाता है।",
        )[idx]
    if guard:
        when, reach = (
            (f"当{guard}时，", "控制流走到包含调用的分支。"),
            (f"When {guard}, ", "If execution reaches the check, this selects the branch containing the call."),
            (f"जब {guard}, तब ", "निष्पादन कॉल वाली शाखा में जाता है।"),
        )[idx]
        question = when + question[0].lower() + question[1:] if language == "en" else when + question
        trace.append(reasoning(guard, reach))
    args = ", ".join(f"`{value}`" for value in topic.arguments)
    input_step = dispatch.format(name=name, args=args) if args else outcome
    result_fact = None
    if topic.result:
        if topic.result[0] == "bind":
            variable = f"`{topic.result[1]}`"
            result_fact = (f"返回值写入 {variable}。", f"The result is assigned to {variable}.",
                           f"नतीजा {variable} में रखा जाता है।")[idx]
        else:
            result_fact = ("处理函数直接返回调用结果。", "The handler returns the call result directly.",
                           "हैंडलर सीधे कॉल का नतीजा लौटाता है।")[idx]
    trace.append(reasoning(input_step, outcome))
    if result_fact:
        trace.append(reasoning(name, result_fact))
    if topic.target:
        target = f"`{topic.target['owner'].rsplit('.', 1)[-1]}.{topic.target['name']}`"
        target_fact = (f"静态调用图把此调用解析到 {target}。",
                       f"The static call graph resolves this call site to {target}.",
                       f"स्थिर कॉल ग्राफ इस कॉल को {target} से जोड़ता है।")[idx]
        trace.append(reasoning(name, target_fact, "rule", "call-target"))
    else:
        target_fact = None
    facts.append(claim(outcome))
    if result_fact:
        facts.append(claim(result_fact))
    if target_fact:
        facts.append(claim(target_fact, "rule", "call-target"))
    if topic.downstream:
        name = f"`{topic.downstream['name']}`"
        next_fact = (f"这个已解析的方法体还在所引源码中调用 {name}。",
                     f"The resolved method body also contains the cited call to {name}.",
                     f"जिस मेथड का स्रोत मिला है, उसमें {name} की दी गई कॉल भी है।")[idx]
        trace.append(reasoning(name, next_fact, "call-target", "downstream"))
        facts.append(claim(next_fact, "call-target", "downstream"))
    for index, (getter, value, _, _) in enumerate(topic.scope, 1):
        scope_fact = (f"共享操作调用 `{getter}()`，此入口的实现返回 `{value}`。",
                      f"The shared operation calls `{getter}()`, whose implementation for this entry returns `{value}`.",
                      f"साझा कार्रवाई `{getter}()` को कॉल करती है। इस प्रवेश का कार्यान्वयन `{value}` लौटाता है।")[idx]
        facts.append(claim(scope_fact, "downstream", f"object-scope-{index}"))
        trace.append(reasoning(f"`{getter}()`", scope_fact, "downstream", f"object-scope-{index}"))
    return f"{scenario} {question}", compose_business(facts, trace)


class DesignPhrases(NamedTuple):
    goal: tuple[str, ...]
    tradeoff: tuple[str, ...]
    action: tuple[str, ...] = ()
    checks: tuple[tuple[tuple[str, ...], tuple[str, ...]], ...] = ()
    summary: tuple[str, ...] = ()
    policy: tuple[str, ...] = ()


BRANCH_RULES = {
    'empty-envelope': DesignPhrases(
        goal=('为 `{entry}` 增加可选查询响应封装，让调用方同时读取结果条目和本次返回数量。请说明接口、实现落点、兼容性和验收条件。',
         'Add an optional response envelope to `{entry}` so callers can read the items and the number returned '
         'in one response. Describe the API, where the change goes, compatibility, and acceptance criteria.',
         '`{entry}` में वैकल्पिक प्रतिक्रिया आवरण जोड़ें, ताकि कॉल करने वाला एक ही जवाब में परिणामों की सूची '
         'और लौटाए गए परिणामों की संख्या पढ़ सके। API, बदलाव की जगह, संगतता और स्वीकृति मानदंड बताएँ।'),
        action=('在 `{entry}` 完成查询及列表转换后统一构造成功响应，让提前返回的空结果也经过此响应构造。`includeCount=true` 时以最终列表的长度填充 '
         '`returnedCount`。缺省或为 `false` 时直接序列化列表。',
         'In `{entry}`, build successful responses in one place after querying and mapping the list. Route the '
         'early empty result through the same code. With `includeCount=true`, set `returnedCount` to the final '
         'list length. When absent or false, serialize the list directly.',
         '`{entry}` में क्वेरी चलाने और सूची तैयार करने के बाद सफल जवाब एक ही जगह बनाएँ। जल्दी लौटाए जाने वाले '
         'खाली परिणाम के लिए भी उसी कोड का उपयोग करें। `includeCount=true` पर `returnedCount` में अंतिम सूची '
         'की लंबाई रखें। पैरामीटर न होने या `false` होने पर सूची को सीधे JSON में लौटाएँ।'),
        tradeoff=('查询参数允许调用方逐步迁移。为所有请求统一返回对象会破坏依赖 JSON 数组的客户端。',
         'The query parameter lets callers migrate gradually. Returning an object for every request would '
         'break clients that expect a JSON array.',
         'क्वेरी पैरामीटर से क्लाइंट धीरे-धीरे नए प्रारूप पर जा सकते हैं। हर अनुरोध पर ऑब्जेक्ट लौटाने से JSON '
         'ऐरे की अपेक्षा रखने वाले क्लाइंट प्रभावित होंगे।'),
        summary=('在 `{entry}` 增加 `includeCount` 查询参数。启用时返回包含 `items` 和 `returnedCount` 的对象。',
         'Add an `includeCount` query parameter to `{entry}`. When enabled, return an object containing '
         '`items` and `returnedCount`.',
         '`{entry}` में `includeCount` क्वेरी पैरामीटर जोड़ें। इसे चालू करने पर `items` और `returnedCount` '
         'वाला ऑब्जेक्ट लौटाएँ।'),
        policy=('空结果仍为 HTTP 200。默认返回原有列表。保持查询范围和现有异常处理。',
         'Empty results still return HTTP 200. Return the existing list by default. Preserve query scope and '
         'existing exception handling.',
         'खाली परिणामों पर HTTP 200 बना रहे। डिफ़ॉल्ट रूप से मौजूदा सूची लौटाएँ। क्वेरी का दायरा और अपवादों का '
         'मौजूदा प्रबंधन बनाए रखें।'),
    ),
    'diagnostics': DesignPhrases(
        goal=('为 `{entry}` 的拒绝条件增加可选的机器可读诊断，便于客户端识别失败原因。请说明接口、实现落点、兼容性和验收条件。',
         'Add optional machine-readable diagnostics to a rejection in `{entry}` so clients can identify the '
         'cause. Describe the API, where the change goes, compatibility, and acceptance criteria.',
         '`{entry}` में अनुरोध अस्वीकार होने पर वैकल्पिक मशीन-पठनीय जानकारी दें, ताकि क्लाइंट कारण पहचान सके। '
         'API, बदलाव की जगह, संगतता और स्वीकृति मानदंड बताएँ।'),
        action=('在 `{entry}` 的原 400 分支检查 `Accept`。客户端显式接受 `application/problem+json` 时构造带稳定错误码的诊断，其余请求返回原响应。',
         'Check `Accept` in the existing 400 branch in `{entry}`. Build a diagnostic containing a stable error '
         'code for clients that explicitly accept `application/problem+json`. Return the original response for '
         'other requests.',
         '`{entry}` की मौजूदा 400 शाखा में `Accept` देखें। जो क्लाइंट स्पष्ट रूप से `application/problem+json` '
         'स्वीकार करते हैं, उन्हें स्थिर त्रुटि कोड के साथ जानकारी दें। बाकी अनुरोधों पर पुराना जवाब लौटाएँ।'),
        tradeoff=('使用 `Accept` 协商可逐步迁移。直接替换响应体会影响依赖原表示的客户端。',
         'Negotiating with `Accept` allows gradual adoption. Replacing the response body directly would affect '
         'clients that depend on the original representation.',
         '`Accept` से प्रारूप चुनने पर क्लाइंट धीरे-धीरे बदलाव अपना सकते हैं। सीधे प्रतिक्रिया का प्रारूप '
         'बदलने से पुराने प्रारूप पर निर्भर क्लाइंट प्रभावित होंगे।'),
        summary=('在 `{entry}` 的现有 400 分支提供可协商的结构化错误。',
         'Offer a negotiated structured error from the existing 400 branch in `{entry}`.',
         '`{entry}` की मौजूदा 400 शाखा में क्लाइंट के अनुरोध पर संरचित त्रुटि दें।'),
        policy=('保留原有拒绝条件和 HTTP 400。诊断只返回稳定错误码和字段名。',
         'Preserve the rejection condition and HTTP 400. Include only stable error codes and field names in '
         'diagnostics.',
         'अस्वीकृति की शर्त और HTTP 400 बनाए रखें। जानकारी में केवल स्थिर त्रुटि कोड और फ़ील्ड के नाम दें।'),
    ),
    'selection-provenance': DesignPhrases(
        goal=('让 `{entry}` 可选地告知客户端本次使用了默认查询还是显式限定查询。请说明接口、实现落点、兼容性和验收条件。',
         'Let `{entry}` optionally tell callers whether it used the default query or an explicitly scoped '
         'query. Describe the API, where the change goes, compatibility, and acceptance criteria.',
         '`{entry}` में वैकल्पिक रूप से बताएँ कि इस बार डिफ़ॉल्ट क्वेरी चली या स्पष्ट रूप से तय दायरे वाली '
         'क्वेरी। API, बदलाव की जगह, संगतता और स्वीकृति मानदंड बताएँ।'),
        action=('在 `{entry}` 的两个查询分支记录实际分支，在汇合后构造响应时按请求选项发送 `default` 或 `explicit`。',
         'In `{entry}`, track which branch runs. After the branches merge, set the header to `default` or '
         '`explicit` when requested.',
         '`{entry}` में दर्ज करें कि कौन-सी शाखा चली। शाखाओं के मिलने के बाद विकल्प चालू होने पर `default` या '
         '`explicit` हेडर मान दें।'),
        tradeoff=('响应头可附加路由信息，同时保留现有响应体格式。',
         'A header carries routing information while preserving the existing body format.',
         'हेडर के ज़रिए शाखा की जानकारी देते हुए प्रतिक्रिया का मौजूदा प्रारूप रखा जा सकता है।'),
        checks=((('分别触发两个查询分支并开启标记。',
           'Enable the indicator and exercise both query branches.',
           'संकेत चालू करके क्वेरी की दोनों शाखाएँ चलाएँ।'),
          ('响应头对应实际分支，查询结果与关闭标记时一致。',
           'The header matches the branch used. Query results match the results with the indicator disabled.',
           'हेडर चली हुई शाखा दिखाता है। क्वेरी के परिणाम वही हैं जो संकेत बंद होने पर मिलते हैं।')),
         (('关闭标记并查询多页结果。',
           'Disable the indicator and request multiple pages.',
           'संकेत बंद करके कई पृष्ठ माँगें।'),
          ('响应没有来源头，分页结果和链接保持一致。',
           'The response omits the header, and pagination results and links are preserved.',
           'हेडर नहीं आता और पृष्ठों के परिणाम व लिंक बने रहते हैं।'))),
        summary=('在 `{entry}` 加入可选的 `X-Query-Scope` 响应头。',
         'Add an optional `X-Query-Scope` response header to `{entry}`.',
         '`{entry}` में वैकल्पिक `X-Query-Scope` प्रतिक्रिया हेडर जोड़ें।'),
        policy=('保持查询结果和分页。响应头只表示实际分支，且仅包含固定枚举。',
         'Preserve query results and pagination. The header identifies the branch actually used and contains '
         'only a fixed enum value.',
         'क्वेरी परिणाम और पृष्ठांकन बनाए रखें। हेडर में केवल तय मान हो जो वास्तव में चली शाखा बताए।'),
    ),
    'idempotency': DesignPhrases(
        goal=('让 `{entry}` 支持可选的幂等键，使网络超时后的重试不会产生重复写入。请说明接口、实现落点、兼容性和验收条件。',
         'Support an optional idempotency key in `{entry}` so retries after network timeouts cannot duplicate '
         'a write. Describe the API, where the change goes, compatibility, and acceptance criteria.',
         '`{entry}` में वैकल्पिक आइडेम्पोटेंसी कुंजी दें, ताकि नेटवर्क टाइमआउट के बाद दोबारा अनुरोध भेजने से '
         'लिखने का काम दो बार न हो। API, बदलाव की जगह, संगतता और स्वीकृति मानदंड बताएँ।'),
        action=('在现有检查通过后，由写入服务在同一事务内按租户、目标和幂等键原子占位并记录请求摘要及结果。相同摘要重放结果，摘要冲突返回 409。',
         'After existing checks, reserve the tenant, target, and key atomically in the write service. Store '
         'the request digest and outcome in the same transaction as the write. Replay matching results and '
         'return 409 for conflicting digests.',
         'मौजूदा जाँचों के बाद लेखन सेवा में टेनेंट, लक्ष्य और कुंजी के संयोजन के लिए परमाणु रूप से जगह '
         'आरक्षित करें। अनुरोध का हैश और परिणाम उसी ट्रांज़ैक्शन में सहेजें। हैश मिलने पर पिछला परिणाम लौटाएँ '
         'और टकराव पर 409 दें।'),
        tradeoff=('进程内缓存无法覆盖多个实例。键的记录和业务写入共用事务可避免两者状态分离。',
         'A process-local cache cannot coordinate multiple instances. A shared transaction keeps the key '
         'record and business write consistent.',
         'एक प्रक्रिया की कैश कई इंस्टेंस में तालमेल नहीं रख सकती। साझा ट्रांज़ैक्शन से कुंजी का रिकॉर्ड और '
         'व्यावसायिक लेखन संगत रहते हैं।'),
        checks=((('并发提交两次同键同内容的请求，并在超时后重试。',
           'Send two identical requests with the same key concurrently, then retry after a timeout.',
           'एक ही कुंजी के साथ दो समान अनुरोध एक साथ भेजें, फिर टाइमआउट के बाद दोबारा भेजें।'),
          ('业务最多写入一次，重试得到相同结果。',
           'At most one write occurs, and the retry receives the same outcome.',
           'लेखन अधिकतम एक बार होता है और दोबारा भेजने पर वही परिणाम मिलता है।')),
         (('用同一键提交不同内容，再在不同租户使用同一键。',
           'Send different content with the same key, then use the key in a different tenant.',
           'उसी कुंजी के साथ अलग सामग्री भेजें, फिर किसी दूसरे टेनेंट में उसी कुंजी का उपयोग करें।'),
          ('同租户同目标下返回 409，另一租户独立处理。',
           'The same tenant and target receive 409. The other tenant is processed independently.',
           'उसी टेनेंट और लक्ष्य के लिए 409 मिलता है। दूसरे टेनेंट का अनुरोध स्वतंत्र रूप से संसाधित होता '
           'है।'))),
        summary=('在 `{entry}` 接受可选的 `Idempotency-Key`，由负责写入的服务持久化处理结果。',
         'Accept an optional `Idempotency-Key` in `{entry}` and persist the result in the service responsible '
         'for writing.',
         '`{entry}` में वैकल्पिक `Idempotency-Key` स्वीकार करें और लिखने वाली सेवा में परिणाम सहेजें।'),
        policy=('键按租户和目标隔离。每次请求都执行原有权限检查。未提供键时沿用现有流程。',
         'Scope keys by tenant and target. Apply existing authorization checks on every request. Preserve the '
         'existing flow when the key is absent.',
         'कुंजी का दायरा टेनेंट और लक्ष्य तक रखें। हर अनुरोध पर मौजूदा अनुमति जाँच लागू करें। कुंजी न होने पर '
         'मौजूदा प्रक्रिया रखें।'),
    ),
}


WORKFLOW_RULES = {
    'retry': DesignPhrases(
        goal=('对 {scope} 相同的重复提交复用首次成功结果，测试同键内容不同时的冲突。',
         'Replay the first successful outcome on repeats with the same {scope}, and define the conflict for '
         'changed content.',
         'समान {scope} दोहरने पर पहले सफल नतीजे का उपयोग करें और बदली सामग्री का टकराव तय करें।'),
        action=('规定业务去重键与租户作用域，在写入层用唯一记录绑定请求摘要和结果。同键同内容重放结果，内容冲突返回明确错误。',
         'Define the business deduplication key and tenant scope. In the write layer, bind the request digest '
         'and result to a unique record. Replay a matching request and reject conflicting content.',
         'व्यावसायिक कुंजी और टेनेंट दायरा तय करें। लेखन स्तर पर अनुरोध के हैश और परिणाम को अद्वितीय रिकॉर्ड '
         'से जोड़ें। समान अनुरोध का परिणाम दोहराएँ और अलग सामग्री अस्वीकार करें।'),
        tradeoff=('唯一记录要与业务变更一起提交。跨系统副作用通过可恢复状态跟踪，以避免超时后重复处理。',
         'Commit the unique record with the business change. Track cross-system effects in recoverable state '
         'to avoid repetition after a timeout.',
         'अद्वितीय रिकॉर्ड और व्यावसायिक बदलाव एक साथ कमिट करें। टाइमआउट के बाद बाहरी कार्रवाई दोहरने से बचाने '
         'के लिए पुनर्प्राप्ति योग्य स्थिति रखें।'),
        checks=((('并发重试同一键，再以不同内容重用该键。',
           'Retry one key concurrently, then reuse the key with different content.',
           'एक कुंजी से साथ-साथ पुनः प्रयास करें, फिर उसी कुंजी से अलग सामग्री भेजें।'),
          ('并发重试只产生一次副作用，内容冲突被拒绝。',
           'Only one effect occurs for matching retries, and conflicting content is rejected.',
           'समान प्रयासों का असर एक बार हो और अलग सामग्री अस्वीकार हो।')),),
    ),
    'version': DesignPhrases(
        goal=('变更前校验 {scope} 对应的预期版本或状态，过时请求不得覆盖后续更新。',
         'Require the expected revision or state for {scope} before modifying it so stale requests cannot '
         'overwrite a later change.',
         'बदलाव से पहले {scope} की अपेक्षित स्थिति या संस्करण माँगें ताकि पुराना अनुरोध नया बदलाव न मिटाए।'),
        action=('把预期状态作为显式前置条件，在拥有变更权限的服务事务中原子比较后再写入。冲突返回当前版本和稳定错误码。',
         'Carry the expected state as an explicit precondition and compare it atomically in the service '
         'transaction before writing. Return a stable conflict code and the current revision when authorized.',
         'अपेक्षित स्थिति स्पष्ट पूर्वशर्त में दें और लिखने से पहले सेवा ट्रांज़ैक्शन में परमाणु तुलना करें। '
         'टकराव पर स्थिर कोड और अनुमति होने पर वर्तमान संस्करण लौटाएँ।'),
        tradeoff=('仅在资源层比对会留下并发窗口。原子比较需要写入层支持，并应避免向无权读取的调用方披露当前状态。',
         'A resource-layer check alone leaves a race. The write layer must support the comparison, and callers '
         'need read access to see current state.',
         'सिर्फ़ संसाधन स्तर की जाँच में समवर्ती बदलाव का जोखिम है। लेखन स्तर पर तुलना करें और वर्तमान स्थिति '
         'केवल अधिकृत कॉलर को दिखाएँ।'),
        checks=((('两个客户端读取同一状态后并发修改。',
           'Have two clients update concurrently from the same state.',
           'दो क्लाइंट एक ही स्थिति से साथ-साथ बदलाव करें।'),
          ('第一个成功修改使另一个请求的前置条件过期，过期请求没有写入。',
           'The first committed update makes the other precondition stale, and the stale request makes no '
           'write.',
           'पहला कमिट दूसरे की पूर्वशर्त पुरानी कर दे और पुराना अनुरोध कुछ न लिखे।')),),
    ),
    'page': DesignPhrases(
        goal=('基于 {scope} 固定分页范围，新增记录后继续翻页也不能重复或漏掉快照内条目。',
         'Pin the page scope from {scope} so new rows cannot cause duplicates or skips within the original '
         'snapshot.',
         'पृष्ठ का दायरा {scope} से स्थिर रखें। नए रिकॉर्ड मूल स्नैपशॉट में दोहराव या कमी न लाएँ।'),
        action=('游标签入作用域、查询指纹和快照边界，在数据访问层用唯一键补齐排序。校验游标后继续已有查询。',
         'Bind the cursor to scope, query fingerprint, and snapshot boundary. Add a unique tie-breaker in the '
         'data access sort and validate the cursor before continuing the query.',
         'कर्सर को दायरे, क्वेरी फ़िंगरप्रिंट और स्नैपशॉट सीमा से बाँधें। डेटा स्तर पर क्रम के लिए अद्वितीय '
         'अंतिम कुंजी जोड़ें और कर्सर सत्यापित करें।'),
        tradeoff=('长期固定快照增加保留成本。限制游标有效期，维持当前访问控制，给过期或范围变化明确错误。',
         'Long-lived snapshots have retention costs. Expire cursors, preserve access checks, and return an '
         'explicit error for stale or mismatched scope.',
         'लंबे स्नैपशॉट रखने का खर्च है। कर्सर की अवधि तय करें, अनुमति जाँच रखें और पुराने या बेमेल दायरे की '
         'त्रुटि स्पष्ट दें।'),
        checks=((('第一页后插入同一范围的新记录，再使用改过范围的游标。',
           'Insert a row after page one, then send the cursor with a changed scope.',
           'पहले पृष्ठ के बाद रिकॉर्ड जोड़ें, फिर बदले दायरे में कर्सर भेजें।'),
          ('后续页维持既定边界，范围不匹配的游标被拒绝。',
           'Later pages respect the established boundary and the mismatched cursor is rejected.',
           'अगले पृष्ठ पुरानी सीमा मानें और बेमेल कर्सर अस्वीकार हो।')),),
    ),
    'projection': DesignPhrases(
        goal=('查询 {scope} 时支持 `includeLookupMeta=true`，按各入口的响应格式返回命中状态。保留默认响应和原错误。',
         'Support `includeLookupMeta=true` when looking up {scope}. Report the match state according to each '
         "entry's response format. Preserve default and error responses.",
         '{scope} की क्वेरी में `includeLookupMeta=true` दें। हर मार्ग के उत्तर प्रारूप के अनुसार मिलान की स्थिति '
         'बताएँ। डिफ़ॉल्ट और त्रुटि उत्तर बनाए रखें।'),
        tradeoff=('正文元数据便于对象客户端读取。响应头允许数组和 XML 客户端继续使用现有解析器。命中状态复用本次查询结果。',
         'Object clients can read metadata in the body. A response header lets array and XML clients keep their '
         'existing parsers. Reuse the current lookup result to determine the state.',
         'ऑब्जेक्ट क्लाइंट बॉडी में मेटाडेटा पढ़ सकते हैं। हेडर से ऐरे और XML क्लाइंट पुराने पार्सर रख सकते हैं। '
         'स्थिति के लिए इसी खोज का परिणाम लें।'),
    ),
    'audit': DesignPhrases(
        goal=('让客服通过 {scope} 关联已提交的业务变更和对应原记录。',
         'Let support correlate the committed change with its original record through {scope}.',
         'सहायता टीम {scope} से कमिट हुए बदलाव को उसके मूल रिकॉर्ड से जोड़ सके।'),
        action=('为变更生成关联标识，在业务变更提交处由已核验的实体写入最少必要审计字段。按原实体权限提供查询。',
         'Generate a correlation ID for the change. At commit, write the minimum audit fields from verified '
         'entities, then query them under the original entity access rules.',
         'बदलाव के लिए संबंध आईडी बनाएँ। कमिट पर सत्यापित इकाइयों से न्यूनतम ऑडिट फ़ील्ड लिखें और मूल इकाई की '
         'अनुमति से पढ़ें।'),
        tradeoff=('请求日志容易与最终提交脱节。持久化关联提高可追溯性，也要求控制访问范围和保留时间。',
         'Request logging can diverge from what committed. Persisted linkage improves traceability and '
         'requires scoped access and retention.',
         'अनुरोध लॉग कमिट हुए बदलाव से अलग हो सकते हैं। स्थायी संबंध से पता लगाना आसान है और उसके लिए पहुँच व '
         'प्रतिधारण सीमा चाहिए।'),
        checks=((('提交一次成功操作并让另一次操作在提交前失败。',
           'Commit one operation and fail another before commit.',
           'एक कार्रवाई कमिट करें और दूसरी को कमिट से पहले विफल करें।'),
          ('成功操作可通过业务标识查到相关审计字段，失败操作没有成功记录。',
           'The committed operation is traceable through its business ID. The failed operation has no success '
           'audit entry.',
           'सफल कार्रवाई व्यावसायिक आईडी से खोजी जाए। विफल कार्रवाई की सफलता प्रविष्टि न बने।')),),
    ),
    'preview': DesignPhrases(
        goal=('为 {scope} 提供只读预览，在确认前返回拟议结果和计算版本。',
         'Provide a read-only preview for {scope} with the proposed outcome and calculation revision before '
         'confirmation.',
         '{scope} का केवल-पढ़ने वाला पूर्वावलोकन दें जिसमें पुष्टि से पहले प्रस्तावित नतीजा और गणना संस्करण '
         'हो।'),
        action=('新增只读预览入口，从与执行路径相同的已授权输入快照计算提案。抽取纯计算逻辑，正式写入仍由原路径完成并重新判定状态。',
         'Add a read-only preview that computes the proposal from the same authorized input snapshot used by '
         'execution. Extract shared pure calculation and let the existing write path recheck state.',
         'केवल पढ़ने वाला पूर्वावलोकन जोड़ें जो वास्तविक कार्रवाई वाले अधिकृत स्नैपशॉट से प्रस्ताव निकाले। '
         'साझा शुद्ध गणना अलग करें। मौजूदा लेखन मार्ग फिर स्थिति जाँचे।'),
        tradeoff=('预览减少试错，但计算结果随状态变化。返回计算时点或版本，并禁止预览触发持久化及外部副作用。',
         'Preview reduces guesswork, but its result depends on state. Return its reference time or revision '
         'and keep it free of writes and external effects.',
         'पूर्वावलोकन स्थिति पर निर्भर है। संदर्भ समय या संस्करण लौटाएँ। पूर्वावलोकन में लेखन या बाहरी असर बंद '
         'रखें।'),
        checks=((('固定输入和参考时刻比较预览与实际操作，再在预览后改变状态。',
           'Compare preview and execution at fixed input and time, then change state after preview.',
           'स्थिर इनपुट और समय पर पूर्वावलोकन व कार्रवाई मिलाएँ, फिर स्थिति बदलें।'),
          ('相同状态下结果一致，预览本身没有写入，正式操作使用新状态重新计算。',
           'Results agree for equal state, preview performs no writes, and execution recalculates from changed '
           'state.',
           'समान स्थिति पर नतीजे मिलें, पूर्वावलोकन कुछ न लिखे और कार्रवाई नई स्थिति से गणना करे।')),),
    ),
    'schedule': DesignPhrases(
        goal=('给 {scope} 对应的排程提供可查询的状态，执行与取消只允许一次有效转换。',
         'Expose a queryable schedule state for {scope} with one effective transition when execution races '
         'cancellation.',
         '{scope} के लिए पूछी जा सकने वाली शेड्यूल स्थिति दें। निष्पादन और रद्दीकरण साथ आएँ तो एक प्रभावी '
         'बदलाव हो।'),
        action=('在持久调度层记录业务标识、目标时刻及状态。执行和取消通过状态比较抢占同一记录，结果可查询。',
         'Persist a business ID, target instant, and status in the scheduling layer. Let execution and '
         'cancellation compete through a conditional transition, and expose the outcome.',
         'शेड्यूल स्तर पर व्यावसायिक आईडी, लक्ष्य समय और स्थिति सहेजें। निष्पादन और रद्दीकरण सशर्त स्थिति '
         'बदलाव से प्रतिस्पर्धा करें और परिणाम दिखाएँ।'),
        tradeoff=('至少一次投递允许恢复，但会重复交付。状态转换要幂等，并用统一时钟处理时间边界。',
         'At-least-once delivery helps recovery but may repeat delivery. Use idempotent transitions and one '
         'time reference at scheduling boundaries.',
         'कम से कम एक बार डिलीवरी से पुनर्प्राप्ति संभव है पर डिलीवरी दोहर सकती है। आइडेम्पोटेंट बदलाव और एक '
         'साझा समय संदर्भ रखें।'),
        checks=((('在调度执行边界并发请求两次执行并测试取消。',
           'At the scheduling boundary race two execution attempts and exercise cancellation.',
           'समय सीमा पर दो निष्पादन प्रयास साथ चलाएँ और रद्दीकरण भी जाँचें।'),
          ('只发生一次有效状态转换，返回状态与实际执行或取消一致。',
           'Only one effective transition occurs, and the reported state matches execution or cancellation.',
           'एक प्रभावी स्थिति बदलाव हो और बताई स्थिति वास्तविक निष्पादन या रद्दीकरण से मिले।')),),
    ),
    'schedule-cancel': DesignPhrases(
        goal=('为 {scope} 增加可选的排程取消结果，返回 `scheduleState` 为 `CANCELLED` 或 `ALREADY_EXECUTED`。同一排程只能完成一次终态转换。',
         'Offer an opt-in cancellation result for {scope}, with `scheduleState` of `CANCELLED` or '
         '`ALREADY_EXECUTED`. Only one terminal transition may commit for a schedule.',
         '{scope} के लिए अनुरोध पर रद्दीकरण परिणाम दें। `scheduleState` का मान `CANCELLED` या '
         '`ALREADY_EXECUTED` हो। एक शेड्यूल में अंतिम स्थिति का बदलाव एक बार ही हो।'),
        tradeoff=('至少一次投递允许恢复，但会重复交付。状态转换要幂等，并用统一时钟处理时间边界。',
         'At-least-once delivery helps recovery but may repeat delivery. Use idempotent transitions and one '
         'time reference at scheduling boundaries.',
         'कम से कम एक बार डिलीवरी से पुनर्प्राप्ति संभव है पर डिलीवरी दोहर सकती है। आइडेम्पोटेंट बदलाव और एक '
         'साझा समय संदर्भ रखें।'),
    ),
    'validation': DesignPhrases(
        goal=('在派发前校验 {scope} 的组合约束，非法组合返回可定位的业务错误。',
         'Validate the compatibility of {scope} before dispatch and identify the offending field on invalid '
         'combinations.',
         'कॉल भेजने से पहले {scope} की संगतता जाँचें और गलत संयोजन में दोष वाला फ़ील्ड बताएँ।'),
        action=('在操作所属服务中用同一份已授权业务快照完成输入与交叉字段检查，再进入调用链。返回稳定的规则码和失败字段。',
         'Validate inputs and cross-field rules in the owning service from one authorized business snapshot '
         'before proceeding. Return a stable rule code and failing field.',
         'आगे बढ़ने से पहले अधिकृत स्नैपशॉट से संबंधित सेवा में इनपुट और फ़ील्ड के आपसी नियम जाँचें। स्थिर '
         'नियम कोड और विफल फ़ील्ड लौटाएँ।'),
        tradeoff=('预检提供明确反馈，服务层仍要保障一致性。依赖实时状态的规则应与变更在同一一致性边界完成。',
         'Early validation gives precise feedback, while the service still owns consistency. Check live-state '
         'rules within the same consistency boundary as the change.',
         'पहले सत्यापन से स्पष्ट प्रतिक्रिया मिलती है, पर संगति सेवा बनाए रखे। लाइव स्थिति वाला नियम बदलाव की '
         'संगति सीमा में ही जाँचें।'),
        checks=((('构造一个满足边界的输入及一个只违反目标规则的输入。',
           'Submit one valid boundary input and one input that violates only the new rule.',
           'एक मान्य सीमा वाला और एक सिर्फ़ नए नियम का उल्लंघन करने वाला इनपुट दें।'),
          ('有效输入继续原操作。违规输入得到对应规则码且没有产生部分更新。',
           'The valid request continues. The invalid one returns the rule code and produces no partial '
           'updates.',
           'मान्य अनुरोध आगे बढ़े। अमान्य अनुरोध नियम कोड दे और आंशिक बदलाव न करें।')),),
    ),
    'diagnostic': DesignPhrases(
        goal=('在 {scope} 被拒时返回可选诊断码和校验位置。',
         'Offer opt-in diagnostics with a rule code and location when {scope} is rejected.',
         '{scope} अस्वीकार होने पर वैकल्पिक नियम कोड और सत्यापन स्थान दें।'),
        action=('在现有校验和依赖调用边界保留结构化失败类型，在响应映射处协商输出稳定字段和规则码。',
         'Preserve typed failures at validation and dependency boundaries. Map them to stable fields and rule '
         'codes in a negotiated error representation.',
         'सत्यापन और निर्भरता की सीमाओं पर त्रुटि प्रकार रखें। चुने गए त्रुटि प्रारूप में उन्हें स्थिर फ़ील्ड '
         'और नियम कोड में बदलें।'),
        tradeoff=('直接改写错误响应会打断旧客户端。协商新表示并保留现有状态码，错误详情不得包含原始敏感输入。',
         'Replacing errors wholesale breaks existing clients. Negotiate the representation, preserve existing '
         'status codes, and exclude sensitive raw inputs.',
         'त्रुटि जवाब बदलने से पुराने क्लाइंट टूट सकते हैं। नया प्रारूप सहमति से दें, मौजूदा स्टेटस कोड रखें '
         'और संवेदनशील कच्चा डेटा हटाएँ।'),
        checks=((('分别触发两种失败并用默认表示和诊断表示请求。',
           'Trigger two causes in both default and diagnostic representations.',
           'डिफ़ॉल्ट और निदान प्रारूपों में दो अलग विफलताएँ बनाएँ।'),
          ('诊断可区分根因，默认客户端仍获得当前契约下的状态码和格式。',
           'Diagnostics distinguish the causes. Default clients still receive their existing status and '
           'format.',
           'निदान कारणों को अलग करे और डिफ़ॉल्ट क्लाइंट को मौजूदा स्टेटस व प्रारूप मिले।')),),
    ),
    'reconcile': DesignPhrases(
        goal=('按 {scope} 对齐总计与明细并区分金额差异和缺失项。',
         'Reconcile totals and details for {scope}, distinguishing amount differences and missing items.',
         '{scope} के लिए कुल और विवरण मिलाएँ और राशि का अंतर तथा गायब मद अलग दिखाएँ।'),
        action=('按稳定业务维度归集明细，从同一版本计算总计与差额。在写入或响应前报告不一致，缺失明细和零值分别记录。',
         'Aggregate detail rows by stable business dimensions. Compute totals and discrepancies at one '
         'revision and report mismatches before write or response. Keep missing rows distinct from zero '
         'values.',
         'स्थिर व्यावसायिक आयामों से विवरण इकट्ठे करें। एक संस्करण पर कुल व अंतर निकालें और लेखन या जवाब से '
         'पहले बेमेल बताएँ। गायब मद को शून्य से अलग रखें।'),
        tradeoff=('统一精度便于复核，舍入可能隐藏差异。明确精度、容差和错误处理，原始金额继续可追溯。',
         'Common precision helps review, but rounding can hide differences. Define precision, tolerance, and '
         'error behavior while retaining traceability to original amounts.',
         'समान सटीकता से समीक्षा आसान है पर गोलाई अंतर छिपा सकती है। सटीकता, सहनशीलता और त्रुटि व्यवहार तय '
         'करें। मूल राशि खोजी जा सके।'),
        checks=((('分别构造明细相符、舍入边界和缺失明细的样例。',
           'Exercise matching detail, a rounding boundary, and missing detail.',
           'मिलता विवरण, गोलाई की सीमा और गायब विवरण जाँचें।'),
          ('结果区分正常总计、允许的差额与缺失明细，保留输入值。',
           'Results distinguish a matching total, a permitted difference, and missing detail while retaining '
           'input values.',
           'सही कुल, अनुमत अंतर और गायब विवरण अलग दिखें और मूल मान बने रहें।')),),
    ),
    'ordering': DesignPhrases(
        goal=('以 {scope} 划分处理键，阻止同一业务键的重复或过时事件产生重复变更。',
         'Scope processing by {scope} so duplicate or stale events cannot cause a second change for the same '
         'business key.',
         'प्रसंस्करण को {scope} तक सीमित करें ताकि डुप्लिकेट या पुराना इवेंट उसी व्यावसायिक कुंजी को फिर न '
         'बदले।'),
        action=('在事件接收与业务调用之间以业务键保存已处理序号或窗口记录，再在同一一致性边界决定忽略、合并或调用。',
         'Persist processed sequences or window state by business key between intake and dispatch. Decide '
         'whether to drop, coalesce, or invoke within that consistency boundary.',
         'घटना लेने और कॉल करने के बीच व्यावसायिक कुंजी से क्रम या विंडो स्थिति सहेजें। उसी संगति सीमा में '
         'छोड़ने, मिलाने या कॉल करने का निर्णय लें।'),
        tradeoff=('全局排序成本高，隔离到业务键可并行处理。重放需要可追踪，同时限定保存窗口。',
         'Global ordering is costly. Scope coordination to a business key, keep replays traceable, and bound '
         'retained state.',
         'वैश्विक क्रम महँगा है। व्यावसायिक कुंजी तक समन्वय सीमित रखें। दोबारा आए इवेंट खोजे जा सकें और स्थिति '
         'रखने की सीमा हो।'),
        checks=((('对同一对象交错发送新旧事件并重放一条，同时发送另一对象的事件。',
           'Interleave newer and older events for one object, replay one, and send an event for another '
           'object.',
           'एक ऑब्जेक्ट के नए व पुराने इवेंट क्रम बदलकर भेजें, एक दोहराएँ और दूसरे ऑब्जेक्ट का इवेंट भेजें।'),
          ('同对象按规则合并或去重，另一对象独立处理。',
           "The policy merges or deduplicates the first object's events and handles the other object "
           'independently.',
           'पहले ऑब्जेक्ट के इवेंट नीति से मिलें या डुप्लिकेट हटें। दूसरा स्वतंत्र चले।')),),
    ),
    'delivery': DesignPhrases(
        goal=('为 {scope} 签发与会话绑定的限时描述符，拒绝跨会话或过期使用。',
         'Issue a session-bound, short-lived descriptor for {scope} and reject cross-session or expired usage.',
         '{scope} के लिए सत्र से जुड़ा अल्पकालिक विवरण दें और दूसरे सत्र या अवधि के बाद उपयोग रोकें।'),
        action=('由会话服务签发绑定账户和操作范围的短期描述符，在消费入口检查过期、绑定关系和重复使用。',
         'Issue a short-lived descriptor from the session service, bound to account and operation scope. Check '
         'expiry, binding, and reuse at consumption.',
         'सत्र सेवा से खाते और कार्रवाई से जुड़ा अल्पकालिक विवरण जारी करें। उपयोग पर अवधि, संबंध और दोबारा '
         'उपयोग जाँचें।'),
        tradeoff=('短有效期减少泄漏影响，但用户可能因过期需要重建表单。以服务端时钟判定，给可重试的过期结果。',
         'Short lifetime limits exposure but may require users to rebuild an expired form. Use the server '
         'clock and an actionable expiry result.',
         'कम अवधि से जोखिम घटता है पर फ़ॉर्म फिर बनाना पड़ सकता है। सर्वर घड़ी और दोबारा प्रयास योग्य समाप्ति '
         'परिणाम दें।'),
        checks=((('在原会话、错误会话及过期后分别使用描述符。',
           'Use the descriptor in the original session, a different session, and after expiry.',
           'विवरण मूल सत्र, दूसरे सत्र और अवधि बीतने पर उपयोग करें।'),
          ('仅符合有效期、会话与操作范围的请求可继续。',
           'Only a request matching lifetime, session, and operation scope proceeds.',
           'सिर्फ़ अवधि, सत्र और कार्रवाई से मिलता अनुरोध आगे बढ़े।')),),
    ),
    'history': DesignPhrases(
        goal=('为 {scope} 的审计历史提供稳定的事件顺序和续查位置。',
         'Give the audit history for {scope} a stable event order and continuation position.',
         '{scope} के ऑडिट इतिहास को स्थिर इवेंट क्रम और आगे पढ़ने की स्थिति दें।'),
        action=('查询审计历史时在数据访问层以事件序号和记录标识固定快照顺序，并为响应生成续查位置。',
         'Order audit history in the data layer by event sequence and record ID, and derive a continuation '
         'position from that snapshot.',
         'डेटा स्तर पर ऑडिट इतिहास को इवेंट क्रम और रिकॉर्ड आईडी से क्रमित करें। स्नैपशॉट से अगला स्थान '
         'निकालें।'),
        tradeoff=('只按展示时间排序会遗漏同一时刻的事件。续查位置要绑定授权范围和事件上界。',
         'Sorting on display time alone can lose events sharing a timestamp. Bind continuation to the '
         'authorized scope and event high-water mark.',
         'केवल दिखने वाले समय पर क्रम करने से एक समय के इवेंट छूट सकते हैं। अगले स्थान को अनुमति दायरे और '
         'अंतिम इवेंट से बाँधें।'),
        checks=((('准备两条同时间的不同事件，读第一页后补录一条事件。',
           'Read the first page of two simultaneous events and then append another event.',
           'समान समय के दो इवेंट का पहला पृष्ठ पढ़ें और फिर एक इवेंट जोड़ें।'),
          ('同时间事件按稳定次序可查，已建立快照的续查保持原上界。',
           'Equal-time events remain independently visible in stable order, and continuation keeps the '
           'original snapshot boundary.',
           'समान समय के इवेंट स्थिर क्रम में अलग दिखें और अगला पृष्ठ मूल सीमा रखे।')),),
    ),
    'fingerprint': DesignPhrases(
        goal=('为 {scope} 返回经过规范化的业务内容指纹，供客户端比较两个读取版本。',
         'Expose a canonical content fingerprint for {scope} so clients can compare two reads.',
         '{scope} का मानकीकृत सामग्री फ़िंगरप्रिंट दें ताकि क्लाइंट दो रीड की तुलना कर सकें।'),
        action=('在返回对象完成后，用稳定序列化计算摘要并通过可选字段公开。只包含业务字段，排除生成时间等不稳定值。',
         'After assembling the result, hash a canonical representation and expose it through optional '
         'metadata. Include only business fields and omit volatile timestamps.',
         'नतीजा तैयार होने पर स्थिर प्रारूप का हैश निकालें और वैकल्पिक मेटाडेटा में दें। सिर्फ़ व्यावसायिक '
         'फ़ील्ड लें और बदलते टाइमस्टैम्प छोड़ें।'),
        tradeoff=('稳定摘要降低重复比较成本，但字段语义变化要更新算法版本。摘要不应披露内容。',
         'A stable digest makes comparison cheaper, but changes to field semantics require a digest version. '
         'The digest must not expose underlying content.',
         'स्थिर हैश से तुलना सस्ती होती है। फ़ील्ड के अर्थ बदलने पर हैश संस्करण बदलें और मूल सामग्री उजागर न '
         'करें।'),
        checks=((('重排相同输入的字段，再修改一个业务字段。',
           'Reorder fields in an equivalent result and then change a business field.',
           'समान परिणाम के फ़ील्ड का क्रम बदलें, फिर एक व्यावसायिक फ़ील्ड बदलें।'),
          ('仅重排时摘要相同，业务字段变化后摘要变化。',
           'Reordering leaves the digest unchanged, while the business change produces a new digest.',
           'क्रम बदलने पर हैश वही रहे और व्यावसायिक बदलाव पर नया हैश आए।')),),
    ),
}


OBSERVATION = {
    "zh-CN": "`{entry}` 中，{condition}时，{effect}",
    "en": "In `{entry}`, when {condition}, the following occurs. {effect}",
    "hi": "`{entry}` में जब {condition}, तब यह व्यवहार होता है। {effect}",
}


def acceptance(trigger, expected):
    return {"scenario": trigger, "expected": expected}


def compose_design(summary, observations, decision, tradeoff, policy, checks, change_ids):
    # The observations keep their individual citations. The trace joins the
    # existing facts to the new decision without treating the decision as fact.
    ids = list(dict.fromkeys([*change_ids, *(key for fact in observations for key in fact["evidence_ids"])]))
    return {
        "summary": summary,
        "current_facts": observations,
        "proposed_changes": [claim(decision, *change_ids)],
        "constraints": [policy, tradeoff],
        "acceptance_checks": checks,
        "design_trace": [{"observation": " ".join(fact["statement"] for fact in observations),
                          "constraint": tradeoff, "decision": decision, "evidence_ids": ids}],
    }


def check_pairs(pairs, idx):
    return [acceptance(trigger[idx], expected[idx]) for trigger, expected in pairs]


# These fixtures describe the contract of an optional feature independently of the question.
BASELINE_CHECKS = {
    "empty-envelope": (
        (("触发源码中的空列表分支，省略 `includeCount` 或设为 false。",
          "On the explicit empty-list branch, omit `includeCount` or set it to false.",
          "स्रोत की खाली-सूची शाखा चलाएँ और `includeCount` छोड़ें या false रखें।"),
         ("返回 HTTP 200，响应体保留原有空数组。", "HTTP 200 with the original empty array.",
          "HTTP 200 और जवाब में पहले वाला खाली ऐरे मिले।")),
        (("触发同一空列表分支并使用 `includeCount=true`。",
          "On the same empty-list branch, use `includeCount=true`.",
          "उसी खाली-सूची शाखा को `includeCount=true` के साथ चलाएँ।"),
         ('返回 HTTP 200，响应体为 `{"items":[],"returnedCount":0}`。',
          'HTTP 200 with `{"items":[],"returnedCount":0}`.',
          'HTTP 200 और `{"items":[],"returnedCount":0}` मिले।')),
        (("准备能让原查询返回两项的数据并使用 `includeCount=true`。",
          "Use `includeCount=true` when the existing query yields two items.",
          "जब मौजूदा खोज दो आइटम देती है, तब `includeCount=true` रखें।"),
         ("保留原来的状态、项目及顺序，`returnedCount` 为 2。",
          "Keep the original status, items and order, with `returnedCount` equal to 2.",
          "मूल स्टेटस, आइटम और क्रम बने रहें और `returnedCount` 2 हो।")),
    ),
    "idempotency": (
        (("省略 `Idempotency-Key`，并重发本可成功的请求。",
          "Omit `Idempotency-Key` and repeat the successful request.",
          "`Idempotency-Key` छोड़े हुए सफल अनुरोध दोहराएँ।"),
         ("两次请求的响应和写入效果均与原实现的相同请求一致。",
          "Both responses and writes match the same requests against the original implementation.",
          "दोनों जवाब और लिखे गए बदलाव मूल कार्यान्वयन में उन्हीं अनुरोधों के समान हों।")),
    ),
}


def diagnostic_checks(condition, idx):
    triggers = (
        (f"触发源码条件 {condition} 并显式接受 `application/problem+json`。",
         f"Exercise the rejection where {condition}. Explicitly accept `application/problem+json`.",
         f"स्रोत की शर्त {condition} पूरी करें और स्पष्ट रूप से `application/problem+json` स्वीकार करें।"),
        (f"触发同一源码条件 {condition}，仅接受原有表示。",
         f"Exercise the same rejection where {condition}. Accept only the original representation.",
         f"स्रोत की वही शर्त {condition} पूरी करें और केवल पुराना प्रारूप स्वीकार करें।"),
        ("发送不会触发该拒绝的有效请求，同时接受原有成功媒体类型和 `application/problem+json`。",
         "Send a valid request outside that rejection condition, accepting both the original success media type "
         "and `application/problem+json`.",
         "एक वैध अनुरोध भेजें जो उस अस्वीकृति की शर्त पूरी न करे, और सफलता का पुराना मीडिया प्रकार व "
         "`application/problem+json` दोनों स्वीकार करें।"),
    )
    expected = (
        ("返回 HTTP 400，媒体类型为 `application/problem+json`，响应体包含稳定错误码和字段名。",
         "Return HTTP 400 as `application/problem+json` with a stable error code and field name.",
         "HTTP 400 का `application/problem+json` जवाब स्थिर त्रुटि कोड और फ़ील्ड का नाम दे।"),
        ("HTTP 400 的媒体类型和响应体与原实现一致。",
         "HTTP 400 keeps the original media type and response body.",
         "HTTP 400 का मीडिया प्रकार और जवाब का मूल भाग पहले जैसा रहे।"),
        ("成功状态和数据与原实现一致，响应不含诊断。",
         "Keep the original success status and data and omit diagnostics.",
         "सफलता का स्टेटस और डेटा पहले जैसा रहे और जवाब में निदान न हो।"),
    )
    return check_pairs(zip(triggers, expected), idx)


def branch_requirement(topic, language):
    idx = LANGUAGES.index(language)
    return BRANCH_RULES[topic.kind].goal[idx].format(entry=topic.label)


def design_content(topic, language):
    idx = LANGUAGES.index(language)
    recipe = BRANCH_RULES[topic.kind]
    entry = topic.label
    condition = condition_text(topic, language)
    facts = [claim(OBSERVATION[language].format(entry=entry, condition=condition,
                                                effect=effect_text(topic.effects[0], language)))]
    if len(topic.effects) == 2:
        facts.append(claim(f"{ELSE_BRANCH[language]} {effect_text(topic.effects[1], language)}"))
    checks = check_pairs(recipe.checks, idx)
    checks.extend(check_pairs(BASELINE_CHECKS.get(topic.kind, ()), idx))
    if topic.kind == "empty-envelope":
        checks.append(query_failure_check("includeCount=true", idx))
    if topic.kind == "diagnostics":
        checks.extend(diagnostic_checks(condition, idx))
    return branch_requirement(topic, language), compose_design(
        recipe.summary[idx].format(entry=entry), facts, recipe.action[idx].format(entry=entry),
        recipe.tradeoff[idx], recipe.policy[idx], checks, ("rule", "entry-context"),
    )


def design_requirements(topic, category, fields):
    entry = f"`{topic.label}`"
    scope = ", ".join(f"`{value}`" for value in fields) or f"`{topic.event or topic.call['name']}`"
    prefixes = (f"为 {entry} 设计以下改动。", f"Design the following change for {entry}. ",
                f"{entry} के लिए यह बदलाव डिज़ाइन करें। ")
    return {language: prefixes[idx] + WORKFLOW_RULES[category].goal[idx].format(scope=scope)
            for idx, language in enumerate(LANGUAGES)}


def query_failure_check(option, idx):
    trigger = (f"使用 `{option}` 并让原有查询依赖失败。",
               f"Force the existing query dependency to fail while using `{option}`.",
               f"`{option}` के साथ मौजूदा खोज निर्भरता को विफल करें।")
    expected = ("保留原错误响应且不返回拟议的成功数据。",
                "Preserve the existing error response and omit the proposed success data.",
                "मौजूदा त्रुटि जवाब रखें और प्रस्तावित सफलता डेटा न दें।")
    return acceptance(trigger[idx], expected[idx])


def lookup_entries(rule):
    for endpoint in (rule, *rule.get("variants", [])):
        anchor = endpoint["anchor"]
        scope = ", ".join(f"`{field}`" for field in endpoint["scope_fields"]) or f"`{anchor['call']}`"
        yield f"`{anchor['entry']}`", scope, endpoint["lookup_response"]


LOOKUP_SHAPES = {
    "xml": ("XML 文档", "XML document", "XML दस्तावेज़"),
    "json_array": ("JSON 顶层数组", "top-level JSON array", "शीर्ष-स्तरीय JSON ऐरे"),
    "json_object": ("JSON 对象", "JSON object", "JSON ऑब्जेक्ट"),
}


def lookup_effect(shape, http, state, idx):
    if shape == "json_object":
        field = f"`lookupMeta.matchState={state}`"
        return (f"保留原状态、媒体类型和其他 JSON 字段，在正文加入 {field}。",
                f"Preserve the status, media type and other JSON fields, and add {field} in the body.",
                f"मूल स्टेटस, मीडिया प्रकार और बाकी JSON फ़ील्ड रखें तथा बॉडी में {field} जोड़ें।")[idx]
    if http:
        field = f"`X-Lookup-Match: {state}`"
        result = (f"保留原状态、媒体类型和响应体，只在响应头返回 {field}。",
                  f"Preserve the status, media type and body, and return {field} only as a response header.",
                  f"मूल स्टेटस, मीडिया प्रकार और बॉडी रखें तथा {field} केवल रिस्पॉन्स हेडर में दें।")[idx]
        if shape in LOOKUP_SHAPES:
            label = LOOKUP_SHAPES[shape][idx]
            result += (f" 正文仍可解析为{label}。", f" The unchanged body still parses as a {label}.",
                       f" मूल बॉडी अब भी {label} के रूप में पढ़ी जाए।")[idx]
        return result
    return ("先核对实际返回及其对外协议，再确定如何携带匹配状态。",
            "Confirm the actual return and its public contract before choosing where to carry the match state.",
            "मिलान की स्थिति कहाँ देनी है, यह तय करने से पहले वास्तविक रिटर्न और उसका सार्वजनिक अनुबंध जाँचें।")[idx]


def lookup_pending(response, idx):
    if response["shape"] in LOOKUP_SHAPES:
        return ""
    if response["http"]:
        return ("源码已确认是 HTTP 响应，正文形状仍需确认。",
                "The source confirms an HTTP response. Its body shape still needs confirmation.",
                "स्रोत HTTP उत्तर की पुष्टि करता है। बॉडी का आकार अभी जाँचना है।")[idx]
    return ("源码证据不足以确认响应形状和 HTTP 边界。",
            "Source evidence is insufficient to establish the response shape and HTTP boundary.",
            "स्रोत से उत्तर का आकार और HTTP सीमा तय करने के लिए पर्याप्त प्रमाण नहीं है।")[idx]


def projection_requirements(rule):
    prompts = {}
    for idx, language in enumerate(LANGUAGES):
        parts = []
        for entry, scope, response in lookup_entries(rule):
            lead = (f"为 {entry} 设计以下改动。", f"Design the following change for {entry}. ",
                    f"{entry} के लिए यह बदलाव डिज़ाइन करें। ")[idx]
            parts.extend((lead + WORKFLOW_RULES["projection"].goal[idx].format(scope=scope),
                          lookup_pending(response, idx),
                          lookup_effect(response["shape"], response["http"], "FOUND", idx)))
            for empty in response["empty"]:
                parts.extend((("遇到源码已有的空结果成功分支时。", "For the existing successful empty branch.",
                               "मौजूदा सफल खाली शाखा के लिए।")[idx],
                              lookup_effect(empty["shape"], response["http"], "EMPTY", idx)))
        prompts[language] = " ".join(filter(None, parts))
    return prompts


def lookup_branch_case(branch, idx, fallback):
    conditions = branch["conditions"]
    if not conditions:
        return fallback, [branch["evidence_id"]]
    guard = condition_text(None, LANGUAGES[idx], (item["condition"] for item in conditions))
    scenario = (f"用 `includeLookupMeta=true` 并构造满足以下条件的请求：{guard}。",
                f"Use `includeLookupMeta=true` with input that satisfies these conditions: {guard}.",
                f"`includeLookupMeta=true` के साथ इन शर्तों वाला इनपुट दें: {guard}।")[idx]
    return scenario, [branch["evidence_id"], *(item["evidence_id"] for item in conditions)]


def lookup_design(rule, idx):
    facts, checks, actions, cited = [], [], [], []
    for index, (entry, _, response) in enumerate(lookup_entries(rule)):
        entry_ids = ["entry", "rule"] if index == 0 else [f"variant-{index}"]
        proof_ids = list(dict.fromkeys([*entry_ids, *response["shape_evidence"]]))
        cited.extend(proof_ids)
        shape = response["shape"]
        if shape in LOOKUP_SHAPES:
            label = LOOKUP_SHAPES[shape][idx]
            observed = (f"{entry} 的成功响应为 {label}。", f"The successful response at {entry} is a {label}.",
                        f"{entry} का सफल उत्तर {label} है।")[idx]
        else:
            observed = f"{entry} · {lookup_pending(response, idx)}"
        facts.append(claim(observed, *proof_ids))
        if index:
            operation = f"`{rule['variants'][index - 1]['anchor']['call']}`"
            facts.append(claim((
                f"{entry} 通过 {operation} 执行对应查询。",
                f"{entry} performs the corresponding lookup through {operation}.",
                f"{entry} संबंधित खोज के लिए {operation} चलाता है।",
            )[idx], *entry_ids))
        prefix = (f"通过 {entry} 发起请求。", f"Call {entry}. ", f"{entry} को कॉल करें। ")[idx]
        enabled = ("用 `includeLookupMeta=true` 查询有匹配数据的样例。",
                   "Use `includeLookupMeta=true` for a lookup with a match.",
                   "मिलान वाली खोज में `includeLookupMeta=true` दें।")[idx]
        comparable = ("先对照固定提交记录 HTTP 状态、媒体类型和正文顶层形状。再",
                      "Record the fixed revision's HTTP status, media type and top-level body shape, then ",
                      "पहले स्थिर कमिट का HTTP स्टेटस, मीडिया प्रकार और शीर्ष-स्तरीय बॉडी आकार दर्ज करें। फिर ")[idx]
        if shape == "unknown" and response["http"]:
            enabled = comparable + enabled
        effect = lookup_effect(shape, response["http"], "FOUND", idx)
        placement = (
            f"在 {entry} 的成功响应组装边界读取已有查询结果。匹配且 `includeLookupMeta=true` 时，",
            f"Use the existing lookup result at the success assembly boundary of {entry}. "
            "On a match with `includeLookupMeta=true`, apply this contract. ",
            f"{entry} के सफल उत्तर में मौजूदा खोज परिणाम लें। मिलान और `includeLookupMeta=true` होने पर। ",
        )[idx]
        actions.append(placement + lookup_pending(response, idx) + " " + effect)
        checks.append(acceptance(prefix + enabled, effect))
        unchanged = ("原状态、媒体类型、正文和响应头与固定提交一致。",
                     "The original status, media type, body and response headers match the fixed revision.",
                     "मूल स्टेटस, मीडिया प्रकार, बॉडी और रिस्पॉन्स हेडर स्थिर कमिट जैसे रहें।")[idx]
        if not response["http"]:
            unchanged = ("对外结果与固定提交一致。", "The public result matches the fixed revision.",
                         "सार्वजनिक परिणाम स्थिर कमिट जैसा रहे।")[idx]
        checks.extend((
            acceptance(prefix + ("查询同一数据并省略 `includeLookupMeta`。",
                                 "Look up the same data without `includeLookupMeta`.",
                                 "वही डेटा `includeLookupMeta` के बिना खोजें।")[idx], unchanged),
            acceptance(prefix + ("查询同一数据并显式传入 `includeLookupMeta=false`。",
                                 "Look up the same data with explicit `includeLookupMeta=false`.",
                                 "वही डेटा स्पष्ट `includeLookupMeta=false` से खोजें।")[idx], unchanged),
        ))
        for empty in response["empty"]:
            fact = ("源码有显式的空结果成功分支。", "The source has an explicit successful empty result.",
                    "स्रोत में सफल खाली परिणाम की स्पष्ट शाखा है।")[idx]
            trigger = ("使用 `includeLookupMeta=true` 触发引用源码中的空结果成功分支。",
                       "Trigger the cited successful empty branch with `includeLookupMeta=true`.",
                       "संदर्भित सफल खाली शाखा को `includeLookupMeta=true` से चलाएँ।")[idx]
            trigger, evidence_ids = lookup_branch_case(empty, idx, trigger)
            facts.append(claim(f"{entry} · {fact}", *evidence_ids))
            empty_effect = lookup_effect(empty["shape"], response["http"], "EMPTY", idx)
            actions.append((f"{entry} 的显式空成功分支启用时，",
                            f"On opt-in for the explicit empty success at {entry}. ",
                            f"{entry} की स्पष्ट सफल खाली शाखा में विकल्प चालू होने पर। ")[idx] + empty_effect)
            checks.append(acceptance(prefix + trigger, empty_effect))
        for error in response["errors"]:
            code = error["status"]
            fact = (f"端点声明 HTTP {code}。", f"The endpoint documents HTTP {code}.",
                    f"एंडपॉइंट HTTP {code} दर्ज करता है।") if error["documented"] else (
                        f"源码有返回 HTTP {code} 的分支。", f"A source branch returns HTTP {code}.",
                        f"स्रोत की एक शाखा HTTP {code} लौटाती है।")
            trigger = (f"使用 `includeLookupMeta=true` 触发所引用的 HTTP {code} 错误。",
                       f"Trigger the cited HTTP {code} error with `includeLookupMeta=true`.",
                       f"`includeLookupMeta=true` के साथ संदर्भित HTTP {code} त्रुटि चलाएँ।")[idx]
            if error["documented"] and code == "404":
                trigger = ("用 `includeLookupMeta=true` 查询不存在的标识。",
                           "Look up a nonexistent identifier with `includeLookupMeta=true`.",
                           "गैर-मौजूद पहचानकर्ता को `includeLookupMeta=true` के साथ खोजें।")[idx]
            trigger, evidence_ids = lookup_branch_case(error, idx, trigger)
            facts.append(claim(f"{entry} · {fact[idx]}", *evidence_ids))
            expected = (f"仍返回 HTTP {code} 和原错误体，省略成功元数据。",
                        f"Keep HTTP {code} and the original error body, with no success metadata.",
                        f"HTTP {code} और मूल त्रुटि बॉडी बनाए रखें, सफलता मेटाडेटा न दें।")[idx]
            checks.append(acceptance(prefix + trigger, expected))
        failure = query_failure_check("includeLookupMeta=true", idx)
        checks.append(acceptance(prefix + failure["scenario"], failure["expected"]))
    return " ".join(actions), facts, checks, list(dict.fromkeys(cited))


SCHEDULE_CANCEL_ACTION = (
    "在调度服务中将选择条件解析为一条记录。执行和取消原子竞争终态转换，仅在 `includeScheduleState=true` 时映射已提交的 `scheduleState`。",
    "Resolve the selector to one record in the scheduling service. Execution and cancellation atomically compete "
    "for its terminal transition. Map the committed `scheduleState` only for `includeScheduleState=true`.",
    "शेड्यूलिंग सेवा में चयनकर्ता से एक रिकॉर्ड पहचानें। निष्पादन और रद्दीकरण में अंतिम स्थिति का बदलाव एटॉमिक हो। "
    "केवल `includeScheduleState=true` पर दर्ज `scheduleState` लौटाएँ।",
)
SCHEDULE_CANCEL_CHECKS = (
    (("`includeScheduleState=true` 时，令一条记录先完成取消，另一条先完成执行，再重试取消。",
      "Enable `includeScheduleState=true`. Let cancellation commit first, then let execution commit first on another record, and retry cancellation.",
      "`includeScheduleState=true` पर एक रिकॉर्ड में पहले रद्द करें और दूसरे में पहले निष्पादन पूरा करें, फिर रद्दीकरण दोहराएँ।"),
     ("两者分别返回 `CANCELLED` 和 `ALREADY_EXECUTED`。重试读取已提交状态，每条记录仅发生一次终态转换。",
      "Observe `CANCELLED` and `ALREADY_EXECUTED` respectively. A retry sees the committed state and there is one terminal transition per record.",
      "क्रमशः `CANCELLED` और `ALREADY_EXECUTED` मिलें। दोहराने पर दर्ज स्थिति मिले और प्रति रिकॉर्ड अंतिम बदलाव एक बार हो।")),
    (("省略 `includeScheduleState` 并取消一条待执行的排程。",
      "Omit `includeScheduleState` and cancel a pending schedule.",
      "`includeScheduleState` छोड़कर लंबित शेड्यूल रद्द करें।"),
     ("状态码、响应体和取消效果与原路径一致。",
      "Status, body and cancellation behavior match the original path.",
      "स्टेटस, जवाब का भाग और रद्दीकरण का असर पुराने पथ जैसा रहे।")),
)


def workflow_design(topic, language, rule):
    idx = LANGUAGES.index(language)
    goal = rule["requirement"][language]
    category = rule["category"]
    recipe = WORKFLOW_RULES[category]
    entry = f"`{topic.label}`"
    call = f"`{topic.effects[0][1]}`"
    scope = ", ".join(f"`{value}`" for value in rule["scope_fields"]) or f"`{topic.event or topic.call['name']}`"
    observed = (
        f"{entry} 的源码路径调用 {call}。",
        f"The cited path in {entry} invokes {call}.",
        f"{entry} का संदर्भित स्रोत पथ {call} को कॉल करता है।",
    )[idx]
    guard = condition_text(topic, language)
    if guard:
        observed += (f" 调用的前提是 {guard}。", f" The call is under the condition that {guard}.",
                     f" यह कॉल तब होती है जब {guard}।")[idx]
    facts = [claim(observed, "entry", "rule")]
    ids = ["entry", "rule"]
    policy = (
        "保留原有的身份、租户和业务授权检查及默认行为。",
        "Keep the existing identity, tenant and business authorization checks and default behavior.",
        "पहचान, टेनेंट और व्यावसायिक अनुमति की मौजूदा जाँच और डिफ़ॉल्ट व्यवहार बनाए रखें।",
    )[idx]
    if category == "projection":
        action, lookup_facts, checks, ids = lookup_design(rule, idx)
        return goal, compose_design(goal, facts + lookup_facts, action, recipe.tradeoff[idx], policy, checks, ids)
    action = SCHEDULE_CANCEL_ACTION[idx] if category == "schedule-cancel" else recipe.action[idx]
    action = (
        f"在 {entry} 调用 `{topic.call['name']}` 的位置接入。{action}",
        f"Integrate at the call to `{topic.call['name']}` in {entry}. {action}",
        f"{entry} में `{topic.call['name']}` की कॉल पर बदलाव जोड़ें। {action}",
    )[idx]
    pairs = SCHEDULE_CANCEL_CHECKS if category == "schedule-cancel" else recipe.checks
    checks = check_pairs(pairs, idx)
    scoped_check = (
        f"在 {entry} 使用 {scope}。", f"At {entry} using {scope}, execute this fixture. ",
        f"{entry} में {scope} के साथ यह परीक्षण करें। ",
    )[idx]
    for check in checks:
        check["scenario"] = scoped_check + check["scenario"]
    primary_checks = tuple(checks)
    for index, variant in enumerate(rule.get("variants", []), 1):
        alternate = f"`{variant['anchor']['entry']}`"
        variant_call = f"`{variant['anchor']['call']}`"
        variant_fact = (
            f"{alternate} 通过 {variant_call} 执行对应操作。",
            f"{alternate} performs the corresponding operation through {variant_call}.",
            f"{alternate} संबंधित कार्रवाई के लिए {variant_call} को कॉल करता है।",
        )[idx]
        facts.append(claim(variant_fact, f"variant-{index}"))
        params = ", ".join(f"`{field}`" for field in variant["scope_fields"])
        description = (params or variant_call)
        prefix = (f"在 {alternate} 使用 {description}。", f"At {alternate} using {description}, execute this fixture. ",
                  f"{alternate} में {description} के साथ यह परीक्षण करें। ")[idx]
        checks.extend(acceptance(prefix + check["scenario"].removeprefix(scoped_check), check["expected"])
                      for check in primary_checks)
    return goal, compose_design(goal, facts, action, recipe.tradeoff[idx], policy, checks, ids)


def reviewed_design(entry, language, original, review, evidence_ids):
    """Apply one checked contract and render its shared acceptance cases in a language."""
    goal = review["requirement"][language]
    decision = review["change"][language]
    compatibility = review["compatibility"][language]
    fixtures = [acceptance(check["scenario"][language], check["expected"][language])
                for check in review["checks"]]
    default_trigger = {
        "zh-CN": f"对 `{entry}` 重放同一合法请求或事件。分别运行固定提交和未启用拟议改动的实现。",
        "en": f"Replay the same valid request or event at `{entry}` against the fixed revision and with the proposed change inactive.",
        "hi": f"`{entry}` पर वही वैध अनुरोध या इवेंट स्थिर कमिट और प्रस्तावित बदलाव बंद रखकर चलाएँ।",
    }
    fixtures.append(acceptance(default_trigger[language], compatibility))
    return goal, compose_design(goal, original["current_facts"], decision, original["constraints"][-1],
                                compatibility, fixtures, evidence_ids)
