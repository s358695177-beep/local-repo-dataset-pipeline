# स्थानीय कोड रिपॉज़िटरी की प्रश्नोत्तर डेटा पाइपलाइन

[English](README.md) · [简体中文](README.zh-CN.md) · **हिन्दी**

<a name="यहाँ-से-शुरू-करें"></a>
यह परियोजना स्थानीय Java Git रिपॉज़िटरी से स्रोत कोड पर आधारित व्यावसायिक प्रश्नोत्तर और आर्किटेक्चर डिज़ाइन तैयार करती है। यह दी गई नई आवश्यकता के लिए भी डिज़ाइन प्रस्ताव बना सकती है। **2025 Interview Homework D** के लिए Kill Bill पर 160 प्रश्न दिए गए हैं। हर प्रश्न का एक रिकॉर्ड अंग्रेज़ी, सरल चीनी और हिन्दी में है।

[समर्थित परिदृश्य](#core-scenarios) · [वितरण की फ़ाइलें](#formal-delivery) · [जल्दी शुरू करें](#first-run-setup)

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

## 3. डिज़ाइन के मुख्य सिद्धांत

1. **कॉल ग्राफ़ से संबंधित कोड ढूँढ़ें।** Tree-sitter से पूरी Java फ़ाइलें पढ़ें। प्रवेश बिंदु पहचानें और उन कॉल को आगे खोजें जिनका लक्ष्य पता चलता है। जहाँ आगे का पता न चले, उस सीमा को भी दर्ज करें ताकि साक्ष्य का दायरा साफ़ रहे।
2. **तय Git कमिट से उद्धरण मिलाएँ।** रिपॉज़िटरी के सापेक्ष पथ और पंक्तियों की सीमा से मूल कोड पढ़ें। पहली और आखिरी पंक्ति भी शामिल करें। रिकॉर्ड की बनावट और साक्ष्य-संदर्भ जाँचें, फिर एक स्वतंत्र रन में उद्धरण Git से मिलाएँ।
3. **स्रोत समूह के आधार पर बाँटें।** जिन प्रश्नों की मूल कार्रवाई और साक्ष्य समान हों, उन्हें और उनके सभी भाषा संस्करणों को `group_id` के आधार पर प्रशिक्षण या परीक्षण में एक साथ रखें।

<a name="कार्यप्रवाह-का-अवलोकन"></a>
## 4. शुरू से अंत तक का कार्यप्रवाह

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

## 5. दस्तावेज़ों की मार्गदर्शिका

| दस्तावेज़ | किस काम के लिए |
| --- | --- |
| [सिस्टम डिज़ाइन और डेटा प्रारूप](docs/dataset-format.hi.md) | पाइपलाइन के भीतर के चरण, रिकॉर्ड फ़ील्ड, व्यावसायिक तर्क, डिज़ाइन निर्णय और कवरेज। |
| [JSON Schema](schemas/record.schema.json) | दोनों तरह के रिकॉर्ड जाँचने के मशीन-पठनीय नियम। |
| [Windows डेस्कटॉप गाइड](docs/windows-desktop.hi.md) | Tkinter ऐप शुरू करना, वर्कस्पेस, स्थानीय प्रश्न खोजना और वैकल्पिक मॉडल सेटअप। |

## 6. पाइपलाइन के चरण

- **स्वचालित बैच।** नियमों से रिकॉर्ड बनाएँ (3-1), जाँचें (4-1) और लिखें (1-2)। लक्ष्य संख्या पूरी होने पर डेटा बाँटें (4-2)।
- **आवश्यकता से डिज़ाइन।** पहले संबंधित स्रोत ढूँढ़ें (2-4), फिर डिज़ाइन तैयार करें (3-5, 3-6)।
- **प्रश्न-संग्रह में खोज।** उसी रिपॉज़िटरी और कमिट में खोजें (3-7)। सत्यापित उत्तर मिलते ही उसे लौटाएँ और कॉल ग्राफ़ (2-2) छोड़ दें। उत्तर न मिले तो पहले मेल खाता Astra अडैप्टर तैयार करें (5-4), फिर स्रोत का विश्लेषण (2) और स्थानीय इन्फ़रेंस (3-8) करें।

<table>
  <thead>
    <tr>
      <th width="245" scope="col">चरण संख्या</th>
      <th scope="col">Python पैकेज या फ़ाइल</th>
      <th scope="col">उपयोग</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>1 प्रवेश और काम का बँटवारा</strong></td>
      <td><code>src/data_pipeline/</code></td>
      <td>इनपुट लें और चुना गया कार्यप्रवाह चलाएँ। हर रन की निर्देशिका और आउटपुट फ़ाइलें संभालें।</td>
    </tr>
    <tr>
      <td>1-1</td>
      <td><code>src/data_pipeline/generate_dataset.py</code></td>
      <td>इनपुट पढ़ें और चुना गया कार्यप्रवाह चलाएँ।</td>
    </tr>
    <tr>
      <td>1-2</td>
      <td><code>src/data_pipeline/run_output.py</code></td>
      <td>समय-मुद्रा वाली रन निर्देशिकाएँ बनाएँ, आउटपुट का पथ संभालें और रिकॉर्ड व निर्माण रिपोर्ट लिखें。</td>
    </tr>
    <tr>
      <td><strong>2 रिपॉज़िटरी का विश्लेषण</strong></td>
      <td><code>src/source_analysis/</code></td>
      <td>तय कमिट पढ़ें, Java कॉल ग्राफ़ बनाएँ और स्रोत साक्ष्य ढूँढ़ें।</td>
    </tr>
    <tr>
      <td>2-1</td>
      <td><code>src/source_analysis/git_source.py</code></td>
      <td>रिपॉज़िटरी की पहचान करें और Git में रखी फ़ाइलों के मूल बाइट पढ़ें।</td>
    </tr>
    <tr>
      <td>2-2</td>
      <td><code>src/source_analysis/discover_flows.py</code></td>
      <td>Java पार्स करें, क्लास और मेथड का इंडेक्स बनाएँ, कॉल के लक्ष्य पता करें और व्यावसायिक प्रवेश बिंदुओं से पहुँच सकने वाला कोड खोजें।</td>
    </tr>
    <tr>
      <td>2-3</td>
      <td><code>src/source_analysis/source_evidence.py</code></td>
      <td>तय कमिट से फ़ाइल और पंक्ति सीमा के अनुसार स्रोत अंश निकालें और उन्हें Git के मूल अंशों से मिलाएँ।</td>
    </tr>
    <tr>
      <td>2-4</td>
      <td><code>src/source_analysis/design_source_search.py</code></td>
      <td>आवश्यकता या प्रश्न से जुड़े प्रवेश बिंदुओं को प्रासंगिकता के क्रम में रखें और कार्यान्वयन का साक्ष्य ढूँढ़ने के लिए उनकी कॉल का अनुसरण करें।</td>
    </tr>
    <tr>
      <td><strong>3 प्रश्नोत्तर और डिज़ाइन तैयार करना</strong></td>
      <td><code>src/qa_generation/</code><br><code>src/model_runtime/</code><br><code>finetuning/</code></td>
      <td>नियमों से बैच में प्रश्न बनाएँ, दी गई आवश्यकता से डिज़ाइन तैयार करें, प्रश्न-संग्रह से उत्तर खोजें और ज़रूरत पड़ने पर स्थानीय इन्फ़रेंस चलाएँ।</td>
    </tr>
    <tr>
      <td>3-1</td>
      <td><code>src/qa_generation/automatic_question_generation.py</code></td>
      <td>कॉल ग्राफ़ से व्यावसायिक प्रवाह और डिज़ाइन मामले चुनें, दोहराव हटाएँ और नियमों से रिकॉर्ड बनाएँ। स्वचालित बैच के लिए स्थानीय मॉडल की ज़रूरत नहीं है।</td>
    </tr>
    <tr>
      <td>3-2</td>
      <td><code>src/qa_generation/lookup_response.py</code></td>
      <td>वैकल्पिक मेटाडेटा के डिज़ाइन नियमों के लिए Java क्वेरी रिस्पॉन्स का स्टेटस कोड, मीडिया प्रकार और बॉडी की संरचना पहचानें।</td>
    </tr>
    <tr>
      <td>3-3</td>
      <td><code>src/qa_generation/design_rules.py</code></td>
      <td>स्रोत कोड के प्रवाह में मिली कार्रवाइयों और शर्तों से डिज़ाइन के तरीके और उनका दायरा तय करें।</td>
    </tr>
    <tr>
      <td>3-4</td>
      <td><code>src/qa_generation/compose_automatic_qa.py</code></td>
      <td>स्रोत से पुष्ट समान तथ्यों, नियमों और साक्ष्यों से तीन भाषाओं में व्यावसायिक उत्तर और डिज़ाइन प्रस्ताव बनाएँ।</td>
    </tr>
    <tr>
      <td>3-5</td>
      <td><code>src/qa_generation/requirement_design.py</code></td>
      <td>आवश्यकता पढ़ें, संबंधित स्रोत ढूँढ़ने के लिए 2-4 का उपयोग करें और डिज़ाइन बनाने के लिए साक्ष्य 3-6 को दें। मॉडल की ज़रूरत होने पर 3-8 के ज़रिए 3-9 चलाएँ।</td>
    </tr>
    <tr>
      <td>3-6</td>
      <td><code>src/qa_generation/design_plan_content.py</code></td>
      <td>एक साझा डिज़ाइन योजना बनाएँ और उसकी जाँच करें। फिर माँगी गई भाषाओं में उसे स्रोत संदर्भों के साथ लिखें।</td>
    </tr>
    <tr>
      <td>3-7</td>
      <td><code>src/qa_generation/question_answer.py</code></td>
      <td>मौजूदा रिपॉज़िटरी और Git कमिट के प्रश्न-संग्रह में उत्तर खोजें और मिले उत्तर का स्रोत साक्ष्य जाँचें। उत्तर मिलने पर 1-1 वही उत्तर लौटाता है और कॉल ग्राफ़ (2-2) नहीं बनाता। उत्तर न मिलने पर 1-1 पहले 5-4 से अडैप्टर तैयार करता है और स्रोत का विश्लेषण (2) पूरा करता है। उसके बाद 3-8 के ज़रिए उत्तर बनाएँ।</td>
    </tr>
    <tr>
      <td>3-8</td>
      <td><code>src/model_runtime/local_model_client.py</code></td>
      <td>3-9 को स्थानीय उपप्रक्रिया के रूप में शुरू करें और मॉडल के अनुरोध व जवाब JSON की अलग-अलग पंक्तियों में भेजें और लें।</td>
    </tr>
    <tr>
      <td>3-9</td>
      <td><code>finetuning/local_model_backend.py</code></td>
      <td>स्थानीय आधार मॉडल और दिया गया Astra अडैप्टर लोड करें, इन्फ़रेंस चलाएँ और तैयार टेक्स्ट लौटाएँ।</td>
    </tr>
    <tr>
      <td><strong>4 डेटा की डिलीवरी</strong></td>
      <td><code>src/data_pipeline/</code></td>
      <td>डेटासेट की जाँच करें, उसे बाँटें, निर्यात करें, दोबारा जाँचें और संशोधित करें। रन की सामग्री लिखने के लिए 1-2 का उपयोग करें।</td>
    </tr>
    <tr>
      <td>4-1</td>
      <td><code>src/data_pipeline/dataset_validation.py</code></td>
      <td>रिकॉर्ड का Schema, स्रोत साक्ष्य के संदर्भ और भाषा संस्करणों के बीच संगति जाँचें।</td>
    </tr>
    <tr>
      <td>4-2</td>
      <td><code>src/data_pipeline/split_dataset.py</code></td>
      <td>हर स्रोत समूह को एक ही हिस्से में रखें। प्रशिक्षण और परीक्षण की JSONL फ़ाइलें, विभाजन का मैनिफ़ेस्ट और Alpaca निर्यात लिखें।</td>
    </tr>
    <tr>
      <td>4-3</td>
      <td><code>src/data_pipeline/release_layout.py</code></td>
      <td>रिलीज़ का फ़ोल्डर बदलने पर भी पुराने बैच की पहचान और साझा फ़ाइलें ढूँढ़ें।</td>
    </tr>
    <tr>
      <td>4-4</td>
      <td><code>src/data_pipeline/verify_release.py</code></td>
      <td>अलग प्रवेश बिंदु से रिकॉर्ड और साक्ष्य तय स्रोत से फिर मिलाएँ। डेटा का विभाजन हो चुका हो तो उसे भी जाँचें।</td>
    </tr>
    <tr>
      <td>4-5</td>
      <td><code>src/data_pipeline/revise_dataset.py</code></td>
      <td>अलग प्रवेश बिंदु से समीक्षा में तय सुधार लागू करें, डेटा फिर जाँचें और नया बैच लिखें।</td>
    </tr>
    <tr>
      <td><strong>5 वैकल्पिक फ़ाइन-ट्यूनिंग<br>और मूल्यांकन</strong></td>
      <td><code>finetuning/</code><br><code>src/model_runtime/</code></td>
      <td>मॉडल अडैप्टर का प्रशिक्षण और मूल्यांकन करें। स्थानीय प्रश्नोत्तर के लिए मेल खाता Astra अडैप्टर तैयार करें।</td>
    </tr>
    <tr>
      <td>5-1</td>
      <td><code>finetuning/train_and_evaluate.py</code></td>
      <td>LoRA और Astra से Qwen को फ़ाइन-ट्यून करें। आधार मॉडल और दोनों अडैप्टर का मूल्यांकन चलाएँ।</td>
    </tr>
    <tr>
      <td>5-2</td>
      <td><code>finetuning/smoke_test.py</code></td>
      <td>CUDA पर छोटे प्रशिक्षण और दोबारा लोड करने की जाँच चलाएँ। डेटा एन्कोडिंग, Astra कैलिब्रेशन और अडैप्टर निर्यात के लिए साझा फ़ंक्शन दें।</td>
    </tr>
    <tr>
      <td>5-3</td>
      <td><code>finetuning/evaluation.py</code></td>
      <td>परीक्षण सेट पर उत्तर बनाएँ, तय नियमों से जाँचें और मानवीय समीक्षा की सामग्री निर्यात करें।</td>
    </tr>
    <tr>
      <td>5-4</td>
      <td><code>src/model_runtime/astra_adapter_manager.py</code></td>
      <td>प्रशिक्षण बैच और अडैप्टर की संगतता जाँचें। मेल खाता अडैप्टर दोबारा इस्तेमाल करें, या प्रशिक्षण की ज़रूरत और उसकी शर्तें पूरी होने पर 5-5 चलाएँ।</td>
    </tr>
    <tr>
      <td>5-5</td>
      <td><code>finetuning/train_question_astra.py</code></td>
      <td>ऑफ़लाइन प्रश्नोत्तर के लिए मेल खाते डेटा पर Astra प्रशिक्षित करें, अडैप्टर निर्यात करें और जाँचें कि वह दोबारा लोड होता है।</td>
    </tr>
  </tbody>
</table>

### संबंधित परीक्षण

| संबंधित&nbsp;चरण | Python फ़ाइल | परीक्षण का दायरा |
| --- | --- | --- |
| 1-1 | `tests/test_generate_dataset.py` | डेटा निर्माण का प्रवेश बिंदु, जिसमें लिखने और बाँटने से पहले की जाँच शामिल है। |
| 2-2 | `tests/test_discover_flows.py` | कॉल के लक्ष्य, कॉलबैक और अपुष्ट उम्मीदवारों की पहचान। |
| 3-1 | `tests/test_automatic_question_generation.py` | व्यावसायिक और डिज़ाइन नियम, दोहराव हटाना और तीनों भाषाओं में साक्ष्य का मेल। |
| 3-5 | `tests/test_requirement_design.py` | आवश्यकता का इनपुट, स्रोत खोज और डिज़ाइन में तय व्यवहार। |
| 3-7 | `tests/test_question_answer.py` | प्रश्न-संग्रह में मेल, साक्ष्य की जाँच और उत्तर न मिलने पर अडैप्टर की तैयारी। |
| 4-1 | `tests/test_dataset_format.py` | रिकॉर्ड का Schema, भाषाओं का कवरेज और संदर्भ की जाँच। |
| 4-2 | `tests/test_split_dataset.py` | स्रोत समूह के आधार पर विभाजन, फिर चलाने पर वही नतीजा और Alpaca निर्यात। |

<a name="formal-delivery"></a>
<a name="औपचारिक-वितरण"></a>
## 7. वितरण की सामग्री

<table>
  <thead>
    <tr>
      <th width="345" scope="col">सामग्री</th>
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
      <td>कमिट <code>6b2ad3e46f086bcafdb102314a605e837f582e1e</code> पर Spring MVC की जाँच में 2 व्यावसायिक और 2 डिज़ाइन प्रश्न बने। कुल 12 रिकॉर्ड हैं और Git से 10 स्रोत अंश सत्यापित हैं।</td>
    </tr>
  </tbody>
</table>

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

## 10. Windows डेस्कटॉप ऐप

डेस्कटॉप ऐप में रिपॉज़िटरी आयात करने, उदाहरण प्रश्नोत्तर बनाने और स्रोत साक्ष्य देखने के लिए ग्राफ़िकल इंटरफ़ेस है। स्थानीय Git रिपॉज़िटरी जोड़ें या सार्वजनिक GitHub लिंक से आयात करें। ऐप उस समय का Git कमिट तय कर देता है। नई परियोजना में प्रश्न-संग्रह न हो, तो ऐप 2 व्यावसायिक और 2 आर्किटेक्चर डिज़ाइन प्रश्नों का बैच बनाना शुरू करता है। हर प्रश्न सरल चीनी, अंग्रेज़ी और हिन्दी में होता है।

परियोजना चुनने के बाद प्रश्न-संग्रह से कोई उदाहरण चुनें और उसका उत्तर, उद्धृत स्रोत अंश और पंक्ति संख्याएँ देखें। मौजूदा प्रश्न-संग्रह में सीधे खोज सकते हैं। कोई सवाल संग्रह में न हो, तो उत्तर बनाने के लिए स्थानीय मॉडल और मेल खाता Astra अडैप्टर सेट कर सकते हैं।

[Windows डेस्कटॉप ऐप की मार्गदर्शिका](docs/windows-desktop.hi.md)
