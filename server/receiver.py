import os
import psycopg2
import paho.mqtt.client as mqtt
from datetime import datetime
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

# ----------------------------- 
# Configuration PostgreSQL
# ----------------------------- 
DB_CONFIG = {
    "dbname": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "host": os.getenv("DB_HOST"),
    "port": int(os.getenv("DB_PORT", 5432))
}

# ----------------------------- 
# Configuration MQTT
# ----------------------------- 
MQTT_BROKER = os.getenv("MQTT_BROKER")
MQTT_PORT = int(os.getenv("MQTT_PORT", 1883))
MQTT_TOPIC = os.getenv("MQTT_TOPIC")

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
        date_str = now.date()  # YYYY-MM-DD
        time_str = now.time()  # HH:MM:SS.microsec
        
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
# Configuration client MQTT
# ----------------------------- 
client = mqtt.Client()
client.on_message = on_message
client.connect(MQTT_BROKER, MQTT_PORT)
client.subscribe(MQTT_TOPIC)

print("Serveur Python MQTT → PostgreSQL actif...")
client.loop_forever()