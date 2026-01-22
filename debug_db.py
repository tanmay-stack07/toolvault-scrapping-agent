from src.utils.supabase_client import get_supabase_write_client
from dotenv import load_dotenv
import os

load_dotenv()

def debug_supabase():
    client = get_supabase_write_client()
    print(f"URL: {client.url}")
    print(f"Key starts with: {client.key[:10]}")
    
    try:
        res = client.table("tool_metadata").select("*", count="exact").execute()
        print(f"Count: {len(res.data)}")
        if res.data:
            print("First item:", res.data[0])
        else:
            print("Data is empty.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    debug_supabase()
