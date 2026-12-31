"""UPI ID format checks and SEBI's @valid handle rule.

SEBI-registered intermediaries collect payments through IDs such as
abc.brk@validhdfc (name, category suffix, '@valid' plus the sponsor bank).
Source: SEBI press release PR No. 64/2025.

This module only checks FORMAT. A matching format is not proof of
registration: the user must confirm it on SEBI Check.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import parse_qs, unquote, urlsplit

UPI_FORMAT = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9.\-_]{1,255}@[a-zA-Z][a-zA-Z0-9]{1,63}$")
VALID_HANDLE = re.compile(r"^(?P<name>[a-zA-Z0-9.\-_]+)\.(?P<cat>[a-z]{2,4})@valid(?P<bank>[a-z]{2,20})$", re.IGNORECASE)

# Suffixes SEBI's release names explicitly. Others may exist; unknown ones are
# reported as "category not recognised", not as an error.
KNOWN_CATEGORIES = {"brk": "stock broker", "mf": "mutual fund"}


@dataclass
class UpiResult:
    upi_id: str
    format_valid: bool
    is_valid_handle: bool
    category: str | None
    bank: str | None
    note: str

    def to_dict(self) -> dict:
        return self.__dict__.copy()


def check_upi(upi_id: str) -> UpiResult:
    upi = (upi_id or "").strip()
    if not UPI_FORMAT.match(upi):
        return UpiResult(upi, False, False, None, None, "This does not look like a UPI ID.")
    m = VALID_HANDLE.match(upi)
    if m:
        cat = m.group("cat").lower()
        return UpiResult(
            upi,
            True,
            True,
            KNOWN_CATEGORIES.get(cat, "category not recognised"),
            m.group("bank").lower(),
            "Uses SEBI's @valid format. Confirm it on SEBI Check before paying: the format alone is not proof.",
        )
    return UpiResult(
        upi,
        True,
        False,
        None,
        None,
        "Not an @valid handle. SEBI-registered brokers and mutual funds collect money through @valid IDs.",
    )


# Words in a payment note or payee name that pretend the payment is for the user's benefit.
RECEIVE_WORDS = re.compile(r"refund|cash\s*back|prize|reward|lottery|receive|winning|kyc|बोनस|रिफंड|कैशबैक|इनाम|రిఫండ్|క్యాష్‌?బ్యాక్|బహుమతి", re.IGNORECASE)


def parse_upi_link(link: str) -> dict | None:
    """Read a upi://pay link (or a PhonePe/Paytm/GPay/BHIM intent) the way a UPI app would.
    Returns the payee (pa), name (pn), amount (am), note (tn) and merchant code (mc), or None."""
    try:
        parts = urlsplit((link or "").strip())
    except ValueError:
        return None
    if not parts.scheme or not parts.query:
        return None
    q = {k.lower(): unquote(v[0]).strip() for k, v in parse_qs(parts.query, keep_blank_values=True).items() if v}
    payee = q.get("pa", "")
    if not payee:
        return None
    amount = q.get("am") or None
    try:
        amount = f"{float(amount):,.2f}".rstrip("0").rstrip(".") if amount else None
    except ValueError:
        amount = None
    return {
        "scheme": parts.scheme.lower(), "action": (parts.netloc + parts.path).strip("/").lower() or "pay",
        "payee": payee, "name": q.get("pn") or None, "amount": amount, "note": q.get("tn") or None,
        "merchant_code": q.get("mc") or None, "payee_format_valid": bool(UPI_FORMAT.match(payee)),
    }
