import asyncio
from src.utils.supabase_client import create_client
import os
from .browser import BrowserEngine
from .scraper import extract_semantic_content
from .utils import is_safe_url
from dotenv import load_dotenv

load_dotenv()

supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))

async def process_pending_urls():
    # 1. Fetch unprocessed URLs
    # We join raw_tools with page_intel to find which ones are missing.
    # However, supabase-py query builder for left join and filtering null is tricky.
    # Simpler approach for now: Fetch all raw_tools, fetch all page_intel, diff them.
    # Or better: Add a 'processed' boolean to raw_tools? The user prompt implied separate tables.
    # Let's fetch raw_tools and check if they exist in page_intel.
    
    # Fetch all raw tools
    raw_response = supabase.table("raw_tools").select("*").execute()
    raw_tools = raw_response.data
    
    # Fetch all processed urls (optimization: we could just select url)
    processed_response = supabase.table("page_intel").select("url_hash").execute()
    processed_hashes = {row["url_hash"] for row in processed_response.data}
    
    pending_rows = [row for row in raw_tools if row["url_hash"] not in processed_hashes]
    
    if not pending_rows:
        print("No pending URLs to process.")
        return

    print(f"Found {len(pending_rows)} pending URLs.")
    
    engine = BrowserEngine()
    await engine.start()
    
    try:
        for row in pending_rows:
            url = row["url"]
            url_hash = row["url_hash"]
            print(f"Processing: {url}")
            
            if not is_safe_url(url):
                print(f"Skipping unsafe URL: {url}")
                # We should probably record it as 'skipped' or 'unsafe' so we don't keep checking it.
                # For now, inserting a record with status='unsafe' works.
                supabase.table("page_intel").insert({
                    "url_hash": url_hash,
                    "status": "unsafe",
                    "title": "",
                    "meta_desc": "",
                    "hero_text": ""
                }).execute()
                continue
                
            # Fetch page
            page_result = await engine.fetch_page(url)
            status = page_result.get("status", "error")
            
            if status == "success":
                # Scrape content
                html = page_result.get("html", "")
                title = page_result.get("title", "")
                
                content = extract_semantic_content(html, title)
                
                # Write to Supabase
                data = {
                    "url_hash": url_hash,
                    "title": content["title"],
                    "meta_desc": content["meta_desc"],
                    "hero_text": content["hero_text"],
                    "status": "success"
                }
                supabase.table("page_intel").insert(data).execute()
                print(f"✅ Successfully processed: {url}")
            else:
                # Log failure
                print(f"❌ Failed to process {url}: {status}")
                supabase.table("page_intel").insert({
                    "url_hash": url_hash,
                    "status": status,
                    "title": "",
                    "meta_desc": "",
                    "hero_text": str(page_result.get("error", ""))
                }).execute()
                
            # Rate limiting
            await asyncio.sleep(2)
            
    finally:
        await engine.stop()

if __name__ == "__main__":
    asyncio.run(process_pending_urls())
