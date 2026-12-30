"""Safe fetching of user-submitted URLs (SSRF protection).

Rules: http and https only; every host is resolved and refused if any address
is private, loopback, link-local, multicast, reserved or unspecified, and the
check repeats on every redirect; at most 5 redirects, 3 s timeout, 1 MB body;
no cookies, no JavaScript.

Residual risk: DNS rebinding between our check and the connection. In
production the fetcher also runs in a container whose firewall blocks private
ranges, so a rebinding trick still cannot reach internal services.
"""
from __future__ import annotations

import ipaddress
import re
import socket
from dataclasses import dataclass, field
from urllib.parse import urljoin, urlparse

import httpx

MAX_REDIRECTS = 5
TIMEOUT_S = 3.0
MAX_BYTES = 1_000_000
USER_AGENT = "InvestGuard-checker/0.1 (+academic project; no JavaScript)"


class UnsafeURL(ValueError):
    """The URL points somewhere InvestGuard must not fetch."""


def _resolve(host: str) -> list[str]:
    try:
        infos = socket.getaddrinfo(host, None, proto=socket.IPPROTO_TCP)
    except socket.gaierror as e:
        raise UnsafeURL(f"cannot resolve {host}") from e
    return sorted({info[4][0] for info in infos})


def _is_public(addr: str) -> bool:
    ip = ipaddress.ip_address(addr.split("%")[0])
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped:
        ip = ip.ipv4_mapped
    return not (ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved or ip.is_unspecified)


def check_url(url: str, resolver=_resolve) -> str:
    """Return the hostname if the URL is safe to fetch, else raise UnsafeURL."""
    parts = urlparse(url)
    if parts.scheme not in ("http", "https"):
        raise UnsafeURL("only http and https links can be checked")
    if parts.username or parts.password:
        raise UnsafeURL("links with embedded credentials are refused")
    host = (parts.hostname or "").strip(".").lower()
    if not host or host == "localhost" or host.endswith(".localhost") or host.endswith(".internal"):
        raise UnsafeURL("local addresses are refused")
    try:
        literal = ipaddress.ip_address(host)
        addrs = [str(literal)]
    except ValueError:
        addrs = resolver(host)
    if not addrs or not all(_is_public(a) for a in addrs):
        raise UnsafeURL("the link points to a private or reserved network address")
    return host


@dataclass
class FetchResult:
    requested_url: str
    final_url: str
    status: int | None
    https: bool
    redirects: list[str] = field(default_factory=list)
    text: str = ""
    error: str | None = None

    @property
    def final_domain(self) -> str:
        return (urlparse(self.final_url).hostname or "").lower().removeprefix("www.")


TAG_RE = re.compile(r"<(script|style)[^>]*>.*?</\1>|<[^>]+>", re.IGNORECASE | re.DOTALL)


def visible_text(html: str) -> str:
    return re.sub(r"\s+", " ", TAG_RE.sub(" ", html)).strip()[:20000]


def safe_fetch(url: str, client: httpx.Client | None = None, resolver=_resolve) -> FetchResult:
    own_client = client is None
    client = client or httpx.Client(timeout=TIMEOUT_S, follow_redirects=False, headers={"User-Agent": USER_AGENT})
    current, chain = url, []
    try:
        for _ in range(MAX_REDIRECTS + 1):
            check_url(current, resolver)
            with client.stream("GET", current) as resp:
                if resp.is_redirect and resp.headers.get("location"):
                    nxt = urljoin(current, resp.headers["location"])
                    chain.append(nxt)
                    current = nxt
                    continue
                body = b""
                for chunk in resp.iter_bytes():
                    body += chunk
                    if len(body) > MAX_BYTES:
                        body = body[:MAX_BYTES]
                        break
                ctype = resp.headers.get("content-type", "")
                text = visible_text(body.decode(resp.encoding or "utf-8", errors="replace")) if "html" in ctype or "text" in ctype else ""
                return FetchResult(url, current, resp.status_code, current.startswith("https://"), chain, text)
        return FetchResult(url, current, None, current.startswith("https://"), chain, error="too many redirects")
    except UnsafeURL as e:
        return FetchResult(url, current, None, current.startswith("https://"), chain, error=str(e))
    except httpx.HTTPError as e:
        return FetchResult(url, current, None, current.startswith("https://"), chain, error=f"could not reach the site ({type(e).__name__})")
    finally:
        if own_client:
            client.close()
