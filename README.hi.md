# कोड रिपॉज़िटरी से प्रश्नोत्तर डेटा बनाना

[English](README.md) · [简体中文](README.zh-CN.md) · **हिन्दी**

## यहाँ से शुरू करें

| समीक्षा | कहाँ देखें | अपेक्षित परिणाम |
|---|---|---|
| औपचारिक बैच जाँचें और छोटा नमूना बनाएँ | नीचे दिए दो PowerShell आदेश चलाएँ। | केवल-पठन जाँच में 160 प्रश्न, 480 रिकॉर्ड और स्रोत के 579 अंश सत्यापित होते हैं। छोटे रन में दो प्रश्नों के तीनों भाषा संस्करण, कुल 6 रिकॉर्ड बनते हैं। |
| व्यावसायिक उत्तर को स्रोत से मिलाएँ | [भुगतान डिस्पैच और तर्क](docs/reviewer-guide.hi.md#business-qa-example) · [स्रोत पंक्तियाँ 745–764](https://github.com/killbill/killbill/blob/5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9/jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java#L745-L764) · [व्यावसायिक JSONL](outputs/20261202-200009-889082/business-qa.jsonl) | `repo.qa.509d700084a978c65b0b` खोजें। `reasoning_trace` से `AUTHORIZE`, `PURCHASE` और `CREDIT` की भुगतान API कॉल तथा डिफ़ॉल्ट शाखा का HTTP 412 देखें। |
| बाहरी आवश्यकता से डिज़ाइन तक देखें | [इनवॉइस आइटम का `dryRun` इनपुट](outputs/20261203-070929-286989/requirement-input.json) · [डिज़ाइन, स्रोत प्रमाण और `design_trace`](outputs/20261203-070929-286989/architecture-design.jsonl) · [रन रिपोर्ट](outputs/20261203-070929-286989/generation-report.json) | प्रस्ताव में वही सत्यापन रहता है। मान्य इनपुट और `dryRun=true` पर HTTP 204 लौटता है और लिखने की कोई कॉल नहीं होती। डिफ़ॉल्ट व्यवहार में मूल लेखन पथ रहता है। |
| पूरी प्रस्तुति की समीक्षा करें | [समीक्षक मार्गदर्शिका](docs/reviewer-guide.hi.md) · [जाँच-सूची](docs/submission-checklist.hi.md) · [पूरा डेटासेट फिर बनाएँ](#regenerate-the-full-kill-bill-dataset) | प्रश्न अनुक्रमणिका, कवरेज, स्रोत और विभाजन की जाँच तथा मॉडल मूल्यांकन देखें। |

रिपॉज़िटरी क्लोन करें या GitHub का स्रोत आर्काइव निकालें। परियोजना की मूल निर्देशिका में PowerShell खोलें। `$repo` में स्थानीय Kill Bill चेकआउट का पथ दें। [तय कमिट और Python तैयार करें](#regenerate-the-full-kill-bill-dataset)। मौजूदा पाइपलाइन परिवेश का उपयोग करने के लिए `$flow` में उसके Python का निरपेक्ष पथ दें।

```powershell
$repo = 'C:/repos/killbill'
$commit = '5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9'
$flow = '.\.flow-venv\Scripts\python.exe'
& $flow -B src/verify_release.py --repo $repo --run-dir 'outputs/20261202-200009-889082'
& $flow -B src/generate_dataset.py --repo $repo --commit $commit --auto-pilot 1 1
```

### तीन बैचों का उद्देश्य

| बैच | उद्देश्य | Git प्रमाण अंश |
|---|---|---:|
| `20261202-200009-889082` | औपचारिक प्रशिक्षण और मूल्यांकन। [प्रशिक्षण](outputs/20261202-200009-889082/dataset/train.jsonl) · [परीक्षण](outputs/20261202-200009-889082/dataset/test.jsonl) · [LoRA](outputs/20261202-200009-889082/finetuning/lora-adapter/adapter_model.safetensors) · [Astra](outputs/20261202-200009-889082/finetuning/astra-converted-adapter/adapter_model.safetensors) · [रन रिपोर्ट](outputs/20261202-200009-889082/finetuning/run-report.json) · [आधार मॉडल के उत्तर](outputs/20261202-200009-889082/finetuning/base-test-answers.jsonl) · [LoRA के उत्तर](outputs/20261202-200009-889082/finetuning/lora-test-answers.jsonl) · [Astra के उत्तर](outputs/20261202-200009-889082/finetuning/astra-test-answers.jsonl) · [ब्लाइंड समीक्षा](docs/reports/quality-evaluation.hi.md) | 579 |
| `20261203-081908-448784` | प्रश्नवार स्थैतिक संशोधन। मूल इनवॉइस के एकत्रीकरण में देर से आए अलग अधीनस्थ इनवॉइस गिने जाते हैं और उसी अधीनस्थ इनवॉइस का रीप्ले हटाया जाता है। [डिज़ाइन उदाहरण `repo.qa.946e33f1ba346e3f004e`](docs/data-quality-revision.hi.md#before-and-after-examples) · [संशोधन रिपोर्ट](outputs/20261203-081908-448784/revision-report.json) | 612 |
| `20261203-085409-537854` | पूरे स्वचालित रन का संदर्भ बैच। [पूरा रन फिर चलाकर](#regenerate-the-full-kill-bill-dataset) चारों JSONL के हैश मिलाएँ। [XML/JSON अनुबंध](docs/reviewer-guide.hi.md#xmljson-verification-on-first-generation) · [डिज़ाइन JSONL](outputs/20261203-085409-537854/architecture-design.jsonl) · [सत्यापन](outputs/20261203-085409-537854/delivery-verification.json) | 627 |

Git सत्यापन स्रोत अंश, स्थान और रिकॉर्ड से उनका संबंध जाँचता है। स्वीकृति मानदंड प्रस्तावित Java बदलावों का हिस्सा हैं। स्थैतिक संशोधन में बदलाव लागू करने के बाद चले परीक्षणों की संख्या 0 है। औपचारिक परीक्षण सेट पर आधार मॉडल, LoRA और Astra ने प्रत्येक 96 उत्तर दिए। Codex की ब्लाइंड समीक्षा में 12 अलग प्रश्नों के तीन भाषा संस्करण लिए गए, कुल 36 परीक्षण रिकॉर्ड और 108 उत्तर। [नमूना चयन और अंक प्रक्रिया](docs/reports/quality-evaluation.hi.md)

Windows पर सभी 65 Python परीक्षण सफल हुए। पूरे रन की चारों JSONL फ़ाइलों के SHA-256 स्वचालित संदर्भ बैच से मिले। स्थानीय मॉडल से बने `dryRun` डिज़ाइन का Git प्रमाण सत्यापित हुआ। दोनों जारी अडैप्टर औपचारिक बैच में हैं। स्थान बदलने पर पुराने निरपेक्ष पथों से स्वचालित मिलान विफल हुआ, जबकि [स्पष्ट पथ वाला Astra डेमो](#load-the-released-astra-adapter-on-another-machine) सफल रहा। [तय आधार मॉडल](#local-model-and-adapter-setup) अलग से डाउनलोड करें।

स्थानीय Java Git रिपॉज़िटरी से व्यावसायिक प्रश्नोत्तर और आर्किटेक्चर डिज़ाइन प्रश्न बनाएँ। हर प्रश्न सरलीकृत चीनी, अंग्रेज़ी और हिन्दी में मिलता है। एंट्री पॉइंट की खोज JAX-RS, संयोजित Spring MVC रूटिंग एनोटेशन और पहचाने गए इवेंट सब्सक्रिप्शन को संभालती है। नई फ़ाइलें आउटपुट निर्देशिका में लिखी जाती हैं। स्रोत तय कमिट के Git ऑब्जेक्ट से पढ़ा जाता है।

[समीक्षक मार्गदर्शिका और प्रस्तुति सामग्री](docs/reviewer-guide.hi.md) से शुरू करें। इसमें असाइनमेंट के अनुसार जमा की गई फ़ाइलें, दोबारा चलाने के आदेश, कार्यप्रवाह के आरेख और सभी प्रश्नों की अनुक्रमणिका मिलती हैं।

[दस्तावेज़ों का भाषा मानचित्र](docs/documentation-languages.json) हर व्याख्यात्मक पेज और जहाँ लागू हो वहाँ उसकी मूल रिपोर्ट बताता है।

*2025 Interview Homework D* के लिए [प्रस्तुति जाँच-सूची](docs/submission-checklist.hi.md) और [सिस्टम डिज़ाइन और डेटा प्रारूप](docs/dataset-format.hi.md) देखें। [स्वीकृत Kill Bill बैच](outputs/20261202-200009-889082/generation-report.json) में 110 व्यावसायिक और 50 डिज़ाइन प्रश्न हैं। तीन भाषाओं में कुल 480 रिकॉर्ड हैं। स्रोत समूहों पर आधारित विभाजन में 384 प्रशिक्षण और 96 परीक्षण रिकॉर्ड हैं।

जाँच-सूची [व्यावसायिक उदाहरण के रूप में भुगतान डिस्पैच और डिज़ाइन उदाहरण के रूप में खाता खोज](docs/submission-checklist.hi.md#review-one-real-example-from-each-task) समझाती है। [व्यावसायिक डेटा](outputs/20261202-200009-889082/business-qa.jsonl) · [डिज़ाइन डेटा](outputs/20261202-200009-889082/architecture-design.jsonl) · [विभाजन मैनिफ़ेस्ट](outputs/20261202-200009-889082/dataset/split-manifest.json)

<a name="windows-desktop-app"></a>
## Windows डेस्कटॉप ऐप

रिपॉज़िटरी की मूल निर्देशिका से Tkinter ऐप चलाएँ। पहली बार अंग्रेज़ी खुलती है। ऊपर दाएँ कोने से अंग्रेज़ी, सरलीकृत चीनी और हिन्दी के बीच बदलें। ऐप कार्यस्थली और भाषा याद रखता है।

```powershell
.\.flow-venv\Scripts\python.exe -B src/desktop_app.py
```

कार्यस्थली में स्थानीय Git रिपॉज़िटरी या सार्वजनिक GitHub लिंक जोड़ें। ऐप हर परियोजना और उसके तय कमिट के लिए तीन भाषाओं का प्रश्न-संग्रह बनाता है और फिर उसका उपयोग करता है। पहले संग्रह में खोज होती है। उत्तर न मिलने पर ऐप मेल खाने वाला Astra अडैप्टर इस्तेमाल कर सकता है या मॉडल तैयार करने की अनुमति माँगता है। Windows पर मौजूदा मॉडल और अडैप्टर से इन्फ़रेंस तथा प्रशिक्षण के बाद स्वतः दोबारा प्रश्न पूछना सत्यापित हुआ। पहली बार डाउनलोड का अनुकरण किया गया। वितरण में Python स्रोत है। कोई पैकेज किया गया EXE उपलब्ध नहीं है। [डेस्कटॉप लॉन्च, कार्यस्थली और मॉडल सेटअप](docs/windows-desktop.hi.md)

<a name="regenerate-the-full-kill-bill-dataset"></a>
## पूरा Kill Bill डेटासेट फिर बनाएँ

परियोजना की मूल निर्देशिका में PowerShell खोलें। प्रत्येक उदाहरण में `C:/repos/killbill` की जगह अपनी मशीन पर Kill Bill Git रिपॉज़िटरी का मूल पथ दें। पथ को एकल उद्धरण चिह्नों में रख सकते हैं। वितरित बैच का सत्यापन या प्रश्न-संग्रह में मिलान करने के लिए रिपॉज़िटरी में नीचे दिया तय कमिट होना चाहिए और `origin` का मान `https://github.com/killbill/killbill.git` होना चाहिए।

स्रोत रिपॉज़िटरी पहली बार तैयार करने पर `C:/repos/killbill` की जगह इस परियोजना से बाहर का पथ देकर नीचे के आदेश चलाएँ। रिपॉज़िटरी पहले से है तो URL और कमिट जाँचने के लिए अंतिम दो आदेश चलाएँ। कमिट न मिलने पर पहले `git -C $repo fetch origin` चलाएँ। टूल तय Git कमिट के ऑब्जेक्ट सीधे पढ़ता है।

```powershell
$repo = 'C:/repos/killbill'
$commit = '5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9'
git clone --no-checkout https://github.com/killbill/killbill.git $repo
git -C $repo remote get-url origin
git -C $repo cat-file -e "$commit^{commit}"
```

Python 3.14 से `.flow-venv` बनाएँ। [डेटा पाइपलाइन की निर्भरताएँ](requirements-flow.txt)

```powershell
py -3.14 -m venv .flow-venv
$flow = '.\.flow-venv\Scripts\python.exe'
& $flow -m pip install -r requirements-flow.txt
```

पूरा रन 110 व्यावसायिक और 50 डिज़ाइन प्रश्न बनाता है। टर्मिनल में दिखी नई निर्देशिका सत्यापित करें। फिर दोनों प्रश्नोत्तर फ़ाइलों और प्रशिक्षण व परीक्षण फ़ाइलों को साथ दिए संदर्भ बैच से मिलाएँ। अपेक्षित हैं 480 रिकॉर्ड, 627 Git प्रमाण अंश, अलग स्रोत समूह, 384 प्रशिक्षण और 96 परीक्षण रिकॉर्ड।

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

हर रन स्थानीय सिस्टम समय से परियोजना के `outputs/` में `YYYYMMDD-HHMMSS-ffffff` निर्देशिका बनाता है और उसका वास्तविक पथ दिखाता है। स्रोत अनुक्रमणिका, कॉल ग्राफ़ और चरणों की रिपोर्ट `source-scan/` और `flow-discovery/` में रहती हैं। दोनों प्रश्नोत्तर JSONL में क्रमशः 330 और 150 रिकॉर्ड हैं। सत्यापन के बाद टूल डेटा को प्रशिक्षण और परीक्षण सेट में बाँटता है। `design-rules.json` में मिले डिज़ाइन उम्मीदवार और प्रमाण हैं। `generation-report.json` में कवरेज, सत्यापन परिणाम और कमियाँ हैं। किसी चरण की विफलता पर पहले से लिखी फ़ाइलें उपलब्ध रहती हैं। टर्मिनल और रिपोर्ट बताते हैं कि कौन सा चरण क्यों विफल हुआ।

<a name="generate-a-design-for-an-external-requirement"></a>
## बाहरी आवश्यकता से डिज़ाइन बनाएँ

आवश्यकता को UTF-8 JSON में सहेजें। केवल `requirement` अनिवार्य है। इसे सरलीकृत चीनी, अंग्रेज़ी या हिन्दी में एक बार लिखें। सामान्यतः उत्तर उसी भाषा में आता है।

```json
{
  "requirement": "查询目录中某个订阅在指定日期的套餐时，如果找不到匹配事件，允许调用方选择获取结构化诊断。默认响应保持兼容。"
}
```

`output_languages` से आउटपुट की भाषाएँ चुनें। उदाहरण में क्वेरी पैरामीटर, मीडिया प्रकार और निदान कोड भी तय हैं।

```json
{
  "requirement": "查询目录中某个订阅在指定日期的套餐时，如果找不到匹配事件，仅在查询参数 `diagnostics=true` 时以 `application/json` 返回结构化诊断 `code=NO_MATCHING_EVENT`。默认响应保持兼容。",
  "output_languages": ["zh-CN", "en", "hi"]
}
```

परियोजना की मूल निर्देशिका से चलाएँ। इनपुट JSON फ़ाइलें [docs/requirements](docs/requirements) में हैं।

```powershell
$repo = 'C:/repos/killbill'
$commit = '5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9'

.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --requirement-file docs/requirements/before-subscription-start.json
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --requirement-file docs/requirements/account-lookup-metadata.json
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --requirement-file docs/requirements/after-subscription-cancel.json
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --requirement-file docs/requirements/catalog-diagnostics-query.json
```

हर रन एक या कई भाषाओं में डिज़ाइन JSONL देता है। सभी संस्करण वही `question_id`, स्रोत समूह, Git प्रमाण और संरचित योजना साझा करते हैं। टूल स्रोत अनुक्रमणिका और कॉल ग्राफ़ में व्यावसायिक एंट्री पॉइंट तथा आगे की इम्प्लीमेंटेशन खोजता है। स्थानीय Qwen2.5-1.5B-Instruct मौजूदा व्यवहार, बदलाव, विकल्पों के लाभ-हानि और स्वीकृति मानदंड बनाता है। ग्राफ़ से बाइंडिंग तय न होने पर रिपोर्ट संभावित स्थान और प्रमाण की कमी बताती है। केवल “कैटलॉग खोज को मेल खाने वाला इवेंट नहीं मिला” कहने का अर्थ प्लान, चरण, उत्पाद या मूल्य सूची हो सकता है। टूल लक्ष्य स्पष्ट करने के लिए संभावित स्थान दिखाता है।

प्रश्न-संग्रह के बाहर की सुविधा भी माँग सकते हैं। उदाहरण के लिए, इनवॉइस आइटम के कस्टम फ़ील्ड अपडेट के लिए केवल जाँच करने वाला ड्राई रन। उदाहरण में स्वाभाविक भाषा का एक ही फ़ील्ड है।

```json
{
  "requirement": "For invoice item custom-field updates, support `dryRun=true`. Validate the same fields as the normal request and return HTTP 204 for valid input without calling the persistence operation. With the flag omitted, preserve the usual write and response. Show an invalid field still follows the existing error path."
}
```

```powershell
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --requirement-file docs/requirements/invoice-item-field-dry-run.json
```

बाहरी आवश्यकताओं के लिए वज़न सामान्यतः परियोजना की समकक्ष `models/Qwen2.5-1.5B-Instruct` निर्देशिका से लोड होते हैं। PyTorch और Transformers के लिए `.train-venv` उपयोग होता है। मॉडल API कुंजी के बिना ऑफ़लाइन चलता है। मौजूदा व्यवहार के दावे तय कमिट की पंक्तियाँ उद्धृत करते हैं। टूल अनुरोध के फ़्लैग, स्थितियों और संगतता शर्तों से योजना जाँचता है तथा मॉडल का मूल प्रस्ताव रिपोर्ट में रखता है। परिणाम निर्देशिका में इनपुट की प्रति, `requirement-plan.json`, `design-rules.json` और `architecture-design.jsonl` मिलती हैं। रिपोर्ट स्रोत उम्मीदवार, बैकएंड, डिवाइस, चरण, सत्यापन और विफलता के कारण दर्ज करती है। `--auto-pilot` स्थानीय नियमों पर चलता है और उसे प्रशिक्षण परिवेश या मॉडल की आवश्यकता नहीं है। [स्थानीय मॉडल और अडैप्टर की तैयारी](#local-model-and-adapter-setup)

मूल प्रश्न, बदली हुई शब्दावली, बदली हुई शर्तों और संग्रह के बाहर की सुविधाओं के परिणाम और आदेश [बाहरी आवश्यकता सत्यापन रन](docs/requirement-validation.hi.md) में देखें।

<a name="answer-questions-with-the-local-bank-and-astra"></a>
## स्थानीय प्रश्न-संग्रह और Astra से उत्तर दें

`--question-file` व्यावसायिक और डिज़ाइन प्रश्न स्वीकार करता है। इनपुट UTF-8 JSON में एक गैर-रिक्त `question` स्ट्रिंग है। डिफ़ॉल्ट उत्तर इनपुट के अनुसार सरलीकृत चीनी, अंग्रेज़ी या हिन्दी में है। [ऑफ़लाइन प्रश्नोत्तर](src/question_answer.py) और [Astra अडैप्टर प्रबंधन](src/astra_adapter_manager.py) देखें।

```json
{"question": "网络超时后，客户端可能重发取消订阅请求，怎样保证只生效一次？"}
```

Kill Bill के ये दो उदाहरण परियोजना की मूल निर्देशिका से चलाएँ।

```powershell
$repo = 'C:/repos/killbill'
$commit = '5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9'
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --question-file docs/questions/uncancel-paraphrase.json
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --question-file docs/questions/tag-header-constraint.json
```

संग्रह में खोज उसी रिपॉज़िटरी, Git कमिट और भाषा तक सीमित रहती है। सावधानीपूर्ण वाक्यांश सामान्यीकरण उद्देश्य, संबंधित वस्तु और सभी शर्तें बनाए रखते हुए समान अर्थ वाली शब्दावली स्वीकारता है। मिलान होने पर टूल Git प्रमाण फिर जाँचता है और नया रन फ़ोल्डर बनाकर मूल रिकॉर्ड `question-answer.jsonl` में लिखता है। समान अर्थ तय न होने या नई शर्त आने पर स्थानीय उत्तर बनाने की कोशिश होती है।

मिलान न होने पर डिफ़ॉल्ट आधार मॉडल समकक्ष `models/Qwen2.5-1.5B-Instruct` निर्देशिका है। `Qwen/Qwen2.5-1.5B-Instruct` से safetensors वज़न और टोकनाइज़र डाउनलोड करें या `REQUIREMENT_MODEL_DIR` को मौजूदा स्थानीय निर्देशिका पर सेट करें। रन रिपोर्ट से मॉडल पथ, स्रोत कमिट, प्रशिक्षण बैच, प्रशिक्षण फ़ाइल तथा विभाजन मैनिफ़ेस्ट के हैश और परिवर्तित वज़न का हैश जाँचना आवश्यक है। औपचारिक Kill Bill अडैप्टर `outputs/20261202-200009-889082/finetuning/astra-converted-adapter` में है।

स्वतः पुनः उपयोग में मूल रन रिपोर्ट के मॉडल, डेटासेट और अडैप्टर के निरपेक्ष पथ भी मिलाए जाते हैं। समीक्षक की मशीन पर परियोजना या मॉडल का पथ अलग होने पर प्रक्रिया अडैप्टर का प्रशिक्षण शुरू कर सकती है। केवल-पठन सत्यापन और संग्रह के मिलान के लिए स्रोत रिपॉज़िटरी और कमिट का मेल पर्याप्त है। दूसरी मशीन पर जारी वज़न आज़माने के लिए स्थानीय मॉडल और अडैप्टर पथ स्पष्ट रूप से दें। [दूसरी मशीन पर जारी Astra अडैप्टर लोड करें](#load-the-released-astra-adapter-on-another-machine)

अडैप्टर न होने पर Astra तभी शुरू होता है जब मेल खाता प्रशिक्षण सेट उपलब्ध हो। प्रशिक्षण, निर्यात और दोबारा लोड के लिए मौजूदा प्रक्रिया चलती है। नया अडैप्टर रन निर्देशिका के `astra-training/astra-converted-adapter/` में जाता है और उसी प्रशिक्षण स्रोत वाले अगले अनुरोध इस्तेमाल कर सकते हैं। अलग सत्यापन के लिए `--question-data-root` से पहले बनाए गए बैचों का स्वतंत्र समूह चुनें। मॉडल या डेटा न मिलने पर रिपोर्ट पथ या गायब मद और मूल आदेश बताती है।

हर रन टर्मिनल में दिखी समय-मुद्रित निर्देशिका में `question-input.json` और `generation-report.json` रखता है। सफल होने पर `question-answer.jsonl` भी लिखी जाती है। `question_route` संग्रह में मिलान, मौजूदा अडैप्टर से उत्तर, प्रशिक्षण के बाद उत्तर और अनुपलब्ध निर्भरताओं के बीच अंतर बताता है। रिपोर्ट लोड हुआ वास्तविक अडैप्टर, Git प्रमाण और मॉडल के चरण बताती है।

तालिका में उपलब्ध फ़ाइलों के लिंक हैं। कोड के रूप में दिखाए गए `outputs/` पथ पुराने रन के हैं जिनकी फ़ाइलें मौजूदा कार्यस्थली में शामिल नहीं हैं।

| सत्यापित रन | परिणाम | फ़ाइल या पुराना पथ |
|---|---|---|
| नए शब्दों में व्यावसायिक प्रश्न, मॉडल पथ एक अनुपलब्ध पृथक निर्देशिका पर | मूल अंग्रेज़ी प्रश्न और तय कमिट के प्रमाण मिले। मॉडल नहीं चला। | उत्तर `outputs/20261203-031519-439314/question-answer.jsonl` · रिपोर्ट `outputs/20261203-031519-439314/generation-report.json` |
| नाम वाले रिस्पॉन्स हेडर की नई शर्त | संग्रह में मिलान नहीं मिला। जारी Astra अडैप्टर लोड हुआ और 112 टेन्सर जाँचे गए। डिज़ाइन सक्षम करने, डिफ़ॉल्ट में बंद रहने और मौजूदा त्रुटियों को कवर करता है। | उत्तर `outputs/20261203-031659-141828/question-answer.jsonl` · रिपोर्ट `outputs/20261203-031659-141828/generation-report.json` |
| व्यावसायिक प्रश्न में कॉन्टेक्स्ट का क्रम और सफलता की स्थिति जोड़ी | संग्रह में उत्तर नहीं मिला। जारी Astra लोड हुआ। उससे मिली रद्दीकरण वापस लेने की कॉल और पंक्तिवार स्रोत जाँच से दोनों कॉन्टेक्स्ट बनाने का क्रम और HTTP 204 पुष्ट हुए। | उत्तर `outputs/20261203-032416-136454/question-answer.jsonl` · रिपोर्ट `outputs/20261203-032416-136454/generation-report.json` |
| आधार मॉडल या मेल खाता डेटा अनुपलब्ध | दोनों रन ने कोड 1 के साथ समाप्त होकर वास्तविक कमी बताई | मॉडल नहीं मिला `outputs/20261203-031048-408959/generation-report.json` · डेटा नहीं मिला `outputs/20261203-031049-931112/generation-report.json` |
| पृथक छोटे बैच में अडैप्टर नहीं था | 6 रिकॉर्ड पर दो एपॉक में 2 वास्तविक अपडेट। दोबारा लोड होने पर उत्तर बना। अगले रन ने नया अडैप्टर फिर इस्तेमाल किया। | [पृथक बैच](outputs/question-astra-isolation-c23ef42cb3c2490ea31804149f36f017/isolation.json) · प्रशिक्षण रिपोर्ट `outputs/20261203-031405-875864/astra-training/run-report.json` · प्रशिक्षण के बाद उत्तर `outputs/20261203-031405-875864/question-answer.jsonl` · पुनः उपयोग की रिपोर्ट `outputs/20261203-031638-469015/generation-report.json` |
| मौजूदा निर्माण एंट्री पॉइंट की रिग्रेशन जाँच | `--requirement-file` ने 3 और `--auto-pilot 1 1` ने 6 रिकॉर्ड बनाए | आवश्यकता रिपोर्ट `outputs/20261203-031756-938458/generation-report.json` · स्वचालित निर्माण रिपोर्ट `outputs/20261203-031045-089621/generation-report.json` |

पृथक प्रशिक्षण दोहराने के लिए नीचे के आदेश चलाएँ। निर्यात पहले से कैश में होने पर टूल उसे फिर इस्तेमाल करता है।

```powershell
$isolation = 'outputs/question-astra-isolation-c23ef42cb3c2490ea31804149f36f017'
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --question-file docs/questions/tag-header-constraint.json --question-data-root $isolation
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --question-file docs/questions/uncancel-context.json
```

<a name="split-an-existing-batch"></a>
## मौजूदा बैच का विभाजन करें

यह आदेश परियोजना की मूल निर्देशिका से चलाएँ। यह बैच की दोनों मूल प्रश्नोत्तर JSONL फ़ाइलें पढ़ता है।

```powershell
.\.flow-venv\Scripts\python.exe -B src/split_dataset.py --run-dir outputs/20261202-200009-889082
```

प्रशिक्षण और मूल्यांकन बैच के `dataset/` से क्रमशः `train.jsonl` और `test.jsonl` पढ़ते हैं। `split-manifest.json` इनपुट हैश, स्रोत कमिट, यादृच्छिक सीड, लक्ष्य और वास्तविक गणना तथा दोनों सेट में गए स्रोत समूह दर्ज करता है। डिफ़ॉल्ट सीड `20261202` है। विभाजन पूरे समूह रखकर अलग प्रश्नों की संख्या को 80/20 के यथासंभव पास लाता है, फिर हर कार्य के लक्ष्य अनुपात से मिलाता है। दोनों कार्य और सभी भाषा रिकॉर्ड `group_id` से साथ रखे जाते हैं। दोबारा चलाने पर वही `dataset/` अद्यतन होता है। मूल प्रश्नोत्तर की पुष्टि इनपुट हैश से करें।

मौजूदा बैच को बदले बिना उसके सत्यापन के लिए नीचे का आदेश चलाएँ। यह JSONL, तय कमिट के Git प्रमाण और मौजूदा विभाजन की दोबारा जाँच करता है।

```powershell
$repo = 'C:/repos/killbill'
.\.flow-venv\Scripts\python.exe -B src/verify_release.py --repo $repo --run-dir outputs/20261202-200009-889082
```

<a name="switch-repositories"></a>
## रिपॉज़िटरी बदलें

`--commit` न देने पर टूल इनपुट रिपॉज़िटरी का `HEAD` लेता है। प्रत्येक रन तय कमिट से स्कैन और कॉल ग्राफ़ बनाता है। हर चरण मौजूदा रन निर्देशिका में पिछले चरण की फ़ाइलों को पढ़ता है। स्रोत रिपॉज़िटरी केवल-पठन रहती है।

Spring Petclinic का पुनरुत्पादन `6b2ad3e46f086bcafdb102314a605e837f582e1e` पर `--auto-pilot 2 2` से किया गया। इसमें Spring MVC के पठन और लेखन शामिल थे। [आदेश और दायरा](docs/submission-checklist.hi.md#spring-petclinic) · [निर्माण रिपोर्ट](outputs/20261203-072710-575956/generation-report.json)

<a name="optional-local-fine-tuning"></a>
## वैकल्पिक स्थानीय फ़ाइन-ट्यूनिंग

औपचारिक प्रशिक्षण और मूल्यांकन स्वीकृत बैच `20261202-200009-889082` पर हुए। आधार Qwen2.5-1.5B-Instruct, मानक LoRA और Astra ने समान परीक्षण सेट पर प्रति मॉडल 96 उत्तर दिए। तीन भाषाओं में 12 अलग प्रश्नों की Codex ब्लाइंड समीक्षा में औसत अंक क्रमशः 6 में से 2.50, 3.14 और 3.50 रहे। [प्रस्तुति जाँच-सूची](docs/submission-checklist.hi.md) में रन कॉन्फ़िगरेशन, हर प्रश्न के परिणाम, Astra के स्वीकृति परीक्षण की सीमाएँ और उत्तरों के पुनर्लेखन की तुलना है। [औपचारिक रन रिपोर्ट](outputs/20261202-200009-889082/finetuning/run-report.json) · [ब्लाइंड समीक्षा](docs/reports/quality-evaluation.hi.md) · [मानक LoRA](outputs/20261202-200009-889082/finetuning/lora-adapter/adapter_model.safetensors) · [परिवर्तित Astra वज़न](outputs/20261202-200009-889082/finetuning/astra-converted-adapter/adapter_model.safetensors)

Astra के लंबाई निदान, सुपरविज़न और प्रॉम्प्ट निदान तथा संदर्भ उत्तर के पुनर्लेखन की तुलना के लिए `finetuning/experiments/` की स्क्रिप्ट चलती हैं। [मौजूदा पुनरुत्पादन आदेश](docs/submission-checklist.hi.md#reproduce-the-astra-experiments)

<a name="local-model-and-adapter-setup"></a>
### स्थानीय मॉडल और अडैप्टर की तैयारी

औपचारिक रन में Windows पर Python 3.12 और PyTorch CUDA 12.8 का नीचे दिया सेटअप उपयोग हुआ। अडैप्टर प्रशिक्षण के लिए BF16 सहित CUDA चाहिए। आधार मॉडल परियोजना की निर्देशिका से बाहर रखें। `config.json`, टोकनाइज़र फ़ाइलें और `model.safetensors` वाली किसी मौजूदा निर्देशिका या इंडेक्स सहित विभाजित वज़न का पथ दें। अन्य संगत इंटरप्रेटर के लिए `REQUIREMENT_PYTHON` सेट करें। [मॉडल पेज](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/tree/989aa7980e4cf806f80c7fef2b1adb7bc71aa306) · [प्रशिक्षण और इन्फ़रेंस निर्भरताएँ](requirements-train.txt)

नीचे दिया तय आधार चेकपॉइंट लें और इन्फ़रेंस से पहले वज़न का हैश मिलाएँ।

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

<a name="load-the-released-astra-adapter-on-another-machine"></a>
### जारी Astra अडैप्टर दूसरी मशीन पर लोड करें

मौजूदा परिणामों के लिए औपचारिक रन रिपोर्ट और मूल्यांकन उत्तर खोलें। जारी वज़न नए स्थान पर आज़माने हेतु मूल रिपोर्ट से हैश का मिलान करें और बैकएंड को स्थानीय मॉडल तथा अडैप्टर के स्पष्ट पथ दें। ये आदेश एक स्वतंत्र इन्फ़रेंस चलाते हैं और मूल रिपोर्ट व मूल्यांकन फ़ाइलें बनाए रखते हैं। पहले JSON परिणाम में `adapter_path` और जाँचे गए `adapter_reload` टेन्सर की संख्या है। दूसरे में उदाहरण का उत्तर है। [मूल रन रिपोर्ट](outputs/20261202-200009-889082/finetuning/run-report.json) · [स्थानीय बैकएंड](finetuning/local_model_backend.py)

```powershell
$formal = 'outputs/20261202-200009-889082/finetuning'
$adapter = Join-Path $formal 'astra-converted-adapter'
$report = Get-Content -Encoding UTF8 -Raw (Join-Path $formal 'run-report.json') | ConvertFrom-Json
$actual = (Get-FileHash -Algorithm SHA256 (Join-Path $adapter 'adapter_model.safetensors')).Hash
if ($actual -ne $report.training.astra.adapter_sha256) { throw 'Astra weight hash mismatch' }
'{"messages":[{"role":"user","content":"Summarize the role of a billing subscription."}],"max_new_tokens":32}' |
    .\.train-venv\Scripts\python.exe -B finetuning/local_model_backend.py $env:REQUIREMENT_MODEL_DIR $adapter
```

Python रिग्रेशन सूट के लिए `.\.flow-venv\Scripts\python.exe -B -m unittest discover -s tests -v` चलाएँ।

फ़ील्ड और प्रमाण सत्यापन के नियम [डेटा प्रारूप](docs/dataset-format.hi.md) में देखें।
