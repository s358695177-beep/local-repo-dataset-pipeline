# 2025 Interview Homework D की प्रस्तुति जाँच-सूची

[English](submission-checklist.en.md) · [简体中文](submission-checklist.md) · **हिन्दी**

मुख्य स्वीकृति रिपॉज़िटरी Kill Bill है, जिसका तय कमिट `5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9` है। मुख्य बैच `outputs/20261202-200009-889082/` है। परियोजना की मूल निर्देशिका से PowerShell में आदेश चलाएँ और उदाहरणों में `$repo` की जगह संबंधित स्थानीय रिपॉज़िटरी का पथ दें। [पुनरुत्पादन आदेश](../README.hi.md#regenerate-the-full-kill-bill-dataset) · [सिस्टम डिज़ाइन और डेटा प्रारूप](dataset-format.hi.md)

कोड के रूप में दिखाए पुराने रिपोर्ट और परीक्षण आउटपुट पथ उन रन के हैं जिनकी फ़ाइलें यहाँ शामिल नहीं हैं। मुख्य बैच के सापेक्ष लिंक बहाल की गई फ़ाइलों पर जाते हैं।

| जाँच | स्थिति | सत्यापन परिणाम |
|---|---|---|
| सिस्टम डिज़ाइन और दोनों रिकॉर्ड प्रकार | सफल | फ़ील्ड, मेटाडेटा, प्रमाण और तर्क, स्वचालित डिज़ाइन, तीन भाषा समर्थन, डुप्लिकेट हटाना और स्रोत समूह विभाजन दर्ज हैं। [डेटा प्रारूप](dataset-format.hi.md) |
| कार्य 1 में स्वचालित प्रश्न निर्माण और स्रोत पर तर्क | सफल | 110 अलग प्रश्न और तीन भाषाओं के 330 रिकॉर्ड। इसी पेज पर भुगतान डिस्पैच की जाँच देखें। [व्यावसायिक प्रश्नोत्तर JSONL](../outputs/20261202-200009-889082/business-qa.jsonl) |
| कार्य 2 में बैच डिज़ाइन और नियम मैपिंग | सफल | 50 अलग प्रश्न और तीन भाषाओं के 150 रिकॉर्ड। सभी 50 प्रश्न निर्मित नियमों से जुड़े हैं। [डिज़ाइन JSONL](../outputs/20261202-200009-889082/architecture-design.jsonl) · [खोजे गए नियम](../outputs/20261202-200009-889082/design-rules.json) |
| कार्य 2 की स्वाभाविक भाषा आवश्यकताएँ और तीन भाषाओं की कवरेज | सफल, पुनरुत्पादन फ़ाइलें साथ हैं | सरलीकृत चीनी, अंग्रेज़ी और हिन्दी इनपुट ने अपनी-अपनी भाषा में आउटपुट दिया। उसी कैटलॉग शाखा पर Accept नेगोशिएशन की जगह क्वेरी फ़्लैग करने पर डिज़ाइन तीनों भाषाओं में बना। [इनपुट, योजनाएँ और रिपोर्ट](requirement-validation.hi.md#reproduction-runs-for-natural-language-and-three-language-coverage) |
| बाहरी आवश्यकताओं के लिए स्रोत ढूँढ़ना | सफल, पुनरुत्पादन फ़ाइलें साथ हैं | प्लग-इन फ़िंगरप्रिंट और प्लान रैपिंग के मूल अनुरोध और बदली हुई शब्दावली अलग रन में जाँचे गए। अन्य जाँच में नाम-विशिष्ट शर्त, इनवॉइस ड्राई रन, टैग रिस्पॉन्स हेडर और संदिग्ध उम्मीदवार हैं। [इनपुट और सत्यापन परिणाम](requirement-validation.hi.md#reproduction-runs-for-locating-external-requirements) |
| तीन भाषाओं के प्रमाण, तय कमिट और समूह विभाजन | सफल | तीन भाषाओं के 160 प्रश्न समूह और 579 स्रोत अंश Git से सत्यापित हैं। प्रशिक्षण और परीक्षण में कोई साझा स्रोत समूह, प्रश्न या रिकॉर्ड ID नहीं है। [सत्यापन रिपोर्ट](../outputs/20261202-200009-889082/delivery-verification.json) · [विभाजन मैनिफ़ेस्ट](../outputs/20261202-200009-889082/dataset/split-manifest.json) |
| मॉड्यूल, एंट्री पॉइंट और नियमों की कवरेज | सफल, Petclinic की फ़ाइलें साथ हैं | Kill Bill के आँकड़े नीचे हैं। तय Spring Petclinic कमिट पर 2 व्यावसायिक और 2 डिज़ाइन प्रश्न बने। तीन भाषाओं के सभी 12 रिकॉर्ड और 9 स्रोत अंश सत्यापित हुए। [Kill Bill रिपोर्ट](../outputs/20261202-200009-889082/generation-report.json) · [Petclinic निर्माण रिपोर्ट](../outputs/20261203-072710-575956/generation-report.json) · [Petclinic व्यावसायिक प्रश्न](../outputs/20261203-072710-575956/business-qa.jsonl) · [Petclinic डिज़ाइन प्रश्न](../outputs/20261203-072710-575956/architecture-design.jsonl) |
| पूरे बैच की अर्थ गुणवत्ता और डिज़ाइन व्यवहार्यता | डेटा गुणवत्ता और स्थैतिक डिज़ाइन समीक्षा सफल | 10 व्यावसायिक प्रश्नों की शब्दावली और 44 डिज़ाइन प्रश्न संशोधित हुए। चिह्नित 54 समस्याएँ हल हुईं और 0 लंबित हैं। 160 प्रश्न, तीन भाषाओं के 480 रिकॉर्ड, तय कमिट के 612 प्रमाण अंश और मूल समूह विभाजन दोबारा जाँचे गए। डिज़ाइन लागू करने के बाद 0 वास्तविक परीक्षण चले। [मूल समीक्षा](semantic-review.hi.md) · [संशोधन और सत्यापन का विवरण](data-quality-revision.hi.md) · [व्यावसायिक डेटा](../outputs/20261203-081908-448784/business-qa.jsonl) · [डिज़ाइन डेटा](../outputs/20261203-081908-448784/architecture-design.jsonl) · [सत्यापन रिपोर्ट](../outputs/20261203-081908-448784/revision-report.json) |
| पाइपलाइन रिग्रेशन | सफल | नई Windows निर्देशिका में निकालकर चलाने पर सभी 65 Python परीक्षण सफल रहे। `--auto-pilot 1 1` से दो प्रश्न और तीन भाषाओं के 6 रिकॉर्ड बने। पूरे रन की व्यावसायिक, डिज़ाइन, प्रशिक्षण और परीक्षण की चारों JSONL फ़ाइलों के SHA-256 संदर्भ बैच से मिले। [आदेश और हैश की तुलना](../README.hi.md#regenerate-the-full-kill-bill-dataset) |
| रिस्पॉन्स के स्वरूप के अनुसार पहले रन का खोज मेटाडेटा | निर्माण और स्वतंत्र सत्यापन सफल | तय कमिट पर सीधे `--auto-pilot 110 50` चला। कैटलॉग के XML और JSON ऐरे एंट्री पॉइंट बॉडी यथावत रखते हैं और मिलान स्थिति रिस्पॉन्स हेडर में लौटाते हैं। खाते का JSON ऑब्जेक्ट एंट्री पॉइंट बॉडी में मेटाडेटा जोड़ता है। सत्यापन में 160 प्रश्न, तीन भाषाओं के 480 रिकॉर्ड और Git प्रमाण के 627 अंश थे। [उदाहरण और आदेश](reviewer-guide.hi.md#xmljson-verification-on-first-generation) · [डिज़ाइन JSONL](../outputs/20261203-085409-537854/architecture-design.jsonl) · [स्वतंत्र सत्यापन रिपोर्ट](../outputs/20261203-085409-537854/delivery-verification.json) |
| समान परीक्षण सेट पर वैकल्पिक फ़ाइन-ट्यूनिंग और मूल्यांकन | सफल | दोनों अडैप्टर के वज़न के हैश रिपोर्ट से मिलते हैं। तीनों सेट में प्रति मॉडल 96 उत्तर हैं, जिनके ID और क्रम मूल परीक्षण रिकॉर्ड जैसे हैं। [फ़ाइन-ट्यूनिंग रन रिपोर्ट](../outputs/20261202-200009-889082/finetuning/run-report.json) · [नमूना ब्लाइंड समीक्षा](reports/quality-evaluation.hi.md) |

<a name="verified-external-requirement-runs"></a>
## बाहरी आवश्यकताओं के सत्यापित रन

इस खंड में पहली सौंपने की रिकॉर्ड बनाए रखा गया है। [यह बाहरी आवश्यकता पुनः चलाएं](requirement-validation.hi.md#reproduction-runs-for-natural-language-and-three-language-coverage) संलग्न इनपुट स्नैपशॉट, योजना और चलाने की रिपोर्ट शामिल है।

[README के चार आवश्यक कमांड](../README.hi.md#generate-a-design-for-an-external-requirement) का उपयोग करें। हर बार समय डायरेक्टरी में मूल इनपुट, उम्मीदवार, बाइंडिंग योजना, JSONL और सत्यापन रिपोर्ट सहेजें। नीचे दिए गए लाइन नंबर सभी स्थिर कमिट को दर्शाते हैं।

| इनपुट | स्थिति निर्धारण और मुख्य निर्णय | वास्तविक उत्पाद |
|---|---|---|
| साधारण चीनी, सूची खोज में मेल खाने वाला घटना नहीं | `CatalogResource.java:391–393`。 `lastEventBeforeRequestedDate == null` में शुद्ध पाठ बनाए रखें 400 ، स्पष्ट Accept समझौता विकल्प जोड़ें। | चीनी JSONL `outputs/20261203-013635-124105/architecture-design.jsonl` · रिपोर्ट `outputs/20261203-013635-124105/generation-report.json` |
| ID द्वारा पूछे गए खाते के लिए हिट मेटाडेटा | `AccountResource.java:212–215`。 `getAccountById` में सफल प्रतिक्रिया जोड़ी गई है `lookupMeta.matchState=FOUND` , `includeLookupMeta=true` द्वारा सक्रिय किया गया है, मूल प्रतिक्रिया और मौजूदा त्रुटियाँ बरकरार रखी गई हैं। | अंग्रेजी JSONL `outputs/20261203-013635-385551/architecture-design.jsonl` · रिपोर्ट `outputs/20261203-013635-385551/generation-report.json` |
| नहीं, रद्द किए गए सब्सक्रिप्शन प्लानों के लिए प्रश्न | `CatalogResource.java:396–399`。 इवेंट जाँच करें, फिर `getNextPlan()` में खाली ब्रांच नया निदान लौटाएँ, मूल 400 को बनाए रखें। | हिंदी JSONL `outputs/20261203-013635-755044/architecture-design.jsonl` · रिपोर्ट `outputs/20261203-013635-755044/generation-report.json` |
| साधारण चीनी, सूची में मिलान न होने वाले घटनाओं के लिए क्वेरी पैरामीटर का उपयोग किया जाता है, आउटपुट तीन भाषाओं में | यह भी `CatalogResource.java:391–393` है। `diagnostics=true` को सक्षम करें `application/json` और `code=NO_MATCHING_EVENT`। तीन साझा संस्करण `repo.qa.d916640680c99c9e0300` तथा पाँच स्थान Git प्रमाण। | तीन भाषाएँ JSONL `outputs/20261203-013636-450406/architecture-design.jsonl` · विकल्प `outputs/20261203-013636-450406/design-rules.json` · रिपोर्ट `outputs/20261203-013636-450406/generation-report.json` |
| साधारण चीनी, किस डायरेक्टरी ऑब्जेक्ट की जांच करना है इसका उल्लेख नहीं | 4 समानार्थी उम्मीदवार वापस करें, पैकेज, चरण, उत्पाद या कीमत सूची में विशिष्ट वस्तुओं को जोड़कर दायरे को संकीर्ण किया जा सकता है। | [अस्पष्ट इनपुट](requirements/ambiguous-catalog.json) · विफलता रिपोर्ट `outputs/20261203-013701-650664/generation-report.json` |

उसी कैटलॉग शाखा में पहला डिज़ाइन Accept विकल्प छोड़ने और स्पष्ट रूप से भेजने की तुलना करता है। संशोधित डिज़ाइन में सामान्य Accept हेडर समान है और डिफ़ॉल्ट की तुलना `diagnostics=true` से होती है। दोनों डिफ़ॉल्ट साधारण टेक्स्ट 400 सत्यापित करते हैं। संशोधित डिज़ाइन की तीनों भाषाएँ सक्षम होने पर JSON और `NO_MATCHING_EVENT` की अपेक्षा करती हैं। दोनों में रद्द और सफल शाखाओं के अलग रिग्रेशन केस हैं।

```powershell
$repo = 'C:/repos/killbill'
$commit = '5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9'
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --requirement-file docs/requirements/ambiguous-catalog.json
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --auto-pilot 1 1
.\.flow-venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

<a name="verification-of-the-primary-batch"></a>
## मुख्य बैच का सत्यापन

```powershell
$repo = 'C:/repos/killbill'
.\.flow-venv\Scripts\python.exe -B src/verify_release.py --repo $repo --run-dir outputs/20261202-200009-889082
```

दो मूल Q&A डेटासेटों का SHA-256 पार्टिशन सूची के समान है। मूल पंक्ति और उसके विभाजन के गंतव्य की एक-एक जाँच करें। 105 एक स्रोत घटक प्रशिक्षण पक्ष में 86 और परीक्षण पक्ष में 19 जाता है, तीन स्तरों के चिह्नों का कोई मेल नहीं है।

| सेट | व्यावसायिक प्रश्न | डिज़ाइन प्रश्न | चीनी／अंग्रेजी／हिंदी | कुल रिकॉर्ड |
|---|---:|---:|---:|---:|
| मूल बैच | 110 | 50 | 160／160／160 | 480 |
| प्रशिक्षण | 88 | 40 | 128／128／128 | 384 |
| टेस्ट | 22 | 10 | 32／32／32 | 96 |

[पुनः जाँच रिपोर्ट](../outputs/20261202-200009-889082/delivery-verification.json) · [ट्रेनिंग सेट](../outputs/20261202-200009-889082/dataset/train.jsonl) · [टेस्ट सेट](../outputs/20261202-200009-889082/dataset/test.jsonl)

<a name="review-one-real-example-from-each-task"></a>
### हर कार्य से एक वास्तविक उदाहरण की जाँच

- **व्यावसायिक `repo.qa.509d700084a978c65b0b.en`।** `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/PaymentResource.java:745` पर `transactionType` के आधार पर डिस्पैच होता है। `AUTHORIZE` पंक्ति 747 पर `createAuthorizationWithPaymentControl`, `PURCHASE` पंक्ति 752 पर `createPurchaseWithPaymentControl` और `CREDIT` पंक्ति 757 पर `createCreditWithPaymentControl` को कॉल करता है। शाखाएँ क्रमशः पंक्ति 750 तथा 755 और 760 पर switch से निकलती हैं। पंक्तियाँ 761–762 की default शाखा तत्काल 412 लौटाती है। चुनी गई कॉल का परिणाम पंक्ति 764 पर रिस्पॉन्स बनाने के लिए जाता है। रिकॉर्ड का क्रमवार ट्रेस 412 को default तक सीमित करता है। [व्यावसायिक प्रश्नोत्तर JSONL](../outputs/20261202-200009-889082/business-qa.jsonl)
- **डिज़ाइन `repo.qa.3c072531438af21309df.en`।** `jaxrs/src/main/java/org/killbill/billing/jaxrs/resources/AccountResource.java:212–215` पहले अकाउंट की जाँच करें, फिर ऑडिट लॉग पढ़ें और `AccountJson` वापस लौटाएं 200. 379 – 382 लाइन के बाहरी की-वे वेरिएंट भी पहले पूछे जाते हैं और फिर एकत्रित किए जाते हैं। 203 – 205 स्तंभ-स्तंभ सफलता और मूल त्रुटि अनुबंध। इस प्रकार नया फील्ड हिट होने के बाद की रिस्पॉन्स जोड़ने वाले स्थान पर रखें, सक्रिय करते समय मूल डेटा बनाए रखें और `lookupMeta.matchState=FOUND` जोड़ें। आयोजन तुलना स्विच, ID बाहरी कुंजी, अनुपस्थिति एवं निर्भरता विफलता; अनुपस्थिति एवं विफलताएँ मूल स्थिति एवं त्रुटि-भाग को बनाए रखती हैं। [डिज़ाइन JSONL](../outputs/20261202-200009-889082/architecture-design.jsonl)

<a name="diversity-and-coverage"></a>
### विविधता और कवरेज

स्कैन में 2,079 फ़ाइलें और 4,187 इंडेक्स अंश थे। कॉल ग्राफ़ में 285 HTTP, 42 इवेंट बस और 6 अधिसूचना कतार एंट्री पॉइंट मिले और 1,174 स्थितियाँ ट्रैक हुईं। उम्मीदवारों में 31 शाखा विषय और 415 कॉल साइट थीं। इन्हें मानकीकृत कर 209 कार्यप्रवाह और 160 उम्मीदवार डिज़ाइन नियम मिले। 202 गौण कॉल और समान अर्थ वाली 56 डिज़ाइन हटाई गईं।

व्यावसायिक विषय कवर 20 एक घटक, प्रवेश मॉड्यूल के अनुसार JAX-RS 108 , भुगतान 1 , इनवॉइस 1। HTTP 108 、इवेंट बस 2 । अधिक प्रश्नों वाले घटकों में खाता 14, बिल 12, निदेश 10, सेवा पैक 9, भुगतान और सब्सक्रिप्शन प्रत्येक 8 शामिल हैं। साक्ष्य में `usage` 、 `catalog` 、 `invoice` 、 `overdue` 、 `payment` और `entitlement` भी शामिल हैं।

डिज़ाइन विषय 15 एक कॉम्पोनेंट को कवर करता है, इनलेट मॉड्यूल के अनुसार JAX-RS 48 , भुगतान 1 , इनवॉइस 1 के रूप में गिना जाता है। HTTP 48 、इवेंट बस 2 । 19 क्लास डिज़ाइन में, प्रोजेक्शन 7 , संस्करण और रीट्राइल प्रत्येक 6 , अकाउंटिंग और सॉर्टिंग प्रत्येक 5 , साथ ही चेक, पैगिन, बैलेंसिंग, प्रीव्यू, पावर-ओलेप, आरक्षण रद्दीकरण और डायग्नोसिस आदि। नमूने मुख्य रूप से HTTP व्यावसायिक नियमों का प्रतिनिधित्व करते हैं, सूचना कतार जबकि पाई गई थी, अंतिम चयन संख्या 0 है। [व्यापक कवरेज और प्रति प्रश्न प्रवेश बिंदु](../outputs/20261202-200009-889082/generation-report.json)

### Spring Petclinic

स्थानीय Spring Petclinic checkout स्थिर कमेंट `6b2ad3e46f086bcafdb102314a605e837f582e1e` का उपयोग करें। निम्नलिखित कमांड में `$repo` स्थानीय उसी सबमिट में checkout पथ को बदल सकता है।

```powershell
$repo = 'C:/repos/spring-petclinic'
$commit = '6b2ad3e46f086bcafdb102314a605e837f582e1e'
.\.flow-venv\Scripts\python.exe -B src/generate_dataset.py --repo $repo --commit $commit --auto-pilot 2 2
```

मूल बैच `outputs/20261203-011926-123619/` नहीं मिला।**इस बार फिर से चलाना**17 एक HTTP इनलेट और 42 ट्रैकिंग स्थिति का पता लगाएं। व्यावसायिक कवरेज `OwnerController.showOwner` के लिए पढ़ना और `PetController.processCreationForm` के लिए लिखना। डिज़ाइन किया गया `OwnerController.showOwner` क्वेरी प्रोजेक्शन तथा `OwnerController.processCreationForm` कमिट कॉलेस्ट्रेशन रीटर्न। कुल 12 तीन भाषा रिकॉर्ड और 9 स्थानों की Git साक्ष्य, विभाजित 9 ／ 3 。 यह स्रोत कोड उत्पादन और प्रमाण की जाँच करता है, Spring अनुप्रयोग और Java व्यावसायिक परीक्षण चलाने की जाँच के लिए रखे गए हैं। [निर्माण रिपोर्ट](../outputs/20261203-072710-575956/generation-report.json) · [व्यावसायिक प्रश्नोत्तर JSONL](../outputs/20261203-072710-575956/business-qa.jsonl) · [डिज़ाइन JSONL](../outputs/20261203-072710-575956/architecture-design.jsonl) · [पुनः जाँच रिपोर्ट](../outputs/20261203-072710-575956/delivery-verification.json)

<a name="optional-fine-tuning-and-evaluation"></a>
## वैकल्पिक फ़ाइन-ट्यूनिंग और मूल्यांकन

आधार मॉडल स्थानीय Qwen2.5-1.5B-Instruct है। मानक LoRA और Astra दोनों ने तीन भाषाओं के 384 रिकॉर्ड पर दो एपॉक का प्रशिक्षण लिया और प्रत्येक में 96 ऑप्टिमाइज़र अपडेट हुए। प्रशिक्षण रैंक दोनों की 4 और निर्यात रैंक क्रमशः 4 व 8 थीं। तीनों मॉडलों ने समान परीक्षण सेट पर 96 उत्तर प्रति मॉडल बनाए। आधार मॉडल, LoRA और Astra में पार्स होने वाले JSON की संख्या क्रमशः 0/96, 58/96 और 45/96 थी। कटे हुए उत्तरों की संख्या 7/96, 18/96 और 24/96 थी। [चलाने की कॉन्फ़िगरेशन](../outputs/20261202-200009-889082/finetuning/run-report.json) · [मूल उत्तर](../outputs/20261202-200009-889082/finetuning/base-test-answers.jsonl) · [LoRA उत्तर](../outputs/20261202-200009-889082/finetuning/lora-test-answers.jsonl) · [Astra उत्तर](../outputs/20261202-200009-889082/finetuning/astra-test-answers.jsonl)

Codex ने 12 अलग प्रश्न चुने, व्यावसायिक और डिज़ाइन में हर श्रेणी के 6 प्रश्न। तीन भाषाओं में 36 रिकॉर्ड और 108 अनाम उत्तरों को अंक मिले। अंक तय होने के बाद मॉडल की पहचान खोली गई। आधार मॉडल, LoRA और Astra के औसत अंक 6 में से क्रमशः 2.50, 3.14 और 3.50 थे। 36 भाषा रिकॉर्ड में आधार मॉडल की तुलना में Astra की 23 जीत, 10 बराबरी और 3 हार थीं। ये छोटे नमूने की एकल समीक्षा के अंक हैं। सभी 96 उत्तरों के स्वचालित माप अलग रखे गए हैं। [गुणवत्ता रिपोर्ट](reports/quality-evaluation.hi.md) · [प्रत्येक प्रश्न के अनुसार](../outputs/20261202-200009-889082/finetuning/quality-scores.jsonl)

10 हिन्दी डिज़ाइन रिकॉर्ड पर 768 टोकन, 1536-टोकन प्रीफ़िक्स और 2304 टोकन में सत्यापन योग्य स्वीकृति सभी में 2/20 रही। पूर्ण स्वीकृति 0/10 रही। लंबाई बढ़ाने पर कटे उत्तर कम हुए और अंक यथावत रहे। सुपरवाइज़न ऑडिट ने पुष्टि की कि सभी 120 डिज़ाइन प्रशिक्षण रिकॉर्ड के स्वीकृति फ़ील्ड लॉस में शामिल थे। मूल संदर्भों में 9 रिकॉर्ड की स्वीकृति पर्याप्त विशिष्ट नहीं थी। संशोधित संदर्भों की तुलना में 8 अलग प्रश्नों के तीन भाषाओं वाले 24 सत्यापन रिकॉर्ड थे। स्वीकृति 5/48 से 6/48 हुई, पूर्ण स्वीकृति 0/24 रही, स्रोत में बदलाव की जगह के अंक 22/48 से 21/48 और शाखा निर्धारण 11/48 से 10/48 हुआ। अपनाने की शर्तें पूरी नहीं हुईं। [लंबाई निदान](reports/astra-length-diagnostic.hi.md) · [निर्देशित एवं प्रॉम्प्ट निदान](reports/astra-design-diagnostic.hi.md) · [पुनर्व्याख्या तुलना](reports/astra-design-v2-pilot.hi.md)

[LoRA वजन](../outputs/20261202-200009-889082/finetuning/lora-adapter/adapter_model.safetensors) · [LoRA कॉन्फ़िगर](../outputs/20261202-200009-889082/finetuning/lora-adapter/adapter_config.json) · [Astra रूपांतरण भार](../outputs/20261202-200009-889082/finetuning/astra-converted-adapter/adapter_model.safetensors) · [Astra कॉन्फ़िगर](../outputs/20261202-200009-889082/finetuning/astra-converted-adapter/adapter_config.json)

<a name="reproduce-the-astra-experiments"></a>
### Astra प्रयोग फिर चलाएँ

प्रोजेक्ट मूल डायरेक्टरी से चलाएं, जिसमें `$run` को फिर से चलाने योग्य बैच कॉपी की ओर निर्देशित करें। स्क्रिप्ट कॉपी के `dataset/` और `finetuning/` से डेटा, औपचारिक रिपोर्ट एवं एडैप्टर को चलाती है, तथा कॉपी के प्रयोग उप-निदेशालय में लिखती है। ऐतिहासिक रिपोर्ट में कमांड रिकॉर्ड उस समय के निष्पादन पथ को दर्शाते हैं। [लंबाई निदान स्क्रिप्ट](../finetuning/experiments/diagnose_astra_length.py) · [निर्देशित एवं टीप संबंधी निदान स्क्रिप्ट](../finetuning/experiments/diagnose_astra_design.py) · [पुनः लेखन तुलना स्क्रिप्ट](../finetuning/experiments/astra_design_v2_pilot.py)

दोन निदान के लिए इनपुट की निरपेक्ष पथ की जाँच करके आगे चलने की स्थिति की जाँच की जाती है। नये कॉपी का उपयोग करते समय, खाली निदान आउटपुट डायरेक्टर से शुरू करें। निर्देशित एवं टीप-आधारित निदान में `astra-length-diagnostic/design-scores.jsonl` भी पढ़ा जाता है, कृपया चलाने से पहले लंबाई निदान के प्रत्येक प्रश्न के अंक प्रदान करें। पुनः लेखन तुलना आधारित पर्यवेक्षण ऑडिट। नया कंट्रोल शुरू करने से पहले, अभी तक लॉक नहीं की गई वैरिफ़ाइंग सूची की प्रति का उपयोग करें, और उसके `finetuning/astra-design-v2-pilot/` में समीक्षित `reference-rewrite-spec.jsonl` प्रदान करें।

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
