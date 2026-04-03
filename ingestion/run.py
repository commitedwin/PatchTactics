import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ingestion.fetch_players import get_challenger_puuids
from ingestion.fetch_matches import fetch_matches_for_players
from ingestion.compute_stats import compute_and_store

def run(player_limit=50, matches_per_player=20):
    print("=== PatchTactics Ingestion ===")
    print(f"Fetching {player_limit} players, {matches_per_player} matches each...")
    
    puuids = get_challenger_puuids(limit=player_limit)
    matches = fetch_matches_for_players(puuids, matches_per_player=matches_per_player)
    compute_and_store(matches)
    
    print("=== Done ===")

if __name__ == "__main__":
    run()