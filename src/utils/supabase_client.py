import os
from postgrest import SyncPostgrestClient

class SupabaseClient:
    def __init__(self, url: str, key: str):
        self.url = f"{url}/rest/v1"
        self.key = key
        self.headers = {
            "apikey": self.key,
            "Authorization": f"Bearer {self.key}",
            "Content-Type": "application/json"
        }
        self.client = SyncPostgrestClient(self.url, headers=self.headers)

    def table(self, name: str):
        return self.client.from_(name)

def create_client(url: str, key: str) -> SupabaseClient:
    return SupabaseClient(url, key)

def get_supabase_write_client():
    return create_client(
        os.getenv("SUPABASE_URL"),
        os.getenv("SUPABASE_SERVICE_ROLE_KEY")
    )
