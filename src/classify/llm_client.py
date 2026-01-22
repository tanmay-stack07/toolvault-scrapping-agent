import os
import httpx
import json

MODEL_ID = "accounts/fireworks/models/llama-v3p3-70b-instruct"

import asyncio

async def call_qwen(prompt: str) -> str:
    FIREWORKS_API_KEY = os.getenv("FIREWORKS_API_KEY")
    if not FIREWORKS_API_KEY:
        raise ValueError("FIREWORKS_API_KEY environment variable is not set")

    async with httpx.AsyncClient(timeout=30.0) as client:
        for attempt in range(3):
            try:
                response = await client.post(
                    "https://api.fireworks.ai/inference/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {FIREWORKS_API_KEY}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": MODEL_ID,
                        "messages": [{"role": "user", "content": prompt}],
                        "max_tokens": 512, # Increased slightly for safety
                        "temperature": 0.1
                    }
                )
                if response.status_code != 200:
                    print(f"Error {response.status_code}: {response.text}")
                response.raise_for_status()
                return response.json()["choices"][0]["message"]["content"]
            except (httpx.TimeoutException, httpx.ConnectError) as e:
                if attempt == 2:
                    raise e
                await asyncio.sleep(2 ** attempt)  # Exponential backoff: 1s, 2s
