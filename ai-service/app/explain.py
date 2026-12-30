"""Plain-language text for every evidence code, in English, Hindi and Telugu.

Explanations are templates filled only with facts from the evidence ledger,
so the report can never state something a check did not find.
"""
from __future__ import annotations

LANGS = ("en", "hi", "te")

LABELS: dict[str, dict[str, str]] = {
    "ACCOUNT_HANDLING": {
        "en": "Asks for your trading login, or offers to trade your account for you",
        "hi": "आपका ट्रेडिंग लॉगिन मांगता है, या आपके खाते से खुद ट्रेड करने की पेशकश करता है",
        "te": "మీ ట్రేడింగ్ లాగిన్ అడుగుతోంది, లేదా మీ అకౌంట్‌లో తామే ట్రేడ్ చేస్తామంటోంది",
    },
    "GUARANTEED_RETURNS": {
        "en": "Promises guaranteed or risk-free returns; no real investment can promise this",
        "hi": "गारंटीड या बिना जोखिम वाले रिटर्न का वादा करता है; कोई असली निवेश ऐसा वादा नहीं कर सकता",
        "te": "గ్యారంటీ లేదా రిస్క్ లేని లాభాలు ఇస్తామంటోంది; నిజమైన ఏ పెట్టుబడీ ఇలా హామీ ఇవ్వలేదు",
    },
    "RETURN_PROMISE": {
        "en": "Promises a fixed daily or weekly return",
        "hi": "रोज़ या हर हफ़्ते तय रिटर्न का वादा करता है",
        "te": "రోజుకు లేదా వారానికి ఖచ్చితమైన లాభం ఇస్తామంటోంది",
    },
    "URGENCY": {
        "en": "Pushes you to pay or join quickly",
        "hi": "जल्दी पैसे देने या जुड़ने का दबाव डालता है",
        "te": "త్వరగా డబ్బు కట్టమని లేదా చేరమని ఒత్తిడి చేస్తోంది",
    },
    "GROUP_INVITE": {
        "en": "Invites you to a WhatsApp or Telegram trading group (common in scams; not scored on its own)",
        "hi": "व्हाट्सऐप या टेलीग्राम ट्रेडिंग ग्रुप में बुलाता है (धोखाधड़ी में आम; अकेले इससे स्कोर नहीं बढ़ता)",
        "te": "వాట్సాప్ లేదా టెలిగ్రామ్ ట్రేడింగ్ గ్రూప్‌లో చేరమంటోంది (మోసాల్లో సాధారణం; దీని ఒక్కదానితో స్కోర్ పెరగదు)",
    },
    "MODEL_HIGH": {
        "en": "Our language model rates the wording as very similar to known scam messages",
        "hi": "हमारा भाषा मॉडल इन शब्दों को ज्ञात धोखाधड़ी संदेशों जैसा मानता है",
        "te": "మా భాషా మోడల్ ఈ పదాలు తెలిసిన మోస మెసేజ్‌ల లాగే ఉన్నాయని అంచనా వేసింది",
    },
    "NON_VALID_UPI_WITH_CLAIM": {
        "en": "Claims SEBI registration but asks for payment to a UPI ID that is not an @valid handle",
        "hi": "सेबी पंजीकरण का दावा करता है, पर ऐसे UPI ID पर पैसे मांगता है जो @valid हैंडल नहीं है",
        "te": "సెబీ రిజిస్ట్రేషన్ ఉందని చెబుతూ, @valid హ్యాండిల్ కాని UPI ID కి డబ్బు అడుగుతోంది",
    },
    "VALID_HANDLE_FORMAT": {
        "en": "The UPI ID uses SEBI's @valid format; confirm it on SEBI Check, because the format alone is not proof",
        "hi": "यह UPI ID सेबी के @valid फ़ॉर्मेट में है; सेबी चेक पर पुष्टि करें, क्योंकि सिर्फ़ फ़ॉर्मेट सबूत नहीं है",
        "te": "ఈ UPI ID సెబీ @valid ఫార్మాట్‌లో ఉంది; ఫార్మాట్ ఒక్కటే రుజువు కాదు కాబట్టి సెబీ చెక్‌లో నిర్ధారించుకోండి",
    },
    "NCRP_MATCH": {
        "en": "You found this UPI ID, number or account in the NCRP suspect search",
        "hi": "आपको यह UPI ID, नंबर या खाता NCRP संदिग्ध खोज में मिला",
        "te": "ఈ UPI ID, నంబర్ లేదా అకౌంట్ NCRP అనుమానితుల సెర్చ్‌లో మీకు కనిపించింది",
    },
    "NCRP_NO_MATCH": {
        "en": "Not found in the NCRP suspect search; this proves nothing, because the list only holds reported cases",
        "hi": "NCRP संदिग्ध खोज में नहीं मिला; इससे कुछ साबित नहीं होता, क्योंकि सूची में सिर्फ़ शिकायत वाले मामले हैं",
        "te": "NCRP అనుమానితుల సెర్చ్‌లో కనిపించలేదు; దీనితో ఏమీ రుజువు కాదు, ఎందుకంటే ఫిర్యాదు చేసిన కేసులే ఆ జాబితాలో ఉంటాయి",
    },
    "SEBI_CHECK_CONFIRMED": {
        "en": "You confirmed on SEBI Check that this payee belongs to the registered entity named",
        "hi": "आपने सेबी चेक पर पुष्टि की कि यह प्राप्तकर्ता बताई गई पंजीकृत संस्था का है",
        "te": "ఈ చెల్లింపుదారు పేర్కొన్న రిజిస్టర్డ్ సంస్థదేనని మీరు సెబీ చెక్‌లో నిర్ధారించారు",
    },
    "SEBI_CHECK_NOT_FOUND": {
        "en": "SEBI Check did not confirm this payee as a registered intermediary",
        "hi": "सेबी चेक ने इस प्राप्तकर्ता को पंजीकृत मध्यस्थ के रूप में पुष्टि नहीं की",
        "te": "ఈ చెల్లింపుదారు రిజిస్టర్డ్ మధ్యవర్తి అని సెబీ చెక్ నిర్ధారించలేదు",
    },
    "SEBI_CHECK_PENDING": {
        "en": "Not yet checked on SEBI Check",
        "hi": "अभी सेबी चेक पर जाँच नहीं हुई",
        "te": "ఇంకా సెబీ చెక్‌లో తనిఖీ చేయలేదు",
    },
    "NCRP_PENDING": {
        "en": "Not yet checked in the NCRP suspect search",
        "hi": "अभी NCRP संदिग्ध खोज में जाँच नहीं हुई",
        "te": "ఇంకా NCRP అనుమానితుల సెర్చ్‌లో తనిఖీ చేయలేదు",
    },
    "LOOKALIKE_DOMAIN": {
        "en": "The website address imitates {target}, but it is not that site",
        "hi": "वेबसाइट का पता {target} जैसा दिखता है, पर वह वही साइट नहीं है",
        "te": "వెబ్‌సైట్ అడ్రస్ {target} లాగా కనిపిస్తుంది, కానీ అది ఆ సైట్ కాదు",
    },
    "NEW_DOMAIN": {
        "en": "The website was registered only {days} days ago",
        "hi": "वेबसाइट सिर्फ़ {days} दिन पहले रजिस्टर हुई",
        "te": "వెబ్‌సైట్ కేవలం {days} రోజుల క్రితం రిజిస్టర్ అయింది",
    },
    "DOMAIN_AGE_UNKNOWN": {
        "en": "We could not find when the website was registered",
        "hi": "वेबसाइट कब रजिस्टर हुई, यह पता नहीं चल सका",
        "te": "వెబ్‌సైట్ ఎప్పుడు రిజిస్టర్ అయిందో తెలుసుకోలేకపోయాం",
    },
    "NO_HTTPS": {
        "en": "The website does not use a secure (HTTPS) connection",
        "hi": "वेबसाइट सुरक्षित (HTTPS) कनेक्शन का उपयोग नहीं करती",
        "te": "వెబ్‌సైట్ సురక్షిత (HTTPS) కనెక్షన్ వాడటం లేదు",
    },
    "CROSS_REDIRECT": {
        "en": "The website sends you on to a different domain",
        "hi": "वेबसाइट आपको किसी दूसरे डोमेन पर भेज देती है",
        "te": "వెబ్‌సైట్ మిమ్మల్ని వేరే డొమైన్‌కి పంపుతోంది",
    },
    "GENUINE_DOMAIN": {
        "en": "The website is the genuine domain of {target}",
        "hi": "यह वेबसाइट {target} का असली डोमेन है",
        "te": "ఈ వెబ్‌సైట్ {target} అసలు డొమైన్",
    },
    "PAGE_WARNING_SIGNS": {
        "en": "The website's own text shows {count} of the warning signs listed above (shown for context, not scored twice)",
        "hi": "वेबसाइट के अपने टेक्स्ट में ऊपर बताए गए {count} चेतावनी संकेत हैं (संदर्भ के लिए, दोबारा स्कोर नहीं किए गए)",
        "te": "వెబ్‌సైట్ సొంత టెక్స్ట్‌లో పైన చెప్పిన {count} హెచ్చరిక సంకేతాలు ఉన్నాయి (సందర్భం కోసం మాత్రమే, మళ్లీ స్కోర్ చేయలేదు)",
    },
    "ORIGIN_INTERNATIONAL": {
        "en": "Calling from outside India: {country} ({cc}). The number does not tell us who is calling",
        "hi": "भारत के बाहर से कॉल: {country} ({cc})। नंबर से यह पता नहीं चलता कि कौन कॉल कर रहा है",
        "te": "భారత్ బయటి నుంచి కాల్: {country} ({cc}). నంబర్‌తో ఎవరు కాల్ చేస్తున్నారో తెలియదు",
    },
    "ORIGIN_INDIAN_MOBILE": {
        "en": "Indian mobile number. Its city cannot be told from the number, because people keep their number when they move or change operator",
        "hi": "भारतीय मोबाइल नंबर। नंबर से शहर पता नहीं चलता, क्योंकि लोग शहर या ऑपरेटर बदलने पर भी वही नंबर रखते हैं",
        "te": "భారతీయ మొబైల్ నంబర్. నంబర్‌తో ఊరు తెలియదు, ఎందుకంటే ఊరు లేదా ఆపరేటర్ మారినా అదే నంబర్ ఉంచుకుంటారు",
    },
    "ORIGIN_LANDLINE": {
        "en": "Indian landline from {region}",
        "hi": "{region} का भारतीय लैंडलाइन नंबर",
        "te": "{region} భారతీయ ల్యాండ్‌లైన్ నంబర్",
    },
    "ORIGIN_1600": {
        "en": "1600 series: reserved for banks, regulated financial firms and government bodies for service calls",
        "hi": "1600 सीरीज़: बैंकों, विनियमित वित्तीय संस्थाओं और सरकारी विभागों की सर्विस कॉल के लिए आरक्षित",
        "te": "1600 సిరీస్: బ్యాంకులు, నియంత్రిత ఆర్థిక సంస్థలు, ప్రభుత్వ విభాగాల సర్వీస్ కాల్స్ కోసం కేటాయించింది",
    },
    "ORIGIN_TOLL_FREE": {
        "en": "Indian toll-free (1800) number",
        "hi": "भारतीय टोल-फ़्री (1800) नंबर",
        "te": "భారతీయ టోల్-ఫ్రీ (1800) నంబర్",
    },
    "ORIGIN_OTHER": {
        "en": "Indian number in an unusual format",
        "hi": "असामान्य फ़ॉर्मेट वाला भारतीय नंबर",
        "te": "అసాధారణ ఫార్మాట్‌లో ఉన్న భారతీయ నంబర్",
    },
    "ORIGIN_INVALID": {
        "en": "This does not look like a complete phone number",
        "hi": "यह पूरा फ़ोन नंबर नहीं लगता",
        "te": "ఇది పూర్తి ఫోన్ నంబర్‌లా లేదు",
    },
    "NAME_NOT_LOOKED_UP": {
        "en": "InvestGuard does not look up who owns a number. From 1 November 2026, phones on 4G and 5G networks show the caller's KYC-registered name (CNAP); type it in if your phone showed one",
        "hi": "InvestGuard यह नहीं खोजता कि नंबर किसका है। 1 नवंबर 2026 से 4G और 5G फ़ोन पर कॉल करने वाले का KYC वाला नाम (CNAP) दिखता है; अगर दिखा हो तो उसे लिखें",
        "te": "నంబర్ ఎవరిదో InvestGuard వెతకదు. 1 నవంబర్ 2026 నుంచి 4G, 5G ఫోన్లలో కాల్ చేసేవారి KYC పేరు (CNAP) కనిపిస్తుంది; మీ ఫోన్‌లో కనిపిస్తే దాన్ని టైప్ చేయండి",
    },
    "INTL_CLAIMS_INDIAN_ORG": {
        "en": "The caller claims to be from an Indian {claimed} but is calling from {country}",
        "hi": "कॉल करने वाला भारतीय {claimed} से होने का दावा करता है, पर {country} से कॉल कर रहा है",
        "te": "కాల్ చేసే వ్యక్తి భారతీయ {claimed} నుంచి అని చెబుతున్నారు, కానీ {country} నుంచి కాల్ చేస్తున్నారు",
    },
    "BFSI_USES_1600": {
        "en": "The call comes from the 1600 series that regulated financial firms must use for service calls; still never share an OTP or PIN",
        "hi": "कॉल 1600 सीरीज़ से है, जिसे विनियमित वित्तीय संस्थाओं को सर्विस कॉल के लिए इस्तेमाल करना होता है; फिर भी OTP या PIN कभी न बताएं",
        "te": "నియంత్రిత ఆర్థిక సంస్థలు సర్వీస్ కాల్స్‌కి వాడాల్సిన 1600 సిరీస్ నుంచి ఈ కాల్ వచ్చింది; అయినా OTP లేదా PIN ఎప్పుడూ చెప్పకండి",
    },
    "BFSI_NOT_1600": {
        "en": "The caller claims to be a bank or broker, but banks, mutual funds and stockbrokers must make service calls from 1600-series numbers",
        "hi": "कॉल करने वाला बैंक या ब्रोकर होने का दावा करता है, पर बैंक, म्यूचुअल फ़ंड और स्टॉकब्रोकर को सर्विस कॉल 1600 सीरीज़ के नंबर से करनी होती है",
        "te": "కాల్ చేసేవారు బ్యాంక్ లేదా బ్రోకర్ అని చెబుతున్నారు, కానీ బ్యాంకులు, మ్యూచువల్ ఫండ్లు, స్టాక్‌బ్రోకర్లు సర్వీస్ కాల్స్ 1600 సిరీస్ నంబర్ల నుంచే చేయాలి",
    },
    "CNAP_PERSON_NAME": {
        "en": "Your phone showed the personal name \"{name}\", but the caller says they are from a {claimed}",
        "hi": "आपके फ़ोन पर व्यक्तिगत नाम \"{name}\" दिखा, पर कॉल करने वाला खुद को {claimed} से बताता है",
        "te": "మీ ఫోన్‌లో వ్యక్తిగత పేరు \"{name}\" కనిపించింది, కానీ కాల్ చేసేవారు తాము {claimed} నుంచి అని చెబుతున్నారు",
    },
    "CNAP_SHOWN": {
        "en": "Your phone showed the name \"{name}\"",
        "hi": "आपके फ़ोन पर नाम \"{name}\" दिखा",
        "te": "మీ ఫోన్‌లో \"{name}\" అనే పేరు కనిపించింది",
    },
    "OFFICIAL_CLAIM_VERIFY": {
        "en": "The caller claims to be police or a regulator: hang up and call the office yourself on the number from its official website",
        "hi": "कॉल करने वाला पुलिस या नियामक होने का दावा करता है: फ़ोन काटें और आधिकारिक वेबसाइट के नंबर पर खुद कॉल करें",
        "te": "కాల్ చేసేవారు పోలీస్ లేదా నియంత్రణ సంస్థ అని చెబుతున్నారు: ఫోన్ పెట్టేసి, అధికారిక వెబ్‌సైట్‌లోని నంబర్‌కి మీరే కాల్ చేయండి",
    },
    "OTP_REQUEST": {
        "en": "Asks for an OTP, PIN or CVV; no genuine bank, broker or official ever asks for these",
        "hi": "OTP, PIN या CVV मांगता है; कोई असली बैंक, ब्रोकर या अधिकारी इन्हें कभी नहीं मांगता",
        "te": "OTP, PIN లేదా CVV అడుగుతోంది; నిజమైన బ్యాంక్, బ్రోకర్ లేదా అధికారి వీటిని ఎప్పుడూ అడగరు",
    },
    "REMOTE_ACCESS": {
        "en": "Asks you to install a screen-sharing app such as AnyDesk or TeamViewer",
        "hi": "AnyDesk या TeamViewer जैसा स्क्रीन-शेयरिंग ऐप इंस्टॉल करने को कहता है",
        "te": "AnyDesk లేదా TeamViewer లాంటి స్క్రీన్-షేరింగ్ యాప్ ఇన్‌స్టాల్ చేయమంటోంది",
    },
    "DIGITAL_ARREST": {
        "en": "Threatens arrest or a case (CBI, customs, parcel, money laundering) or asks you to keep it secret: a typical \"digital arrest\" scam",
        "hi": "गिरफ्तारी या केस (CBI, कस्टम, पार्सल, मनी लॉन्ड्रिंग) की धमकी देता है या बात गुप्त रखने को कहता है: आम \"डिजिटल अरेस्ट\" धोखाधड़ी",
        "te": "అరెస్ట్ లేదా కేసు (CBI, కస్టమ్స్, పార్సిల్, మనీ లాండరింగ్) అని బెదిరిస్తోంది లేదా రహస్యంగా ఉంచమంటోంది: సాధారణ \"డిజిటల్ అరెస్ట్\" మోసం",
    },
    "ACCOUNT_BLOCK": {
        "en": "Says your account, KYC or SIM will be blocked unless you act now",
        "hi": "कहता है कि तुरंत कुछ न करने पर आपका खाता, KYC या SIM बंद हो जाएगा",
        "te": "వెంటనే చేయకపోతే మీ అకౌంట్, KYC లేదా SIM బ్లాక్ అవుతుందని చెబుతోంది",
    },
    "KNOWN_CONTACT_MISMATCH": {
        "en": "The caller says they are someone you know, but this is not the number you saved for them. A \"new number\" story is a common trick",
        "hi": "कॉल करने वाला खुद को आपका जानकार बताता है, पर यह वह नंबर नहीं है जो आपने उनके लिए सेव किया है। \"नया नंबर\" वाली कहानी एक आम चाल है",
        "te": "కాల్ చేసేవారు మీకు తెలిసినవారని చెబుతున్నారు, కానీ మీరు వాళ్ల కోసం సేవ్ చేసిన నంబర్ ఇది కాదు. \"కొత్త నంబర్\" కథ సాధారణ మోసపు ఎత్తుగడ",
    },
    "KNOWN_CONTACT_MATCH": {
        "en": "The number matches the one you saved. Voices can be faked, so confirm any money request by calling them back yourself",
        "hi": "नंबर आपके सेव किए नंबर से मिलता है। आवाज़ नकली हो सकती है, इसलिए पैसे की किसी भी माँग की पुष्टि खुद वापस कॉल करके करें",
        "te": "నంబర్ మీరు సేవ్ చేసినదానితో సరిపోతుంది. గొంతు నకిలీ కావచ్చు, కాబట్టి డబ్బు అడిగితే మీరే తిరిగి కాల్ చేసి నిర్ధారించుకోండి",
    },
    "KNOWN_CALL_BACK": {
        "en": "Add the number you saved for this person to compare. Either way, call them back on that saved number before sending money",
        "hi": "तुलना के लिए इस व्यक्ति का सेव किया नंबर जोड़ें। हर हाल में, पैसे भेजने से पहले उसी सेव नंबर पर वापस कॉल करें",
        "te": "పోల్చడానికి ఈ వ్యక్తి కోసం మీరు సేవ్ చేసిన నంబర్ ఇవ్వండి. ఏదేమైనా, డబ్బు పంపే ముందు ఆ సేవ్ చేసిన నంబర్‌కే తిరిగి కాల్ చేయండి",
    },
    "APK_LINK": {
        "en": "Asks you to install an app from a link instead of the official app store",
        "hi": "आधिकारिक ऐप स्टोर के बजाय लिंक से ऐप इंस्टॉल करने को कहता है",
        "te": "అధికారిక యాప్ స్టోర్ నుంచి కాకుండా లింక్ ద్వారా యాప్ ఇన్‌స్టాల్ చేయమంటోంది",
    },
    "APP_IMPERSONATION": {
        "en": "The app's name uses the brand {brand}, but its publisher is not that company",
        "hi": "ऐप के नाम में {brand} ब्रांड है, पर उसका प्रकाशक वह कंपनी नहीं है",
        "te": "యాప్ పేరులో {brand} బ్రాండ్ ఉంది, కానీ దాని పబ్లిషర్ ఆ కంపెనీ కాదు",
    },
    "APP_BRAND_UNVERIFIED": {
        "en": "The app's name uses the brand {brand}; check in the official store that the publisher is the real company",
        "hi": "ऐप के नाम में {brand} ब्रांड है; आधिकारिक स्टोर में देखें कि प्रकाशक असली कंपनी ही है",
        "te": "యాప్ పేరులో {brand} బ్రాండ్ ఉంది; అధికారిక స్టోర్‌లో పబ్లిషర్ అసలు కంపెనీయేనా చూడండి",
    },
    "OFFICIAL_RBI_ALERT": {
        "en": "Matches {name} on the RBI Alert List of unauthorised forex trading platforms (list dated {as_of})",
        "hi": "आरबीआई की अनधिकृत फ़ॉरेक्स ट्रेडिंग प्लेटफ़ॉर्म अलर्ट सूची में {name} से मेल खाता है (सूची की तारीख {as_of})",
        "te": "RBI అనధికార ఫారెక్స్ ట్రేడింగ్ ప్లాట్‌ఫారమ్‌ల అలర్ట్ జాబితాలోని {name} తో సరిపోతోంది (జాబితా తేదీ {as_of})",
    },
    "OFFICIAL_NSE_CAUTION": {
        "en": "Matches {name} in an NSE investor caution notice (list dated {as_of})",
        "hi": "एनएसई की निवेशक चेतावनी सूचना में {name} से मेल खाता है (सूची की तारीख {as_of})",
        "te": "NSE పెట్టుబడిదారుల హెచ్చరిక నోటీసులోని {name} తో సరిపోతోంది (జాబితా తేదీ {as_of})",
    },
    "SAFE_BROWSING_HIT": {
        "en": "Google Safe Browsing lists this website as possibly unsafe ({threat})",
        "hi": "गूगल सेफ़ ब्राउज़िंग इस वेबसाइट को संभवतः असुरक्षित बताता है ({threat})",
        "te": "గూగుల్ సేఫ్ బ్రౌజింగ్ ఈ వెబ్‌సైట్ అసురక్షితం కావచ్చని చూపుతోంది ({threat})",
    },
    "SEBI_REGISTERED_MATCH": {
        "en": "{name} appears in SEBI's list of registered {kind} (list dated {as_of}); check the payee matches this entity",
        "hi": "{name} सेबी की पंजीकृत {kind} सूची में है (सूची की तारीख {as_of}); देखें कि प्राप्तकर्ता यही संस्था है",
        "te": "{name} సెబీ రిజిస్టర్డ్ {kind} జాబితాలో ఉంది (జాబితా తేదీ {as_of}); చెల్లింపుదారు ఈ సంస్థేనా చూడండి",
    },
    "SEBI_LIST_NOT_LOADED": {
        "en": "SEBI's registered list has not been loaded yet, so registration could not be checked here; use SEBI's own search",
        "hi": "सेबी की पंजीकृत सूची अभी लोड नहीं हुई है, इसलिए यहाँ पंजीकरण नहीं जाँचा जा सका; सेबी की अपनी खोज का उपयोग करें",
        "te": "సెబీ రిజిస్టర్డ్ జాబితా ఇంకా లోడ్ కాలేదు, కాబట్టి ఇక్కడ రిజిస్ట్రేషన్ తనిఖీ చేయలేకపోయాం; సెబీ సొంత సెర్చ్ వాడండి",
    },
    "SEBI_NOT_FOUND": {
        "en": "{name} was not found in SEBI's registered lists (list dated {as_of})",
        "hi": "{name} सेबी की पंजीकृत सूचियों में नहीं मिला (सूची की तारीख {as_of})",
        "te": "{name} సెబీ రిజిస్టర్డ్ జాబితాల్లో కనిపించలేదు (జాబితా తేదీ {as_of})",
    },
}

