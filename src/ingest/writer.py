from src.utils.supabase_client import create_client
import os
import hashlib
from dotenv import load_dotenv

load_dotenv()

# We can lazy load or just load here.
# If this module is imported, it expects env vars to be present for immediate client creation
# if we do it at top level.
# To make it safer for tests (that might not need writer), we could wrap it.
# But following user pattern:

try:
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    if url and key:
        supabase = create_client(url, key)
    else:
        supabase = None # Handle gracefully if env not set during tests
except Exception as e:
    supabase = None

def save_raw_tool(url: str, raw_text: str):
    if not supabase:
        print("Supabase client not initialized.")
        return

    url_hash = hashlib.sha256(url.encode()).hexdigest()
    supabase.table("raw_tools").upsert(
        {
            "url_hash": url_hash,
            "url": url,
            "raw_text": raw_text,
            "received_at": "now()"
        },
        on_conflict="url_hash"
    ).execute()
