"""Step 3 tests: SSRF guard, safe fetch, RDAP, Safe Browsing and OCR.
No real network: every HTTP call goes to an httpx.MockTransport."""
import io
from datetime import datetime, timezone

import httpx
import pytest
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw, ImageFont

from app import ocr
from app.analyzer import AnalysisInput, analyze
from app.main import app
from app.net import UnsafeURL, check_url, safe_fetch
from app.website import domain_age_days, rdap_base_for, registration_date, safe_browsing

PUBLIC = lambda host: ["93.184.216.34"]  # noqa: E731
BOOT = {"services": [[["com", "net"], ["https://rdap.example-registry.test/"]], [["in"], ["https://rdap.in.test/"]]]}


# --- SSRF guard -------------------------------------------------------------
@pytest.mark.parametrize(
    "url",
    [
        "http://127.0.0.1/admin",
        "http://169.254.169.254/latest/meta-data",
        "http://10.0.0.5/",
        "http://[::1]/",
        "http://[::ffff:127.0.0.1]/",
        "http://localhost:8001/analyze",
        "file:///etc/passwd",
        "ftp://example.com/x",
        "http://user:pass@example.com/",
    ],
)
def test_check_url_refuses_unsafe(url):
    with pytest.raises(UnsafeURL):
        check_url(url, resolver=PUBLIC)


def test_check_url_refuses_name_resolving_to_private():
    with pytest.raises(UnsafeURL):
        check_url("http://innocent.example.com/", resolver=lambda h: ["192.168.1.10"])


def test_check_url_allows_public():
    assert check_url("https://example.com/path", resolver=PUBLIC) == "example.com"


def test_redirect_to_private_address_is_blocked():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(302, headers={"location": "http://169.254.169.254/latest"})

    client = httpx.Client(transport=httpx.MockTransport(handler), follow_redirects=False)
    res = safe_fetch("http://trade-now.example.com/", client=client, resolver=PUBLIC)
    assert res.error and "private" in res.error
    assert res.redirects == ["http://169.254.169.254/latest"]


def test_safe_fetch_follows_public_redirect_and_strips_html():
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.host == "short.example.com":
            return httpx.Response(301, headers={"location": "https://landing.example.net/offer"})
        html = "<html><script>evil()</script><h1>Guaranteed 3% daily returns</h1></html>"
        return httpx.Response(200, headers={"content-type": "text/html"}, text=html)

    client = httpx.Client(transport=httpx.MockTransport(handler), follow_redirects=False)
    res = safe_fetch("http://short.example.com/x", client=client, resolver=PUBLIC)
    assert res.error is None and res.https and res.final_domain == "landing.example.net"
    assert "evil" not in res.text and "Guaranteed 3% daily returns" in res.text


def test_safe_fetch_stops_after_five_redirects():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(302, headers={"location": "/again"})

    client = httpx.Client(transport=httpx.MockTransport(handler), follow_redirects=False)
    res = safe_fetch("https://loop.example.com/", client=client, resolver=PUBLIC)
    assert res.error == "too many redirects" and len(res.redirects) == 6


def test_safe_fetch_caps_body_size():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, headers={"content-type": "text/plain"}, content=b"a" * 3_000_000)

    client = httpx.Client(transport=httpx.MockTransport(handler), follow_redirects=False)
    res = safe_fetch("https://big.example.com/", client=client, resolver=PUBLIC)
    assert res.error is None and len(res.text) <= 1_000_000


# --- RDAP -------------------------------------------------------------------
def test_rdap_base_and_registration_date():
    assert rdap_base_for("trade-x.com", BOOT) == "https://rdap.example-registry.test/"
    assert rdap_base_for("trade-x.xyz", BOOT) is None
    rec = {"events": [{"eventAction": "last changed", "eventDate": "2026-12-01T00:00:00Z"}, {"eventAction": "registration", "eventDate": "2026-12-10T08:00:00Z"}]}
    assert registration_date(rec).day == 10


