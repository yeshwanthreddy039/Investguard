"""Rule engine for investment-scam warning signs in English, Hindi, Telugu and
transliterated (Latin-script) Hindi and Telugu.

Each rule has a code, a weight from the version 1 scoring table in the Phase 2
design, and regex patterns. A hit keeps the exact span so the frontend can
highlight it. Weight 0 means "shown as context, not scored alone".
"""
from __future__ import annotations

import re
from dataclasses import dataclass

RULES_VERSION = "rules-1.4"


@dataclass(frozen=True)
class Rule:
    code: str
    weight: int
    patterns: tuple[str, ...]


RULES: tuple[Rule, ...] = (
    Rule(
        "ACCOUNT_HANDLING",
        30,
        (
            r"account\s*handling",
            r"(share|send|give)\s+(?:me\s+|us\s+)?(?:your\s+)?(?:trading\s+|demat\s+)?(?:login|user\s*id|password|credentials)",
            r"(?:login|user)\s*id\s*(?:and|&|aur|mariyu)\s*password",
            r"we\s+will\s+trade\s+(?:on\s+your\s+behalf|for\s+you)",
            r"लॉगिन\s*(?:आईडी|id)", r"पासवर्ड\s*(?:भेजें|दें|शेयर)", r"अकाउंट\s*हैंडलिंग",
            r"లాగిన్\s*(?:ఐడి|id)", r"పాస్‌?వర్డ్\s*(?:పంపండి|ఇవ్వండి|షేర్)", r"అకౌంట్\s*హ్యాండ్లింగ్",
        ),
    ),
    Rule(
        "GUARANTEED_RETURNS",
        25,
        (
            r"(?<!not\s)(?<!n't\s)(?<!never\s)(?<!no\s)guarantee(?:d)?\s+(?:\d+(?:\.\d+)?\s*%\s*)?(?:[a-z]+\s+){0,2}(?:return|profit|income)s?",
            r"(?<!not\s)(?<!n't\s)(?<!never\s)(?<!no\s)assured\s+(?:\d+(?:\.\d+)?\s*%\s*)?(?:[a-z]+\s+){0,2}(?:return|profit|income)s?",
            r"risk[\s-]*free", r"zero\s+risk", r"no\s+risk", r"100\s*%\s*(?:safe|profit|guaranteed)",
            r"pakka\s+(?:profit|return|labham)", r"risk\s+ledu", r"nashtam\s+undadu", r"guarantee\s+labham",
            r"गारंटी(?:ड)?\s*(?:रिटर्न|मुनाफ़?ा|लाभ)", r"निश्चित\s*(?:रिटर्न|लाभ|मुनाफ़?ा)", r"बिना\s*(?:किसी\s*)?जोखिम",
            r"గ్యారంటీ(?:డ్)?\s*(?:రిటర్న్|లాభం|ఆదాయం)", r"ఖచ్చితమైన\s*లాభం", r"రిస్క్\s*లేదు", r"నష్టం\s*ఉండదు",
            # the same promise with the words the other way round ("profit guaranteed"), unless it is denied
            r"(?:return|profit|income)s?\s+(?:are\s+|is\s+)?(?:100\s*%\s*)?guaranteed", r"(?:labham|profit|returns?)\s+pakka",
            r"(?:मुनाफ़?[ाे]|लाभ|रिटर्न)\s*(?:की\s*)?गारंटी(?!\s*(?:नहीं|ना))",
            r"(?:లాభం|లాభాలు|లాభానికి|రిటర్న్\u200c?(?:స్|లు)?|ఆదాయం)\s*గ్యారంటీ(?!\s*(?:లేదు|కాదు|ఉండదు|ఇవ్వలేం))",
        ),
    ),
    Rule(
        "RETURN_PROMISE",
        15,
        (
            r"\d+(?:\.\d+)?\s*%\s*(?:return\s*|profit\s*)?(?:daily|per\s*day|a\s*day|every\s*day|weekly|per\s*week|a\s*week|every\s*week)",
            r"(?:daily|weekly)\s+(?:return|profit)s?\s+(?:of\s+)?\d+(?:\.\d+)?\s*%",
            r"double\s+(?:your\s+)?(?:money|investment)",
            r"(?:roju|rozana|roj)\s*(?:ki|ku)?\s*\d+(?:\.\d+)?\s*%",
            r"(?:रोज़?|प्रतिदिन|हर\s*दिन)\s*\d+(?:\.\d+)?\s*%", r"पैसा\s*डबल",
            r"(?:రోజుకు|ప్రతి\s*రోజు|వారానికి)\s*\d+(?:\.\d+)?\s*%", r"డబ్బు\s*రెట్టింపు",
        ),
    ),
    Rule(
        "URGENCY",
        10,
        (
            r"limited\s+(?:slots?|seats?|time|offer)", r"only\s+today", r"last\s+chance", r"hurry", r"act\s+(?:now|fast)",
            r"(?:join|pay|invest)\s+(?:now|immediately|today)", r"offer\s+ends",
            r"(?:verify|update|click|complete)\s+(?:your\s+)?(?:[^\s.]+\s+)?(?:now|immediately|urgently)\b", r"within\s+\d+\s*(?:hours?|hrs|minutes?|mins)\b",
            r"तुरंत\s*(?:\S+\s*)?(?:अपडेट|कॉल|संपर्क)", r"వెంటనే\s*(?:\S+\s*)?(?:అప్‌?డేట్|కాల్|సంప్రదించండి)", r"(?:tonight|today)\s+(?:at\s+)?\d{1,2}[.:]\d{2}\s*(?:pm|am)\b",
            r"जल्दी\s*(?:करें|करो)", r"आज\s*ही", r"आखिरी\s*मौका",
            r"త్వరగా", r"ఈరోజే", r"చివరి\s*అవకాశం", r"अभी\s*(?:जुड़ें|जुड़िए|जुड़ो|भुगतान|निवेश)", r"ఇప్పుడే\s*(?:చేరండి|కట్టండి|చెల్లించండి|పెట్టుబడి)",
        ),
    ),
    Rule(
        # Task / part-time job scams: money for liking videos, rating hotels or "simple tasks"
        "TASK_SCAM",
        25,
        (
            r"(?:like|subscribe(?:\s+to)?|rate|review|follow)\s+(?:youtube\s+|instagram\s+|google\s+)?(?:videos?|channels?|hotels?|products?|restaurants?|movies?|posts?|pages?)\s+(?:and|&|to)\s+(?:earn|get\s+paid|make\s+money)",
            r"(?:earn|get\s+paid|make)\s+(?:money\s+)?(?:by|for)\s+(?:liking|rating|reviewing|subscribing|following)",
            r"part[\s-]*time\s+(?:job|work|income|opportunity)[^.\n]{0,60}?(?:earn|salary|income|daily|per\s+day|₹|rs\.?\s*\d)",
            r"(?:earn|income\s+of|salary\s+of)\s+(?:rs\.?|₹|inr)\s*\d[\d,]*(?:\s*(?:-|to)\s*(?:rs\.?|₹)?\s*\d[\d,]*)?\s*(?:per|a|every|/)\s*(?:day|task|hour)",
            r"simple\s+(?:online\s+)?tasks?\s+(?:and|&|to)\s+earn", r"(?:prepaid|merchant|combo)\s+tasks?", r"task\s+(?:commission|reward)s?",
            r"ghar\s+baithe\s+(?:kamaye|kamaayein|kamao|kamai|earn)", r"part\s*time\s*(?:job|kaam)[^.\n]{0,40}?(?:kamaye|kamao|daily|roz)",
            r"पार्ट\s*टाइम\s*(?:जॉब|काम|नौकरी)", r"घर\s*बैठे\s*(?:कमाएं|कमाइए|कमाई|पैसे\s*कमाएं)", r"(?:वीडियो|यूट्यूब|रिव्यू)\s*(?:लाइक|सब्सक्राइब|रेटिंग)?\s*(?:करें|करके)\s*(?:और\s*)?(?:कमाएं|पैसे\s*कमाएं)",
            r"పార్ట్\s*టైమ్\s*(?:జాబ్|ఉద్యోగం|పని)", r"ఇంటి\s*(?:నుండి|నుంచి|దగ్గర)\s*(?:నే\s*)?(?:సంపాదించండి|డబ్బు\s*సంపాదించండి)", r"(?:వీడియోలు|యూట్యూబ్\s*వీడియోలు)\s*లైక్\s*(?:చేసి|చేయండి)",
        ),
    ),
    Rule(
        # "Pay a fee or tax first to withdraw / unlock": the last stage of task and investment scams
        "ADVANCE_FEE",
        20,
        (
            r"pay\s+(?:a\s+|the\s+)?(?:\d+(?:\.\d+)?\s*%\s*)?(?:tax|fee|charges?|commission|deposit)\s+(?:to|before|for)\s+(?:withdraw|release|unlock|activate|upgrade)",
            r"withdraw(?:al)?\s+(?:fee|tax|charges?)", r"(?:deposit|recharge|pay)\s+(?:rs\.?\s*|₹\s*)?\d*[\d,]*\s*(?:to|and)\s+(?:unlock|upgrade|withdraw|release|start\s+earning)",
            r"(?:unlock|release)\s+(?:your\s+)?(?:funds|profits?|withdrawal|account)\s+(?:by|after)\s+pay",
            r"निकासी\s*(?:शुल्क|फीस|टैक्स)", r"पैसे\s*निकालने\s*(?:के\s*लिए|से\s*पहले)\s*(?:\d+\s*%\s*)?(?:टैक्स|फीस|शुल्क)",
            r"విత్‌?డ్రా(?:వల్)?\s*(?:ఫీజు|టాక్స్|ఛార్జీలు|చార్జీలు)", r"డబ్బు\s*(?:తీసుకోవడానికి|విత్‌?డ్రా\s*చేయడానికి)\s*(?:ముందు\s*)?(?:\d+\s*%\s*)?(?:ఫీజు|టాక్స్)",
        ),
    ),
    Rule(
        # Installing a trading app from a link instead of the Play Store
        "SIDELOAD",
        20,
        (
            r"(?:allow|enable)\s+(?:installs?\s+|installation\s+)?(?:from\s+)?unknown\s+(?:sources|apps)", r"install\s+unknown\s+apps",
            r"(?<!also\s)(?:not|isn'?t)\s+(?:available\s+)?on\s+(?:the\s+)?(?:google\s+)?play\s*store",
            r"download\s+(?:our|the)\s+(?:trading\s+|investment\s+)?app\s+(?:from|using|through|via)\s+(?:this|the\s+below|the\s+given)\s+link",
            r"अज्ञात\s*(?:स्रोतों?|सोर्स)", r"प्ले\s*स्टोर\s*पर\s*(?:उपलब्ध\s*)?नहीं", r"लिंक\s*से\s*(?:ट्रेडिंग\s*)?ऐप\s*(?:डाउनलोड|इंस्टॉल)",
            r"తెలియని\s*(?:సోర్స్|సోర్సుల|మూలాల)", r"ప్లే\s*స్టోర్‌?లో\s*(?:అందుబాటులో\s*)?(?:లేదు|ఉండదు)", r"లింక్\s*(?:నుండి|నుంచి|ద్వారా)\s*(?:ట్రేడింగ్\s*)?యాప్\s*(?:డౌన్‌?లోడ్|ఇన్‌?స్టాల్)",
        ),
    ),
    Rule(
        # Stock-tip / IPO groups: sure-shot calls, insider tips, "institutional accounts", guaranteed allotment
        "STOCK_TIP",
        25,
        (
            r"sure[\s-]*shot\s+(?:call|tip|stock|profit|trade)s?", r"jackpot\s+(?:call|stock|tip|trade)s?", r"multi[\s-]*bagger\s+(?:call|tip|stock)s?",
            r"operator\s+(?:call|stock|tip)s?", r"insider\s+(?:tip|info|information|news|call)s?",
            r"institutional\s+(?:trading\s+)?(?:account|quota)", r"(?:special|exclusive|discounted|vip)\s+(?:ipo|block[\s-]*deal|otc)\s+(?:shares?|quota|price|allotment)",
            r"(?:guaranteed|assured|confirmed|100\s*%)\s+(?:ipo\s+)?allotment", r"(?:ipo|block[\s-]*deal|otc)\s+(?:allotment|shares?|quota)\s+(?:is\s+)?(?:guaranteed|assured|confirmed|reserved)",
            r"upper\s+circuit\s+(?:guaranteed|confirmed|pakka|stock\s+tips?)",
            r"(?:पक्का|शर्तिया)\s*(?:टिप|कॉल|शेयर)", r"इनसाइडर\s*(?:टिप|जानकारी)", r"आईपीओ\s*(?:अलॉटमेंट|शेयर)\s*(?:पक्का|गारंटी|कन्फर्म)", r"इंस्टिट्यूशनल\s*(?:अकाउंट|खाता)",
            r"(?:ఖచ్చితమైన|ష్యూర్\s*షాట్)\s*(?:టిప్|కాల్|స్టాక్)", r"ఇన్‌?సైడర్\s*(?:టిప్|సమాచారం)", r"ఐపీఓ\s*(?:అలాట్‌?మెంట్|షేర్లు)\s*(?:గ్యారంటీ|ఖచ్చితం|కన్ఫర్మ్)", r"ఇన్‌?స్టిట్యూషనల్\s*అకౌంట్",
        ),
    ),
    Rule(
        # Digital arrest and fake-officer threats sent as messages; calls also use the broader call rule below
        "DIGITAL_ARREST",
        30,
        (
            r"digital\s+arrest", r"arrest\s+warrant", r"(?:you\s+will\s+be|will\s+be)\s+arrested",
            r"(?:cbi|ncb|ed|narcotics|customs|cyber\s+crime)\s+(?:officer|case|notice|inquiry|enquiry|investigation|department|warrant)",
            r"(?:drugs?|illegal\s+items?|contraband)\s+(?:in|found\s+in)\s+(?:your\s+)?(?:parcel|package|courier)",
            r"(?:parcel|package|courier)\s+(?:in\s+your\s+name\s+)?(?:seized|held|intercepted)\s+(?:by|at)\s+(?:customs|police|ncb)",
            r"(?:aadhaar|aadhar|pan|sim)\s+(?:card\s+|number\s+)?(?:is\s+|was\s+)?(?:linked|used)\s+(?:to|in|for)\s+(?:a\s+)?(?:money\s+laundering|illegal|crime|criminal|case)",
            r"(?<!anti[\s-])money\s+laundering\s+case", r"(?:transfer|move)\s+(?:your\s+|all\s+)?(?:money|funds|savings)\s+(?:to|into)\s+(?:a\s+|the\s+)?(?:safe|secure|rbi|verification|government)\s+account",
            r"डिजिटल\s*अरेस्ट", r"गिरफ्तार(?:ी)?\s*(?:वारंट|होंगे|किया\s*जाएगा)", r"(?:सीबीआई|पुलिस)\s*(?:अधिकारी|केस|नोटिस)", r"पार्सल\s*में\s*(?:ड्रग्स|नशीले)", r"मनी\s*लॉन्ड्रिंग\s*(?:केस|मामले)",
            r"డిజిటల్\s*అరెస్ట్", r"అరెస్ట్\s*(?:చేస్తాం|వారెంట్)", r"(?:సీబీఐ|పోలీస్)\s*(?:అధికారి|కేసు|నోటీసు)", r"పార్సిల్‌?లో\s*డ్రగ్స్", r"మనీ\s*లాండరింగ్\s*కేసు",
        ),
    ),
    Rule(
        # Keep it secret, stay on the call: isolation used in digital arrest and investment scams
        "SECRECY",
        20,
        (
            r"(?:don'?t|do\s+not)\s+(?:tell|inform)\s+(?:anyone|your\s+family|anybody|the\s+bank)", r"keep\s+(?:this|it)\s+(?:a\s+)?secret", r"stay\s+on\s+(?:the\s+)?video\s+call",
            r"(?:don'?t|do\s+not)\s+(?:disconnect|cut)\s+the\s+(?:call|video)",
            r"किसी\s*को\s*(?:भी\s*)?(?:न|मत)\s*(?:बताएं|बताना|बताइए)", r"वीडियो\s*कॉल\s*(?:पर\s*)?(?:बने|जुड़े)\s*रहें",
            r"ఎవరికీ\s*(?:చెప్పకండి|చెప్పవద్దు)", r"వీడియో\s*కాల్‌?లో(?:నే)?\s*ఉండండి",
        ),
    ),
    Rule(
        # Scan a QR / enter your PIN "to receive money": UPI only ever asks for the PIN to send
        "RECEIVE_TRAP",
        25,
        (
            r"scan\s+(?:the\s+|this\s+)?(?:qr|code|qr\s+code)\s+(?:to|and)\s+(?:receive|get|claim|accept)", r"scan\s+(?:to|and)\s+(?:receive|get|claim)\s+(?:your\s+|the\s+)?(?:money|refund|cashback|prize|reward|payment|amount)", r"enter\s+(?:your\s+)?(?:upi\s+)?pin\s+to\s+(?:receive|get|claim|accept)",
            r"(?:approve|accept)\s+(?:the\s+)?(?:collect|payment|upi)\s+request\s+to\s+(?:receive|get|claim)",
            r"(?:refund|cashback|prize|reward|lottery)\s+[^.\n]{0,40}?(?:scan\s+(?:the\s+)?qr|enter\s+(?:your\s+)?(?:upi\s+)?pin|approve\s+the\s+request)",
            r"पैसे\s*(?:पाने|लेने|प्राप्त\s*करने)\s*के\s*लिए\s*(?:अपना\s*)?(?:पिन|यूपीआई\s*पिन|QR|क्यूआर)", r"(?:QR|क्यूआर)\s*(?:कोड\s*)?स्कैन\s*करके\s*(?:पैसे|रिफंड|कैशबैक)\s*(?:पाएं|लें|प्राप्त)",
            r"డబ్బు\s*(?:పొందడానికి|రావడానికి|తీసుకోవడానికి)\s*(?:మీ\s*)?(?:పిన్|UPI\s*పిన్|QR|క్యూఆర్)", r"(?:QR|క్యూఆర్)\s*(?:కోడ్\s*)?స్కాన్\s*చేసి\s*(?:డబ్బు|రిఫండ్|క్యాష్‌?బ్యాక్)\s*(?:పొందండి|తీసుకోండి)",
        ),
    ),
    Rule(
        # KYC and account-block phishing sent as SMS or WhatsApp (calls use the broader call rule below)
        "ACCOUNT_BLOCK",
        20,
        (
            r"(?:account|a/c|card|sim|whatsapp|upi|pan|aadhaar|aadhar|wallet|number|connection)\s+(?:will\s+be|has\s+been|is|is\s+being)\s+(?:temporarily\s+|permanently\s+)?(?:blocked|suspended|deactivated|frozen|disabled|closed)",
            r"kyc\s+(?:is\s+)?(?:expired|pending|suspended|not\s+updated|incomplete)", r"update\s+(?:your\s+)?(?:kyc|pan|aadhaar|aadhar)\s+(?:now|today|immediately|within|to\s+avoid|or\s+your)",
            r"(?:electricity|power|light)\s+(?:connection\s+|supply\s+)?(?:will\s+be\s+)?(?:disconnected|cut\s+off)\s+(?:tonight|today|at)",
            r"(?:खाता|अकाउंट|सिम)\s*(?:बंद|ब्लॉक)\s*(?:हो\s*जाएगा|कर\s*दिया\s*जाएगा)", r"केवाईसी\s*(?:अपडेट\s*करें|लंबित|एक्सपायर)", r"बिजली\s*(?:का\s*)?(?:कनेक्शन\s*)?(?:आज\s*रात\s*)?कट",
            r"(?:అకౌంట్|ఖాతా|సిమ్)\s*(?:బ్లాక్|నిలిపివేయబడుతుంది|నిలిపివేస్తాం)", r"కేవైసీ\s*(?:అప్‌?డేట్\s*చేయండి|పెండింగ్|ఎక్స్‌?పైర్)", r"కరెంట్\s*(?:కనెక్షన్\s*)?కట్",
        ),
    ),
    Rule(
        # Asking for an OTP, PIN or CVV in a message; "never share your OTP" is not a request
        "OTP_REQUEST",
        30,
        (
            r"(?<!not\s)(?<!never\s)(?<!n't\s)(?:share|send|tell|forward|give|provide)\s+(?:me\s+|us\s+)?(?:the\s+|your\s+|that\s+)?(?:otp|one[\s-]*time\s+password|verification\s+code|upi\s*pin|atm\s*pin|cvv)",
            r"(?:otp|verification\s+code)\s+(?:you\s+)?(?:received|sent\s+to\s+you)[^.\n]{0,30}?(?:share|send|tell|forward|reply)",
            r"ओटीपी\s*(?:बताएं|भेजें|शेयर\s*करें)", r"ఓటీపీ\s*(?:చెప్పండి|పంపండి|షేర్\s*చేయండి)",
        ),
    ),
    Rule(
        "REMOTE_ACCESS",
        25,
        (
            r"(?:install|download|open)\s+(?:the\s+)?(?:any\s*desk|team\s*viewer|quick\s*support|rust\s*desk|airdroid)",
            r"(?:एनीडेस्क|टीमव्यूअर)\s*(?:डाउनलोड|इंस्टॉल)", r"(?:ఎనీడెస్క్|టీమ్‌?వ్యూయర్)\s*(?:డౌన్‌?లోడ్|ఇన్‌?స్టాల్)",
        ),
    ),
    Rule(
        "GROUP_INVITE",
        0,
        (
            r"vip\s+group", r"premium\s+group", r"join\s+(?:our\s+)?(?:whatsapp|telegram)\s+(?:group|channel)",
            r"refer\s+(?:and|&)\s+earn", r"referral\s+bonus", r"t\.me/",
            r"ग्रुप\s*(?:में\s*)?(?:जुड़ें|जॉइन)", r"గ్రూప్‌?లో\s*చేరండి",
        ),
    ),
)

