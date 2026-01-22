from src.intel.scraper import extract_semantic_content

def test_extraction():
    html = """
    <html><head><title>Test Tool</title>
    <meta name="description" content="AI-powered builder"></head>
    <body><h1>Welcome</h1><p>This is a great tool for developers.</p></body></html>
    """
    result = extract_semantic_content(html, "Test Tool")
    assert "Test Tool" in result["title"]
    assert "AI-powered" in result["meta_desc"]
    assert "Welcome" in result["hero_text"]
