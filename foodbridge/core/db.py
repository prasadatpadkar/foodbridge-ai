import sqlite3

SCHEMA = """CREATE TABLE IF NOT EXISTS donations(
 id INTEGER PRIMARY KEY, donor TEXT, food TEXT, quantity REAL, unit TEXT, diet TEXT,
 category TEXT, storage TEXT, area TEXT, prepared_at TEXT, safe_until TEXT,
 status TEXT DEFAULT 'Available', ngo TEXT)"""


def connect(path):
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    con.execute(SCHEMA)
    return con
