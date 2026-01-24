from flask import Flask, jsonify, render_template
import psycopg2
from datetime import datetime

app = Flask(__name__)

# Configuration PostgreSQL
DB_CONFIG = {
    'host': 'localhost',
    'dbname': 'heartbeat_db',
    'user': 'postgres', 
    'password': 'MistralRag2025!'     
}

SEUIL_HAUT = 120
SEUIL_BAS = 50

@app.route('/data')
def get_data():
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()
    
    # ✅ Récupérer les 50 dernières valeurs
    cur.execute("SELECT bpm, date, time FROM heartbeat_records ORDER BY id DESC LIMIT 50")
    rows = cur.fetchall()
    conn.close()

    # ✅ Transformer en format compatible Chart.js
    data = []
    for r in reversed(rows):  # Inverser pour avoir l'ordre chronologique
        bpm = r[0]
        date_str = r[1]  # '2025-01-17'
        time_str = r[2]  # '14:30:25'
        
        # Créer un timestamp ISO 8601 pour Chart.js
        datetime_obj = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M:%S.%f")

        timestamp = datetime_obj.isoformat()  # '2025-01-17T14:30:25'
        
        data.append({
            "bpm": bpm,
            "datetime": timestamp
        })

    # Calcul statistiques
    bpm_values = [r['bpm'] for r in data] if data else []
    stats = {
        "max": max(bpm_values) if bpm_values else 0,
        "min": min(bpm_values) if bpm_values else 0,
        "avg": round(sum(bpm_values)/len(bpm_values), 1) if bpm_values else 0,
        "seuil_haut": SEUIL_HAUT,
        "seuil_bas": SEUIL_BAS
    }

    print(f"📊 Envoi de {len(data)} points - Stats: {stats}")  # Debug

    return jsonify({"data": data, "stats": stats})

@app.route('/')
def index():
    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')  # ✅ Accessible depuis le réseau local