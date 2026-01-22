import os
import httpx

# Using Nomic Embed v1.5 which is good for retrieval
# Ensure the table uses VECTOR(768)
EMBEDDING_MODEL = "nomic-ai/nomic-embed-text-v1.5"

async def generate_embedding(text: str) -> list:
    api_key = os.getenv("FIREWORKS_API_KEY")
    if not api_key:
        raise ValueError("FIREWORKS_API_KEY environment variable is not set")

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            "https://api.fireworks.ai/inference/v1/embeddings",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": EMBEDDING_MODEL,
                "input": text
            }
        )
        response.raise_for_status()
        data = response.json()
        if "data" in data and len(data["data"]) > 0:
            return data["data"][0]["embedding"]
        else:
            raise ValueError(f"Invalid embedding response: {data}")
