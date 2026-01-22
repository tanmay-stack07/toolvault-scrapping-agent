from src.ingest.filter import contains_tool_link
 
def test_valid_tool_message():
    assert contains_tool_link("Here's your access 👉 https://aiapp.com") == True
 
def test_no_link():
    assert contains_tool_link("Hey how are you?") == False
 
def test_irrelevant_link():
    assert contains_tool_link("Check this cat video: https://youtube.com") == False
 
def test_notion_template():
    assert contains_tool_link("Free Notion template: https://notion.vip/tool") == True
