from instagrapi import Client
import os

SESSION_FILE = "session.json"

def get_instagram_client():
    cl = Client()
    
    if os.path.exists(SESSION_FILE):
        try:
            cl.load_settings(SESSION_FILE)
        except Exception as e:
            print(f"⚠️ Could not load session: {e}")

    try:
        # This will use the loaded session if valid, otherwise perform a fresh login
        cl.login(
            os.getenv("INSTAGRAM_USERNAME"),
            os.getenv("INSTAGRAM_PASSWORD")
        )
        # Save the session for next time
        cl.dump_settings(SESSION_FILE)
    except Exception as e:
        print(f"❌ Login failed: {e}")
        # If we have a BadPassword error with "blacklist" message, it means IP block.
        if "blacklist" in str(e).lower():
            print("\n🚨 CRITICAL: Your IP is temporarily blocked by Instagram.")
            print("Try the following:")
            print("1. Switch to a different network (e.g., mobile hotspot).")
            print("2. Wait 12-24 hours.")
            print("3. Log in via browser on this device to verify the account.")
        raise e
        
    return cl
