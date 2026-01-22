import re

TOOL_KEYWORDS = {
    "access", "free", "link", "tool", "notion", "saas", "invite", 
    "prompt", "template", "chrome", "extension", "ai", "app", "bot", 
    "code", "tech", "gpt", "llm", "editor", "video", "chat"
}

def contains_tool_link(text: str) -> bool:
    if not re.search(r"https?://", text):
        return False
    return any(kw in text.lower() for kw in TOOL_KEYWORDS)
