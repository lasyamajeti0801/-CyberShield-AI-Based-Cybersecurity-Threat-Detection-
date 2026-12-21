"""Unit tests for offline URL lexical phishing feature extraction."""
from machine_learning.preprocessing.phishing_features import extract_url_lexical_features


def test_extract_url_lexical_features_flags_suspicious_url():
    ip_feats = extract_url_lexical_features("http://192.168.10.22/verify-login")
    assert ip_feats["is_ip_host"] == 1
    assert ip_feats["is_http_only"] == 1

    tld_feats = extract_url_lexical_features("http://verify-login-secure.tk/auth")
    assert tld_feats["has_suspicious_tld"] == 1
    assert tld_feats["hyphen_count"] == 2


def test_extract_url_lexical_features_clean_https():
    feats = extract_url_lexical_features("https://portal.enterprise.org/dashboard")
    assert feats["is_ip_host"] == 0
    assert feats["is_http_only"] == 0
    assert feats["has_suspicious_tld"] == 0
