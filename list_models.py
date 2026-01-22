import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("FIREWORKS_API_KEY")
print(f"Key: {api_key[:10]}...")

response = requests.get(
    "https://api.fireworks.ai/inference/v1/models",
    headers={"Authorization": f"Bearer {api_key}"}
)

if response.status_code == 200:
    data = response.json()
    print("Found models:")
    for m in data.get("data", []):
        if "llama" in m["id"] or "qwen" in m["id"]:
            print(f"- {m['id']}")
else:
    print(f"Error: {response.status_code} {response.text}")
