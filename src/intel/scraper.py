from bs4 import BeautifulSoup

def extract_semantic_content(html: str, title: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    
    # Meta description
    meta_desc = ""
    meta_tag = soup.find("meta", attrs={"name": "description"})
    if meta_tag:
        meta_desc = meta_tag.get("content", "")
    
    # Hero text: first 300 chars of visible body text
    for script in soup(["script", "style", "nav", "footer"]):
        script.decompose()
    
    text = soup.get_text(separator=" ", strip=True)
    hero_text = text[:300].strip()

    return {
        "title": title,
        "meta_desc": meta_desc,
        "hero_text": hero_text
    }
