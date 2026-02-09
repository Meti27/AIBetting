
import requests
import os
from dotenv import load_dotenv

load_dotenv()

key = os.getenv("RAPIDAPI_KEY")
host = "free-api-live-football-data.p.rapidapi.com"


url_root = f"https://{host}/"


url_fixtures_1 = f"https://{host}/football-fixtures-upcoming"
url_fixtures_2 = f"https://{host}/football-get-all-matches-by-date"
url_fixtures_3 = f"https://{host}/football-get-list-all-matches"

headers = {
	"x-rapidapi-key": key,
	"x-rapidapi-host": host
}

def test_endpoint(url, tag):
    try:
        print(f"Testing {tag}: {url}")
        response = requests.get(url, headers=headers)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print(f"Success! Response snippet: {response.text[:200]}")
        else:
            print(f"Failed. {response.text[:200]}")
    except Exception as e:
        print(f"Error {tag}: {e}")
    print("-" * 20)

test_endpoint(url_fixtures_1, "Fixtures 1")
test_endpoint(url_fixtures_2, "Fixtures 2")
test_endpoint(url_fixtures_3, "Fixtures 3")
