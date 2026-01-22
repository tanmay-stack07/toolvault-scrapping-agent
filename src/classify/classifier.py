import json
import re

VALID_CATEGORIES = {'AI Tools', 'Productivity', 'Design', 'Marketing', 'Other'}
VALID_ACCESS_TYPES = {'Open Source', 'Free', 'Freemium', 'Paid', 'Waitlist'}

def build_classification_prompt(title: str, meta_desc: str, hero_text: str) -> str:
    categories_str = " | ".join(sorted(VALID_CATEGORIES))
    access_types_str = " | ".join(sorted(VALID_ACCESS_TYPES))
    
    return f"""You are ToolVault AI, a personal curator for indie hackers.

Analyze this webpage content and output JSON:

{{
  "tool_name": "Clear name or extract from URL if unclear",
  "category": "{categories_str}",
  "access_type": "{access_types_str}",
  "summary": "One-sentence description of what it does and who it's for"
}}

Page
- Title: {title}
- Meta Description: {meta_desc}
- Hero Text: {hero_text[:400]}

Be concise. Never invent details. Output ONLY valid JSON."""

def parse_llm_response(response: str) -> dict:
    # Extract JSON from markdown or plain text
    match = re.search(r'\{.*\}', response, re.DOTALL)
    if not match:
        raise ValueError("No JSON found in LLM response")
    try:
        data = json.loads(match.group())
        
        # Validate/Normalize Category
        category = data.get("category", "Other").strip()
        # Simple fuzzy matching or direct check
        if category not in VALID_CATEGORIES:
            category = "Other"
        data["category"] = category
        
        # Validate/Normalize Access Type
        access_type = data.get("access_type", "Free").strip()
        if access_type not in VALID_ACCESS_TYPES:
            access_type = "Free" # Default fallback
        data["access_type"] = access_type
            
        return data
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON: {e}")