SUMMARY = {
    "low": {
        "en": "We found few warning signs. That is not a guarantee of safety.",
        "hi": "हमें कम चेतावनी संकेत मिले। यह सुरक्षा की गारंटी नहीं है।",
        "te": "మాకు కొన్ని హెచ్చరిక సంకేతాలు మాత్రమే కనిపించాయి. ఇది సురక్షితమని హామీ కాదు.",
    },
    "caution": {
        "en": "Some warning signs. Verify everything below before you pay.",
        "hi": "कुछ चेतावनी संकेत हैं। पैसे देने से पहले नीचे दी गई हर बात जाँचें।",
        "te": "కొన్ని హెచ్చరిక సంకేతాలు ఉన్నాయి. డబ్బు కట్టే ముందు కింద ఉన్న ప్రతిదీ నిర్ధారించుకోండి.",
    },
    "high": {
        "en": "High risk: several strong warning signs. Do not pay until every item below is verified.",
        "hi": "उच्च जोखिम: कई गंभीर चेतावनी संकेत। नीचे दी गई हर बात की पुष्टि होने तक पैसे न दें।",
        "te": "అధిక ప్రమాదం: చాలా బలమైన హెచ్చరిక సంకేతాలు. కింద ఉన్న ప్రతి విషయం నిర్ధారణ అయ్యే వరకు డబ్బు కట్టకండి.",
    },
    "very_high": {
        "en": "Very high risk. Do not pay. If you have already paid, call 1930 now.",
        "hi": "बहुत उच्च जोखिम। पैसे न दें। अगर पहले ही दे चुके हैं, तो अभी 1930 पर कॉल करें।",
        "te": "చాలా అధిక ప్రమాదం. డబ్బు కట్టకండి. ఇప్పటికే కట్టి ఉంటే, వెంటనే 1930 కి కాల్ చేయండి.",
    },
}

