import asyncio
import os
from dotenv import load_dotenv
from src.utils.supabase_client import create_client, get_supabase_write_client
from .llm_client import call_qwen
from .classifier import build_classification_prompt, parse_llm_response
from .embedder import generate_embedding

load_dotenv()

async def classify_pending_pages():
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    if not url or not key:
        print("❌ Supabase credentials missing")
        return

    supabase = create_client(url, key)
    
    # Initialize write client for admin operations (upsert)
    write_client = get_supabase_write_client()
    
    # Get unclassified pages
    # We want rows from page_intel where status='success' 
    # AND url_hash is NOT in tool_metadata
    
    # 1. Fetch success pages
    try:
        intel_response = supabase.table("page_intel").select("*").eq("status", "success").execute()
        intel_rows = intel_response.data
    except Exception as e:
        print(f"❌ Failed to fetch page_intel: {e}")
        return

    if not intel_rows:
        print("No successful pages to classify.")
        return

    # 2. Fetch existing metadata hashes to filter
    try:
        metadata_response = supabase.table("tool_metadata").select("url_hash").execute()
        classified_hashes = {row["url_hash"] for row in metadata_response.data}
    except Exception as e:
        # Table might not exist yet or empty
        print(f"⚠️ Could not fetch tool_metadata (might be empty): {e}")
        classified_hashes = set()

    pending_rows = [row for row in intel_rows if row["url_hash"] not in classified_hashes]

    print(f"Found {len(pending_rows)} pages pending classification.")

    for row in pending_rows:
        print(f"Classifying {row['url_hash']}...")
        try:
            # Build prompt
            prompt = build_classification_prompt(
                row.get("title") or "",
                row.get("meta_desc") or "",
                row.get("hero_text") or ""
            )
            
            # Call LLM
            llm_response = await call_qwen(prompt)
            parsed = parse_llm_response(llm_response)
            
            # Generate embedding
            # Embedding text: "Name: Summary Category Access" for better semantic search
            embed_text = f"{parsed['tool_name']} {parsed['summary']} {parsed['category']}"
            embedding = await generate_embedding(embed_text)
            
            # Save to DB
            data = {
                "url_hash": row["url_hash"],
                "tool_name": parsed["tool_name"],
                "category": parsed["category"],
                "access_type": parsed["access_type"],
                "summary": parsed["summary"],
                "embedding": embedding
            }
            
            write_client.table("tool_metadata").upsert(data).execute()
            print(f"✅ Classified: {parsed['tool_name']}")
            
        except Exception as e:
            print(f"❌ Classification failed for {row['url_hash']}: {e}")
            # Optionally log to error table or just skip

if __name__ == "__main__":
    asyncio.run(classify_pending_pages())
