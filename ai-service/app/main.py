"""InvestGuard AI service (internal). Only the Node API should call it.

Run: uvicorn app.main:app --port 8001
"""
from __future__ import annotations

import os
import secrets
from typing import Literal

from fastapi import Depends, FastAPI, File, Header, HTTPException, UploadFile
from pydantic import BaseModel, Field, HttpUrl  # noqa: F401  (HttpUrl kept for future strict URL fields)

from . import model, ocr
from .rules import detect_script
from .analyzer import AnalysisInput, UserCheck, analyze
from .extract import domain_of, extract
from .website import gather_facts
from .risk import ENGINE_VERSION
from .rules import RULES_VERSION

SERVICE_KEY = os.environ.get("AI_SERVICE_KEY", "")

app = FastAPI(title="InvestGuard AI service", version="0.1.0", docs_url="/docs" if os.environ.get("AI_DOCS") == "1" else None)


def require_key(x_service_key: str = Header(default="")) -> None:
    # In development an empty AI_SERVICE_KEY disables the check; in production
    # docker-compose always sets it.
    if SERVICE_KEY and not secrets.compare_digest(x_service_key, SERVICE_KEY):
        raise HTTPException(status_code=401, detail="invalid service key")


class UserCheckIn(BaseModel):
    portal: Literal["sebi_check", "ncrp"]
    result: Literal["found", "not_found", "unsure"]
    checked_at: str | None = Field(default=None, max_length=40)


class WebsiteFactsIn(BaseModel):
    https: bool | None = None
    age_days: int | None = Field(default=None, ge=0)
    final_domain: str | None = Field(default=None, max_length=253)
    safe_browsing_threat: str | None = Field(default=None, max_length=64)
    age_domain: str | None = Field(default=None, max_length=253)
    redirects: list[str] = Field(default_factory=list, max_length=5)
    feed_matches: list[dict] = Field(default_factory=list, max_length=5)
    status: dict | None = None


class AnalyzeIn(BaseModel):
    text: str = Field(default="", max_length=5000)
    upi_id: str | None = Field(default=None, max_length=320)
    url: str | None = Field(default=None, max_length=2048)
    app_name: str | None = Field(default=None, max_length=200)
    app_publisher: str | None = Field(default=None, max_length=200)
    advisor_name: str | None = Field(default=None, max_length=200)
    language: Literal["en", "hi", "te"] = "en"
    model_probability: float | None = Field(default=None, ge=0, le=1)
    website_facts: WebsiteFactsIn | None = None
    user_checks: list[UserCheckIn] = Field(default_factory=list, max_length=4)
    run_network_checks: bool = False
    phone_number: str | None = Field(default=None, max_length=32)
    call_text: str = Field(default="", max_length=3000)
    claimed_identity: Literal["bank", "regulator", "police", "broker", "company", "known", "unknown"] | None = None
    saved_number: str | None = Field(default=None, max_length=32)
    cnap_name: str | None = Field(default=None, max_length=80)
    source: Literal["qr", "image", "share"] | None = None


def _model_probability(text: str) -> float | None:
    """The classifier adds evidence only when it was trained on real labelled data (unless
    ALLOW_SYNTHETIC_MODEL=1, used in tests), and only for text in a language it was trained on:
    a model trained on English says nothing useful about Hindi or Telugu script."""
    meta = model.info()
    if meta is None or (meta.get("synthetic_only") and os.environ.get("ALLOW_SYNTHETIC_MODEL") != "1"):
        return None
    langs = meta.get("languages") or []
    if langs and detect_script(text or "") not in langs:
        return None
    return model.probability(text)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "engine": ENGINE_VERSION, "rules": RULES_VERSION, "model": model.info()}


@app.post("/analyze", dependencies=[Depends(require_key)])
def analyze_route(body: AnalyzeIn) -> dict:
    if not any([body.text.strip(), body.upi_id, body.url, body.app_name, body.advisor_name, body.phone_number, body.call_text.strip()]):
        raise HTTPException(status_code=422, detail="provide at least one of text, upi_id, url, app_name, advisor_name, phone_number or call_text")
    inp = AnalysisInput(
        text=body.text,
        upi_id=body.upi_id,
        url=body.url,
        app_name=body.app_name,
        app_publisher=body.app_publisher,
        advisor_name=body.advisor_name,
        language=body.language,
        model_probability=body.model_probability if body.model_probability is not None else _model_probability(body.text),
        website_facts=_website_facts(body),
        user_checks=[UserCheck(c.portal, c.result, c.checked_at) for c in body.user_checks],
        phone_number=body.phone_number,
        call_text=body.call_text,
        claimed_identity=body.claimed_identity,
        cnap_name=body.cnap_name,
        saved_number=body.saved_number,
        source=body.source,
    )
    return analyze(inp)


def _website_facts(body: AnalyzeIn) -> dict | None:
    if body.website_facts:
        return body.website_facts.model_dump(exclude_none=True)
    if not body.run_network_checks:
        return None
    url = body.url or next((u.text for u in extract(body.text).urls), None)
    if not url:
        return None
    from .extract import normalise_url

    full = normalise_url(url)
    return gather_facts(full, domain_of(full))


@app.post("/ocr", dependencies=[Depends(require_key)])
async def ocr_route(file: UploadFile = File(...)) -> dict:
    data = await file.read(ocr.MAX_BYTES + 1)
    try:
        return ocr.read_text(data)
    except ocr.BadImage as e:
        raise HTTPException(status_code=422, detail=str(e)) from e
