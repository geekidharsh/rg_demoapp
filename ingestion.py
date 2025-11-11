"""
Note: in real world, this is more of a trigger based event job like AWS lambda, 
that listens to new file dropped in s3/client{}/raw
- captures audit for raw data ingestion - per client
"""

import os
import pandas as pd
import sqlite3
from datetime import datetime
import sys

# Paths
# get client_id from shell
if len(sys.argv) < 2:
    print("Usage: python file.py <client_id>")
    sys.exit(1)

print('Running ingestion lambda for:', sys.argv[1])
CLIENT_ID = sys.argv[1]

RAW_DIR = "dummy_s3/{}/raw".format(CLIENT_ID)
AUDIT_DB = "dummy_s3/{}/audit_log/ingestion_log.db".format(CLIENT_ID)
os.makedirs(os.path.dirname(AUDIT_DB), exist_ok=True)

# Setup SQLite
conn = sqlite3.connect(AUDIT_DB)
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS ingestion_audit (
    client_id TEXT,
    filename TEXT,
    ingestion_time TEXT,
    record_count INTEGER,
    checksum TEXT
)
""")

conn.commit()

def compute_checksum(file_path):
    dummy_checksum = '123456789'
    return dummy_checksum

def get_uploadtime_from_filename(filename):
    """
    pattern: name_YYYYMMDD_HHMM.csv
    """
    import re
    match = re.search(r"_(\d{8}_\d{4})", filename)
    if match:
        ts_str = match.group(1)
        dt = datetime.strptime(ts_str, "%Y%m%d_%H%M")
        return dt.isoformat()
     # fallback
    return datetime.now().isoformat()


# find raw files
for file_name in os.listdir(RAW_DIR):
    if file_name.endswith(".csv"):
        file_path = os.path.join(RAW_DIR, file_name)

        # Count records
        try:
            df = pd.read_csv(file_path)
            record_count = len(df)
        except Exception:
            record_count = None

        # Compute checksum
        checksum = compute_checksum(file_path)

        # Extract ingestion time from file
        ingestion_time = get_uploadtime_from_filename(file_name)

        # Insert into audit log
        cur.execute("""
            INSERT INTO ingestion_audit(client_id, filename, ingestion_time, record_count, checksum)
            VALUES (?, ?, ?, ?, ?)
        """, (CLIENT_ID, file_name, ingestion_time, record_count, checksum))
        conn.commit()

conn.close()
print('Done.')
