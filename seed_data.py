import os
from dotenv import load_dotenv
from src.utils.supabase_client import get_supabase_write_client

load_dotenv()

def seed_data():
    client = get_supabase_write_client()
    
    print("Seeding raw_tools...")
    try:
        client.table("raw_tools").upsert({
            "url_hash": "test_lovable",
            "url": "https://lovable.dev",
            "raw_text": "AI tool for building UIs"
        }).execute()
        print("✅ Inserted raw_tools/test_lovable")
    except Exception as e:
        print(f"⚠️ raw_tools insert failed: {e}")

    print("Seeding page_intel...")
    try:
        client.table("page_intel").upsert({
            "url_hash": "test_lovable",
            "title": "Lovable",
            "meta_desc": "Build UIs with AI",
            "hero_text": "Turn prompts into production UIs in seconds.",
            "status": "success"
        }).execute()
        print("✅ Inserted page_intel/test_lovable")
    except Exception as e:
        print(f"⚠️ page_intel insert failed: {e}")

    # Seed v0.dev
    print("Seeding raw_tools (v0)...")
    try:
        client.table("raw_tools").upsert({
            "url_hash": "test_v0",
            "url": "https://v0.dev",
            "raw_text": "Generative UI system by Vercel."
        }).execute()
        print("✅ Inserted raw_tools/test_v0")
    except Exception as e:
        print(f"⚠️ raw_tools insert failed: {e}")

    print("Seeding page_intel (v0)...")
    try:
        client.table("page_intel").upsert({
            "url_hash": "test_v0",
            "title": "v0 by Vercel",
            "meta_desc": "Generate UI with text prompts. Copy and paste into your React codebase.",
            "hero_text": "Generate UI with text.",
            "status": "success"
        }).execute()
        print("✅ Inserted page_intel/test_v0")
    except Exception as e:
        print(f"⚠️ page_intel insert failed: {e}")

if __name__ == "__main__":
    seed_data()
