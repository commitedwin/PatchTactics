import os
import sys
from collections import defaultdict
from dotenv import load_dotenv

load_dotenv()

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.models import Patch, UnitStat


def parse_patch_version(game_version):
    """Extract patch number from full version string e.g. '16.6' from 'Linux Version 16.6.756...'"""
    parts = game_version.split(" ")
    for part in parts:
        segments = part.split(".")
        if len(segments) >= 2 and segments[0].isdigit() and segments[1].isdigit():
            return f"{segments[0]}.{segments[1]}"
    return "unknown"


def strip_unit_prefix(character_id):
    """Strip TFT16_ prefix from unit name."""
    if "_" in character_id:
        return character_id.split("_", 1)[1]
    return character_id


def compute_and_store(matches):
    """Parse matches, compute unit win rates, store in DB."""
    db = SessionLocal()

    # unit_data[patch][unit_name] = {"games": 0, "top4": 0, "placements": [], "cost": 0}
    unit_data = defaultdict(lambda: defaultdict(lambda: {
        "games": 0, "top4": 0, "placements": [], "cost": 1
    }))

    for match in matches:
        info = match.get("info", {})
        game_version = info.get("game_version", "")
        patch = parse_patch_version(game_version)
        participants = info.get("participants", [])

        for participant in participants:
            placement = participant.get("placement", 9)
            units = participant.get("units", [])

            # deduplicate units per participant
            seen_units = set()
            for unit in units:
                name = strip_unit_prefix(unit.get("character_id", ""))
                cost = unit.get("rarity", 1) + 1  # rarity 0-4 maps to cost 1-5
                if name and name not in seen_units:
                    seen_units.add(name)
                    unit_data[patch][name]["games"] += 1
                    unit_data[patch][name]["cost"] = cost
                    unit_data[patch][name]["placements"].append(placement)
                    if placement <= 4:
                        unit_data[patch][name]["top4"] += 1

    # store in DB
    for patch_version, units in unit_data.items():
        # get or create patch
        patch_obj = db.query(Patch).filter(Patch.version == patch_version).first()
        if not patch_obj:
            patch_obj = Patch(version=patch_version)
            db.add(patch_obj)
            db.commit()
            db.refresh(patch_obj)

        for unit_name, data in units.items():
            games = data["games"]
            top4 = data["top4"]
            placements = data["placements"]
            cost = data["cost"]

            win_rate = round(top4 / games * 100, 2) if games > 0 else 0.0
            avg_placement = round(sum(placements) / len(placements), 2) if placements else 0.0

            # upsert unit stat
            stat = db.query(UnitStat).filter(
                UnitStat.patch_id == patch_obj.id,
                UnitStat.unit_name == unit_name
            ).first()

            if stat:
                stat.games_played = games
                stat.win_rate = win_rate
                stat.avg_placement = avg_placement
            else:
                stat = UnitStat(
                    patch_id=patch_obj.id,
                    unit_name=unit_name,
                    cost=cost,
                    games_played=games,
                    win_rate=win_rate,
                    avg_placement=avg_placement
                )
                db.add(stat)

        db.commit()
        print(f"Stored stats for patch {patch_version} — {len(units)} units")

    db.close()


if __name__ == "__main__":
    from ingestion.fetch_players import get_challenger_puuids
    from ingestion.fetch_matches import fetch_matches_for_players

    puuids = get_challenger_puuids(limit=5)
    matches = fetch_matches_for_players(puuids, matches_per_player=5)
    compute_and_store(matches)