"""Safe offline phishing URL/email feature extractor & malware metadata classifier."""
import re
from typing import Any, Dict, List
from urllib.parse import urlparse
import numpy as np
from sklearn.ensemble import RandomForestClassifier

PHISHING_KEYWORDS = (
    "verify your account",
    "urgent action required",
    "password expired",
    "confirm identity",
    "suspended",
    "wire transfer",
    "gift card",
    "click below",
    "login immediately",
    "invoice attached",
)

SUSPICIOUS_TLDS = (".tk", ".ml", ".ga", ".cf", ".gq", ".xyz", ".top", ".zip", ".click")
URL_SHORTENERS = ("bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd")

# Lightweight deterministic metadata classifier fitted on safe synthetic metadata features
_MALWARE_TRAIN_X = np.array(
    [
        [4.2, 4, 0, 4, 1, 250_000],
        [4.8, 6, 0, 5, 1, 420_000],
        [5.1, 8, 1, 4, 1, 180_000],
        [5.5, 5, 0, 3, 1, 95_000],
        [7.4, 22, 9, 8, 0, 48_000],
        [7.8, 30, 14, 9, 0, 62_000],
        [7.2, 18, 7, 7, 0, 35_000],
        [6.9, 15, 6, 6, 0, 120_000],
    ],
    dtype=float,
)
_MALWARE_TRAIN_Y = np.array([0, 0, 0, 0, 1, 1, 1, 1], dtype=int)
_MALWARE_CLF = RandomForestClassifier(n_estimators=60, random_state=42)
_MALWARE_CLF.fit(_MALWARE_TRAIN_X, _MALWARE_TRAIN_Y)


def analyze_phishing_offline(*, url: str = "", email_text: str = "") -> Dict[str, Any]:
    """
    Analyze supplied URL and/or email text strictly offline using lexical & structural features.
    NEVER resolves DNS or fetches external URLs.
    """
    indicators: List[str] = []
    score = 0.0

    clean_url = (url or "").strip()
    clean_text = (email_text or "").strip()

    if clean_url:
        parsed = urlparse(clean_url if "://" in clean_url else f"http://{clean_url}")
        host = (parsed.hostname or "").lower()
        path = parsed.path or ""

        if parsed.scheme == "http":
            score += 0.14
            indicators.append("Unencrypted HTTP scheme in supplied URL")
        if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", host):
            score += 0.28
            indicators.append("Direct IPv4 address used instead of registered domain")
        if "@" in clean_url:
            score += 0.24
            indicators.append("URL contains '@' credential obfuscation delimiter")
        if host.count(".") >= 3:
            score += 0.16
            indicators.append("Excessive subdomain nesting detected")
        if "-" in host:
            score += 0.10
            indicators.append("Hyphenated domain pattern common in lookalike domains")
        if any(host.endswith(tld) for tld in SUSPICIOUS_TLDS):
            score += 0.20
            indicators.append("High-risk or abuse-prone top-level domain")
        if any(short in host for short in URL_SHORTENERS):
            score += 0.18
            indicators.append("URL shortener obscures final destination")
        if len(clean_url) > 85:
            score += 0.12
            indicators.append("Unusually long URL length (>85 chars)")
        if any(tok in path.lower() for tok in ("login", "verify", "secure", "update", "signin")):
            score += 0.14
            indicators.append("Credential-harvesting path keywords detected")

    if clean_text:
        lower_text = clean_text.lower()
        matched_kw = [kw for kw in PHISHING_KEYWORDS if kw in lower_text]
        if matched_kw:
            score += min(0.45, 0.14 * len(matched_kw))
            indicators.append(f"Urgency/credential lure phrases: {', '.join(matched_kw[:4])}")
        urls_in_text = re.findall(r"https?://[^\s<>'\"]+", clean_text, flags=re.I)
        if len(urls_in_text) >= 2:
            score += 0.12
            indicators.append("Multiple embedded external links inside message body")
        if any(w in lower_text for w in ("dear customer", "kindly", "24 hours", "account closure")):
            score += 0.12
            indicators.append("Generic social-engineering salutation or deadline pressure")

    bounded = round(float(min(max(score, 0.05), 0.99)), 4)
    if bounded >= 0.70:
        category = "CRITICAL"
    elif bounded >= 0.45:
        category = "HIGH"
    elif bounded >= 0.25:
        category = "MEDIUM"
    else:
        category = "LOW"

    if not indicators:
        indicators.append("No prominent lexical phishing indicators detected")

    actions = [
        "Do not click or visit the supplied URL from corporate endpoints.",
        "Verify sender identity via an out-of-band trusted channel.",
    ]
    if category in ("CRITICAL", "HIGH"):
        actions.extend(
            [
                "Quarantine the message and block the indicator domain/URL at the secure web gateway.",
                "Reset credentials and revoke active sessions if any user interacted with the message.",
            ]
        )
    else:
        actions.append("Continue monitoring similar sender patterns in threat intelligence feeds.")

    confidence = round(0.5 + abs(bounded - 0.5), 4)
    return {
        "input_type": "EMAIL" if clean_text and not clean_url else "URL",
        "subject_or_url": (clean_url or clean_text[:180]),
        "risk_score": bounded,
        "risk_category": category,
        "confidence": confidence,
        "suspicious_indicators": indicators,
        "recommended_actions": actions,
    }


def classify_malware_metadata(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Classify pre-extracted file metadata using RandomForest + static metadata heuristics.
    Never executes uploaded binaries or generates malware.
    """
    entropy = float(payload.get("entropy", 5.0))
    imported_dlls = int(payload.get("imported_dlls_count", 5))
    suspicious_apis = int(payload.get("suspicious_api_count", 0))
    sections = int(payload.get("section_count", 4))
    has_sig = 1 if payload.get("has_signature", True) else 0
    file_size = int(payload.get("file_size_bytes", 100_000))
    ext = str(payload.get("file_extension", "")).lower().strip()

    X = np.array([[entropy, imported_dlls, suspicious_apis, sections, has_sig, file_size]], dtype=float)
    prob = float(_MALWARE_CLF.predict_proba(X)[0, 1])

    indicators: List[str] = []
    if entropy >= 7.0:
        prob = min(0.99, prob + 0.12)
        indicators.append(f"High Shannon entropy ({entropy:.2f}) suggests packing or obfuscation")
    if not has_sig:
        prob = min(0.99, prob + 0.08)
        indicators.append("Missing valid digital code signature")
    if suspicious_apis >= 5:
        indicators.append(f"Elevated count of sensitive OS/memory API imports ({suspicious_apis})")
    if ext in (".exe", ".dll", ".scr", ".ps1", ".vbs", ".bat"):
        indicators.append(f"Executable or script extension ({ext}) requires strict execution policy")

    if not indicators:
        indicators.append("Static metadata aligns with benign signed software profile")

    risk_score = round(prob, 4)
    if risk_score >= 0.75:
        category = "CRITICAL"
    elif risk_score >= 0.50:
        category = "HIGH"
    elif risk_score >= 0.25:
        category = "MEDIUM"
    else:
        category = "LOW"

    return {
        "risk_score": risk_score,
        "risk_category": category,
        "confidence": round(max(risk_score, 1.0 - risk_score), 4),
        "contributing_indicators": indicators,
    }
