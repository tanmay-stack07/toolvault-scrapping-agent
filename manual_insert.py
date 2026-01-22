from src.ingest.writer import save_raw_tool

# Simulating a captured DM
test_url = "https://notion.vip/tool"
test_text = "Check this cool tool out: https://notion.vip/tool"

print(f"Manually inserting test record: {test_url}")
save_raw_tool(test_url, test_text)
print("✅ Inserted successfully. Check your Supabase 'raw_tools' table.")