NEXT_STEPS = {
    "CALL_1930": {
        "en": "If you have already paid, call 1930 or report at cybercrime.gov.in immediately",
        "hi": "अगर पैसे दे चुके हैं, तो तुरंत 1930 पर कॉल करें या cybercrime.gov.in पर शिकायत करें",
        "te": "ఇప్పటికే డబ్బు కట్టి ఉంటే, వెంటనే 1930 కి కాల్ చేయండి లేదా cybercrime.gov.in లో ఫిర్యాదు చేయండి",
    },
    "DO_SEBI_CHECK": {
        "en": "Check the UPI ID or bank account on SEBI Check before paying",
        "hi": "पैसे देने से पहले UPI ID या बैंक खाते को सेबी चेक पर जाँचें",
        "te": "డబ్బు కట్టే ముందు UPI ID లేదా బ్యాంక్ అకౌంట్‌ను సెబీ చెక్‌లో తనిఖీ చేయండి",
    },
    "DO_NCRP_CHECK": {
        "en": "Search the UPI ID or phone number in the NCRP suspect search",
        "hi": "UPI ID या फ़ोन नंबर को NCRP संदिग्ध खोज में खोजें",
        "te": "UPI ID లేదా ఫోన్ నంబర్‌ను NCRP అనుమానితుల సెర్చ్‌లో వెతకండి",
    },
    "REPORT_CHAKSHU": {
        "en": "Report the message on Sanchar Saathi (Chakshu) so others are protected",
        "hi": "दूसरों की सुरक्षा के लिए संदेश को संचार साथी (चक्षु) पर रिपोर्ट करें",
        "te": "ఇతరుల రక్షణ కోసం ఈ మెసేజ్‌ను సంచార్ సాథీ (చక్షు) లో రిపోర్ట్ చేయండి",
    },
    "NEVER_SHARE_OTP": {
        "en": "Never share an OTP, PIN or CVV, and never install a screen-sharing app because a caller asked",
        "hi": "OTP, PIN या CVV कभी न बताएं, और किसी कॉल करने वाले के कहने पर स्क्रीन-शेयरिंग ऐप कभी इंस्टॉल न करें",
        "te": "OTP, PIN లేదా CVV ఎప్పుడూ చెప్పకండి, కాల్ చేసినవారు అడిగారని స్క్రీన్-షేరింగ్ యాప్ ఎప్పుడూ ఇన్‌స్టాల్ చేయకండి",
    },
    "CALL_KNOWN_BACK": {
        "en": "Hang up and call the person back on the number you saved for them, or ask something only they would know",
        "hi": "फ़ोन काटें और उस व्यक्ति को उनके सेव किए नंबर पर वापस कॉल करें, या कुछ ऐसा पूछें जो सिर्फ़ वही जानते हों",
        "te": "ఫోన్ పెట్టేసి, ఆ వ్యక్తికి మీరు సేవ్ చేసిన నంబర్‌కే తిరిగి కాల్ చేయండి, లేదా వాళ్లకు మాత్రమే తెలిసినది ఏదైనా అడగండి",
    },
    "HANG_UP_CALL_BACK": {
        "en": "Hang up, then call the organisation yourself on the number from its official website",
        "hi": "फ़ोन काटें, फिर संस्था की आधिकारिक वेबसाइट पर दिए नंबर पर खुद कॉल करें",
        "te": "ఫోన్ పెట్టేసి, ఆ సంస్థ అధికారిక వెబ్‌సైట్‌లోని నంబర్‌కి మీరే కాల్ చేయండి",
    },
    "NEVER_SHARE_LOGIN": {
        "en": "Never share your trading login, password or OTP with anyone",
        "hi": "अपना ट्रेडिंग लॉगिन, पासवर्ड या OTP कभी किसी से साझा न करें",
        "te": "మీ ట్రేడింగ్ లాగిన్, పాస్‌వర్డ్ లేదా OTP ఎవరికీ ఎప్పుడూ ఇవ్వకండి",
    },
}

