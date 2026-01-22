import hashlib
import os
import sqlite3
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(__file__))

FILE_PATH = os.path.join(BASE_DIR, "risk_output", "risk_results.csv")
SECURE_DIR = os.path.join(BASE_DIR, "secure_backup")
DB_PATH = os.path.join(BASE_DIR, "database", "greensentinel.db")
HASH_FILE = os.path.join(SECURE_DIR, "hash_store.txt")
LOG_FILE = os.path.join(SECURE_DIR, "integrity_log.txt")

os.makedirs(SECURE_DIR, exist_ok=True)

def get_hash(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()

current_hash = get_hash(FILE_PATH)

old_hash = ""
if os.path.exists(HASH_FILE):
    old_hash = open(HASH_FILE).read().strip()

if old_hash == "":
    status = "INITIAL HASH STORED"
elif old_hash == current_hash:
    status = "INTEGRITY VERIFIED"
else:
    status = "TAMPERING DETECTED"

open(HASH_FILE, "w").write(current_hash)

with open(LOG_FILE, "a") as log:
    log.write(f"{datetime.now()} | {status} | {current_hash}\n")

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

cur.execute("""
INSERT INTO integrity_logs (file_name, hash, status, timestamp)
VALUES (?, ?, ?, ?)
""", (
    "risk_results.csv",
    current_hash,
    status,
    str(datetime.now())
))

conn.commit()
conn.close()

print(f"🔐 {status}")
