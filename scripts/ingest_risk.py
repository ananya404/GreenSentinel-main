import sqlite3
import pandas as pd
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
CSV_PATH = os.path.join(BASE_DIR, "risk_output", "risk_results.csv")
DB_PATH = os.path.join(BASE_DIR, "database", "greensentinel.db")

# Load CSV
df = pd.read_csv(CSV_PATH)

# Normalize column names (THIS FIXES EVERYTHING)
df.columns = df.columns.str.strip().str.replace(" ", "_")

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

for _, row in df.iterrows():
    cur.execute("""
        INSERT INTO risk_assessment
        (location, risk_score, risk_level, timestamp)
        VALUES (?, ?, ?, ?)
    """, (
        row["Location"],
        row["Risk_Score"],
        row["Risk_Level"],
        str(datetime.now())
    ))

conn.commit()
conn.close()

print("📊 Risk data inserted into database successfully")
