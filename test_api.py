import os
import requests
from data.data_generator import generate_synthetic_event
import json

def get_sentinellm_port() -> int:
    if os.environ.get("PORT"):
        return int(os.environ["PORT"])
    for port in [8000, 8001]:
        try:
            res = requests.get(f"http://localhost:{port}/openapi.json", timeout=1)
            if res.status_code == 200 and "SentinelLLM" in res.text:
                return port
        except Exception:
            pass
    return 8001

def test_api():
    port = get_sentinellm_port()
    print("1. Generating a synthetic event...")
    raw_event = generate_synthetic_event(101)
    print("Raw Event:")
    print(json.dumps(raw_event, indent=2))
    
    print(f"\n2. Sending event to SentinelLLM API (http://localhost:{port}/analyze)...")
    url = f"http://localhost:{port}/analyze"
    response = requests.post(url, json=raw_event)
    
    if response.status_code == 200:
        print("\n3. Received Response from API:")
        print(json.dumps(response.json(), indent=2))
    else:
        print(f"\nError: Received status code {response.status_code}")
        print(response.text)

if __name__ == "__main__":
    test_api()