CALL_RULES: tuple[Rule, ...] = (
    Rule("OTP_REQUEST", 30, (
        r"\botp\b", r"one[\s-]*time\s+password", r"verification\s+code", r"\bcvv\b", r"(?:upi|atm)\s*pin", r"share\s+(?:the\s+)?pin",
        r"ओटीपी", r"पिन\s*(?:बताएं|भेजें)", r"ఓటీపీ", r"పిన్\s*(?:చెప్పండి|పంపండి)",
    )),
    Rule("REMOTE_ACCESS", 25, (
        r"any\s*desk", r"team\s*viewer", r"quick\s*support", r"rust\s*desk", r"screen[\s-]*shar(?:e|ing)",
        r"स्क्रीन\s*शेयर", r"స్క్రీన్\s*షేర్",
    )),
    Rule("DIGITAL_ARREST", 30, (
        r"digital\s+arrest", r"arrest\s+warrant", r"(?:you\s+will\s+be|will\s+be)\s+arrested", r"\bcbi\b", r"narcotics",
        r"(?:drugs?|illegal\s+items?)\s+(?:in|found\s+in)\s+(?:your\s+)?(?:parcel|package|courier)", r"money\s+laundering",
        r"stay\s+on\s+(?:the\s+)?video\s+call", r"(?:don'?t|do\s+not)\s+tell\s+anyone", r"keep\s+(?:this|it)\s+secret",
        r"डिजिटल\s*अरेस्ट", r"गिरफ्तार", r"డిజిటల్\s*అరెస్ట్", r"అరెస్ట్\s*చేస్తాం", r"ఎవరికీ\s*చెప్పకండి",
    )),
    Rule("ACCOUNT_BLOCK", 15, (
        r"account\s+(?:will\s+be\s+)?(?:blocked|suspended|frozen)", r"kyc\s+(?:update|expired|pending|verification)", r"sim\s+will\s+be\s+(?:blocked|deactivated)",
        r"खाता\s*(?:बंद|ब्लॉक)", r"అకౌంట్\s*(?:బ్లాక్|నిలిపివేస్తాం)",
    )),
)

