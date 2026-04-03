import requests
import os
import time
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("RIOT_API_KEY")
HEADERS = {"X-Riot-Token": API_KEY}

def get_match_ids(puuid, region="americas", count=20):
    """Get recent match IDs for a player."""
    url = f"https://{region}.api.riotgames.com/tft/match/v1/matches/by-puuid/{puuid}/ids?count={count}"
    response = requests.get(url, headers=HEADERS)
    if response.status_code == 429:
        print("Rate limited, waiting 10s...")
        time.sleep(10)
        return get_match_ids(puuid, region, count)
    if response.status_code != 200:
        return []
    return response.json()


def get_match_detail(match_id, region="americas"):
    """Get full match data for a match ID."""
    url = f"https://{region}.api.riotgames.com/tft/match/v1/matches/{match_id}"
    response = requests.get(url, headers=HEADERS)
    if response.status_code == 429:
        print("Rate limited, waiting 10s...")
        time.sleep(10)
        return get_match_detail(match_id, region)
    if response.status_code != 200:
        return None
    return response.json()


def fetch_matches_for_players(puuids, matches_per_player=10):
    """Fetch match details for a list of PUUIDs."""
    seen_match_ids = set()
    matches = []

    for i, puuid in enumerate(puuids):
        print(f"Fetching matches for player {i+1}/{len(puuids)}...")
        match_ids = get_match_ids(puuid, count=matches_per_player)

        for match_id in match_ids:
            if match_id in seen_match_ids:
                continue
            seen_match_ids.add(match_id)

            match = get_match_detail(match_id)
            if match:
                matches.append(match)

            time.sleep(0.5)  # stay within rate limits

    print(f"Fetched {len(matches)} unique matches")
    return matches


if __name__ == "__main__":
    from ingestion.fetch_players import get_challenger_puuids
    puuids = get_challenger_puuids(limit=3)  # small test
    matches = fetch_matches_for_players(puuids, matches_per_player=3)
    if matches:
        # print first participant's units from first match
        first = matches[0]["info"]["participants"][0]
        print("Patch:", matches[0]["info"]["game_version"])
        print("Placement:", first["placement"])
        print("Units:", [u["character_id"] for u in first["units"]])