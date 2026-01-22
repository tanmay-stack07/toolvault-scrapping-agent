import re

UNSAFE_DOMAINS = {
    "instagram.com", "wa.me", "facebook.com",
    "twitter.com", "linkedin.com"
}

def is_safe_url(url: str) -> bool:
    if not url.startswith("http"):
        return False
    domain = re.findall(r"https?://([^/]+)", url)
    if not domain:
        return False
    return not any(unsafe in domain[0] for unsafe in UNSAFE_DOMAINS)
