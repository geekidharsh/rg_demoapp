import os
import sqlite3

import sys

# Paths
# get client_id from shell
if len(sys.argv) < 2:
    print("Usage: python file.py <client_id>")
    sys.exit(1)

print('Loading all logs into warehouse client:', sys.argv[1])

CLIENT_ID = sys.argv[1]

AUDIT_DB = f"dummy_s3/{CLIENT_ID}/audit_log/processing_log.db"

WAREHOUSE_DIR = "warehouse"
ALL_LOGS_DB = os.path.join(WAREHOUSE_DIR, "all_logs.db")
os.makedirs(WAREHOUSE_DIR, exist_ok=True)

conn_wh = sqlite3.connect(ALL_LOGS_DB)
cur_wh = conn_wh.cursor()

cur_wh.execute("""
CREATE TABLE IF NOT EXISTS all_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    processing_time TEXT,
    client_id TEXT,
    total_rows INTEGER,
    valid_rows INTEGER,
    rejected_rows INTEGER
)
""")
conn_wh.commit()

if os.path.exists(AUDIT_DB):
    conn_client = sqlite3.connect(AUDIT_DB)
    cur_client = conn_client.cursor()

    cur_client.execute("""
        SELECT processing_time, client_id, total_rows, valid_rows, rejected_rows
        FROM processing_log
    """)
    rows = cur_client.fetchall()

    cur_wh.executemany("""
        INSERT INTO all_logs (processing_time, client_id, total_rows, valid_rows, rejected_rows)
        VALUES (?, ?, ?, ?, ?)
    """, rows)
    conn_wh.commit()
    conn_client.close()
    print(f"Client {CLIENT_ID} logs pushed to all_logs.db.")
else:
    print(f"No audit DB found for client {CLIENT_ID}")

conn_wh.close()
