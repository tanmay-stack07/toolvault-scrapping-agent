from src.classify.classifier import parse_llm_response
import pytest

def test_valid_json_response():
    response = '''{"tool_name": "Promptify", "category": "AI Tools", "access_type": "Free", "summary": "Generates prompts from ideas."}'''
    result = parse_llm_response(response)
    assert result["tool_name"] == "Promptify"
    assert result["category"] == "AI Tools"
    assert result["access_type"] == "Free"

def test_markdown_json_response():
    response = "```json\n{\"tool_name\": \"Test\"}\n```"
    result = parse_llm_response(response)
    assert result["tool_name"] == "Test"
    # Defaults should apply
    assert result["category"] == "Other"
    assert result["access_type"] == "Free"

def test_invalid_json_response():
    response = "This is not JSON"
    with pytest.raises(ValueError, match="No JSON found"):
        parse_llm_response(response)

def test_malformed_json_response():
    response = "{'tool_name': 'Bad Quotes'}" # Single quotes are not valid JSON
    with pytest.raises(ValueError):
        parse_llm_response(response)

def test_validation_normalization():
    response = '''{
        "tool_name": "Bad Category Tool",
        "category": "Super AI",
        "access_type": "Expensive",
        "summary": "..."
    }'''
    result = parse_llm_response(response)
    assert result["category"] == "Other"      # Normalized from "Super AI"
    assert result["access_type"] == "Free"    # Normalized from "Expensive"
