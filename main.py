import argparse
import asyncio
import sys
from src.ingest.writer import save_raw_tool
from src.intel.processor import process_pending_urls
from src.classify.processor import classify_pending_pages
from src.sync.sheets_sync import sync_to_sheets

def add_url(url):
    print(f"\n➕ Adding URL: {url}")
    # We pass "Manual CLI Entry" as raw_text for now
    save_raw_tool(url, "Manual CLI Entry")
    print("✅ Added to ingestion queue.")

async def run_pipeline():
    print("\n🚀 Starting ToolVault Pipeline...")
    
    print("\n--- Phase 1: Intel (Scraping) ---")
    await process_pending_urls()
    
    print("\n--- Phase 2: Classification (AI) ---")
    await classify_pending_pages()
    
    print("\n--- Phase 3: Sync (Google Sheets) ---")
    sync_to_sheets()
    
    print("\n✅ Pipeline Complete!")

async def main():
    parser = argparse.ArgumentParser(description="ToolVault AI Agent CLI")
    subparsers = parser.add_subparsers(dest="command", help="Command to run")
    
    # 'add' command
    add_parser = subparsers.add_parser("add", help="Add a new tool URL")
    add_parser.add_argument("url", help="The URL of the AI tool")
    
    # 'run' command
    subparsers.add_parser("run", help="Run the processing pipeline (Scrape -> Classify -> Sync)")
    
    # 'all' command (Add + Run)
    all_parser = subparsers.add_parser("all", help="Add a URL and run the pipeline immediately")
    all_parser.add_argument("url", help="The URL of the AI tool")

    args = parser.parse_args()
    
    if args.command == "add":
        add_url(args.url)
    elif args.command == "run":
        await run_pipeline()
    elif args.command == "all":
        add_url(args.url)
        await run_pipeline()
    else:
        parser.print_help()

if __name__ == "__main__":
    asyncio.run(main())
