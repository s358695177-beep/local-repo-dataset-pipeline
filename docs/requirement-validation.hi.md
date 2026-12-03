# सामान्य बाहरी आवश्यकताओं के सत्यापन रन

[English](requirement-validation.en.md) · [简体中文](requirement-validation.md) · **हिन्दी**

Kill Bill कमिट का उपयोग करें `5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9` । स्वीकृत `outputs/20261202-200009-889082/architecture-design.jsonl` से प्रश्न को देखें। नीचे के स्वीकृति मानदंड प्रस्तावित सुविधाएँ लागू करने के बाद चलाए जाने वाले परीक्षण बताते हैं।

इस बार फिर से चलाने में वर्तमान कोड, एक ही निश्चित कमेंट और संलग्न इनपुट का उपयोग किया गया है। नीचे दिया गया इस बार फिर से चलाने का लिंक वास्तविक परिणाम है, पूर्ववर्ती मार्ग इस पृष्ठ के अंत में देखें।

<a name="command-and-backend"></a>
## आदेश और बैकएंड

प्रोजेक्ट मूल डायरेक्टरी से चलाएं, `$repo` को समीक्षा मशीन पर Kill Bill ट्री के मूल डायरेक्टरी से बदलें। प्रत्येक फ़ाइल के लिए अलग स्टैम्पटाइम डायरेक्टरी बनाई जाती है।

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

