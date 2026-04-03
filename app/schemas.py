from pydantic import BaseModel
from typing import List, Optional

class UnitStatOut(BaseModel):
    unit_name: str
    cost: int
    games_played: int
    win_rate: float
    avg_placement: float

    class Config:
        from_attributes = True

class UnitDeltaOut(BaseModel):
    unit_name: str
    cost: int
    current_win_rate: float
    previous_win_rate: float
    delta: float
    current_games: int
    current_avg_placement: float

class PatchOut(BaseModel):
    id: int
    version: str

    class Config:
        from_attributes = True