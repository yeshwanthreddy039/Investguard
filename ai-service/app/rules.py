"""Rule engine for investment-scam warning signs in English, Hindi, Telugu and
transliterated (Latin-script) Hindi and Telugu.

Each rule has a code, a weight from the version 1 scoring table in the Phase 2
design, and regex patterns. A hit keeps the exact span so the frontend can
highlight it. Weight 0 means "shown as context, not scored alone".
"""
from __future__ import annotations

import re
from dataclasses import dataclass

RULES_VERSION = "rules-1.2"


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
            r"जल्दी\s*(?:करें|करो)", r"आज\s*ही", r"आखिरी\s*मौका",
            r"త్వరగా", r"ఈరోజే", r"చివరి\s*అవకాశం", r"अभी\s*(?:जुड़ें|जुड़िए|जुड़ो|भुगतान|निवेश)", r"ఇప్పుడే\s*(?:చేరండి|కట్టండి|చెల్లించండి|పెట్టుబడి)",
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
    """Call-scam rules (OTP, remote access, digital arrest, account block) plus the investment rules."""
    return run_rules(text, _CALL_COMPILED) + run_rules(text)
