# स्थानीय कोड रिपॉज़िटरी की प्रश्नोत्तर डेटा पाइपलाइन

[English](README.md) · [简体中文](README.zh-CN.md) · **हिन्दी**

## यहाँ से शुरू करें

यह **2025 Interview Homework D** की प्रस्तुति है। यह टूल स्थानीय Java Git रिपॉज़िटरी से स्रोत पर आधारित व्यावसायिक प्रश्नोत्तर और डिज़ाइन के नमूने बनाता है। यह नई डिज़ाइन आवश्यकताएँ भी स्वीकार करता है। Kill Bill डेटासेट में 110 व्यावसायिक और 50 डिज़ाइन प्रश्न हैं। हर प्रश्न का अंग्रेज़ी, सरलीकृत चीनी और हिन्दी में अलग रिकॉर्ड है। कुल 480 रिकॉर्ड हैं।

नीचे पहले औपचारिक वितरण और दोनों उदाहरण देखें। पाइपलाइन चलाने के लिए Windows PowerShell के चरण क्रम से अपनाएँ। स्वचालित प्रक्रिया के लिए मॉडल वेट या API Key की आवश्यकता नहीं है।

[औपचारिक वितरण](#formal-delivery) · [दो मुख्य कार्य](#core-scenarios) · [खुद चलाएँ](#first-run-setup) · [सिस्टम डिज़ाइन और Schema](docs/dataset-format.hi.md)

<a name="formal-delivery"></a>
## औपचारिक वितरण

| सामग्री | कहाँ देखें | उद्देश्य |
|---|---|---|
| [औपचारिक वितरण](outputs/killbill-formal-release) | [व्यावसायिक JSONL](outputs/killbill-formal-release/business-qa.jsonl) · [डिज़ाइन JSONL](outputs/killbill-formal-release/architecture-design.jsonl) · [निर्माण रिपोर्ट](outputs/killbill-formal-release/generation-report.json) · [Git सत्यापन](outputs/killbill-formal-release/delivery-verification.json) | जारी किए गए LoRA और Astra का प्रशिक्षण और मूल्यांकन इसी बैच पर हुआ। Git से 579 स्रोत अंश जाँचे गए। मूल विभाजन में 384 प्रशिक्षण और 96 परीक्षण रिकॉर्ड हैं। स्रोत समूह दोनों में अलग हैं। |
| [हर प्रश्न की स्थिर समीक्षा](outputs/killbill-reviewed-dataset) | [संशोधन रिपोर्ट](outputs/killbill-reviewed-dataset/revision-report.json) · [हर प्रश्न की समीक्षा](outputs/killbill-reviewed-dataset/revision-full-review.jsonl) · [डिज़ाइन JSONL](outputs/killbill-reviewed-dataset/architecture-design.jsonl) | 54 समस्याएँ प्रश्न-दर-प्रश्न सुधारी गईं और 612 अंश दोबारा जाँचे गए। जैसे, देर से आने वाला अलग चाइल्ड इनवॉइस भी पैरेंट के कुल में जुड़ना चाहिए और उसी चाइल्ड इनवॉइस की दोबारा आई प्रति गिनी नहीं जानी चाहिए। प्रस्तावित Java बदलाव अभी लागू नहीं हुए हैं। कार्यान्वयन के बाद चलाए गए परीक्षण: 0। |
| [पूरा रन जाँचने का संदर्भ](outputs/killbill-regeneration-reference) | [डिज़ाइन JSONL](outputs/killbill-regeneration-reference/architecture-design.jsonl) · [Git सत्यापन](outputs/killbill-regeneration-reference/delivery-verification.json) · [SHA-256 तुलना](outputs/killbill-regeneration-reference/evidence-migration.json) | मौजूदा जनरेटर के दो अलग रन में चारों संदर्भ JSONL के हैश समान रहे। 627 स्रोत अंश सीधे तय Git कमिट से जाँचे जा सकते हैं। वैकल्पिक लुकअप मेटाडेटा XML और शीर्ष-स्तरीय JSON ऐरे के लिए `X-Lookup-Match` में और पुष्ट JSON ऑब्जेक्ट के लिए `lookupMeta.matchState` में प्रस्तावित है। |
| [दूसरी रिपॉज़िटरी पर जाँच](outputs/spring-petclinic-validation) | [व्यावसायिक JSONL](outputs/spring-petclinic-validation/business-qa.jsonl) · [डिज़ाइन JSONL](outputs/spring-petclinic-validation/architecture-design.jsonl) · [निर्माण रिपोर्ट](outputs/spring-petclinic-validation/generation-report.json) · [Git सत्यापन](outputs/spring-petclinic-validation/delivery-verification.json) | Spring Petclinic कमिट `6b2ad3e46f086bcafdb102314a605e837f582e1e` पर 2 व्यावसायिक और 2 डिज़ाइन प्रश्न बनाकर Spring MVC समर्थन की जाँच की गई। 12 रिकॉर्ड और Git से सत्यापित 10 अंश शामिल हैं। |

[मूल प्रशिक्षण डेटा](outputs/killbill-formal-release/dataset/train.jsonl) · [मूल परीक्षण डेटा](outputs/killbill-formal-release/dataset/test.jsonl) · [विभाजन सूची](outputs/killbill-formal-release/dataset/split-manifest.json) · [Alpaca प्रशिक्षण](outputs/killbill-formal-release/dataset/train_alpaca.jsonl) · [Alpaca परीक्षण](outputs/killbill-formal-release/dataset/test_alpaca.jsonl) · [LLaMA-Factory रजिस्ट्री](outputs/killbill-formal-release/dataset/dataset_info.json)

औपचारिक परीक्षण सेट पर मूल Qwen2.5-1.5B-Instruct, LoRA और Astra ने 96-96 उत्तर दिए। Codex की ब्लाइंड समीक्षा में 12 अलग प्रश्न तीनों भाषाओं में लिए गए। हर मॉडल के 36 और कुल 108 उत्तर जाँचे गए। 6 में से औसत स्कोर क्रमशः 2.50, 3.14 और 3.50 थे। कुछ अधूरे हिन्दी डिज़ाइन उत्तरों में स्वीकृति की शर्तें छूट गईं। स्कोर केवल इस नमूने के हैं। Alpaca फ़ाइलें मूल औपचारिक विभाजन को बदले बिना संगतता के लिए बनाई गई हैं।

[प्रशिक्षण और मूल्यांकन रिपोर्ट](outputs/killbill-formal-release/finetuning/run-report.json) · [स्कोर देने का तरीका और परिणाम](outputs/killbill-formal-release/finetuning/quality-evaluation.md) · [ब्लाइंड स्कोर](outputs/killbill-formal-release/finetuning/quality-blind-scores.lock.jsonl) · [Base](outputs/killbill-formal-release/finetuning/base-test-answers.jsonl) · [LoRA](outputs/killbill-formal-release/finetuning/lora-test-answers.jsonl) · [Astra](outputs/killbill-formal-release/finetuning/astra-test-answers.jsonl) · [LoRA adapter](outputs/killbill-formal-release/finetuning/lora-adapter) · [Astra adapter](outputs/killbill-formal-release/finetuning/astra-converted-adapter)

मूल संशोधन, प्रशिक्षण और मूल्यांकन रिपोर्टों में उस समय के पथ ऐतिहासिक रिकॉर्ड के रूप में हैं। नए रन के लिए नीचे दिए मॉड्यूल कमांड चलाएँ।

## कार्यप्रवाह का अवलोकन

```mermaid
flowchart TD
    repo(["स्थानीय रिपॉज़िटरी और तय Git कमिट"]) --> trace["Java पार्स करें, प्रवेश ढूँढ़ें और कॉल का क्रम देखें<br/>(discover_flows.py)"]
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

गोल किनारों वाले नोड इनपुट या नतीजे दिखाते हैं। आयत चरण दिखाते हैं और हीरे का आकार प्रक्रिया का चुनाव दिखाता है।

<a name="core-scenarios"></a>
## दो मुख्य कार्य

<a name="business-qa-example"></a>
### व्यावसायिक प्रश्नोत्तर: भुगतान का चयन

औपचारिक व्यावसायिक JSONL में `repo.qa.509d700084a978c65b0b.hi` खोजें। `reasoning_trace` से `evidence` देखें, जिसमें `PaymentResource.java` की पंक्तियाँ हैं। `AUTHORIZE`, `PURCHASE` और `CREDIT` अपनी-अपनी भुगतान API को कॉल करते हैं। असमर्थित लेन-देन प्रकार मौजूदा HTTP 412 शाखा में जाता है। भुगतान का कॉल चुनने के बाद उत्तर बनाया जाता है।

[व्यावसायिक JSONL](outputs/killbill-formal-release/business-qa.jsonl) · [स्रोत पंक्तियाँ](https://github.com/killbill/killbill/blob/5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9/jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java#L745-L764)

<a name="external-requirement-example"></a>
### आर्किटेक्चर डिज़ाइन: इनवॉइस आइटम का ड्राई रन

स्थानीय Qwen के वास्तविक रन ने इनवॉइस आइटम के कस्टम फ़ील्ड का हैंडलर और साझा लेखन मेथड ढूँढ़ा। प्रस्ताव पहले फ़ील्ड की मौजूदा जाँच करता है, फिर फ़्लैग देखता है। मान्य इनपुट और `dryRun=true` पर प्रस्तावित परिणाम HTTP 204 है, बिना डेटा लिखे। फ़्लैग न देने पर सामान्य लेखन और उत्तर जारी रहते हैं। अमान्य इनपुट मौजूदा त्रुटि वाले रास्ते पर जाता है। ये व्यवहार और स्वीकृति शर्तें प्रस्ताव का हिस्सा हैं। Git से संदर्भित कोड और उसकी पंक्तियाँ जाँची जाती हैं।

[मूल आवश्यकता](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/input.json) · [प्रमाण और तर्क सहित डिज़ाइन](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/architecture-design.jsonl) · [संरचित योजना](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/requirement-plan.json) · [मॉडल रन की रिपोर्ट](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/generation-report.json) · [Git सत्यापन](outputs/killbill-formal-release/examples/invoice-item-field-dry-run/delivery-verification.json)

## खुद चलाएँ

<a name="first-run-setup"></a>
<a name="pipeline-environment"></a>
### पहली बार की तैयारी

परियोजना की मूल निर्देशिका में **Windows PowerShell** खोलें। Git और Windows `py` लॉन्चर के साथ Python 3.14 उपलब्ध हो। `C:/repos/killbill` की जगह अपनी रिपॉज़िटरी का पथ दें या किसी लिखने योग्य मूल फ़ोल्डर में नया स्थान चुनें। क्लोन, फ़ेच और पैकेज स्थापना के लिए इंटरनेट चाहिए। यह सत्र खुला रखें ताकि आगे `$repo`, `$commit` और `$flow` उपलब्ध रहें।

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

### वितरण जाँचें और छोटा नमूना बनाएँ

पहला कमांड साथ दिए औपचारिक बैच की केवल पढ़कर जाँच करता है। दूसरा कमांड 2 प्रश्न और 6 रिकॉर्ड बनाता है। दोनों फ़ाइलों में 3-3 रिकॉर्ड होते हैं। `Run directory:` के बाद दिखे नए समय-मुद्रित फ़ोल्डर में `business-qa.jsonl`, `architecture-design.jsonl` और `generation-report.json` खोलें।

छोटे नमूने की जाँच और उसका दोबारा विभाजन करने के लिए टर्मिनल का दिया रन पथ उपयोग करें। Petclinic के लिए भी यही मॉड्यूल कमांड है।

```powershell
$formal = 'outputs/killbill-formal-release'
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir $formal
if ($LASTEXITCODE -ne 0) { throw 'Formal release verification failed' }
& $flow -B -m data_pipeline.generate_dataset --repo $repo --commit $commit --auto-pilot 1 1
if ($LASTEXITCODE -ne 0) { throw 'Quick generation failed' }
$sampleRun = Read-Host 'Paste the new sample path from Run directory:'
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir $sampleRun
& $flow -B -m data_pipeline.split_dataset --run-dir $sampleRun
```

<a name="regenerate-the-full-kill-bill-dataset"></a>
### Kill Bill का पूरा डेटासेट फिर बनाएँ

इसी PowerShell सत्र में ऊपर की तैयारी पूरी करें। पूरे रन से 160 प्रश्न और 480 रिकॉर्ड बनेंगे। नया रन पथ चिपकाकर उनकी जाँच करें और चार JSONL फ़ाइलें दिए गए संदर्भ से मिलाएँ। अपेक्षा है कि Git के 627 अंश जाँच में सही निकलें, 384 प्रशिक्षण और 96 परीक्षण रिकॉर्ड दिखें, और चारों के लिए `Match = True` मिले। निर्माण रिपोर्ट में शामिल मॉड्यूल, प्रवेश प्रकार और नियम दिखते हैं।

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

### प्रश्न-संग्रह में खोज और Alpaca निर्यात

ऊपर की तैयारी और सत्यापन के वैरिएबल उपयोग करें। सदस्यता वाला प्रश्न साथ दिए संग्रह में मिलना चाहिए। नए `generation-report.json` में `question_route=corpus_hit` दिखेगा। निर्यात कमांड मौजूदा विभाजन जाँचता है और केवल तीन Alpaca फ़ाइलें फिर लिखता है। पंक्तियों का क्रम वही रहता है। `instruction` में प्रश्न, `input` में स्ट्रिंग के रूप में स्रोत प्रमाण और `output` में पूरा संरचित उत्तर है। हर भाषा के 128 प्रशिक्षण और 32 परीक्षण रिकॉर्ड हैं। LLaMA-Factory में `dataset_dir` के लिए औपचारिक `dataset/` निर्देशिका दें, प्रशिक्षण के लिए `killbill_train` और मूल्यांकन के लिए `killbill_test` चुनें। प्रारूप की आधिकारिक जानकारी नीचे है।

[Qwen](https://qwen15.readthedocs.io/en/stable/training/llama_factory.html) · [LLaMA-Factory](https://github.com/hiyouga/LlamaFactory/blob/main/data/README.md)

निर्यात को हर JSONL रिकॉर्ड और रजिस्ट्री के स्तर पर जाँचा गया। स्थानीय परिवेश में LLaMA-Factory उपलब्ध नहीं थी, इसलिए फ़्रेमवर्क का प्रीप्रोसेसिंग नहीं चलाया गया।

[प्रश्न-संग्रह में मिला उत्तर](outputs/killbill-formal-release/examples/uncancel-question/question-answer.jsonl) · [Git सत्यापन](outputs/killbill-formal-release/examples/uncancel-question/delivery-verification.json)

```powershell
& $flow -B -m data_pipeline.generate_dataset --repo $repo --commit $commit --question-file docs/questions/uncancel-paraphrase.json
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir (Join-Path $formal 'examples/uncancel-question')
& $flow -B -m data_pipeline.split_dataset --run-dir $formal --export-alpaca-only
```

### अन्य संदर्भ बैच की जाँच

इसी PowerShell परिवेश का उपयोग करें। Petclinic का पथ अपनी मशीन के अनुसार दें। उसकी रिपॉज़िटरी का `origin` ठीक `https://github.com/spring-projects/spring-petclinic.git` होना चाहिए। सत्यापन कमांड स्थिर संशोधन और साथ दिए दूसरी रिपॉज़िटरी के नमूने को केवल पढ़कर जाँचते हैं। तीनों Kill Bill बैच एक ही कॉल ग्राफ़ साझा करते हैं। सत्यापक उद्धृत पंक्तियाँ सीधे तय Git कमिट से पढ़ता है। चारों वितरण फ़ोल्डर `outputs/` में साथ रखें।

आखिरी कमांड Petclinic का नमूना फिर बनाता है।

```powershell
$revision = 'outputs/killbill-reviewed-dataset'
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir $revision

$petclinic = 'C:/repos/spring-petclinic'
$petclinicCommit = '6b2ad3e46f086bcafdb102314a605e837f582e1e'
if (-not (Test-Path -LiteralPath $petclinic)) {
    git clone --no-checkout https://github.com/spring-projects/spring-petclinic.git $petclinic
    if ($LASTEXITCODE -ne 0) { throw 'Spring Petclinic clone failed' }
}
git -C $petclinic cat-file -e "$petclinicCommit^{commit}" 2>$null
if ($LASTEXITCODE -ne 0) {
    git -C $petclinic fetch origin
    if ($LASTEXITCODE -ne 0) { throw 'Spring Petclinic fetch failed' }
}
& $flow -B -m data_pipeline.verify_release --repo $petclinic --run-dir outputs/spring-petclinic-validation
& $flow -B -m data_pipeline.generate_dataset --repo $petclinic --commit $petclinicCommit --auto-pilot 2 2
```

स्थिर संशोधन दोबारा बनाने के लिए समीक्षा केस फ़ाइल का उपयोग करें। यह नया समय-मुद्रित बैच लिखता है।

```powershell
& $flow -B -m data_pipeline.revise_dataset --repo $repo --run-dir $formal --review-cases docs/data-quality-revision-cases.json
```

<a name="local-model-and-adapter-setup"></a>
### वैकल्पिक: स्थानीय मॉडल और अडैप्टर

अगर केवल नतीजे देखने हैं या ऑफ़लाइन नियम चलाने हैं, तो इतनी तैयारी पर्याप्त है। नई बाहरी आवश्यकता या अडैप्टर प्रदर्शन के लिए Python 3.12 और संगत PyTorch परिवेश भी चाहिए। नीचे के कमांड Windows CUDA 12.8 का परिवेश बनाते हैं। संगत PyTorch से CPU पर भी उत्तर बनाए जा सकते हैं। Astra प्रशिक्षण के लिए BF16 वाला CUDA GPU चाहिए। तय चेकपॉइंट पहले से हो तो `$model` में उसका पथ दें।

```powershell
py -3.12 -m venv .train-venv
$train = '.\.train-venv\Scripts\python.exe'
& $train -m pip install torch==2.9.1+cu128 --index-url https://download.pytorch.org/whl/cu128
& $train -m pip install -r requirements-train.txt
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

दोनों परिवेश तैयार करने के बाद `dryRun` उदाहरण चलाएँ। नए रन फ़ोल्डर में `architecture-design.jsonl` और `generation-report.json` देखें। दूसरे ब्लॉक में जारी Astra वेट का हैश जाँचकर साफ़ तौर पर दिए स्थानीय पथों से एक उत्तर बनता है। उसमें प्रशिक्षण नहीं होता। अगर मूल मॉडल का पथ वही है, तो बैच का नाम बदलने के बाद भी जारी अडैप्टर का मिलान हो सकता है। मॉडल पथ प्रशिक्षण रिपोर्ट से अलग हो तो सीधे पथ वाला प्रदर्शन चलाएँ। CLI को सवाल और संगत अडैप्टर न मिलने पर प्रशिक्षण शुरू हो सकता है।

उसी Git रिपॉज़िटरी से साथ दिए आवश्यकता के नमूने की स्वतंत्र जाँच करें।

```powershell
$inputFile = Join-Path $formal 'examples/invoice-item-field-dry-run/input.json'
& $flow -B -m data_pipeline.generate_dataset --repo $repo --commit $commit --requirement-file $inputFile
& $flow -B -m data_pipeline.verify_release --repo $repo --run-dir (Join-Path $formal 'examples/invoice-item-field-dry-run')
```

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

मूल LoRA और Astra प्रशिक्षण दोबारा चलाने के लिए मूल JSONL और smoke रिपोर्ट में रखी कैलिब्रेशन नमूना सूची उपयोग करें। जारी वेट और मूल्यांकन को सुरक्षित रखने के लिए नई निर्देशिका में लिखें।

```powershell
$trainingRun = Join-Path 'outputs' ('training-' + (Get-Date -Format 'yyyyMMdd-HHmmss-ffffff'))
& $train -B finetuning/train_and_evaluate.py --model-dir $model --dataset-dir (Join-Path $formal 'dataset') --smoke-report (Join-Path $formal 'finetuning-smoke/smoke-report.json') --output-dir $trainingRun
```

Tkinter के वैकल्पिक ऐप को चलाने और वर्कस्पेस बनाने के लिए डेस्कटॉप निर्देश देखें। प्रश्न-संग्रह की खोज स्थानीय है। पहली मॉडल डाउनलोड प्रक्रिया का अनुकरण किया गया था। मौजूदा अडैप्टर से उत्तर और प्रशिक्षण के बाद दोबारा उत्तर का Windows पर परीक्षण हुआ था। वितरण में Python स्रोत है। [डेस्कटॉप निर्देश](docs/windows-desktop.hi.md)
