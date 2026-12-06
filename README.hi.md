# स्थानीय कोड रिपॉज़िटरी की प्रश्नोत्तर डेटा पाइपलाइन

[English](README.md) · [简体中文](README.zh-CN.md) · **हिन्दी**

<a name="यहाँ-से-शुरू-करें"></a>
यह परियोजना स्थानीय Java Git रिपॉज़िटरी से स्रोत कोड पर आधारित व्यावसायिक प्रश्नोत्तर और आर्किटेक्चर डिज़ाइन तैयार करती है। यह दी गई नई आवश्यकता के लिए भी डिज़ाइन प्रस्ताव बना सकती है। **2025 Interview Homework D** के लिए Kill Bill पर 160 प्रश्न दिए गए हैं। हर प्रश्न का एक रिकॉर्ड अंग्रेज़ी, सरल चीनी और हिन्दी में है।

[परिदृश्य और उदाहरण](#core-scenarios) · [वितरण की फ़ाइलें](#formal-delivery) · [जल्दी शुरू करें](#first-run-setup)

## 1. लक्ष्य रिपॉज़िटरी

[Kill Bill](https://github.com/killbill/killbill) बिलिंग और भुगतान के लिए एक ओपन सोर्स Java प्लेटफ़ॉर्म है। विश्लेषण में व्यावसायिक प्रवेश बिंदु और स्रोत में खोजी जा सकने वाली Java कॉल शामिल हैं। इनमें भुगतान, इनवॉइस, खाते, सदस्यताएँ, बंडल और उत्पाद कैटलॉग की कार्रवाइयाँ आती हैं। प्रोग्राम स्थानीय चेकआउट को बदले बिना [तय कमिट](https://github.com/killbill/killbill/tree/5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9) `5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9` से स्रोत पढ़ता है।

<a name="core-scenarios"></a>
<a name="दो-मुख्य-कार्य"></a>
## 2. समर्थित परिदृश्य

<a name="business-qa-example"></a>
<a name="व्यावसायिक-प्रश्नोत्तर-भुगतान-का-चयन"></a>
<a name="व्यावसायिक-प्रश्नोत्तर-भुगतान-का-प्रकार-चुनना"></a>
### व्यावसायिक प्रश्नोत्तर: लेनदेन के प्रकार के अनुसार भुगतान की कार्रवाई

**प्रश्न।** `PaymentResource.createComboPayment` अलग-अलग लेनदेन प्रकारों को कैसे संभालता है?

**उत्तर।** `AUTHORIZE`, `PURCHASE` और `CREDIT` के लिए `paymentApi` पर क्रमशः `createAuthorizationWithPaymentControl`, `createPurchaseWithPaymentControl` और `createCreditWithPaymentControl` चलते हैं। असमर्थित प्रकार पर HTTP 412 लौटता है। इन तीन समर्थित प्रकारों में मेथड भुगतान API की कार्रवाई चलाने के बाद रिस्पॉन्स बनाता है।

**साक्ष्य।** व्यावसायिक JSONL में प्रश्न `repo.qa.509d700084a978c65b0b` खोजें। `reasoning_trace` से उसके `evidence` और `PaymentResource.java` की पंक्तियाँ 745–764 देखें। [व्यावसायिक JSONL](outputs/killbill-formal-release/business-qa.jsonl) · [तय कमिट पर स्रोत](https://github.com/killbill/killbill/blob/5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9/jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java#L745-L764)

<a name="external-requirement-example"></a>
<a name="आर्किटेक्चर-डिज़ाइन-इनवॉइस-आइटम-का-ड्राई-रन"></a>
### आर्किटेक्चर डिज़ाइन: इनवॉइस आइटम के कस्टम फ़ील्ड का ड्राई रन

**आवश्यकता।** इनवॉइस आइटम के कस्टम फ़ील्ड अपडेट में `dryRun=true` जोड़ें, ताकि कॉल करने वाला डेटा सहेजे बिना इनपुट जाँच सके।

**प्रस्ताव और स्वीकृति की शर्तें।** पहले मौजूदा फ़ील्ड सत्यापन चलाएँ, फिर फ़्लैग के आधार पर रास्ता चुनें। इनपुट सही हो और `dryRun=true` हो, तो डेटा लिखे बिना HTTP 204 लौटाएँ। फ़्लैग न देने पर सामान्य लेखन और रिस्पॉन्स बने रहें। अमान्य इनपुट पुराने त्रुटि-पथ से ही जाए। यह प्रस्ताव स्थानीय Qwen मॉडल चलाकर बनाया गया और उद्धरणों की स्वतंत्र Git जाँच हुई। स्वीकृति की ये शर्तें प्रस्तावित व्यवहार के लिए हैं और इनकी मानवीय समीक्षा बाकी है। Java में बदलाव अभी लागू नहीं हुआ है और उसके बाद के परीक्षण भी नहीं चले हैं।

**साक्ष्य।** `InvoiceItemResource.java` की पंक्तियाँ 144–158 प्रवेश बिंदु दिखाती हैं। `JaxRsResourceBase.java` की पंक्तियाँ 277–289 सत्यापन, डेटा सहेजना और मौजूदा रिस्पॉन्स दिखाती हैं। डिज़ाइन JSONL में `design_trace` इन अंशों को निर्णयों से जोड़ता है। [मूल इनपुट](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/input.json) · [डिज़ाइन और निर्णय क्रम](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/architecture-design.jsonl) · [संरचित योजना](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/requirement-plan.json) · [मॉडल रन की रिपोर्ट](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/generation-report.json) · [Git सत्यापन](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/delivery-verification.json)

## 3. डिज़ाइन के मुख्य सिद्धांत

1. **कॉल ग्राफ़ से संबंधित कोड ढूँढ़ें।** Tree-sitter से पूरी Java फ़ाइलें पढ़ें। प्रवेश बिंदु पहचानें और उन कॉल को आगे खोजें जिनका लक्ष्य पता चलता है। जहाँ आगे का पता न चले, उस सीमा को भी दर्ज करें ताकि साक्ष्य का दायरा साफ़ रहे।
2. **तय Git कमिट से उद्धरण मिलाएँ।** रिपॉज़िटरी के सापेक्ष पथ और पंक्तियों की सीमा से मूल कोड पढ़ें। पहली और आखिरी पंक्ति भी शामिल करें। रिकॉर्ड की बनावट और साक्ष्य-संदर्भ जाँचें, फिर एक स्वतंत्र रन में उद्धरण Git से मिलाएँ।
3. **स्रोत समूह के आधार पर बाँटें।** जिन प्रश्नों की मूल कार्रवाई और साक्ष्य समान हों, उन्हें और उनके सभी भाषा संस्करणों को `group_id` के आधार पर प्रशिक्षण या परीक्षण में एक साथ रखें।

<a name="कार्यप्रवाह-का-अवलोकन"></a>
## 4. शुरू से अंत तक का कार्यप्रवाह

```mermaid
flowchart TD
    repo(["स्थानीय रिपॉज़िटरी और तय Git कमिट"]) --> trace["Java पार्स करें, प्रवेश बिंदु ढूँढ़ें और कॉल के लक्ष्य खोजें<br/>(discover_flows.py)"]
    trace --> mode{"कौन-सी प्रक्रिया चलानी है?"}
    mode -->|"--auto-pilot"| select["प्रश्न और डिज़ाइन नियम चुनें<br/>(automatic_question_generation.py)"]
    select --> extract["उद्धृत पंक्तियाँ Git कमिट से पढ़ें<br/>(source_evidence.py)"]
    extract --> compose["तीन भाषाओं में प्रश्नोत्तर तैयार करें<br/>(compose_automatic_qa.py)"]
    compose --> validateAuto["प्रश्नोत्तर जाँचें और JSONL में लिखें<br/>(dataset_validation.py, run_output.py)"]
    validateAuto -->|"प्रश्नों की तय संख्या पूरी"| split["स्रोत समूह के आधार पर डेटा बाँटें<br/>(split_dataset.py)"]
    split --> datasets(["प्रशिक्षण और परीक्षण की JSONL फ़ाइलें"])
    mode -->|"--requirement-file"| request(["दी गई आवश्यकता की JSON फ़ाइल"])
    request --> locate["संबंधित स्रोत कोड और कॉल ढूँढ़ें<br/>(design_source_search.py)"]
    locate --> evidence["उद्धृत पंक्तियाँ Git कमिट से पढ़ें<br/>(source_evidence.py)"]
    evidence --> design["स्थानीय मॉडल से डिज़ाइन का मसौदा बनाएँ<br/>(design_plan_content.py)"]
    design --> validateReq["डिज़ाइन जाँचें और JSONL में लिखें<br/>(dataset_validation.py, run_output.py)"]
    validateReq --> proposal(["आर्किटेक्चर का प्रस्ताव JSONL में"])
    datasets --> audit["अलग रन में Git से उद्धरण मिलाएँ<br/>(verify_release.py)"]
    proposal --> audit
```

गोल किनारों वाले नोड इनपुट और आउटपुट हैं। आयत काम के चरण दिखाते हैं और हीरे के आकार का नोड कार्यप्रवाह चुनता है।

## 5. दस्तावेज़ों की मार्गदर्शिका

| दस्तावेज़ | किस काम के लिए |
| --- | --- |
| [सिस्टम डिज़ाइन और डेटा प्रारूप](docs/dataset-format.hi.md) | पाइपलाइन के भीतर के चरण, रिकॉर्ड फ़ील्ड, व्यावसायिक तर्क, डिज़ाइन निर्णय और कवरेज। |
| [JSON Schema](schemas/record.schema.json) | दोनों तरह के रिकॉर्ड जाँचने के मशीन-पठनीय नियम। |
| [Windows डेस्कटॉप गाइड](docs/windows-desktop.hi.md) | Tkinter ऐप शुरू करना, वर्कस्पेस, स्थानीय प्रश्न खोजना और वैकल्पिक मॉडल सेटअप। |

## 6. पाइपलाइन के चरण

| चरण | स्क्रिप्ट या मॉड्यूल | किस काम के लिए |
| --- | --- | --- |
| 1 | [`python -m source_analysis.discover_flows`](src/source_analysis/discover_flows.py) | Java के व्यावसायिक प्रवेश बिंदु ढूँढ़ें और कॉल ग्राफ़ बनाएँ। जेनरेटर इस चरण को अपने भीतर चलाता है। |
| 2 | [`python -m data_pipeline.generate_dataset`](src/data_pipeline/generate_dataset.py) `--auto-pilot` | व्यावसायिक और डिज़ाइन प्रश्न चुनें, तीन भाषाओं में बनाएँ और रिकॉर्ड जाँचें। माँगी गई प्रश्न संख्या पूरी हो तो डेटा बाँटें। स्वचालित प्रक्रिया को मॉडल या API कुंजी की ज़रूरत नहीं है। |
| 3 | [`python -m data_pipeline.generate_dataset`](src/data_pipeline/generate_dataset.py) `--requirement-file` | संबंधित कोड ढूँढ़ें और स्थानीय मॉडल से डिज़ाइन व निर्णय क्रम तैयार करें। |
| 4 | [`python -m data_pipeline.generate_dataset`](src/data_pipeline/generate_dataset.py) `--question-file` | उसी रिपॉज़िटरी और कमिट के प्रश्न-संग्रह में उत्तर खोजें। उत्तर न मिलने पर स्थानीय मॉडल और मेल खाने वाला Astra अडैप्टर चाहिए। CLI ऐसा अडैप्टर मेल खाने वाले सत्यापित प्रशिक्षण विभाजन से प्रशिक्षित कर सकता है। |
| 5 | [`python -m data_pipeline.verify_release`](src/data_pipeline/verify_release.py) | साथ दिए बैच या नए रन को तय स्रोत से मिलाएँ। जहाँ डेटा-विभाजन है, उसे भी जाँचें। |
| 6 | [`python -m data_pipeline.split_dataset`](src/data_pipeline/split_dataset.py) | मौजूदा डेटासेट बाँटें या केवल Alpaca फ़ाइलें फिर से बनाएँ। |

<a name="formal-delivery"></a>
<a name="औपचारिक-वितरण"></a>
## 7. वितरण की सामग्री

| सामग्री | कहाँ खोलें | किस काम के लिए |
| --- | --- | --- |
| [औपचारिक रिलीज़](outputs/killbill-formal-release) | [व्यावसायिक JSONL](outputs/killbill-formal-release/business-qa.jsonl) · [डिज़ाइन JSONL](outputs/killbill-formal-release/architecture-design.jsonl) · [डेटा बनाने की रिपोर्ट](outputs/killbill-formal-release/generation-report.json) · [Git सत्यापन](outputs/killbill-formal-release/delivery-verification.json) | औपचारिक प्रशिक्षण और मूल्यांकन का बैच। 110 व्यावसायिक और 50 डिज़ाइन प्रश्नों के 480 रिकॉर्ड हैं। Git से 579 स्रोत अंश सत्यापित हैं। |
| औपचारिक प्रशिक्षण और परीक्षण विभाजन | [मूल प्रशिक्षण डेटा](outputs/killbill-formal-release/dataset/train.jsonl) · [मूल परीक्षण डेटा](outputs/killbill-formal-release/dataset/test.jsonl) · [विभाजन का मैनिफ़ेस्ट](outputs/killbill-formal-release/dataset/split-manifest.json) | प्रशिक्षण में 384 और परीक्षण में 96 रिकॉर्ड हैं। कोई स्रोत समूह दोनों में नहीं है। |
| Alpaca संगत निर्यात | [Alpaca प्रशिक्षण डेटा](outputs/killbill-formal-release/dataset/train_alpaca.jsonl) · [Alpaca परीक्षण डेटा](outputs/killbill-formal-release/dataset/test_alpaca.jsonl) · [LLaMA-Factory रजिस्ट्री](outputs/killbill-formal-release/dataset/dataset_info.json) | मूल विभाजन से बनी संगत फ़ाइलें। औपचारिक प्रशिक्षण में मूल JSONL इस्तेमाल हुई। |
| [हर प्रश्न की स्थिर समीक्षा और संशोधन](outputs/killbill-reviewed-dataset) | [संशोधन रिपोर्ट](outputs/killbill-reviewed-dataset/revision-report.json) · [पूरी स्थिर समीक्षा](outputs/killbill-reviewed-dataset/revision-full-review.jsonl) · [व्यावसायिक JSONL](outputs/killbill-reviewed-dataset/business-qa.jsonl) · [डिज़ाइन JSONL](outputs/killbill-reviewed-dataset/architecture-design.jsonl) · [डेटा बनाने की रिपोर्ट](outputs/killbill-reviewed-dataset/generation-report.json) · [Git सत्यापन](outputs/killbill-reviewed-dataset/delivery-verification.json) | समीक्षा के लिए चुने गए 54 प्रश्नों में पाई गई समस्याएँ ठीक हुईं और Git से 612 स्रोत अंश सत्यापित हुए। प्रस्तावित बदलाव लागू करने के बाद चलाए गए परीक्षणों की संख्या 0 है। |
| [पूरा डेटा फिर बनाने का संदर्भ](outputs/killbill-regeneration-reference) | [हैश की तुलना](outputs/killbill-regeneration-reference/evidence-migration.json) · [व्यावसायिक JSONL](outputs/killbill-regeneration-reference/business-qa.jsonl) · [डिज़ाइन JSONL](outputs/killbill-regeneration-reference/architecture-design.jsonl) · [डेटा बनाने की रिपोर्ट](outputs/killbill-regeneration-reference/generation-report.json) · [Git सत्यापन](outputs/killbill-regeneration-reference/delivery-verification.json) | Git से 627 स्रोत अंश सत्यापित हैं। रिकॉर्ड किए गए दोनों रन में चारों JSONL फ़ाइलों के SHA-256 हैश मिले। |
| [Spring Petclinic पर दूसरी रिपॉज़िटरी की जाँच](outputs/spring-petclinic-validation) | [व्यावसायिक JSONL](outputs/spring-petclinic-validation/business-qa.jsonl) · [डिज़ाइन JSONL](outputs/spring-petclinic-validation/architecture-design.jsonl) · [डेटा बनाने की रिपोर्ट](outputs/spring-petclinic-validation/generation-report.json) · [Git सत्यापन](outputs/spring-petclinic-validation/delivery-verification.json) | कमिट `6b2ad3e46f086bcafdb102314a605e837f582e1e` पर Spring MVC की जाँच में 2 व्यावसायिक और 2 डिज़ाइन प्रश्न बने। कुल 12 रिकॉर्ड हैं और Git से 10 स्रोत अंश सत्यापित हैं। |

<a name="खुद-चलाएँ"></a>
## 8. चलाने का तरीका

<a name="first-run-setup"></a>
<a name="pipeline-environment"></a>
<a name="पहली-बार-की-तैयारी"></a>
### परिवेश तैयार करें

परियोजना की मूल निर्देशिका में **Windows PowerShell** खोलें। Git और Windows `py` लॉन्चर सहित Python 3.14 रखें। `$repo` में अपना स्थानीय Kill Bill चेकआउट दें, या किसी मौजूदा लिखने योग्य फ़ोल्डर के अंदर नया पथ दें। क्लोन, फ़ेच और निर्भरता स्थापना के लिए नेटवर्क चाहिए। तैयारी वाले कमांड जाँचते हैं कि `origin` का पता `https://github.com/killbill/killbill.git` है और तय कमिट उपलब्ध है। आगे के कमांड इसी सत्र में चलाएँ।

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

<a name="वितरण-जाँचें-और-छोटा-नमूना-बनाएँ"></a>
### औपचारिक रिलीज़ का सत्यापन करें

यह कमांड केवल पढ़ता है। अपेक्षित नतीजा है 160 प्रश्न, 480 सत्यापित रिकॉर्ड और Git से सत्यापित 579 स्रोत अंश। कोई स्रोत समूह दोनों विभाजनों में नहीं होना चाहिए।

```powershell
$formal = 'outputs/killbill-formal-release'
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir $formal
if ($LASTEXITCODE -ne 0) { throw 'Formal release verification failed' }
```

### छोटा नमूना बनाएँ

इस रन में 2 प्रश्न और 6 रिकॉर्ड बनते हैं। एक प्रश्न व्यवसाय का है, एक डिज़ाइन का, और हर प्रश्न के तीन भाषा संस्करण हैं। टर्मिनल में `Run directory:` के बाद समय-मुद्रा वाले नए फ़ोल्डर का पथ दिखेगा। उसमें `business-qa.jsonl`, `architecture-design.jsonl` और `generation-report.json` खोलें।

```powershell
& $flow -B -m data_pipeline.generate_dataset --repo $repo --commit $commit --auto-pilot 1 1
if ($LASTEXITCODE -ne 0) { throw 'Quick generation failed' }
```

<a name="regenerate-the-full-kill-bill-dataset"></a>
<a name="kill-bill-का-पूरा-डेटासेट-फिर-बनाएँ"></a>
<details>
<summary>पूरा Kill Bill डेटा फिर बनाएँ और हैश मिलाएँ</summary>

पहले [परिवेश तैयार करें](#first-run-setup)। पूरे रन में प्रश्नों और रिकॉर्ड की संख्या, तथा प्रशिक्षण और परीक्षण सेट का आकार, औपचारिक बैच के बराबर होना चाहिए। पूछे जाने पर नए रन का पथ चिपकाएँ। उसकी चार JSONL फ़ाइलें साथ दिए गए पुनर्जनन संदर्भ से मिलाएँ। रिपोर्ट में दर्ज कॉन्फ़िगरेशन में 627 स्रोत अंश और चार `Match = True` नतीजे अपेक्षित हैं।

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

<a name="प्रश्न-संग्रह-में-खोज-और-alpaca-निर्यात"></a>
<details>
<summary>प्रश्न-संग्रह में खोज और Alpaca निर्यात</summary>

पहले [परिवेश तैयार करें](#first-run-setup)। सदस्यता रद्द करने का अनुरोध वापस लेने वाले प्रश्न का जवाब मॉडल चलाए बिना प्रश्न-संग्रह से मिलना चाहिए। नई `generation-report.json` में `question_route` का मान `corpus_hit` होना चाहिए। अगला कमांड साथ दिए उदाहरण को जाँचता है। केवल निर्यात वाला कमांड मौजूदा विभाजन जाँचता है और दो Alpaca JSONL फ़ाइलें व `dataset_info.json` अपडेट करता है। मूल विभाजन और पंक्तियों का क्रम बना रहता है। प्रश्न `instruction` में जाता है। साक्ष्य और संरचित उत्तर को JSON टेक्स्ट बनाकर क्रमशः `input` और `output` में रखा जाता है।

```powershell
$formal = 'outputs/killbill-formal-release'
& $flow -B -m data_pipeline.generate_dataset --repo $repo --commit $commit --question-file docs/questions/uncancel-paraphrase.json
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir (Join-Path $formal 'examples/uncancel-question')
& $flow -B -m data_pipeline.split_dataset --run-dir $formal --export-alpaca-only
```

LLaMA-Factory में `dataset_dir` के लिए औपचारिक बैच का `dataset/` फ़ोल्डर दें और `killbill_train` तथा `killbill_test` चुनें। हर भाषा में 128 प्रशिक्षण और 32 परीक्षण रिकॉर्ड हैं। JSONL की पंक्तियाँ और रजिस्ट्री स्थानीय रूप से जाँची गईं। LLaMA-Factory का प्रीप्रोसेसिंग चरण नहीं चलाया गया। [Qwen प्रारूप](https://qwen15.readthedocs.io/en/stable/training/llama_factory.html) · [LLaMA-Factory प्रारूप](https://github.com/hiyouga/LlamaFactory/blob/main/data/README.md) · [संग्रह में मिले उत्तर का रन](outputs/killbill-formal-release/examples/uncancel-question/question-answer.jsonl) · [Git सत्यापन](outputs/killbill-formal-release/examples/uncancel-question/delivery-verification.json)

</details>

<a name="अन्य-संदर्भ-बैच-की-जाँच"></a>
<details>
<summary>स्थिर संशोधन और Spring Petclinic का सत्यापन</summary>

पहले [परिवेश तैयार करें](#first-run-setup)। `$petclinic` में ऐसा स्थानीय चेकआउट दें जिसका `origin` `https://github.com/spring-projects/spring-petclinic.git` हो, या किसी मौजूदा लिखने योग्य फ़ोल्डर के अंदर नया पथ दें। सत्यापनकर्ता हर बैच का तय कमिट इस्तेमाल करता है। साझा फ़ाइलें मिल सकें, इसके लिए चारों रिलीज़ फ़ोल्डर `outputs/` में साथ रखें। आखिरी कमांड Petclinic का नमूना फिर बनाता है।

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

नीचे का कमांड औपचारिक बैच पर वही समीक्षा मामले लागू करता है और संशोधन अलग समय-मुद्रा वाले फ़ोल्डर में लिखता है।

```powershell
$formal = 'outputs/killbill-formal-release'
& $flow -B -m data_pipeline.revise_dataset --repo $repo --run-dir $formal --review-cases docs/data-quality-revision-cases.json
```

</details>

<a name="local-model-and-adapter-setup"></a>
<a name="वैकल्पिक-स्थानीय-मॉडल-और-अडैप्टर"></a>
## 9. वैकल्पिक फ़ाइन-ट्यूनिंग और मूल्यांकन

औपचारिक विभाजन से **Qwen2.5-1.5B-Instruct** को स्थानीय रूप से LoRA और Astra के साथ फ़ाइन-ट्यून किया गया। मूल मॉडल और दोनों अडैप्टर से पूरे परीक्षण सेट पर 96 उत्तर प्रति मॉडल बने। Codex ने 12 अलग प्रश्न (6 व्यावसायिक, 6 डिज़ाइन) तीनों भाषाओं में चुनकर मॉडल की पहचान छिपा कर समीक्षा की। इसमें प्रति मॉडल 36 और कुल 108 उत्तर थे। इस नमूने में मूल मॉडल, LoRA और Astra के औसत क्रमशः 2.50, 3.14 और 3.50 रहे। अधिकतम अंक 6 थे। हिन्दी में लंबाई सीमा पर रुके कुछ डिज़ाइन उत्तरों में स्वीकृति की शर्तें छूट गईं।

[प्रशिक्षण और मूल्यांकन रिपोर्ट](outputs/killbill-formal-release/finetuning/run-report.json) · [ब्लाइंड समीक्षा की विधि और नतीजे](outputs/killbill-formal-release/finetuning/quality-evaluation.md) · [ब्लाइंड समीक्षा के अंक](outputs/killbill-formal-release/finetuning/quality-blind-scores.lock.jsonl) · [मूल मॉडल के उत्तर](outputs/killbill-formal-release/finetuning/base-test-answers.jsonl) · [LoRA के उत्तर](outputs/killbill-formal-release/finetuning/lora-test-answers.jsonl) · [Astra के उत्तर](outputs/killbill-formal-release/finetuning/astra-test-answers.jsonl) · [LoRA अडैप्टर](outputs/killbill-formal-release/finetuning/lora-adapter) · [Astra अडैप्टर](outputs/killbill-formal-release/finetuning/astra-converted-adapter)

<details>
<summary>मॉडल की तैयारी, स्थानीय डिज़ाइन और इन्फ़रेंस का प्रदर्शन, और प्रशिक्षण</summary>

पहले [पाइपलाइन का परिवेश तैयार करें](#first-run-setup)। मॉडल के अलग परिवेश के लिए Windows के `py` लॉन्चर सहित Python 3.12 लगाएँ। निर्भरताएँ लगाने या मॉडल वज़न डाउनलोड करने के लिए नेटवर्क चाहिए। नीचे के कमांड में पहले इस्तेमाल हुआ Windows CUDA 12.8 कॉन्फ़िगरेशन है। इन्फ़रेंस के लिए PyTorch का संगत CPU बिल्ड भी इस्तेमाल कर सकते हैं। Astra प्रशिक्षण के लिए BF16 वाला CUDA GPU चाहिए। चेकपॉइंट पहले से डाउनलोड है, तो `$model` में उसका पथ दें।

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

साथ दिया `dryRun` इनपुट स्थानीय मॉडल पर चलाएँ और नया डिज़ाइन व रन की रिपोर्ट खोलें। पूछे जाने पर नए रन का पथ चिपकाएँ, ताकि उसके स्रोत उद्धरण Git से मिलाए जा सकें।

```powershell
$formal = 'outputs/killbill-formal-release'
$inputFile = Join-Path $formal 'examples/invoice-item-field-dry-run/input.json'
& $flow -B -m data_pipeline.generate_dataset --repo $repo --commit $commit --requirement-file $inputFile
if ($LASTEXITCODE -ne 0) { throw 'Design generation failed. See generation-report.json.' }
$designRun = Read-Host 'Paste only the path after Run directory:'
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir $designRun
```

पथ सीधे देने वाला डेमो साथ दिए Astra वज़न का हैश जाँचता है, फिर इन्फ़रेंस चलाता है। आधार मॉडल का पथ प्रशिक्षण में दर्ज पथ से अलग हो, तो अडैप्टर अपने आप मिलने में दिक्कत हो सकती है। ऐसे में इस डेमो का इस्तेमाल करें। CLI में संग्रह से उत्तर न मिले और कोई अडैप्टर दोबारा इस्तेमाल न हो सके, तो प्रशिक्षण तभी शुरू होता है जब स्थानीय मॉडल, उसका Python परिवेश और मेल खाने वाला सत्यापित प्रशिक्षण विभाजन उपलब्ध हो।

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

यह कमांड मूल JSONL और सुरक्षित रखी कैलिब्रेशन नमूनों की सूची इस्तेमाल करता है। नए मॉडल वज़न और मूल्यांकन की फ़ाइलें अलग फ़ोल्डर में जाती हैं।

```powershell
$trainingRun = Join-Path 'outputs' ('training-' + (Get-Date -Format 'yyyyMMdd-HHmmss-ffffff'))
& $train -B finetuning/train_and_evaluate.py --model-dir $model --dataset-dir (Join-Path $formal 'dataset') --smoke-report (Join-Path $formal 'finetuning-smoke/smoke-report.json') --output-dir $trainingRun
```

</details>