_COMPILED = [(r, [re.compile(p, re.IGNORECASE) for p in r.patterns]) for r in RULES]
_CALL_COMPILED = [(r, [re.compile(p, re.IGNORECASE) for p in r.patterns]) for r in CALL_RULES]


@dataclass
class RuleHit:
    code: str
    weight: int
    text: str
    start: int
    end: int


def run_rules(text: str, compiled=None) -> list[RuleHit]:
    """Return one hit per rule (the first match), so a sign is counted once."""
    hits: list[RuleHit] = []
    if not text:
        return hits
    for rule, patterns in (compiled or _COMPILED):
        best = None
        for p in patterns:
            m = p.search(text)
            if m and (best is None or m.start() < best.start()):
                best = m
        if best:
            hits.append(RuleHit(rule.code, rule.weight, best.group(0), best.start(), best.end()))
    return hits


def detect_script(text: str) -> str:
    """Return 'te', 'hi' or 'en' by counting characters in each Unicode block."""
    te = sum(1 for ch in text if "\u0c00" <= ch <= "\u0c7f")
    hi = sum(1 for ch in text if "\u0900" <= ch <= "\u097f")
    if te == 0 and hi == 0:
        return "en"
    return "te" if te >= hi else "hi"


def run_call_rules(text: str) -> list[RuleHit]:
    """Call-scam rules (OTP, remote access, digital arrest, account block) plus the message rules.
    A code found by the broader call rule is not counted again by its message version."""
    hits = run_rules(text, _CALL_COMPILED)
    seen = {h.code for h in hits}
    return hits + [h for h in run_rules(text) if h.code not in seen]
