import requests
import os
import json
from dotenv import load_dotenv


load_dotenv()

RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY")
RAPIDAPI_HOST = os.getenv("RAPIDAPI_HOST", "free-api-live-football-data.p.rapidapi.com")

if not RAPIDAPI_KEY:
    print("Error: RAPIDAPI_KEY not found in .env")
    exit(1)

base_url = f"https://{RAPIDAPI_HOST}"
headers = {
    "x-rapidapi-key": RAPIDAPI_KEY,
    "x-rapidapi-host": RAPIDAPI_HOST
}


endpoints = [
    "/football-get-all-matches-by-league",
    "/football-players-search"
]


params_match = {
    "leagueid": "42"
}
params_search = {
    "search": "Messi"
}

print(f"--- Starting Discovery on {RAPIDAPI_HOST} ---")

for ep in endpoints:
    url = f"{base_url}{ep}"
    print(f"\nTesting: {url}")
    

    curr_params = params_match if "league" in ep else params_search
    
    try:
        response = requests.get(url, headers=headers, params=curr_params)
        
        if response.status_code == 200:
            print("Status: 200 OK")
            try:
                data = response.json()

                print(f"Response Snippet: {response.text[:100]}...")
                

                if isinstance(data, dict):
                    print(f"Keys: {list(data.keys())}")

                    if 'response' in data:
                        print(f"Keys in 'response': {list(data['response'].keys()) if isinstance(data['response'], dict) else 'List/Deep Structure'}")
                else:
                    print("Root response is a List")
            except json.JSONDecodeError:
                print("Response is not valid JSON")
        elif response.status_code == 404:
            print("Status: 404 Not Found (Skipping)")
        else:
            print(f"Status: {response.status_code}")
            print(f"Message: {response.text[:100]}")
            
    except Exception as e:
        print(f"Error: {e}")

print("\n--- Discovery Complete ---")
