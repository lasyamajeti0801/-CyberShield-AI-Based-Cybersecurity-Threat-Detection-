"""Offline lexical and structural URL/email feature extraction (never resolves or fetches URLs)."""
import re
from typing import Dict
from urllib.parse import urlparse

SUSPICIOUS_TLDS = (".tk", ".ml", ".ga", ".cf", ".gq", ".xyz", ".top", ".zip", ".click")
URL_SHORTENERS = ("bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd")


def extract_url_lexical_features(url: str) -> Dict[str, float | int]:
    """Extract purely lexical features from a URL string offline."""
    clean = (url or "").strip()
    if not clean:
        return {
            "url_length": 0,
            "dot_count": 0,
            "hyphen_count": 0,
            "has_at_symbol": 0,
            "is_ip_host": 0,
            "is_http_only": 0,
            "has_suspicious_tld": 0,
            "is_shortener": 0,
        }
    parsed = urlparse(clean if "://" in clean else f"http://{clean}")
    host = (parsed.hostname or "").lower()
    return {
        "url_length": len(clean),
        "dot_count": host.count("."),
        "hyphen_count": host.count("-"),
        "has_at_symbol": int("@" in clean),
        "is_ip_host": int(bool(re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", host))),
        "is_http_only": int(parsed.scheme == "http"),
        "has_suspicious_tld": int(any(host.endswith(t) for t in SUSPICIOUS_TLDS)),
        "is_shortener": int(any(s in host for s in URL_SHORTENERS)),
    }
