"""Conservative, rule-based 'collect before' time.

WHO's Five Keys to Safer Food: do not leave cooked food at room temperature for
more than 2 hours. The other windows are prototype assumptions, not food-safety
certification: the receiver must always inspect the food.
"""
from datetime import timedelta

WINDOW_HOURS = {
    ("cooked", "room"): 2,
    ("cooked", "hot"): 4,       # held above 60 C (assumption)
    ("cooked", "fridge"): 24,   # held below 5 C (assumption)
    ("raw", "room"): 12,
    ("raw", "fridge"): 48,
    ("packaged", "room"): 72,
    ("packaged", "fridge"): 72,
}


def safe_until(category, storage, prepared_at):
    hours = WINDOW_HOURS.get((category, storage), 2)
    return prepared_at + timedelta(hours=hours)
