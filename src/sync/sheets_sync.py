import os
import json
import gspread
from src.utils.supabase_client import create_client, get_supabase_write_client
from dotenv import load_dotenv

load_dotenv()

def fetch_tool_data():
    """Fetch all classified tools from Supabase."""
    # Use write client (Service Role) to bypass RLS and ensure we can read all data
    supabase = get_supabase_write_client()
    
    # Select specific fields from tool_metadata
    try:
        response = supabase.table("tool_metadata").select("tool_name, category, access_type, summary, url_hash").execute()
        metadata = response.data
    except Exception as e:
        print(f"❌ Error fetching tool_metadata: {e}")
        return []

    # Fetch URLs from raw_tools to map hash -> url
    try:
        raw_response = supabase.table("raw_tools").select("url_hash, url").execute()
        url_map = {item["url_hash"]: item["url"] for item in raw_response.data}
    except Exception as e:
        print(f"⚠️ Error fetching raw_tools (URL mapping might fail): {e}")
        url_map = {}
        
    # Merge URL into metadata
    for item in metadata:
        item["url"] = url_map.get(item["url_hash"], item["url_hash"])
        
    return metadata

def sync_to_sheets():
    """Sync Supabase data to Google Sheets."""
    
    sheet_name = os.getenv("GOOGLE_SHEET_NAME", "ToolVault – My AI Tools")
    creds_json_str = os.getenv("GOOGLE_CREDS_JSON")
    
    if not creds_json_str:
        print("❌ GOOGLE_CREDS_JSON environment variable missing.")
        return

    try:
        # Parse JSON string to dict
        creds_dict = json.loads(creds_json_str)
        gc = gspread.service_account_from_dict(creds_dict)
    except Exception as e:
        print(f"❌ Failed to authenticate with Google: {e}")
        return

    # 2. Fetch Data
    try:
        print("Fetching data from Supabase...")
        tools = fetch_tool_data()
        print(f"Found {len(tools)} tools.")
    except Exception as e:
        print(f"❌ Failed to fetch data from Supabase: {e}")
        return

    # 3. Prepare Data for Sheet
    # Header: Title, Use Case (Summary), Category, Access Type, URL
    header = ["Title", "Use Case", "Category", "Access Type", "URL"]
    rows = [header]
    
    if tools:
        for tool in tools:
            rows.append([
                tool.get("tool_name", ""),
                tool.get("summary", ""),
                tool.get("category", ""),
                tool.get("access_type", ""),
                tool.get("url", "")
            ])
    else:
        print("No data found in Supabase. Only header will be written.")

    # 4. Write to Sheet
    try:
        print(f"Opening sheet '{sheet_name}'...")
        try:
            sh = gc.open(sheet_name)
        except gspread.SpreadsheetNotFound:
            print(f"⚠️ Sheet '{sheet_name}' not found. Please ensure you created it and shared it with the service account email.")
            print(f"Service Account Email: {creds_dict.get('client_email')}")
            return
        except gspread.exceptions.APIError as e:
            if "Google Drive API" in str(e):
                print("❌ Google Drive API is not enabled. Please enable it in your Google Cloud Console:")
                print("   https://console.developers.google.com/apis/api/drive.googleapis.com/overview")
            else:
                print(f"❌ Google Sheets API Error: {e}")
            return

        worksheet = sh.get_worksheet(0) # First tab
        
        print("Clearing and writing data...")
        worksheet.clear()
        worksheet.update(rows)
        
        print(f"✅ Successfully synced {len(rows)-1} tools to Google Sheets!")
        print(f"🔗 Sheet URL: {sh.url}")
        
    except Exception as e:
        print(f"❌ Google Sheets operation failed: {e}")

if __name__ == "__main__":
    sync_to_sheets()
