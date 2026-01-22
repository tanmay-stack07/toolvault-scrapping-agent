import asyncio
import os
import sys
from dotenv import load_dotenv

# Ensure src is in python path
sys.path.append(os.getcwd())

from src.ingest.writer import save_raw_tool
from src.intel.processor import process_pending_urls
from src.utils.supabase_client import create_client

# Load env vars
load_dotenv()

async def run_test():
    print("🧪 Starting Phase 2 Test Pipeline...")
    
    # 1. Define Test Data
    # Using a reliable safe URL for testing
    test_url = "https://example.com" 
    raw_text = "Check out this example domain https://example.com"
    
    print(f"\n1️⃣  Step 1: Ingesting URL: {test_url}")
    try:
        save_raw_tool(test_url, raw_text)
        print("   ✅ Raw tool saved to Supabase (raw_tools table)")
    except Exception as e:
        print(f"   ❌ Failed to save raw tool: {e}")
        return

    print("\n2️⃣  Step 2: Running Link Intelligence Processor")
    print("   (This will launch a headless browser, fetch the page, and extract content)")
    try:
        await process_pending_urls()
        print("   ✅ Processor finished execution")
    except Exception as e:
        print(f"   ❌ Processor failed: {e}")
        import traceback
        traceback.print_exc()
        return

    print("\n3️⃣  Step 3: Verifying Results")
    try:
        # Initialize client to check results
        url = os.getenv("SUPABASE_URL")
        key = os.getenv("SUPABASE_KEY")
        supabase = create_client(url, key)
        
        # Query page_intel for the processed data
        # We need the hash to query efficiently
        import hashlib
        url_hash = hashlib.sha256(test_url.encode()).hexdigest()
        
        response = supabase.table("page_intel").select("*").eq("url_hash", url_hash).execute()
        data = response.data
        
        if data:
            print("   ✅ SUCCESS! Data found in `page_intel` table:")
            record = data[0]
            print(f"   --------------------------------------------------")
            print(f"   Title:       {record.get('title')}")
            print(f"   Description: {record.get('meta_desc')}")
            print(f"   Hero Text:   {record.get('hero_text')[:100]}...") # Truncate for display
            print(f"   Status:      {record.get('status')}")
            print(f"   --------------------------------------------------")
        else:
            print("   ⚠️  No data found in page_intel. The processor might have skipped it or failed silently.")
            
    except Exception as e:
        print(f"   ❌ Verification failed: {e}")

if __name__ == "__main__":
    asyncio.run(run_test())
