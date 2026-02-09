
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

def verify_top_scorers():

    league_id = 47
    url = f"https://{RAPIDAPI_HOST}/football-get-top-players-by-goals"
    params = {'leagueid': league_id}
    
    print(f"Testing Top Scorers for League {league_id}...")
    try:
        response = requests.get(url, headers=HEADERS, params=params)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response Snippet: {response.text[:300]}...")
            

            if 'response' in data and 'players' in data['response']:
                players = data['response']['players']
                print(f"Found {len(players)} players.")
                if players:
                    first_p = players[0]
                    print(f"Top Player: {first_p}")
            else:
                print("Unexpected JSON structure.")
        else:
            print(f"Error: {response.text}")
            
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    verify_top_scorers()