वास्तविक बैकएंड स्थानीय है Qwen2.5-1.5B-Instruct । मॉडल `.train-venv` ऑफलाइन लोड किया जाता है, CUDA का उपयोग किया जाता है, PyTorch `2.9.1+cu128`, Transformers `5.17.0`. रिपोर्ट में मॉडल कॉल, डिवाइस, स्रोत कोड चयन तथा अनअप्रूव्ड बाइंडिंग को सहेजा गया है। बाहरी पथ से पहले स्थिर कमिट प्रमाण लिया जाता है, फिर मॉडल द्वारा ड्राफ्ट तैयार किया जाता है। स्पष्ट विकल्पों और स्रोत कोड प्रमाण वाले अनुरोधों के लिए, पहले की क्रियाएँ मूल टेक्स्ट द्वारा सीलबंद हैं; स्विच, संगतता और दृश्यमान परिणाम आवश्यकता के आधार पर एक ही योजना में जाँचे गए हैं। मूल मॉडल को चलाने की रिपोर्ट में संग्रहीत करने की सलाह दी जाती है। स्वचालित प्रश्न तैयार करने में मूल नियमों का उपयोग किया जाता है। [उपयोग निर्देश](../README.hi.md#generate-a-design-for-an-external-requirement)

<a name="reproduction-runs-for-natural-language-and-three-language-coverage"></a>
## स्वाभाविक भाषा और तीनों भाषाओं की कवरेज के पुनरुत्पादन रन

| उपयोग मामले और पुनः इनपुट चलाना | जाँच परिणाम | इस बार फिर से चलाने का परिणाम |
|---|---|---|
| [सरल भाषा में इनपुट, डायरेक्टर में मिलान होने वाली घटना नहीं](requirements/before-subscription-start.json) | `CatalogResource.getPlanForSubscriptionAndDate` 391 – 393 पंक्ति। मूल शाखा सिर्फ पाठ है HTTP 400। योजना `Accept: application/problem+json` का उपयोग करके निदान चुनती है। | [इनपुट स्नैप](../outputs/20261203-070754-628663/requirement-input.json) · [योजना JSONL](../outputs/20261203-070754-628663/architecture-design.jsonl) · [चलन रिपोर्ट](../outputs/20261203-070754-628663/generation-report.json) |
| [अंग्रेजी इनपुट, अकाउंट हिट मेटाडेटा](requirements/account-lookup-metadata.json) | `AccountResource.getAccount` पंक्ति 212 से खाता लें। प्राप्त होने पर `includeLookupMeta=true` में `lookupMeta.matchState=FOUND` जोड़ा जाता है, डिफ़ॉल्ट प्रतिक्रिया और मौजूदा त्रुटियाँ बनी रहती हैं। | [इनपुट स्नैप](../outputs/20261203-070754-661122/requirement-input.json) · [योजना JSONL](../outputs/20261203-070754-661122/architecture-design.jsonl) · [चलन रिपोर्ट](../outputs/20261203-070754-661122/generation-report.json) |
| [हिंदी इनपुट, असूचित](requirements/after-subscription-cancel.json) | `CatalogResource.getPlanForSubscriptionAndDate` 396 – 399 पंक्ति। पहले मेल खाने वाली घटनाओं की जाँच करें, फिर स्वतंत्र `plan == null` शाखा 400 की ओर आगे बढ़ें। | [इनपुट स्नैप](../outputs/20261203-070814-320147/requirement-input.json) · [योजना JSONL](../outputs/20261203-070814-320147/architecture-design.jsonl) · [चलन रिपोर्ट](../outputs/20261203-070814-320147/generation-report.json) |
| [ट्रिगर प्रतिबंध बदलें, तीन भाषाओं में आउटपुट](requirements/catalog-diagnostics-query.json) | जेआन में दिए गए के समान 391 – 393 पंक्तियाँ हैं। स्विच को `diagnostics=true` पर बदलें, `application/json` का उपयोग करें, `code=NO_MATCHING_EVENT` वापस लें। तीन भाषाओं की स्वीकृति सभी समान सामान्य Accept अनुरोध हेडर के अंतर्गत तुलना स्विच चालू और डिफ़ॉल्ट दोनों में की जाती है। | [इनपुट स्नैप](../outputs/20261203-070814-290915/requirement-input.json) · [योजना JSONL](../outputs/20261203-070814-290915/architecture-design.jsonl) · [चलन रिपोर्ट](../outputs/20261203-070814-290915/generation-report.json) |

<a name="reproduction-runs-for-locating-external-requirements"></a>
## बाहरी आवश्यकता के लिए कोड ढूँढ़ने वाले पुनरुत्पादन रन

| उपयोग मामले और पुनः इनपुट चलाना | जाँच परिणाम | इस बार फिर से चलाने का परिणाम |
|---|---|---|
| [प्लगइन फिंगरप्रिंट मूल प्रश्न](requirements/plugin-fingerprint-original.json) | `PluginInfoResource.getPluginsInfo` 84 – 89 पंक्ति। नया `X-Content-Fingerprint` जोड़ा जाएगा ताकि पूर्ण प्रतिक्रिया सामग्री का हैश गणना की जा सके। | [इनपुट स्नैप](../outputs/20261203-070831-755466/requirement-input.json) · [योजना JSONL](../outputs/20261203-070831-755466/architecture-design.jsonl) · [चलन रिपोर्ट](../outputs/20261203-070831-755466/generation-report.json) |
| [प्लगइन फिंगरप्रिंट पुनर्लेखन](requirements/plugin-fingerprint-paraphrase.json) | मूल प्रश्न के इनपुट, साक्ष्य और अंतरिम स्वीकृति सेट के साथ मेल खाता है। | [इनपुट स्नैप](../outputs/20261203-070831-607896/requirement-input.json) · [योजना JSONL](../outputs/20261203-070831-607896/architecture-design.jsonl) · [चलन रिपोर्ट](../outputs/20261203-070831-607896/generation-report.json) |
| [प्लगइन फिंगरप्रिंट को नाम के लिए विशेष कर दिया गया](requirements/plugin-fingerprint-name-only.json) | एक ही प्रवेश बिंदु। केवल `includeFingerprint=true` पर `X-Plugin-Fingerprint` वापस करें, केवल हैश के क्रमबद्ध `pluginName`। संस्करण परिवर्तन से फिंगरप्रिंट नहीं बदलता, नाम बदलने पर परिवर्तन होता है। | [इनपुट स्नैप](../outputs/20261203-070929-400503/requirement-input.json) · [योजना JSONL](../outputs/20261203-070929-400503/architecture-design.jsonl) · [चलन रिपोर्ट](../outputs/20261203-070929-400503/generation-report.json) |
| [पैकेज प्रतिक्रिया एनकैप्सुलेशन मूल प्रश्न](requirements/base-plans-envelope-original.json) | `CatalogResource.getAvailableBasePlans` 361 – 377 पंक्ति। `includeCount=true` तब `items` और `count` लौटाए जाते हैं, स्वीकृति कवरेज दो मामलों में सामान्य है—खाली सूची और डिफ़ॉल्ट अनुक्रम। | [इनपुट स्नैप](../outputs/20261203-070859-511826/requirement-input.json) · [योजना JSONL](../outputs/20261203-070859-511826/architecture-design.jsonl) · [चलन रिपोर्ट](../outputs/20261203-070859-511826/generation-report.json) |
| [पैकेज प्रतिक्रिया एनकैप्सुलेशन पुनर्लिखित](requirements/base-plans-envelope-paraphrase.json) | मूल प्रश्न के इनपुट, साक्ष्य और अंतरिम स्वीकृति सेट के साथ मेल खाता है। | [इनपुट स्नैप](../outputs/20261203-070858-684067/requirement-input.json) · [योजना JSONL](../outputs/20261203-070858-684067/architecture-design.jsonl) · [चलन रिपोर्ट](../outputs/20261203-070858-684067/generation-report.json) |
| [रसीद विवरण फील्ड ठीक चल रहा](requirements/invoice-item-field-dry-run.json) | `InvoiceItemResource.modifyInvoiceItemCustomFields` ट्रांसफर `JaxRsResourceBase.modifyCustomFields` । प्रोटोकॉल पहले सत्यापन सफल होने के बाद, 287 पंक्ति लिखने से पहले फ़िल्टर किया जाता है, `dryRun=true` के समय 204 वापस किया जाता है एवं कॉल लिखने की संख्या शून्य होती है। | [इनपुट स्नैप](../outputs/20261203-070929-286989/requirement-input.json) · [योजना JSONL](../outputs/20261203-070929-286989/architecture-design.jsonl) · [चलन रिपोर्ट](../outputs/20261203-070929-286989/generation-report.json) |
| [लेबल नाम प्रतिक्रिया हेडर](requirements/tag-definition-name-header.json) | `TagDefinitionResource.getTagDefinition` 119 – 127 पंक्ति। `includeNameHeader=true` को सक्रिय करने के बाद, सफल प्रतिक्रिया में `tagDefinition.getName()` के द्वारा `X-Tag-Definition-Name` उत्पन्न करें। तीन भाषाओं की रिकॉर्ड, `DefaultTagUserApi` अभी भी रनटाइम बाइंडिंग सत्यापित नहीं हुई उम्मीदवार है। | [इनपुट स्नैप](../outputs/20261203-070957-253149/requirement-input.json) · [योजना JSONL](../outputs/20261203-070957-253149/architecture-design.jsonl) · [चलन रिपोर्ट](../outputs/20261203-070957-253149/generation-report.json) |
| [सूची भ्रम](requirements/ambiguous-catalog.json) | `source_retrieval` चरण में बाहर निकला। निष्फलति कारण चार समानांतर स्थान देता है, `CatalogResource.java` का पैकेज 391 , चरण 417 , उत्पाद 443 , मूल्य सारणी 469 पंक्ति। रिपोर्ट पूर्ण उम्मीदवार सूची को संरक्षित रखता है। | [इनपुट स्नैप](../outputs/20261203-070957-469740/requirement-input.json) · [चलन रिपोर्ट](../outputs/20261203-070957-469740/generation-report.json) |

12 दोहरी पुनः चलाव में, 11 बार डिज़ाइन उत्पन्न किया गया, कुल 15 रिकॉर्ड। एक के बाद एक Schema, उसी प्रश्न के लिए साक्ष्य और नियम उद्धरण सत्यापन, 52 में साक्ष्य निश्चित कमिट Git मूल पाठ के साथ सुसंगत है। अस्पष्टता वाला केस अपेक्षित निकास कोड 1 से समाप्त हुआ और रिपोर्ट में उम्मीदवार बने रहे। डिज़ाइन अंतर्योजन विवरण कार्यान्वित के बाद परीक्षण का वर्णन करता है।

<a name="past-runs"></a>
## पिछले रन

निम्नलिखित मूल चलने का डायरेक्टोरी इस कमिट कार्यक्षेत्र में अनुपस्थित है। ऐतिहासिक पथ को ट्रेस करने के लिए संरक्षित रखें।

<a name="bank-question-paraphrase-and-key-constraint"></a>
### संग्रह का प्रश्न, उसका पुनर्लेखन और मुख्य शर्त

| केस स्टडी | सत्यापन के लिए मुख्य स्रोत कोड और परिणाम | वास्तविक उत्पाद |
|---|---|---|
| प्लगइन जानकारी फिंगरप्रिंट मूल प्रश्न `repo.qa.c704f9ed975d6eed48d4.en` और पुनर्लेखन | दोनों बार `PluginInfoResource.java:84–89` पर हिट हुआ। 85 – 87 पंक्ति-पठन सूची को `PluginInfoJson` में रूपांतरित करें, 88 पंक्ति मूल JSON को वापस लौटाए। मौजूदा प्रतिक्रियाओं में पूर्ण सामग्री फिंगरप्रिंट जोड़ा जाएगा, केवल गणना के समय विनिर्देशित क्रम ही रहेगा। | मूल प्रश्न JSONL `outputs/20261203-023456-322263/architecture-design.jsonl` · पुनः लेखन JSONL `outputs/20261203-023603-827262/architecture-design.jsonl` |
| एक ही प्लगइन कार्य में जोड़े गए नामों के लिए विशेष प्रतिबंध | एक ही प्रवेश बिंदु। DTO `PluginInfoJson.java:31–71` साथ ही `pluginName` और `version` भी प्रदान किए जाते हैं। `includeFingerprint=true` में केवल `X-Plugin-Fingerprint` वापस करें, केवल हैश-सॉर्ट किए गए नाम। जब स्वीकृति संस्करण अलग-अलग बदलता है तो फिंगरप्रिंट अपरिवर्तित रहता है, नाम बदलने पर परिवर्तन होते हैं, और यह हेडर डिफ़ॉल्ट रूप से मौजूद नहीं होता। | JSONL `outputs/20261203-023653-548899/architecture-design.jsonl` · संरचित योजना `outputs/20261203-023653-548899/requirement-plan.json` · रिपोर्ट `outputs/20261203-023653-548899/generation-report.json` |
| उपलब्ध पैकेज प्रतिक्रिया एन्कोडिंग मूल प्रश्न `repo.qa.0a9c4b8fe5df66559d14.en` तथा पुनर्लेखन | दोनों बार `CatalogResource.java:355–377` पर हिट हुआ, 368 – 369 पंक्तियों के खाली सूचियों और 371 – 376 पंक्तियों की सामान्य सूचियों को प्रभावित किया। स्विच सक्रिय होने पर `items` और इस बार `count` लौटाए जाते हैं, डिफ़ॉल्ट में मूल अनुक्रम को बनाए रखा जाता है। दो ब्रांचों और शून्य ब्रांच के दो को स्वीकृति तुलना करें। | मूल प्रश्न JSONL `outputs/20261203-023807-203992/architecture-design.jsonl` · पुनः लेखन JSONL `outputs/20261203-023927-840089/architecture-design.jsonl` |

अकाउंट के लिए ईमेल पता जोड़ने का इलीमेटिक मूल प्रश्न स्वीकृति बैच में संग्रहित नियम `design.5691683568050b8e294d` में है। संबंधित रिकॉर्ड `repo.qa.fbd572e52700f2c0acb0.en` में कॉन्करेशन तथा टाइमआउट पुनःप्रयास को अधिकतम एक बार लिखने की आवश्यकता है, पावर-ओलेग कीव छोड़ देने पर मूल प्रक्रिया का उपयोग जारी रहेगा। [आदान-प्रदान नियम](../outputs/20261202-200009-889082/design-rules.json) · [डिज़ाइन रिकॉर्ड](../outputs/20261202-200009-889082/architecture-design.jsonl)

<a name="two-requirements-outside-the-bank"></a>
### प्रश्न-संग्रह से बाहर की दो आवश्यकताएँ

| केस स्टडी | स्रोत कोड सबूत और स्वीकृति | वास्तविक उत्पाद |
|---|---|---|
| इनवॉइस विवरणों में कस्टम फील्डों का अपडेट चलाएं | `InvoiceItemResource.java:156–157` चित्र के माध्यम से पुष्टि की गई `JaxRsResourceBase.modifyCustomFields` । 282 – 283 पंजीकरण के बाद, 287 पंक्ति `customFieldUserApi.updateCustomFields` से पहले शाखा जोड़ें। वैध चलन 204 है एवं कॉल संख्या शून्य है; फील्ड की कमी ID मूल त्रुटि के अनुरूप होती है; छोड़े गए स्विच मूल लेखन को निष्पादित करता है। | अंग्रेजी JSONL `outputs/20261203-023700-753538/architecture-design.jsonl` · रिपोर्ट `outputs/20261203-023700-753538/generation-report.json` |
| सिंगल टैग परिभाषा के लिए नाम प्रतिक्रिया हेडर | `TagDefinitionResource.java:119–126` ID में क्वेरी करके सफल रूप से असेंबल किया गया JSON , `TagDefinitionJson.java:65` के लिए `tagDefinition.getName()` का उपयोग किया जाता है। सफल प्रतिक्रिया निर्माण पर स्पष्ट स्विच और `X-Tag-Definition-Name` जोड़ें, बंद करना और हिट न होना अभी भी मूल कॉन्ट्रैक्ट का उपयोग करते हैं। `DefaultTagUserApi.java:102–107` रनटाइम बाइंडिंग प्रमाण अभी नहीं है घोषित किया गया स्रोत कोड उम्मीदवार। | तीन भाषाएँ JSONL `outputs/20261203-023835-356849/architecture-design.jsonl` · संरचित योजना `outputs/20261203-023835-356849/requirement-plan.json` · रिपोर्ट `outputs/20261203-023835-356849/generation-report.json` |

<a name="earlier-entry-point-and-exception-paths"></a>
### पुराना एंट्री पॉइंट और अपवाद पथ

| वैधता | परिणाम | वास्तविक रिपोर्ट |
|---|---|---|
| अकाउंट मेटाडेटा | प्रश्न पूरा होने पर `includeLookupMeta=true` के अनुसार `FOUND` लौटाया जाता है, मूल त्रुटि बरकरार रखी जाती है। | रिपोर्ट `outputs/20261203-023157-147858/generation-report.json` |
| सूची में कोई घटना नहीं | संक्षिप्त, `CatalogResource.java:391–393` , डिफ़ॉल्ट शुद्ध पाठ 400 。 | रिपोर्ट `outputs/20261203-023241-728563/generation-report.json` |
| सूची रद्द की गई है | हिंदी, `CatalogResource.java:396–399` , डिफ़ॉल्ट शुद्ध पाठ 400 . | रिपोर्ट `outputs/20261203-023329-249938/generation-report.json` |
| सूची खोज पैरामीटर निदान | तीन भाषाएँ, डिफ़ॉल्ट रखें 400 , केवल `diagnostics=true` में संरचित सामग्री लौटाएँ। | रिपोर्ट `outputs/20261203-023405-123117/generation-report.json` |
| अस्पष्ट इनपुट | अवरोध कोड 1 ，चार उम्मीदवार सूचीबद्ध करें: पैकेज, चरण, उत्पाद और मूल्य सारणी। | रिपोर्ट `outputs/20261203-022027-760397/generation-report.json` |
| मॉडल कॉन्फ़िगरेशन अनुपस्थित | अनुपस्थित अस्थायी मॉडल पथ को निर्देशित करने पर, एक्टिवेट कोड 1 , चरण `model_startup` , स्पष्ट रूप से लोड करने योग्य `REQUIREMENT_MODEL_DIR` की कमी है। | रिपोर्ट `outputs/20261203-020813-542686/generation-report.json` |
| स्वचालित प्रश्न उत्पादन | `--auto-pilot 1 1` दो प्रश्न और छह तीन-भाषी रिकॉर्ड बनाएं, रिपोर्ट में विभाजन संलग्न है। | रिपोर्ट `outputs/20261203-020750-364893/generation-report.json` |

रिट्रीट 48 कार्य सफल रहा। चयनित 11 बाहरी रनों से 15 रिकॉर्ड प्राप्त हुए, जिन्हें Schema, उद्धरणों और क्रॉस-आइटम साक्ष्य के माध्यम से प्रत्येक आइटम की जाँच की गई। 52 साक्ष्य बिट-दर-बिट रूप में स्थिर जमा किए गए Git मूल लेख के साथ तुलना किया गया है। दोन समूहों के मूल प्रश्न और पुनर्लेखन का एक ही प्रवेश, साक्ष्य और स्वीकृति संचय साझा है। मॉडल ने प्रारंभिक प्रयासों में अमान्य संरचनाएँ, सत्यापित न होने वाली वर्तमान स्थितियाँ या अनुवाद में खोए गए शाब्दिक मूल्यों को आउटपुट किया था। अंतिम निरीक्षण दो मूल डिज़ाइन प्रकारों और दो बैकडेट से बाहर के फ़ंक्शनों को कवर करता है। मुफ्त आवश्यकताओं के लिए अन्य मॉडल मसौदों को अभी भी स्रोत कोड की समीक्षा की आवश्यकता है।
