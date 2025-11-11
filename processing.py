import os
import pandas as pd
import sqlite3
from datetime import datetime
import sys
from validation import validate_row

# Paths
# get client_id from shell
if len(sys.argv) < 2:
    print("Usage: python file.py <client_id>")
    sys.exit(1)

print('Processing raw data for:', sys.argv[1])

CLIENT_ID = sys.argv[1]
BASE_DIR = f"dummy_s3/{CLIENT_ID}"
RAW_DIR = f"{BASE_DIR}/raw"
PROCESSED_DIR = f"{BASE_DIR}/processed"
REJECTED_DIR = f"{BASE_DIR}/rejected"
AUDIT_DIR = f"{BASE_DIR}/audit_log"
DB_PATH = f"{AUDIT_DIR}/processing_log.db"

os.makedirs(PROCESSED_DIR, exist_ok=True)
os.makedirs(REJECTED_DIR, exist_ok=True)
os.makedirs(AUDIT_DIR, exist_ok=True)

# --- Setup audit database ---
conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS processing_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id TEXT,
    processing_time TEXT,
    total_rows INTEGER,
    valid_rows INTEGER,
    rejected_rows INTEGER,
    source_path TEXT,
    processed_path TEXT,
    rejected_path TEXT
)
""")
conn.commit()


# --- Process incoming CSV files ---
for filename in os.listdir(RAW_DIR):
    if not filename.endswith(".csv"):
        continue

    file_path = os.path.join(RAW_DIR, filename)
    df = pd.read_csv(file_path)

    df['is_valid'] = df.apply(validate_row, axis=1)
    valid_rows = df[df['is_valid']].drop(columns='is_valid')
    rejected_rows = df[~df['is_valid']].drop(columns='is_valid')

    # file names
    processed_path = os.path.join(PROCESSED_DIR, f"{filename}_processed.csv")
    rejected_path = os.path.join(REJECTED_DIR, f"{filename}_rejected.csv")

    valid_rows.to_csv(processed_path, index=False)
    rejected_rows.to_csv(rejected_path, index=False)

    # processing time
    processing_time = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

    # --- Log audit info ---
    cur.execute("""
        INSERT INTO processing_log (
            client_id, processing_time,
            total_rows, valid_rows, rejected_rows,
            source_path, processed_path, rejected_path
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        CLIENT_ID,
        processing_time,
        len(df),
        len(valid_rows),
        len(rejected_rows),
        file_path,
        processed_path,
        rejected_path
    ))
    conn.commit()

conn.close()
print('Done')