
import os
import requests
import json
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY")
RAPIDAPI_HOST = "free-api-live-football-data.p.rapidapi.com"
HEADERS = {
    "x-rapidapi-key": RAPIDAPI_KEY,
    "x-rapidapi-host": RAPIDAPI_HOST
}

def check_endpoints():

    date_str = datetime.now().strftime("%Y%m%d")
    url_matches = f"https://{RAPIDAPI_HOST}/football-get-matches-by-date"
    print(f"Fetching matches for {date_str}...")
    
    try:
        resp = requests.get(url_matches, headers=HEADERS, params={'date': date_str})
        data = resp.json()
        matches = data.get('response', {}).get('matches', [])
        
        if not matches:
            # Fallback to yesterday for testing if today is empty (early morning)
            date_str = (datetime.now().replace(day=datetime.now().day-1)).strftime("%Y%m%d")
        
        if matches:
            first_match = matches[0]
            print(f"Found Match: {first_match.get('home', {}).get('name')} vs {first_match.get('away', {}).get('name')}")
            

            print(f"Match Keys: {first_match.keys()}")
            
            event_id = first_match.get('id')
            league_id = first_match.get('league', {}).get('id') if isinstance(first_match.get('league'), dict) else first_match.get('leagueid')
            
            print(f"Event ID: {event_id}, League ID: {league_id}")
            
            if event_id:

                print(f"\n--- Testing Lineups (Event {event_id}) ---")
                url_lineup_h = f"https://{RAPIDAPI_HOST}/football-get-hometeam-lineup"
                resp_h = requests.get(url_lineup_h, headers=HEADERS, params={'eventid': event_id})
                print(f"Home Lineup Status: {resp_h.status_code}")
                print(f"Home Lineup Snippet: {resp_h.text[:200]}")
                

                url_lineup_a = f"https://{RAPIDAPI_HOST}/football-get-awayteam-lineup"
                resp_a = requests.get(url_lineup_a, headers=HEADERS, params={'eventid': event_id})
                print(f"Away Lineup Status: {resp_a.status_code}")
                print(f"Away Lineup Snippet: {resp_a.text[:200]}")
                
            if league_id:

                print(f"\n--- Testing Standings (League {league_id}) ---")
                url_stand = f"https://{RAPIDAPI_HOST}/football-get-standing-all"
                resp_s = requests.get(url_stand, headers=HEADERS, params={'leagueid': league_id})
                print(f"Standings Status: {resp_s.status_code}")
                print(f"Standings Snippet: {resp_s.text[:200]}")
                
        else:
            print("No matches found to extract IDs from.")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_endpoints()
