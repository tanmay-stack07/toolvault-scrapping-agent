import time
import os
import re
from dotenv import load_dotenv

# Load env vars first
load_dotenv()

from .client import get_instagram_client
from .filter import contains_tool_link
from .writer import save_raw_tool

def extract_urls(text: str):
    return re.findall(r'https?://[^\s]+', text)

def run_once():
    try:
        cl = get_instagram_client()
        inbox = cl.direct_inbox()
        # instagrapi structure handling
        threads = inbox.get("inbox", {}).get("threads", [])
        
        for thread in threads:
            for item in thread.get("items", []):
                text = item.get("text", "")
                if contains_tool_link(text):
                    for url in extract_urls(text):
                        print(f"✅ Captured: {url}")
                        save_raw_tool(url, text)
    except Exception as e:
        print(f"❌ Error: {e}")
        # exit(1) # Commented out to prevent crashing the agent shell during test runs if imported
        # But for actual running it's fine.
        raise e

if __name__ == "__main__":
    run_once()
