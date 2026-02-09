

import requests
import os
from dotenv import load_dotenv

load_dotenv()

football_key = os.getenv("FOOTBALL_DATA_API_KEY")
odds_key = os.getenv("ODDS_API_KEY")

print(f"Football Key Length: {len(football_key) if football_key else 0}")
print(f"Odds Key Length: {len(odds_key) if odds_key else 0}")


print("Testing API-Football (Direct)...")
url_fb = "https://v3.football.api-sports.io/status"
headers_fb = {
    'x-apisports-key': football_key.strip()
}
try:
    response = requests.get(url_fb, headers=headers_fb)
    print(f"Football Status Code: {response.status_code}")
    print(f"Football Response: {response.text}")
except Exception as e:
    print(f"Football Error: {e}")


print("Testing The Odds API...")
url_odds = "https://api.the-odds-api.com/v4/sports"
params_odds = {
    'apiKey': odds_key.strip()
}
try:
    response = requests.get(url_odds, params=params_odds)
    print(f"Odds Status Code: {response.status_code}")

    print(f"Odds Response: {response.text[:100]}...")
except Exception as e:
    print(f"Odds Error: {e}")
