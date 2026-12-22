from app.services.fishing_score import (
    category_for,
    pressure_points,
    score_day,
    score_days,
    temperature_points,
    wind_points,
)


def test_wind_points():
    assert wind_points(5) == 40
    assert wind_points(10) == 40
    assert wind_points(20) == 20
    assert wind_points(30) == 0


def test_temperature_points():
    assert temperature_points(15) == 30
    assert temperature_points(7) == 15
    assert temperature_points(25) == 15
    assert temperature_points(-3) == 0
    assert temperature_points(35) == 0


def test_pressure_points():
    assert pressure_points(1018) == 30
    assert pressure_points(1005) == 15
    assert pressure_points(1030) == 15
    assert pressure_points(990) == 0


def test_missing_value_gives_zero_points():
    assert wind_points(None) == 0
    assert temperature_points(None) == 0
    assert pressure_points(None) == 0


def test_category_boundaries():
    assert category_for(0) == "nepovoljni"
    assert category_for(39) == "nepovoljni"
    assert category_for(40) == "umjereni"
    assert category_for(69) == "umjereni"
    assert category_for(70) == "povoljni"
    assert category_for(100) == "povoljni"


def test_perfect_day():
    result = score_day(temp_c=15, wind_kmh=5, pressure_hpa=1018)
    assert result["score"] == 100
    assert result["category"] == "povoljni"
    assert result["recommendation"]


def test_bad_day():
    result = score_day(temp_c=-5, wind_kmh=40, pressure_hpa=990)
    assert result["score"] == 0
    assert result["category"] == "nepovoljni"


def test_score_days_uses_average_temperature():
    # prosek (4 + 16) / 2 = 10 °C, vetar 15 (20 poena), pritisak 1015 (30 poena)
    days = [{"temp_min_c": 4, "temp_max_c": 16, "wind_speed_max_kmh": 15, "pressure_hpa": 1015}]
    result = score_days(days)
    assert len(result) == 1
    assert result[0]["score"] == 80
