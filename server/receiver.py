import psycopg2
import paho.mqtt.client as mqtt
from datetime import datetime

# -----------------------------
# Configuration PostgreSQL
# -----------------------------
DB_CONFIG = {
    "dbname": "heartbeat_db",
    "user": "postgres",        # change selon ton setup
    "password": "MistralRag2025!",    # change selon ton setup
    "host": "localhost",       # si PostgreSQL est local
    "port": 5432
}

# -----------------------------
# Connexion à la base
# -----------------------------
conn = psycopg2.connect(**DB_CONFIG)
cursor = conn.cursor()

# -----------------------------
# Callback MQTT
# -----------------------------
def on_message(client, userdata, msg):
    try:
        bpm = int(msg.payload.decode())
        now = datetime.now()
        date_str = now.date()       # YYYY-MM-DD
        time_str = now.time()       # HH:MM:SS.microsec

        print(f"Battement reçu: {bpm} à {date_str} {time_str}")

        cursor.execute(
            "INSERT INTO heartbeat_records (bpm, date, time) VALUES (%s, %s, %s)",
            (bpm, date_str, time_str)
        )
        conn.commit()

    except Exception as e:
        print("Erreur insertion DB:", e)
        conn.rollback()

# -----------------------------
# Configuration MQTT
# -----------------------------
MQTT_BROKER = "172.20.10.3"  # ton broker MQTT
MQTT_TOPIC = "heartbeat"

client = mqtt.Client()

client.on_message = on_message

client.connect(MQTT_BROKER, 1883)
client.subscribe(MQTT_TOPIC)

print("Serveur Python MQTT → PostgreSQL actif...")
client.loop_forever()


