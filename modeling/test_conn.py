import os
import base64
from pathlib import Path
import datarobot as dr
from dotenv import load_dotenv

def test_connection():
    env_path = Path(__file__).resolve().parent / ".env"
    print(f"Loading env from: {env_path}")
    load_dotenv(env_path)
    
    token = os.environ.get("DATAROBOT_API_TOKEN")
    
    if not token:
        print("Error: DATAROBOT_API_TOKEN is not set in env.")
        return
        
    endpoints = [
        "https://app.datarobot.com/api/v2",
        "https://app2.datarobot.com/api/v2",
        "https://app.eu.datarobot.com/api/v2",
    ]
    
    candidates = [("Original Token", token)]
    try:
        decoded = base64.b64decode(token).decode('utf-8')
        if ":" in decoded:
            candidates.append(("Base64-Decoded Token", decoded))
    except Exception:
        pass
        
    for ep in endpoints:
        for label, tok in candidates:
            print(f"\n--- Testing Endpoint: {ep} | Token: {label} ---")
            try:
                dr.Client(token=tok, endpoint=ep)
                print("Successfully initialized Client! Testing Project.list()...")
                projects = dr.Project.list(limit=5)
                print(f"Success! Found {len(projects)} projects:")
                for p in projects:
                    print(f"  - {p.project_name} (ID: {p.id})")
                print("Credentials are CONFIRMED to be working!")
                print(f"Working endpoint: {ep}")
                print(f"Working token representation: {label}")
                return
            except Exception as e:
                # print first line of error message
                err_msg = str(e).split('\n')[0]
                print(f"Failed to connect: {err_msg}")

if __name__ == "__main__":
    test_connection()
