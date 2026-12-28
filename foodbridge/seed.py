"""Load SAMPLE donations so the dashboard is not empty. Run once: python seed.py"""
import sys
from datetime import datetime, timedelta

from core import db, safety

SAMPLES = [
    ("Campus Mess (demo)", "veg pulao", 60, "meals", "veg", "cooked", "hot", "Koramangala", "Collected", "Annapoorna Shelter (sample)"),
    ("Wedding Hall (demo)", "chicken biryani", 120, "meals", "non-veg", "cooked", "hot", "Indiranagar", "Collected", "City Night Shelter (sample)"),
    ("Grocery Store (demo)", "sealed biscuit packets", 80, "packets", "veg", "packaged", "room", "Jayanagar", "Collected", "Little Steps Home (sample)"),
    ("Vegetable Vendor (demo)", "mixed vegetables", 24, "kg", "veg", "raw", "room", "HSR Layout", "Claimed", "Hope Kitchen (sample)"),
    ("Office Cafeteria (demo)", "chapati and dal", 35, "meals", "veg", "cooked", "fridge", "Whitefield", "Available", None),
]


def seed(path="foodbridge.db"):
    con = db.connect(path)
    if con.execute("SELECT COUNT(*) FROM donations").fetchone()[0]:
        print("Database already has data; nothing added.")
        return
    prepared = datetime.now() - timedelta(minutes=20)
    for donor, food, q, unit, diet, cat, storage, area, status, ngo in SAMPLES:
        con.execute("INSERT INTO donations(donor,food,quantity,unit,diet,category,storage,area,prepared_at,safe_until,status,ngo)"
                    " VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                    (donor, food, q, unit, diet, cat, storage, area, prepared.isoformat(),
                     safety.safe_until(cat, storage, prepared).isoformat(), status, ngo))
    con.commit()
    print("Sample data added.")


if __name__ == "__main__":
    seed(*sys.argv[1:])
