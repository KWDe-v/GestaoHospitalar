"""Clinical helper calculations."""
from __future__ import annotations

from datetime import date


def age_years(born: date, today: date) -> int:
    """Full years elapsed between two dates."""
    return today.year - born.year - ((today.month, today.day) < (born.month, born.day))


def bmi(weight_kg: float, height_m: float) -> float:
    """Body-mass index rounded to one decimal."""
    if height_m <= 0:
        raise ValueError("height must be positive")
    return round(weight_kg / (height_m ** 2), 1)


def overlaps(start_a: int, end_a: int, start_b: int, end_b: int) -> bool:
    """Half-open interval overlap check for appointment slots."""
    return start_a < end_b and start_b < end_a
