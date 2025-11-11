# Demo Pipeline App

This demo simulates a lightweight end-to-end data ingestion and processing pipeline.
- Has a Flask-based API
- a mock S3 structure for file management, and 
- a SQLite-based warehouse for auditing and analytics

---

## Overview

### Flask API

**Run the server:**
```bash
python app.py
```

#### Endpoints

##### 1. Health Check  
**GET**  
`http://127.0.0.1:5000/api/v1/health`

Response:
```json
{"status": "ok"}
```

---

##### 2. Authorize Upload  
**POST**  
`http://127.0.0.1:5000/api/v1/upload/authorize`

**Sample Request:**
```json
{
  "client_id": "client3"
}
```

**Sample Response:**
```json
{
  "authorized": true,
  "client_id": "client3",
  "message": "Upload authorized",
  "presigned_url": "dummy_s3/client3/raw/"
}
```

---

#### 3. Upload File  
**POST**  
`http://127.0.0.1:5000/api/v1/upload/file`

**Form Data:**
- `client_id`
- `file`

**Sample Response:**
```json
{
  "client_id": "client3",
  "message": "File: dummy-data.csv uploaded successfully at 20251110_1233",
  "status": "success"
}
```

---

## Directory Structure

```
demo_app/
│
├── dummy_s3/
│   ├── client_id/
│   │   ├── raw/
│   │   ├── processed/
│   │   ├── rejected/
│   │   └── audit_log/
│   │       ├── ingestion_log.db
│   │       └── processing_log.db
│
└── warehouse/
    ├── all_clients.db
    └── all_logs.db
```

---

## Pipeline Workflow

### Step 1: Client Upload  
A client uploads a file through the API.  
The uploaded file is saved under:
```
dummy_s3/{client_id}/raw/
```

### Step 2: Manual Trigger  
Run the main pipeline:
```bash
bash run.sh
```

This script executes the following steps:
1. **ingestion.py** – Performs ingestion audit and validation  
2. **processing.py** – Transforms and audits raw files  
3. **load_*.py** – Loads client data and logs into the warehouse  

---

## Processing Flow

1. **Ingestion Phase**  
   - Triggered by a new file arrival in the `raw` folder  
   - Logs activity into `audit_log/ingestion_log.db`

2. **Processing Phase**  
   - Triggered after ingestion  
   - Applies validation and transformations  
   - Logs outcomes to `audit_log/processing_log.db`

3. **Warehouse Load**  
   - Consolidates client data and logs into SQLite files:
     - `warehouse/all_clients.db`
     - `warehouse/all_logs.db`

---

## Analytics

- Load SQLite databases using DB Browser for SQLite
- Run KPIs or metrics using provided queries in:
  ```
  kpi.sql
  ```


### AWS snippet for policy - dynamic provisioning: 

```
variable "bucket_name" {
  default = "dummy_s3"
}

Statement = [
      {
        Sid    = "ListObjectsForClient",
        Effect = "Allow",
        Action = ["s3:ListBucket"],
        Resource = "arn:aws:s3:::${var.bucket_name}",
        Condition = {
          StringLike = {
            "s3:prefix" = "${aws:username}/raw/*"
          }
        }
      },
      {
        Sid    = "AccessClientObjects",
        Effect = "Allow",
        Action = ["s3:PutObject"],
        Resource = "arn:aws:s3:::${var.bucket_name}/*"
      }
    ]
  ```

---

## Design decisions and assumptions
- Giving a multi tenant structure to get better isolation, security, trails in S3.
- On S3, least privilege putObject + use of presigned url to provide isolation.
- The scope of this app can be very wide but to keep things simple: 
  - pipeline trigger is manual
  - trigger checks in raw folder - ideally should upload only the newest file
  - use of sql and manually working with .db files

- For processing the dummy data - assumptions:
    - Receive data from client as is, no schema validation during ingestion
    - Schema validation during processing
        - rejection criteria (like SLA)
            a member can have: 
                - no last name, or no first name - but must have one. 
                - no phone number
                - must have email id
                - must have an address aka zipcode
                - must have dob
        - if a row fails this, reject it and log it to rejected rows.


## Limitations
- Sample api upload has limited features - probably an overhead for this project's scope. It does however only aim to 'show' at the presigned url as a preferred option I would chose in real world. 
- Using manual run_pipeline.sh for the demo app - in real world, this is usually event driven
- Save files per client - for scale, this can be partitioned by client + date
- Providing aws snippet for the main piece of the policy, limited terraform experience. 


