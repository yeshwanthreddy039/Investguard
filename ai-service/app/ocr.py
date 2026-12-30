"""Screenshot OCR with Tesseract. Images are checked by magic bytes, size-limited,
re-encoded (which drops any embedded payload), cleaned up and read in English,
Hindi and Telugu where those language packs are installed.
"""
from __future__ import annotations

import io
import subprocess
from functools import lru_cache

from PIL import Image, ImageOps

MAX_BYTES = 5 * 1024 * 1024
WANTED = ("eng", "hin", "tel")


class BadImage(ValueError):
    pass


def sniff(data: bytes) -> str:
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if data.startswith(b"\xff\xd8\xff"):
        return "jpeg"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    raise BadImage("only PNG, JPEG and WebP images are accepted")


@lru_cache(maxsize=1)
def installed_langs() -> tuple[str, ...]:
    try:
        out = subprocess.run(["tesseract", "--list-langs"], capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.TimeoutExpired):
        return ()
    have = {line.strip() for line in out.splitlines()[1:]}
    return tuple(l for l in WANTED if l in have)


def prepare(data: bytes) -> Image.Image:
    if len(data) > MAX_BYTES:
        raise BadImage("image is larger than 5 MB")
    sniff(data)
    try:
        img = Image.open(io.BytesIO(data))
        img.load()
    except Exception as e:  # noqa: BLE001 - any decoder failure means a bad image
        raise BadImage("the image could not be read") from e
    img = ImageOps.exif_transpose(img).convert("L")
    if img.width < 1000:
        scale = 1000 / img.width
        img = img.resize((1000, int(img.height * scale)), Image.LANCZOS)
    return ImageOps.autocontrast(img)


def read_text(data: bytes) -> dict:
    import pytesseract

    img = prepare(data)
    langs = installed_langs()
    if not langs:
        return {"text": "", "languages": [], "missing_languages": list(WANTED), "error": "Tesseract is not installed"}
    text = pytesseract.image_to_string(img, lang="+".join(langs), config="--psm 6")
    return {"text": text.strip()[:5000], "languages": list(langs), "missing_languages": [l for l in WANTED if l not in langs]}
