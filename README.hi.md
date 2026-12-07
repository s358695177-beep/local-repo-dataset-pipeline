# स्थानीय कोड रिपॉज़िटरी की प्रश्नोत्तर डेटा पाइपलाइन

[English](README.md) · [简体中文](README.zh-CN.md) · **हिन्दी**

<a name="यहाँ-से-शुरू-करें"></a>
यह परियोजना स्थानीय Java Git रिपॉज़िटरी से स्रोत कोड पर आधारित व्यावसायिक प्रश्नोत्तर और आर्किटेक्चर डिज़ाइन तैयार करती है। यह दी गई नई आवश्यकता के लिए भी डिज़ाइन प्रस्ताव बना सकती है। **2025 Interview Homework D** के लिए Kill Bill पर 160 प्रश्न दिए गए हैं। हर प्रश्न का एक रिकॉर्ड अंग्रेज़ी, सरल चीनी और हिन्दी में है।

[समर्थित परिदृश्य](#core-scenarios) · [जल्दी शुरू करें](#quick-start) · [वितरण की फ़ाइलें](#formal-delivery) · [विस्तृत इस्तेमाल](#detailed-usage) · [फ़ाइन-ट्यूनिंग और मूल्यांकन](#local-model-and-adapter-setup)

## 1. लक्ष्य रिपॉज़िटरी

[Kill Bill](https://github.com/killbill/killbill) बिलिंग और भुगतान के लिए एक ओपन सोर्स Java प्लेटफ़ॉर्म है। विश्लेषण में व्यावसायिक प्रवेश बिंदु और स्रोत में खोजी जा सकने वाली Java कॉल शामिल हैं। इनमें भुगतान, इनवॉइस, खाते, सदस्यताएँ, बंडल और उत्पाद कैटलॉग की कार्रवाइयाँ आती हैं। प्रोग्राम स्थानीय चेकआउट को बदले बिना [तय कमिट](https://github.com/killbill/killbill/tree/5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9) `5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9` से स्रोत पढ़ता है।

<a name="core-scenarios"></a>
<a name="दो-मुख्य-कार्य"></a>
## 2. समर्थित परिदृश्य (असाइनमेंट की अपेक्षाओं के अनुसार)

### परिदृश्य 1: कोड रिपॉज़िटरी से अपने आप व्यावसायिक प्रश्नोत्तर बनाना

**बनाने का आधार**

- स्थानीय कोड रिपॉज़िटरी में व्यावसायिक प्रक्रियाएँ और नियम पहचानें।
- इनके आधार पर मौजूदा व्यवहार से जुड़े प्रश्न और उत्तर अपने आप बनाएँ।

**आउटपुट में क्या है**

- तय Git कमिट से मूल कोड अंश, फ़ाइल पथ और पंक्ति संख्याएँ।
- एक संरचित विवरण, जो दिखाता है कि उत्तर किन कोड अंशों और व्यावसायिक नियमों पर आधारित है।

---

### परिदृश्य 2: दी गई आवश्यकता के लिए आर्किटेक्चर डिज़ाइन प्रस्ताव बनाना

**बनाने का आधार**

- उपयोगकर्ता की नई आवश्यकता से शुरू करें और संबंधित स्रोत कोड ढूँढ़ें।
- रिपॉज़िटरी की मौजूदा आर्किटेक्चर परतों, व्यावसायिक नियमों और निष्पादन प्रवाह के आधार पर डिज़ाइन तैयार करें।

**आउटपुट में क्या है**

- संबंधित कोड अंशों के साथ एक डिज़ाइन प्रस्ताव।
- निर्णयों का संरचित विवरण, जिसमें मौजूदा कार्यान्वयन का असर और जाँची जा सकने वाली स्वीकृति की शर्तें दी जाती हैं।

<a name="खुद-चलाएँ"></a>
<a name="8-चलाने-का-तरीका"></a>
<a name="quick-start"></a>
<a name="first-run-setup"></a>
## 3. जल्दी शुरू करें

प्रोजेक्ट की मूल डायरेक्टरी में **Windows PowerShell** खोलें। Git और Windows के `py` लॉन्चर के साथ Python 3.14 इंस्टॉल करें। `C:/repos/killbill` की जगह अपने स्थानीय Kill Bill का पथ दें। लिखने की अनुमति वाली डायरेक्टरी के अंदर नया पथ भी दे सकते हैं। क्लोन करने, कमिट लाने और निर्भरताएँ इंस्टॉल करने के लिए इंटरनेट चाहिए। [PowerShell स्क्रिप्ट](scripts/run.ps1) के ये कमांड इसी क्रम में चलाएँ।

<a name="पहली-बार-की-तैयारी"></a>
<a name="परिवेश-तैयार-करें"></a>
### परिवेश की तैयारी और त्वरित जाँच

**पाइपलाइन तैयार करें।** तय Kill Bill कमिट की जाँच करें या उसे अपेक्षित `origin` से लाएँ, `.flow-venv` बनाएँ या मौजूदा परिवेश का इस्तेमाल करें, और `requirements-flow.txt` की निर्भरताएँ इंस्टॉल करें।

```powershell
.\scripts\run.ps1 setup -Repo 'C:/repos/killbill'
```

<a name="वितरण-जाँचें-और-छोटा-नमूना-बनाएँ"></a>
<a name="औपचारिक-रिलीज़-का-सत्यापन-करें"></a>

**औपचारिक रिलीज़ की जाँच करें।** फ़ाइलें बदले बिना 160 प्रश्नों, 480 रिकॉर्ड और Git स्रोत के 579 अंशों की पुष्टि होनी चाहिए। ट्रेन और टेस्ट सेट में कोई स्रोत समूह साझा नहीं होना चाहिए।

```powershell
.\scripts\run.ps1 verify -Repo 'C:/repos/killbill'
```

<a name="छोटा-नमूना-बनाएँ"></a>

**छोटा नमूना बनाएँ।** एक व्यावसायिक और एक डिज़ाइन प्रश्न बनना चाहिए, दोनों तीनों भाषाओं में, यानी कुल छह रिकॉर्ड। `Run directory:` के बाद दिखाई गई समय-मुद्रित डायरेक्टरी में `business-qa.jsonl`, `architecture-design.jsonl` और `generation-report.json` देखें।

```powershell
.\scripts\run.ps1 sample -Repo 'C:/repos/killbill'
```

हर रन के लिए `outputs/` के अंदर समय-मुद्रा वाली नई डायरेक्टरी बनती है।

<a name="pipeline-environment"></a>
### अपनी Java Git रिपॉज़िटरी इस्तेमाल करें

Git और Windows के `py` लॉन्चर के साथ Python 3.14 इंस्टॉल करें। प्रोजेक्ट की मूल डायरेक्टरी में Windows PowerShell खोलें, `.flow-venv` तैयार करें और `requirements-flow.txt` की निर्भरताएँ इंस्टॉल करें। `setup -Repo` तय संस्करण वाले Kill Bill के लिए है। किसी दूसरी स्थानीय Java Git रिपॉज़िटरी के लिए नीचे दिया Python CLI चलाएँ। `$repo` में उसका स्थानीय पथ दें। किसी खास संस्करण पर वही रन दोहराने के लिए `HEAD` की जगह उस रिपॉज़िटरी का कोई उपलब्ध Git कमिट दें।

```powershell
$flow = '.\.flow-venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $flow)) { py -3.14 -m venv .flow-venv }
& $flow -m pip install -r requirements-flow.txt
$env:PYTHONPATH = Join-Path (Get-Location) 'src'
$repo = 'C:/repos/my-java-project'
$commit = 'HEAD'
& $flow -B -m data_pipeline.generate_dataset --repo $repo --commit $commit --auto-pilot 1 1
```

`--auto-pilot 1 1` एक व्यावसायिक और एक डिज़ाइन प्रश्न माँगता है, दोनों तीन भाषाओं में। `Run directory:` के बाद दिखने वाली `outputs/` की समय-मुद्रित डायरेक्टरी में `business-qa.jsonl`, `architecture-design.jsonl` और `generation-report.json` खोलें। विश्लेषण रिपॉज़िटरी से केवल पढ़ता है।

पाइपलाइन Java में JAX-RS और Spring MVC के रूट और इवेंट हैंडलर पहचानती है। स्थिर विश्लेषण कुछ कॉल का लक्ष्य तय नहीं कर पाता और किसी रिपॉज़िटरी में पर्याप्त योग्य प्रश्न भी नहीं मिल सकते। डेटा बाँटने के लिए कम से कम दो स्रोत समूह चाहिए। तय Spring Petclinic कमिट पर `1 1` एक ही समूह में छह रिकॉर्ड लिखता है और फिर विभाजन की त्रुटि दिखाता है। उसी संस्करण पर `2 2` से पर्याप्त समूह मिलते हैं और रन पूरा होता है।

<a name="3-डिज़ाइन-के-मुख्य-सिद्धांत"></a>
## 4. डिज़ाइन के मुख्य सिद्धांत

1. **कॉल ग्राफ़ से संबंधित कोड ढूँढ़ें।** Tree-sitter से पूरी Java फ़ाइलें पढ़ें। प्रवेश बिंदु पहचानें और उन कॉल को आगे खोजें जिनका लक्ष्य पता चलता है। जहाँ आगे का पता न चले, उस सीमा को भी दर्ज करें ताकि साक्ष्य का दायरा साफ़ रहे।
2. **तय Git कमिट से उद्धरण मिलाएँ।** रिपॉज़िटरी के सापेक्ष पथ और पंक्तियों की सीमा से मूल कोड पढ़ें। पहली और आखिरी पंक्ति भी शामिल करें। रिकॉर्ड की बनावट और साक्ष्य-संदर्भ जाँचें, फिर एक स्वतंत्र रन में उद्धरण Git से मिलाएँ।
3. **स्रोत समूह के आधार पर बाँटें।** जिन प्रश्नों की मूल कार्रवाई और साक्ष्य समान हों, उन्हें और उनके सभी भाषा संस्करणों को `group_id` के आधार पर प्रशिक्षण या परीक्षण में एक साथ रखें।

<a name="कार्यप्रवाह-का-अवलोकन"></a>
<a name="4-शुरू-से-अंत-तक-का-कार्यप्रवाह"></a>
## 5. शुरू से अंत तक का कार्यप्रवाह

```
स्थानीय रिपॉज़िटरी के तय Git कमिट से Java स्रोत पढ़ें
↓
Java पार्स करें और क्लास, मेथड व कॉल का इंडेक्स बनाएँ
↓
कॉल के लक्ष्य पहचानें और कॉल ग्राफ़ बनाएँ
↓
व्यावसायिक प्रवेश बिंदुओं से कॉल खोजें और तय स्रोत से साक्ष्य लें
↓
प्रवाह और साक्ष्य से व्यावसायिक व डिज़ाइन प्रश्नोत्तर बनाएँ
↓
तीनों भाषाओं और संदर्भों को जाँचें। मूल प्रश्नोत्तर व रिपोर्ट लिखें
↓
स्रोत समूह से प्रशिक्षण/परीक्षण बाँटें। विभाजन व Alpaca निर्यात करें
↓
(वैकल्पिक) छोटा मॉडल फ़ाइन-ट्यून करें। परीक्षण उत्तर बनाएँ और जाँचें
```

<a name="5-दस्तावेज़ों-की-मार्गदर्शिका"></a>
## 6. दस्तावेज़ों की मार्गदर्शिका

| दस्तावेज़ | किस काम के लिए |
| --- | --- |
| [सिस्टम डिज़ाइन और डेटा प्रारूप](docs/dataset-format.hi.md) | पाइपलाइन के भीतर के चरण, रिकॉर्ड फ़ील्ड, व्यावसायिक तर्क, डिज़ाइन निर्णय और कवरेज। |
| [JSON Schema](schemas/record.schema.json) | दोनों तरह के रिकॉर्ड जाँचने के मशीन-पठनीय नियम। |
| [Windows डेस्कटॉप गाइड](docs/windows-desktop.hi.md) | Tkinter ऐप शुरू करना, वर्कस्पेस, स्थानीय प्रश्न खोजना और वैकल्पिक मॉडल सेटअप। |

<a name="6-पाइपलाइन-के-चरण"></a>
## 7. पाइपलाइन के चरण

कॉल ग्राफ संबंधित Java कोड ढूँढता है। जनरेटर उस साक्ष्य से व्यावसायिक प्रश्नोत्तर और डिज़ाइन रिकॉर्ड बनाता है और तीनों भाषा संस्करणों की जाँच करता है। ट्रेन और टेस्ट डेटा बाँटते समय एक `group_id` वाले रिकॉर्ड साथ रखे जाते हैं। रिलीज़ की जाँच करने वाला टूल उद्धरणों को तय Git कमिट के मूल कोड से मिलाता है।

[कार्यान्वयन के चरण और संबंधित टेस्ट](docs/dataset-format.hi.md#implementation-and-test-map)

<a name="संबंधित-परीक्षण"></a>
<a name="regression-tests"></a>
रिग्रेशन टेस्ट CLI एंट्री पॉइंट, कॉल के लक्ष्य, रिकॉर्ड और स्रोत साक्ष्य, तीनों भाषाओं की सामग्री, स्रोत समूहों के अनुसार विभाजन, Alpaca निर्यात और डेस्कटॉप के कामों की जाँच करते हैं। [पाइपलाइन का परिवेश](#pipeline-environment) तैयार करने के बाद प्रोजेक्ट की मूल डायरेक्टरी से Windows PowerShell में चलाएँ।

```powershell
$flow = '.\.flow-venv\Scripts\python.exe'
$env:PYTHONPATH = Join-Path (Get-Location) 'src'
& $flow -B -m unittest discover -s tests -v
```

<a name="formal-delivery"></a>
<a name="औपचारिक-वितरण"></a>
<a name="7-वितरण-की-सामग्री"></a>
## 8. वितरण की सामग्री

<table>
  <thead>
    <tr>
      <th scope="col">सामग्री</th>
      <th scope="col">पथ</th>
      <th scope="col">किस काम के लिए</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td nowrap><a href="outputs/killbill-formal-release">औपचारिक रिलीज़</a></td>
      <td nowrap><a href="outputs/killbill-formal-release/business-qa.jsonl">व्यावसायिक JSONL</a><br><a href="outputs/killbill-formal-release/architecture-design.jsonl">डिज़ाइन JSONL</a><br><a href="outputs/killbill-formal-release/generation-report.json">डेटा बनाने की रिपोर्ट</a><br><a href="outputs/killbill-formal-release/delivery-verification.json">Git सत्यापन</a></td>
      <td>औपचारिक प्रशिक्षण और मूल्यांकन का बैच। 110 व्यावसायिक और 50 डिज़ाइन प्रश्नों के 480 रिकॉर्ड हैं। Git से 579 स्रोत अंश सत्यापित हैं।</td>
    </tr>
    <tr>
      <td nowrap>औपचारिक प्रशिक्षण और परीक्षण विभाजन</td>
      <td nowrap><a href="outputs/killbill-formal-release/dataset/train.jsonl">मूल प्रशिक्षण डेटा</a><br><a href="outputs/killbill-formal-release/dataset/test.jsonl">मूल परीक्षण डेटा</a><br><a href="outputs/killbill-formal-release/dataset/split-manifest.json">विभाजन का मैनिफ़ेस्ट</a></td>
      <td>प्रशिक्षण में 384 और परीक्षण में 96 रिकॉर्ड हैं। कोई स्रोत समूह दोनों में नहीं है।</td>
    </tr>
    <tr>
      <td nowrap>Alpaca संगत निर्यात</td>
      <td nowrap><a href="outputs/killbill-formal-release/dataset/train_alpaca.jsonl">Alpaca प्रशिक्षण डेटा</a><br><a href="outputs/killbill-formal-release/dataset/test_alpaca.jsonl">Alpaca परीक्षण डेटा</a><br><a href="outputs/killbill-formal-release/dataset/dataset_info.json">LLaMA-Factory रजिस्ट्री</a></td>
      <td>मूल विभाजन से बनी संगत फ़ाइलें। औपचारिक प्रशिक्षण में मूल JSONL इस्तेमाल हुई।</td>
    </tr>
    <tr>
      <td nowrap><a href="outputs/killbill-reviewed-dataset">हर प्रश्न की स्थिर समीक्षा और संशोधन</a></td>
      <td nowrap><a href="outputs/killbill-reviewed-dataset/revision-report.json">संशोधन रिपोर्ट</a><br><a href="outputs/killbill-reviewed-dataset/revision-full-review.jsonl">पूरी स्थिर समीक्षा</a><br><a href="outputs/killbill-reviewed-dataset/business-qa.jsonl">व्यावसायिक JSONL</a><br><a href="outputs/killbill-reviewed-dataset/architecture-design.jsonl">डिज़ाइन JSONL</a><br><a href="outputs/killbill-reviewed-dataset/generation-report.json">डेटा बनाने की रिपोर्ट</a><br><a href="outputs/killbill-reviewed-dataset/delivery-verification.json">Git सत्यापन</a></td>
      <td>समीक्षा के लिए चुने गए 54 प्रश्नों में पाई गई समस्याएँ ठीक हुईं और Git से 612 स्रोत अंश सत्यापित हुए। प्रस्तावित बदलाव लागू करने के बाद चलाए गए परीक्षणों की संख्या 0 है।</td>
    </tr>
    <tr>
      <td nowrap><a href="outputs/killbill-regeneration-reference">पूरा डेटा फिर बनाने का संदर्भ</a></td>
      <td nowrap><a href="outputs/killbill-regeneration-reference/evidence-migration.json">हैश की तुलना</a><br><a href="outputs/killbill-regeneration-reference/business-qa.jsonl">व्यावसायिक JSONL</a><br><a href="outputs/killbill-regeneration-reference/architecture-design.jsonl">डिज़ाइन JSONL</a><br><a href="outputs/killbill-regeneration-reference/generation-report.json">डेटा बनाने की रिपोर्ट</a><br><a href="outputs/killbill-regeneration-reference/delivery-verification.json">Git सत्यापन</a></td>
      <td>Git से 627 स्रोत अंश सत्यापित हैं। रिकॉर्ड किए गए दोनों रन में चारों JSONL फ़ाइलों के SHA-256 हैश मिले।</td>
    </tr>
    <tr>
      <td nowrap><a href="outputs/spring-petclinic-validation">Spring Petclinic पर दूसरी रिपॉज़िटरी की जाँच</a></td>
      <td nowrap><a href="outputs/spring-petclinic-validation/business-qa.jsonl">व्यावसायिक JSONL</a><br><a href="outputs/spring-petclinic-validation/architecture-design.jsonl">डिज़ाइन JSONL</a><br><a href="outputs/spring-petclinic-validation/generation-report.json">डेटा बनाने की रिपोर्ट</a><br><a href="outputs/spring-petclinic-validation/delivery-verification.json">Git सत्यापन</a></td>
      <td>कमिट <a href="https://github.com/spring-projects/spring-petclinic/commit/6b2ad3e46f086bcafdb102314a605e837f582e1e"><code>6b2ad3e</code></a> पर Spring MVC की जाँच में 2 व्यावसायिक और 2 डिज़ाइन प्रश्न बने। कुल 12 रिकॉर्ड हैं और Git से 10 स्रोत अंश सत्यापित हैं।</td>
    </tr>
  </tbody>
</table>

इन आउटपुट में उद्धृत कोड अंशों के लिए [अपस्ट्रीम स्रोत कोड के लाइसेंस और स्रोत](docs/third-party/README.md) देखें।

<a name="detailed-usage"></a>
## 9. विस्तृत इस्तेमाल

पहले [Kill Bill का परिवेश तैयार करें](#first-run-setup), फिर प्रोजेक्ट की मूल डायरेक्टरी से Windows PowerShell के कमांड चलाएँ। उदाहरण के पथों की जगह अपनी रिपॉज़िटरी के पथ दें। हर कार्य अपना Python इंटरप्रेटर और `PYTHONPATH` सेट करता है। `petclinic` के लिए लिखने की अनुमति वाली डायरेक्टरी में नया पथ भी दे सकते हैं।

### पूरा डेटासेट, प्रश्न की खोज और निर्यात

<a name="regenerate-the-full-kill-bill-dataset"></a>
<a name="kill-bill-का-पूरा-डेटासेट-फिर-बनाएँ"></a>

**पूरा Kill Bill डेटासेट फिर बनाएँ।** रिग्रेशन टेस्ट चलाएँ, साथ दिए गए संदर्भ बैच की जाँच करें और 110 व्यावसायिक तथा 50 डिज़ाइन प्रश्न बनाएँ। फिर स्क्रिप्ट नई डायरेक्टरी की जाँच करके चारों JSONL फ़ाइलों के SHA-256 हैश अपने आप मिलाती है। अपेक्षित परिणाम हैं 627 स्रोत अंश, 384 ट्रेन और 96 टेस्ट रिकॉर्ड, और चार `Match = True`।

```powershell
.\scripts\run.ps1 regenerate -Repo 'C:/repos/killbill'
```

<a name="प्रश्न-संग्रह-में-खोज-और-alpaca-निर्यात"></a>

**प्रश्न-संग्रह में उत्तर खोजें।** सदस्यता रद्द करने का अनुरोध वापस लेने वाला प्रश्न चलाएँ, नई `generation-report.json` में `question_route = corpus_hit` देखें और साथ दिए उदाहरण की जाँच करें। [दर्ज उत्तर](outputs/killbill-formal-release/examples/uncancel-question/question-answer.jsonl) · [Git सत्यापन](outputs/killbill-formal-release/examples/uncancel-question/delivery-verification.json)

```powershell
.\scripts\run.ps1 ask-demo -Repo 'C:/repos/killbill'
```

**Alpaca फ़ाइलें निर्यात करें।** औपचारिक बैच के मौजूदा विभाजन की जाँच करके दोनों Alpaca JSONL फ़ाइलें और `dataset_info.json` अपडेट करें। किसी दूसरे बैच के लिए `-RunDir` में उसका पथ दें।

```powershell
.\scripts\run.ps1 export-alpaca
```

निर्यात में मूल विभाजन और पंक्तियों का क्रम बना रहता है। प्रश्न `instruction` में, JSON स्ट्रिंग के रूप में स्रोत साक्ष्य `input` में और संरचित उत्तर `output` में जाता है। LLaMA-Factory में `dataset_dir` को औपचारिक बैच की `dataset/` डायरेक्टरी पर सेट करें और `killbill_train` तथा `killbill_test` चुनें। हर भाषा में 128 ट्रेन और 32 टेस्ट रिकॉर्ड हैं। JSONL रिकॉर्ड और पंजीकरण कॉन्फ़िगरेशन की स्थानीय जाँच हो चुकी है। LLaMA-Factory की प्रीप्रोसेसिंग अभी नहीं चलाई गई है। [Qwen फ़ॉर्मेट](https://qwen15.readthedocs.io/en/stable/training/llama_factory.html) · [LLaMA-Factory फ़ॉर्मेट](https://github.com/hiyouga/LlamaFactory/blob/main/data/README.md)

### संशोधन और दूसरी रिपॉज़िटरी की जाँच

<a name="अन्य-संदर्भ-बैच-की-जाँच"></a>

**समीक्षित संशोधन की जाँच करें।** साथ दिए गए स्थिर संशोधन बैच को तय Git कमिट से अलग से सत्यापित करें।

```powershell
.\scripts\run.ps1 verify-reviewed -Repo 'C:/repos/killbill'
```

**समीक्षित संशोधन फिर बनाएँ।** `docs/data-quality-revision-cases.json` के समीक्षा मामलों को औपचारिक बैच पर लागू करें और परिणाम नई समय-मुद्रित डायरेक्टरी में लिखें।

```powershell
.\scripts\run.ps1 revise -Repo 'C:/repos/killbill'
```

**Petclinic नमूना जाँचें और फिर बनाएँ।** तय Spring Petclinic कमिट की जाँच करें या उसे अपेक्षित `origin` से लाएँ, साथ दिए गए 4 प्रश्नों, 12 रिकॉर्ड और 10 स्रोत अंशों की पुष्टि करें, फिर दो व्यावसायिक और दो डिज़ाइन प्रश्न तीनों भाषाओं में बनाएँ।

```powershell
.\scripts\run.ps1 petclinic -Repo 'C:/repos/spring-petclinic'
```

**Windows Git Bash** में प्रोजेक्ट की उसी मूल डायरेक्टरी से [फ़ॉरवर्ड करने वाली स्क्रिप्ट](scripts/run.sh) चलाएँ। बाकी कामों के लिए वही कार्य नाम और आर्ग्युमेंट इस्तेमाल करें।

```bash
bash scripts/run.sh verify -Repo 'C:/repos/killbill'
```

<a name="local-model-and-adapter-setup"></a>
<a name="वैकल्पिक-स्थानीय-मॉडल-और-अडैप्टर"></a>
<a name="9-वैकल्पिक-फ़ाइन-ट्यूनिंग-और-मूल्यांकन"></a>
## 10. वैकल्पिक फ़ाइन-ट्यूनिंग और मूल्यांकन

औपचारिक विभाजन से **Qwen2.5-1.5B-Instruct** को स्थानीय रूप से LoRA और Astra के साथ फ़ाइन-ट्यून किया गया। मूल मॉडल और दोनों अडैप्टर से पूरे परीक्षण सेट पर 96 उत्तर प्रति मॉडल बने। Codex ने 12 अलग प्रश्न (6 व्यावसायिक, 6 डिज़ाइन) तीनों भाषाओं में चुनकर मॉडल की पहचान छिपा कर समीक्षा की। इसमें प्रति मॉडल 36 और कुल 108 उत्तर थे। इस नमूने में मूल मॉडल, LoRA और Astra के औसत क्रमशः 2.50, 3.14 और 3.50 रहे। अधिकतम अंक 6 थे। हिन्दी में लंबाई सीमा पर रुके कुछ डिज़ाइन उत्तरों में स्वीकृति की शर्तें छूट गईं।

[प्रशिक्षण और मूल्यांकन रिपोर्ट](outputs/killbill-formal-release/finetuning/run-report.json) · [ब्लाइंड समीक्षा की विधि और नतीजे](outputs/killbill-formal-release/finetuning/quality-evaluation.md) · [ब्लाइंड समीक्षा के अंक](outputs/killbill-formal-release/finetuning/quality-blind-scores.lock.jsonl) · [मूल मॉडल के उत्तर](outputs/killbill-formal-release/finetuning/base-test-answers.jsonl) · [LoRA के उत्तर](outputs/killbill-formal-release/finetuning/lora-test-answers.jsonl) · [Astra के उत्तर](outputs/killbill-formal-release/finetuning/astra-test-answers.jsonl) · [LoRA अडैप्टर](outputs/killbill-formal-release/finetuning/lora-adapter) · [Astra अडैप्टर](outputs/killbill-formal-release/finetuning/astra-converted-adapter)

<details>
<summary>मॉडल की तैयारी, स्थानीय डिज़ाइन और इन्फ़रेंस का प्रदर्शन, और प्रशिक्षण</summary>

पहले [पाइपलाइन की तैयारी](#first-run-setup) एक बार पूरी करें। प्रोजेक्ट की मूल डायरेक्टरी में Windows PowerShell खोलकर नीचे के कमांड ब्लॉक क्रम से चलाएँ। वे अपने वेरिएबल ख़ुद सेट करते हैं, इसलिए सेटअप वाली विंडो खुली रखना ज़रूरी नहीं है। मॉडल के अलग परिवेश के लिए Windows के `py` लॉन्चर सहित Python 3.12 लगाएँ। निर्भरताएँ लगाने या मॉडल वज़न डाउनलोड करने के लिए नेटवर्क चाहिए। नीचे के कमांड में पहले इस्तेमाल हुआ Windows CUDA 12.8 कॉन्फ़िगरेशन है। इन्फ़रेंस के लिए PyTorch का संगत CPU बिल्ड भी इस्तेमाल कर सकते हैं। Astra प्रशिक्षण के लिए BF16 वाला CUDA GPU चाहिए। चेकपॉइंट पहले से डाउनलोड है, तो `$model` में उसका पथ दें।

```powershell
$formal = 'outputs/killbill-formal-release'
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

`$repo` को सेटअप में इस्तेमाल किए गए Kill Bill पथ पर सेट करें। साथ दिया `dryRun` इनपुट स्थानीय मॉडल पर चलाएँ और नया डिज़ाइन व रन की रिपोर्ट खोलें। पूछे जाने पर नए रन का पथ चिपकाएँ, ताकि उसके स्रोत उद्धरण Git से मिलाए जा सकें।

```powershell
$flow = '.\.flow-venv\Scripts\python.exe'
$repo = 'C:/repos/killbill'
$commit = '5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9'
$env:PYTHONPATH = (Join-Path (Get-Location) 'src')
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

<a name="10-windows-डेस्कटॉप-ऐप"></a>
## 11. Windows डेस्कटॉप ऐप

डेस्कटॉप ऐप में रिपॉज़िटरी आयात करने, उदाहरण प्रश्नोत्तर बनाने और स्रोत साक्ष्य देखने के लिए ग्राफ़िकल इंटरफ़ेस है। स्थानीय Git रिपॉज़िटरी जोड़ें या सार्वजनिक GitHub लिंक से आयात करें। ऐप उस समय का Git कमिट तय कर देता है। नई परियोजना में प्रश्न-संग्रह न हो, तो ऐप 2 व्यावसायिक और 2 आर्किटेक्चर डिज़ाइन प्रश्नों का बैच बनाना शुरू करता है। हर प्रश्न सरल चीनी, अंग्रेज़ी और हिन्दी में होता है।

परियोजना चुनने के बाद प्रश्न-संग्रह से कोई उदाहरण चुनें और उसका उत्तर, उद्धृत स्रोत अंश और पंक्ति संख्याएँ देखें। मौजूदा प्रश्न-संग्रह में सीधे खोज सकते हैं। कोई सवाल संग्रह में न हो, तो उत्तर बनाने के लिए स्थानीय मॉडल और मेल खाता Astra अडैप्टर सेट कर सकते हैं।

[Windows डेस्कटॉप ऐप की मार्गदर्शिका](docs/windows-desktop.hi.md)
