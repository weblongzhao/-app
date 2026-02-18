from flask import Flask, render_template, request, jsonify, send_from_directory
import os
import json
import datetime
import uuid
from werkzeug.utils import secure_filename

app = Flask(__name__)

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

DATA_FILE = 'records.json'

def load_records():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_records(records):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(records, f, ensure_ascii=False, indent=2)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/records', methods=['GET'])
def get_records():
    records = load_records()
    return jsonify(records)

@app.route('/api/records', methods=['POST'])
def add_record():
    data = request.get_json()
    
    record = {
        'id': str(uuid.uuid4()),
        'type': data['type'],
        'time': data['time'],
        'createdAt': datetime.datetime.now().isoformat()
    }
    
    if data['type'] == 'feed':
        record['feedType'] = data.get('feedType', '母乳')
        record['amount'] = data.get('amount', 0)
        record['notes'] = data.get('notes', '')
    elif data['type'] == 'poop':
        record['color'] = data.get('color', '黄色')
        record['consistency'] = data.get('consistency', '正常')
        record['notes'] = data.get('notes', '')
    elif data['type'] == 'vitamin':
        record['vitaminType'] = data.get('vitaminType', '维生素D')
        record['dosage'] = data.get('dosage', '1滴')
        record['notes'] = data.get('notes', '')
    
    if 'photo' in data and data['photo']:
        record['photo'] = data['photo']
    
    records = load_records()
    records.append(record)
    save_records(records)
    
    return jsonify(record)

@app.route('/api/records/<record_id>', methods=['DELETE'])
def delete_record(record_id):
    records = load_records()
    records = [r for r in records if r['id'] != record_id]
    save_records(records)
    return jsonify({'success': True})

@app.route('/api/upload', methods=['POST'])
def upload_photo():
    if 'photo' not in request.files:
        return jsonify({'error': 'No photo provided'}), 400
    
    file = request.files['photo']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    ext = os.path.splitext(file.filename)[1]
    filename = f"{uuid.uuid4()}{ext}"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)
    
    return jsonify({'filename': filename})

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/api/stats', methods=['GET'])
def get_stats():
    records = load_records()
    
    feed_count = sum(1 for r in records if r['type'] == 'feed')
    poop_count = sum(1 for r in records if r['type'] == 'poop')
    vitamin_count = sum(1 for r in records if r['type'] == 'vitamin')
    
    return jsonify({
        'feedCount': feed_count,
        'poopCount': poop_count,
        'vitaminCount': vitamin_count,
        'totalRecords': len(records)
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)