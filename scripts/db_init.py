import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, "database", "greensentinel.db")

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS risk_assessment (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    location TEXT,
    latitude REAL,
    longitude REAL,
    risk_score REAL,
    risk_level TEXT,
    timestamp TEXT
);
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS integrity_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    file_name TEXT,
    hash TEXT,
    status TEXT,
    timestamp TEXT
)
""")

conn.commit()
conn.close()

print("✅ Database initialized")
