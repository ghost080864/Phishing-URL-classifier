"""Turn a URL into numbers a machine-learning model can use."""
import math
import re
from urllib.parse import urlparse

SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd", "cutt.ly", "rb.gy", "ow.ly", "shorturl.at"}
RISKY_TLDS = {"zip", "mov", "xyz", "top", "tk", "ml", "ga", "cf", "gq", "click", "work", "loan", "icu", "buzz", "rest", "cam"}
BRANDS = ["paypal", "google", "amazon", "apple", "microsoft", "facebook", "instagram", "netflix",
          "paytm", "phonepe", "sbi", "hdfc", "icici", "flipkart", "irctc", "linkedin", "whatsapp"]
KEYWORDS = ["login", "signin", "verify", "update", "secure", "account", "bank", "confirm", "password",
            "wallet", "free", "bonus", "gift", "prize", "kyc", "suspend", "reward", "refund", "claim"]

FEATURE_NAMES = [
    "url_length", "host_length", "path_length", "query_length", "num_dots", "num_hyphens_host",
    "host_digits", "host_digit_ratio", "num_subdomains", "has_at", "has_ip_host", "uses_https",
    "is_shortener", "risky_tld", "num_keywords", "brand_misuse", "has_punycode", "host_entropy",
    "num_special_chars", "has_port", "num_params",
]


def _parse(url):
    url = url.strip()
    if "://" not in url:
        url = "http://" + url
    return url, urlparse(url)


def _entropy(text):
    if not text:
        return 0.0
    counts = {c: text.count(c) for c in set(text)}
    return -sum(n / len(text) * math.log2(n / len(text)) for n in counts.values())


def _registered_domain(host):
    parts = host.split(".")
    if len(parts) <= 2:
        return host
    if len(parts[-1]) == 2 and parts[-2] in {"co", "com", "org", "net", "gov", "ac", "edu"}:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


def extract_features(url):
    """Return a list of numbers, in the same order as FEATURE_NAMES."""
    full, p = _parse(url)
    host = (p.hostname or "").lower()
    path, query = p.path or "", p.query or ""
    lowered = full.lower()
    reg = _registered_domain(host)
    reg_label = reg.split(".")[0]
    host_digits = sum(c.isdigit() for c in host)

    brand_misuse = int(any(b in host and reg_label != b for b in BRANDS))
    try:
        has_port = int(p.port is not None)
    except ValueError:
        has_port = 1

    return [
        len(full),
        len(host),
        len(path),
        len(query),
        host.count("."),
        host.count("-"),
        host_digits,
        host_digits / max(len(host), 1),
        max(host.count(".") - 1, 0),
        int("@" in full),
        int(bool(re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", host))),
        int(p.scheme == "https"),
        int(host in SHORTENERS),
        int(host.rsplit(".", 1)[-1] in RISKY_TLDS),
        sum(k in lowered for k in KEYWORDS),
        brand_misuse,
        int("xn--" in host),
        _entropy(host),
        sum(full.count(c) for c in "?=&%_~"),
        has_port,
        len(query.split("&")) if query else 0,
    ]
