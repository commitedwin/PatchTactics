from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Patch, UnitStat
from app.schemas import UnitStatOut, UnitDeltaOut, PatchOut
from typing import List

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/patches", response_model=List[PatchOut])
def get_patches(db: Session = Depends(get_db)):
    return db.query(Patch).order_by(Patch.created_at.desc()).all()


@router.get("/current", response_model=List[UnitStatOut])
def get_current_stats(
    min_games: int = Query(default=10),
    cost: int = Query(default=None),
    db: Session = Depends(get_db)
):
    patch = db.query(Patch).order_by(Patch.created_at.desc()).first()
    if not patch:
        raise HTTPException(status_code=404, detail="No patch data found")

    query = db.query(UnitStat).filter(
        UnitStat.patch_id == patch.id,
        UnitStat.games_played >= min_games,
        UnitStat.cost <= 5  # filter out special units
    )
    if cost:
        query = query.filter(UnitStat.cost == cost)

    return query.order_by(UnitStat.win_rate.desc()).all()


@router.get("/compare", response_model=List[UnitDeltaOut])
def compare_patches(
    min_games: int = Query(default=10),
    db: Session = Depends(get_db)
):
    patches = db.query(Patch).order_by(Patch.created_at.desc()).limit(2).all()
    if len(patches) < 2:
        raise HTTPException(status_code=404, detail="Need at least 2 patches to compare")

    current_patch, previous_patch = patches[0], patches[1]

    current_stats = {
        s.unit_name: s for s in db.query(UnitStat).filter(
            UnitStat.patch_id == current_patch.id,
            UnitStat.games_played >= min_games,
            UnitStat.cost <= 5
        ).all()
    }

    previous_stats = {
        s.unit_name: s for s in db.query(UnitStat).filter(
            UnitStat.patch_id == previous_patch.id,
            UnitStat.games_played >= min_games,
            UnitStat.cost <= 5
        ).all()
    }

    deltas = []
    for unit_name, current in current_stats.items():
        if unit_name in previous_stats:
            previous = previous_stats[unit_name]
            delta = round(current.win_rate - previous.win_rate, 2)
            deltas.append(UnitDeltaOut(
                unit_name=unit_name,
                cost=current.cost,
                current_win_rate=current.win_rate,
                previous_win_rate=previous.win_rate,
                delta=delta,
                current_games=current.games_played,
                current_avg_placement=current.avg_placement
            ))

    deltas.sort(key=lambda x: abs(x.delta), reverse=True)
    return deltas