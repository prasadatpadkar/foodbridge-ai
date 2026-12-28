"""Rule-based text understanding: turns one sentence into donation fields."""
import re

from .matcher import AREAS

UNITS = {"plate": "meals", "meal": "meals", "serving": "meals", "portion": "meals",
         "kg": "kg", "kilo": "kg", "packet": "packets", "box": "packets"}
NUMBER_WORDS = {"ten": 10, "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "hundred": 100}
NON_VEG = r"\b(non[- ]?veg\w*|chicken|mutton|fish|egg|eggs|meat|prawn\w*)\b"


def parse(text):
    t = text.lower()
    out = {"quantity": "", "unit": "meals", "food": "", "diet": "veg",
           "category": "cooked", "storage": "room", "hours_ago": 0.0, "area": ""}

    qty = re.search(r"(\d+)\s*(plate|meal|serving|portion|kg|kilo|packet|box)(?:e?s)?\b(?:\s+of)?", t)
    if qty:
        out["quantity"], out["unit"] = int(qty.group(1)), UNITS[qty.group(2)]
        rest = t[qty.end():]
        food = re.split(r",|\.|;|\b(?:cooked|made|prepared|kept|stored|at|in|from|near|left)\b", rest)[0]
        out["food"] = food.strip()
    else:
        word = re.search(r"\b(%s)\b" % "|".join(NUMBER_WORDS), t)
        if word:
            out["quantity"] = NUMBER_WORDS[word.group(1)]

    if re.search(NON_VEG, t):
        out["diet"] = "non-veg"
    if re.search(r"\b(packaged|sealed|biscuit\w*|packet\w*)\b", t):
        out["category"] = "packaged"
    elif re.search(r"\b(raw|uncooked|vegetables|fruits?)\b", t):
        out["category"] = "raw"
    if re.search(r"\b(fridge|refrigerat\w+|chilled)\b", t):
        out["storage"] = "fridge"
    elif re.search(r"\b(hot[- ]?case|kept hot|warmer)\b", t):
        out["storage"] = "hot"

    hrs = re.search(r"(\d+(?:\.\d+)?)\s*(?:hours?|hrs?)\s*ago", t)
    mins = re.search(r"(\d+)\s*(?:minutes?|mins?)\s*ago", t)
    if hrs:
        out["hours_ago"] = float(hrs.group(1))
    elif mins:
        out["hours_ago"] = round(int(mins.group(1)) / 60, 2)

    for area in AREAS:
        if area.lower() in t:
            out["area"] = area
    return out
