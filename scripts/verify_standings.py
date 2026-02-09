
import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY")
RAPIDAPI_HOST = "free-api-live-football-data.p.rapidapi.com"
HEADERS = {
    "x-rapidapi-key": RAPIDAPI_KEY,
    "x-rapidapi-host": RAPIDAPI_HOST
}

def verify_standings():

    league_id = 47
    url = f"https://{RAPIDAPI_HOST}/football-get-standing-all"
    params = {'leagueid': league_id}
    
    print(f"Testing Standings for League {league_id}...")
    try:
        response = requests.get(url, headers=HEADERS, params=params)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            # print(f"Full JSON: {json.dumps(data, indent=2)}") 
            

            resp_obj = data.get('response', {})
            if isinstance(resp_obj, list):
                print("Response is a LIST.")
            elif isinstance(resp_obj, dict):
                print("Response is a DICT.")
                standing = resp_obj.get('standing')
                if standing:
                    print(f"Standing type: {type(standing)}")
                    if isinstance(standing, list) and len(standing) > 0:
                        print(f"First item: {standing[0]}")
                        t_name = standing[0].get('team', {}).get('name')
                        print(f"Extracted Name: {t_name}")
                else:
                    print("'standing' key not found in response dict.")
            else:
                print(f"Response type: {type(resp_obj)}")

    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    verify_standings()
