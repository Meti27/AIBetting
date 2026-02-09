
import os
import requests
from dotenv import load_dotenv
from thefuzz import process

load_dotenv()

RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY")
RAPIDAPI_HOST = "free-api-live-football-data.p.rapidapi.com"
HEADERS = {
    "x-rapidapi-key": RAPIDAPI_KEY,
    "x-rapidapi-host": RAPIDAPI_HOST
}

def find_leagues():
    targets = [
        "Premier League", 
        "La Liga", "Primera Division", 
        "Bundesliga", 
        "Serie A", 
        "Ligue 1"
    ]
    
    dates_to_try = ['20260207', '20260208', '20260206']
    

    dates_to_try = ['20260207', '20260208', '20260206']
    leagues_found = {}
    
    for date_str in dates_to_try:
        url = f"https://{RAPIDAPI_HOST}/football-get-matches-by-date"
        print(f"Fetching matches for {date_str}...")
        try:
            resp = requests.get(url, headers=HEADERS, params={'date': date_str})
            if resp.status_code != 200:
                print(f"Failed to fetch date {date_str}: {resp.status_code}")
                continue
                
            data = resp.json()
            matches = data.get('response', {}).get('matches', [])
            
            if not matches:
                print(f"No matches found for {date_str}.")
                continue
                
            print(f"Found {len(matches)} matches.")
            if matches:
                 print(f"DEBUG Match Snippet: {matches[0]}")

            for m in matches:
                l = m.get('league', {})
                if not l: continue
                
                lid = l.get('id')
                lname = l.get('name')
                if lid and lname:
                    leagues_found[lname] = lid
        except Exception as e:
            print(f"Error checking date {date_str}: {e}")
            
    print(f"\nFound {len(leagues_found)} unique leagues across checked dates.")
    print("-" * 30)
    

    for t in targets:

        match = process.extractOne(t, list(leagues_found.keys()))
        if match:
             name, score = match
             if score > 80:
                print(f"✅ Found {t}: {name} (ID: {leagues_found[name]})")
             else:
                print(f"❌ Could not find reliable match for {t} (Best: {name} @ {score})")
        else:
             print(f"❌ Could not find any match for {t}")
         
    print("-" * 30)
    print("All Leagues Found:")
    for name, lid in leagues_found.items():
        print(f"{name}: {lid}")

if __name__ == "__main__":
    find_leagues()