def test_domain_age_days_via_mock(monkeypatch):
    def handler(request: httpx.Request) -> httpx.Response:
        if "data.iana.org" in str(request.url):
            return httpx.Response(200, json=BOOT)
        assert request.url.path == "/domain/trade-x.com"
        return httpx.Response(200, json={"events": [{"eventAction": "registration", "eventDate": "2026-12-01T00:00:00Z"}]})

    monkeypatch.setattr("app.website.BOOTSTRAP_CACHE", __import__("pathlib").Path("/tmp/ig_rdap_test.json"))
    client = httpx.Client(transport=httpx.MockTransport(handler))
    age, status = domain_age_days("www.trade-x.com", client, now=datetime(2026, 12, 25, tzinfo=timezone.utc))
    assert (age, status) == (24, "ok")


# --- Safe Browsing ----------------------------------------------------------
def test_safe_browsing_not_configured_and_hit():
    client = httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(200, json={"matches": [{"threatType": "SOCIAL_ENGINEERING"}]})))
    assert safe_browsing("http://x.test", client, api_key="") == (None, "not configured")
    assert safe_browsing("http://x.test", client, api_key="k") == ("SOCIAL_ENGINEERING", "ok")
    clean = httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(200, json={})))
    assert safe_browsing("http://x.test", clean, api_key="k") == (None, "ok")


def test_safe_browsing_hit_sets_floor_in_report():
    r = analyze(AnalysisInput(url="https://offer.example.net", website_facts={"https": True, "age_days": 400, "safe_browsing_threat": "SOCIAL_ENGINEERING"}))
    assert r["score"] == 75 and r["floor_reason"] == "SAFE_BROWSING_HIT"


def test_failed_network_checks_do_not_count_as_completed():
    facts = {"age_days": None, "status": {"fetch": "could not reach the site", "rdap": "RDAP lookup failed", "safe_browsing": "not configured"}}
    r = analyze(AnalysisInput(url="https://offer.example.net", website_facts=facts))
    assert "website" not in r["checks_completed"] and r["score"] == 0


# --- OCR --------------------------------------------------------------------
def _png(text: str) -> bytes:
    img = Image.new("RGB", (900, 160), "white")
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 40)
    except OSError:
        font = ImageFont.load_default()
    draw.text((20, 50), text, fill="black", font=font)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_ocr_rejects_non_images_and_large_files():
    with pytest.raises(ocr.BadImage):
        ocr.prepare(b"%PDF-1.7 not an image")
    with pytest.raises(ocr.BadImage):
        ocr.prepare(b"\x89PNG\r\n\x1a\n" + b"0" * (ocr.MAX_BYTES + 1))


@pytest.mark.skipif("eng" not in ocr.installed_langs(), reason="Tesseract English data not installed")
def test_ocr_reads_english_screenshot():
    out = ocr.read_text(_png("Guaranteed returns 5% daily"))
    assert "guaranteed" in out["text"].lower()


def test_ocr_endpoint_validates_type():
    client = TestClient(app)
    bad = client.post("/ocr", files={"file": ("x.png", b"GIF89a....", "image/png")})
    assert bad.status_code == 422


def test_gather_facts_end_to_end_with_mocks(monkeypatch):
    from app.website import gather_facts

    monkeypatch.setattr("app.website.BOOTSTRAP_CACHE", __import__("pathlib").Path("/tmp/ig_rdap_test2.json"))
    monkeypatch.delenv("SAFE_BROWSING_API_KEY", raising=False)

    def handler(request: httpx.Request) -> httpx.Response:
        if "data.iana.org" in str(request.url):
            return httpx.Response(200, json=BOOT)
        if request.url.host == "rdap.example-registry.test":
            return httpx.Response(200, json={"events": [{"eventAction": "registration", "eventDate": "2026-12-20T00:00:00Z"}]})
        return httpx.Response(200, headers={"content-type": "text/html"}, text="<p>Assured returns, limited slots</p>")

    client = httpx.Client(transport=httpx.MockTransport(handler), follow_redirects=False)
    facts = gather_facts("https://quick-profit.example.com/", "quick-profit.example.com", client=client, resolver=PUBLIC)
    assert facts["https"] is True and facts["age_days"] is not None and facts["age_days"] < 90
    assert facts["status"] == {"fetch": "ok", "rdap": "ok", "safe_browsing": "not configured"}
    assert {"GUARANTEED_RETURNS", "URGENCY"} <= set(facts["page_signs"])
    r = analyze(AnalysisInput(url="https://quick-profit.example.com/", website_facts=facts))
    assert {"NEW_DOMAIN", "PAGE_WARNING_SIGNS"} <= {e["code"] for e in r["evidence"]}
    assert "website" in r["checks_completed"]
