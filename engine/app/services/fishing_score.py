# Ocena povoljnosti dana za ribolov (0 do 100).
# Formula je objašnjena u docs/fishing_score.md.
# Ovde nema Redisa ni interneta, samo računanje, pa se lako testira
# i može da se pokrene u worker procesu (submit_task).

RECOMMENDATIONS = {
    "povoljni": "Dobri uslovi za pecanje, vredi krenuti.",
    "umjereni": "Prosečni uslovi, ulov je moguć uz malo strpljenja.",
    "nepovoljni": "Loši uslovi za pecanje, bolje odložiti izlazak.",
}


def wind_points(wind_kmh):
    """Vetar: najviše 40 poena. Što je slabiji, to bolje."""
    if wind_kmh is None:
        return 0
    if wind_kmh <= 10:
        return 40
    if wind_kmh <= 25:
        return 20
    return 0


def temperature_points(temp_c):
    """Temperatura: najviše 30 poena. Najbolje je umereno (10 do 22 °C)."""
    if temp_c is None:
        return 0
    if 10 <= temp_c <= 22:
        return 30
    if 5 <= temp_c <= 28:
        return 15
    return 0


def pressure_points(pressure_hpa):
    """Pritisak: najviše 30 poena. Najbolje je normalan (1010 do 1025 hPa)."""
    if pressure_hpa is None:
        return 0
    if 1010 <= pressure_hpa <= 1025:
        return 30
    if 1000 <= pressure_hpa <= 1035:
        return 15
    return 0


def category_for(score):
    """Kategorija po opsezima iz specifikacije."""
    if score >= 70:
        return "povoljni"
    if score >= 40:
        return "umjereni"
    return "nepovoljni"


def score_day(temp_c, wind_kmh, pressure_hpa):
    """Ocena, kategorija i preporuka za jedan dan."""
    score = wind_points(wind_kmh) + temperature_points(temp_c) + pressure_points(pressure_hpa)
    category = category_for(score)
    return {
        "score": score,
        "category": category,
        "recommendation": RECOMMENDATIONS[category],
    }


def score_days(days):
    """Ocenjuje svaki dan prognoze. Ova funkcija se šalje u worker proces.

    days je lista rečnika sa ključevima temp_min_c, temp_max_c,
    wind_speed_max_kmh i pressure_hpa (oblik iz docs-local/API.md).
    Za temperaturu dana uzima se prosek minimuma i maksimuma.
    """
    results = []
    for day in days:
        temp_c = None
        if day.get("temp_min_c") is not None and day.get("temp_max_c") is not None:
            temp_c = (day["temp_min_c"] + day["temp_max_c"]) / 2
        results.append(score_day(temp_c, day.get("wind_speed_max_kmh"), day.get("pressure_hpa")))
    return results
