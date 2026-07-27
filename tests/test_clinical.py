from datetime import date

from hospital.clinical import age_years, bmi, overlaps


def test_age_years() -> None:
    assert age_years(date(2000, 6, 1), date(2026, 5, 31)) == 25
    assert age_years(date(2000, 6, 1), date(2026, 6, 1)) == 26


def test_bmi() -> None:
    assert bmi(80, 2.0) == 20.0


def test_overlaps() -> None:
    assert overlaps(0, 10, 5, 15)
    assert not overlaps(0, 10, 10, 20)
