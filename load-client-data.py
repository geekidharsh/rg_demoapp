import os
import sqlite3
import pandas as pd
import sys

# Paths
# get client_id from shell
if len(sys.argv) < 2:
    print("Usage: python file.py <client_id>")
    sys.exit(1)

print('Loading processed data into warehouse for client:', sys.argv[1])
CLIENT_ID = sys.argv[1]
PROCESSED_DIR = f"dummy_s3/{CLIENT_ID}/processed"
WAREHOUSE_DIR = "warehouse"
ALL_CLIENTS_DB = os.path.join(WAREHOUSE_DIR, "all_clients.db")
os.makedirs(WAREHOUSE_DIR, exist_ok=True)

conn_wh = sqlite3.connect(ALL_CLIENTS_DB)
cur_wh = conn_wh.cursor()

cur_wh.execute("""
CREATE TABLE IF NOT EXISTS all_clients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id TEXT,
    member_id TEXT,
    first_name TEXT,
    last_name TEXT,
    dob TEXT,
    gender TEXT,
    phone TEXT,
    email TEXT,
    zip5 TEXT,
    plan_id TEXT
)
""")
conn_wh.commit()

for filename in os.listdir(PROCESSED_DIR):
    if not filename.endswith(".csv"):
        continue

    file_path = os.path.join(PROCESSED_DIR, filename)
    df = pd.read_csv(file_path)
    df['client_id'] = CLIENT_ID
    df = df[['client_id', 'member_id', 'first_name', 'last_name',
             'dob', 'gender', 'phone', 'email', 'zip5', 'plan_id']]
    df.to_sql('all_clients', conn_wh, if_exists='append', index=False)

conn_wh.commit()
conn_wh.close()
print(f"All processed data for client {CLIENT_ID} loaded into warehouse all_clients.db.")