DISCLAIMER = {
    "en": "This score is an informational assessment based on the checks listed. It is not a guarantee of safety or financial advice.",
    "hi": "यह स्कोर ऊपर दी गई जाँचों पर आधारित जानकारी भर है। यह सुरक्षा की गारंटी या वित्तीय सलाह नहीं है।",
    "te": "ఈ స్కోర్ పైన ఉన్న చెక్‌ల ఆధారంగా ఇచ్చిన సమాచారం మాత్రమే. ఇది సురక్షితమని హామీ కాదు, ఆర్థిక సలహా కూడా కాదు.",
}


CLAIMS = {
    "bank": {"en": "bank", "hi": "बैंक", "te": "బ్యాంక్"},
    "regulator": {"en": "regulator (SEBI or RBI)", "hi": "नियामक (सेबी या आरबीआई)", "te": "నియంత్రణ సంస్థ (సెబీ లేదా RBI)"},
    "police": {"en": "police or investigation agency", "hi": "पुलिस या जाँच एजेंसी", "te": "పోలీస్ లేదా దర్యాప్తు సంస్థ"},
    "broker": {"en": "broker or investment adviser", "hi": "ब्रोकर या निवेश सलाहकार", "te": "బ్రోకర్ లేదా పెట్టుబడి సలహాదారు"},
    "company": {"en": "company", "hi": "कंपनी", "te": "కంపెనీ"},
    "known": {"en": "someone you know", "hi": "आपका कोई जानकार", "te": "మీకు తెలిసిన వ్యక్తి"},
}


def label(code: str, lang: str, **facts: object) -> str:
    lang = lang if lang in LANGS else "en"
    if facts.get("claimed") in CLAIMS:
        facts = {**facts, "claimed": CLAIMS[facts["claimed"]][lang]}
    template = LABELS.get(code, {}).get(lang) or LABELS.get(code, {}).get("en") or code
    try:
        return template.format(**facts)
    except (KeyError, IndexError):
        return template
