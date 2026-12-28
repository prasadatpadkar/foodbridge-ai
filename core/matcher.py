"""Ranks NGOs for a donation. All organisations here are FICTIONAL sample data."""
from datetime import timedelta
from math import asin, cos, radians, sin, sqrt

AREAS = {  # approximate Bengaluru locality coordinates
    "Koramangala": (12.9352, 77.6245), "Indiranagar": (12.9784, 77.6408),
    "Jayanagar": (12.9250, 77.5938), "Whitefield": (12.9698, 77.7500),
    "Malleshwaram": (13.0031, 77.5643), "HSR Layout": (12.9116, 77.6474),
    "Electronic City": (12.8399, 77.6770), "Yelahanka": (13.1007, 77.5963),
}

NGOS = [
    {"name": "Annapoorna Shelter (sample)", "area": "Koramangala", "capacity": 60, "accepts": {"veg"}},
    {"name": "Hope Kitchen (sample)", "area": "HSR Layout", "capacity": 150, "accepts": {"veg", "non-veg"}},
    {"name": "Little Steps Home (sample)", "area": "Jayanagar", "capacity": 45, "accepts": {"veg"}},
    {"name": "City Night Shelter (sample)", "area": "Indiranagar", "capacity": 100, "accepts": {"veg", "non-veg"}},
    {"name": "Seva Trust (sample)", "area": "Malleshwaram", "capacity": 200, "accepts": {"veg"}},
    {"name": "East Side Food Bank (sample)", "area": "Whitefield", "capacity": 300, "accepts": {"veg", "non-veg"}},
]

SPEED_KMPH = 18
HANDLING_MIN = 30


def distance_km(a, b):
    (la1, lo1), (la2, lo2) = [(radians(x), radians(y)) for x, y in (a, b)]
    h = sin((la2 - la1) / 2) ** 2 + cos(la1) * cos(la2) * sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371 * asin(sqrt(h))


def meals_equivalent(quantity, unit):
    return int(round(quantity / 0.4)) if unit == "kg" else int(quantity)


def rank(donation, now, until, limit=3):
    """Drop NGOs that cannot accept or cannot arrive in time, then score 0-100."""
    meals = meals_equivalent(donation["quantity"], donation["unit"])
    results = []
    for ngo in NGOS:
        if donation["diet"] not in ngo["accepts"]:
            continue
        km = distance_km(AREAS[donation["area"]], AREAS[ngo["area"]])
        eta = HANDLING_MIN + km / SPEED_KMPH * 60
        if now + timedelta(minutes=eta) > until:
            continue
        nearness = max(0, 1 - km / 25)
        fit = min(ngo["capacity"], meals) / max(ngo["capacity"], meals, 1)
        coverage = min(1, ngo["capacity"] / max(meals, 1))
        score = round(100 * (0.5 * nearness + 0.3 * coverage + 0.2 * fit))
        results.append({**ngo, "km": round(km, 1), "eta": int(round(eta)), "score": score})
    return sorted(results, key=lambda r: -r["score"])[:limit]
