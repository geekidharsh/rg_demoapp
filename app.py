from flask import Flask, jsonify, request
import pandas as pd
import os
from datetime import datetime


app = Flask(__name__)

# basic client list client CSV
CLIENT_CSV = os.path.join("data", "main/client-list.csv")

# dummy s3 loc
BASE_DIR = "dummy_s3"

# dummy authorized_clients pool
authorized_clients = set()

client_df = pd.read_csv(CLIENT_CSV)
client_set = set(client_df['client_id'].astype(str))


@app.route('/api/v1/health', methods=['GET'])
def health():
    return jsonify({"status": "ok"})



@app.route('/api/v1/upload/authorize', methods=['POST'])
def upload_authorize():
    data = request.get_json()
    client_id = data.get("client_id") if data else None

    if not client_id:
        return jsonify({"error": "client_id is required"}), 400

    if client_id in client_set:
        # basic pool to track auth
        authorized_clients.add(client_id)
        
        return jsonify({
            "client_id": client_id,
            "authorized": True,
            "message": "Upload authorized",
            'presigned_url': 'dummy_s3/{}/raw/'.format(client_id)
        })
    else:
        return jsonify({
            "client_id": client_id,
            "authorized": False,
            "message": "No such client"
        }), 403
    

@app.route('/api/v1/upload/file', methods=['POST'])
def upload_file():
    client_id = request.form.get("client_id")
    file = request.files.get("file")
    if not client_id or client_id not in authorized_clients:
        return jsonify({'error': 'Missing client_id or client unauthorized'}), 400
    
    upload_dir = os.path.join(BASE_DIR, client_id, 'raw')
    os.makedirs(upload_dir, exist_ok = True)
    
    # basic upload, not accounting for dupes, filename validations etc
    timestamp = datetime.now().strftime("%Y%m%d_%H%M")
    filename, ext = os.path.splitext(file.filename)
    new_filename = f"{filename}_{timestamp}{ext}"
    
    file_path = os.path.join(upload_dir, new_filename)
    file.save(file_path)
    return jsonify({
            "client_id": client_id,
            "message": "File: {} uploaded successfully at {}".format(file.filename, timestamp),
            "status": 'success'

        })

if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
