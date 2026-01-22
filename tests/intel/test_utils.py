from src.intel.utils import is_safe_url

def test_is_safe_url_valid():
    assert is_safe_url("https://example.com") is True
    assert is_safe_url("http://google.com") is True

def test_is_safe_url_unsafe():
    assert is_safe_url("https://instagram.com/p/123") is False
    assert is_safe_url("https://wa.me/123") is False

def test_is_safe_url_invalid():
    assert is_safe_url("not_a_url") is False
