#!/bin/bash

CLIENT_ID=$1

# Pass it into Python script
python ingestion.py "$CLIENT_ID"
python processing.py "$CLIENT_ID"
python load-client-data.py "$CLIENT_ID"
python load-client-logs.py "$CLIENT_ID"