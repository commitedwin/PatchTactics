import requests
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("RIOT_API_KEY")
HEADERS = {"X-Riot-Token": API_KEY}

def get_challenger_puuids(region="na1", limit=50):
    """Get PUUIDs of top Challenger TFT players."""
    url = f"https://{region}.api.riotgames.com/tft/league/v1/challenger"
    response = requests.get(url, headers=HEADERS)
    response.raise_for_status()
    data = response.json()

    entries = data["entries"]
    entries.sort(key=lambda x: x["leaguePoints"], reverse=True)
    entries = entries[:limit]

    puuids = [entry["puuid"] for entry in entries]
    print(f"Fetched {len(puuids)} challenger PUUIDs")
    return puuids


if __name__ == "__main__":
    puuids = get_challenger_puuids()
    print(puuids[:3])