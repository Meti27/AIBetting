import os
import requests
from dotenv import load_dotenv
from thefuzz import process

load_dotenv()


RAPID_KEY = os.getenv("RAPIDAPI_KEY")
RAPID_HEADERS = {
    "X-RapidAPI-Key": RAPID_KEY,
    "X-RapidAPI-Host": "free-api-live-football-data.p.rapidapi.com"
}
BASE_URL = "https://free-api-live-football-data.p.rapidapi.com"


url = f"{BASE_URL}/football-get-all-matches-by-league"
params = {'leagueid': '39'}

print("Fetching League 39 (EPL) Fixtures...")
response = requests.get(url, headers=RAPID_HEADERS, params=params)
data = response.json()
fixtures = data.get('response', {}).get('matches', [])

rapid_teams = []
if fixtures:
    for f in fixtures[:5]:
        print(f"Fixture: {f['home']['name']} vs {f['away']['name']}")
        rapid_teams.append(f['home']['name'])


ODDS_KEY = os.getenv("ODDS_API_KEY")
odds_url = f"https://api.the-odds-api.com/v4/sports/soccer_epl/odds"
odds_params = {'apiKey': ODDS_KEY, 'regions': 'uk', 'markets': 'h2h'}
print("\nFetching ODDS API Data...")
resp_odds = requests.get(odds_url, params=odds_params)
data_odds = resp_odds.json()

odds_teams = []
if isinstance(data_odds, list) and data_odds:
    for m in data_odds[:5]:
        print(f"Odds Match: {m['home_team']} vs {m['away_team']}")
        odds_teams.append(m['home_team'])


print("\n--- Testing Mapping ---")
for o_team in odds_teams:
    match, score = process.extractOne(o_team, rapid_teams)
    print(f"Odds: '{o_team}' -> Best Match: '{match}' (Score: {score})")
