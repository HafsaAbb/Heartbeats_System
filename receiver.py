#!/usr/bin/env python3
"""
Script pour afficher les données du capteur cardiaque Grove
Reçoit les messages MQTT et les affiche en temps réel
"""

import paho.mqtt.client as mqtt
from datetime import datetime
import sys

# ========================================
# CONFIGURATION
# ========================================
MQTT_BROKER = "localhost"  # ou "127.0.0.1"
MQTT_PORT = 1883
MQTT_TOPIC = "heartbeat"

# ========================================
# Callbacks MQTT
# ========================================
def on_connect(client, userdata, flags, rc):
    """Appelé quand la connexion au broker est établie"""
    if rc == 0:
        print("✓ Connecté au broker MQTT")
        print(f"✓ Abonnement au topic: {MQTT_TOPIC}")
        print("-" * 60)
        print("En attente des données du capteur...")
        print("-" * 60)
        client.subscribe(MQTT_TOPIC)
    else:
        print(f"✗ Échec de connexion, code: {rc}")
        sys.exit(1)

def on_message(client, userdata, msg):
    """Appelé quand un message est reçu"""
    try:
        valeur = int(msg.payload.decode())
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Affichage formaté
        print(f"[{timestamp}] 💓 Battement cardiaque: {valeur:3d} BPM")
        
        # Indicateur visuel selon la valeur
        if valeur < 60:
            print("           ⚠️  Valeur basse")
        elif valeur > 100:
            print("           ⚠️  Valeur élevée")
            
    except ValueError:
        print(f"[ERREUR] Données invalides: {msg.payload}")

def on_disconnect(client, userdata, rc):
    """Appelé lors de la déconnexion"""
    if rc != 0:
        print(f"\n⚠️  Déconnexion inattendue (code: {rc})")

# ========================================
# Programme principal
# ========================================
def main():
    print("=" * 60)
    print("    RÉCEPTEUR DE DONNÉES - CAPTEUR CARDIAQUE GROVE")
    print("=" * 60)
    print()
    
    # Création du client MQTT
    client = mqtt.Client(client_id="pc_receiver")
    client.on_connect = on_connect
    client.on_message = on_message
    client.on_disconnect = on_disconnect
    
    try:
        # Connexion au broker
        print(f"Connexion au broker MQTT sur {MQTT_BROKER}:{MQTT_PORT}...")
        client.connect(MQTT_BROKER, MQTT_PORT, 60)
        
        # Boucle d'écoute
        print("\nAppuyez sur Ctrl+C pour arrêter\n")
        client.loop_forever()
        
    except ConnectionRefusedError:
        print("\n✗ ERREUR: Impossible de se connecter au broker MQTT")
        print("  → Vérifiez que Mosquitto est bien démarré")
        print("  → Windows: net start mosquitto")
        print("  → Mac: brew services start mosquitto")
        print("  → Linux: sudo systemctl start mosquitto")
        sys.exit(1)
        
    except KeyboardInterrupt:
        print("\n\n" + "=" * 60)
        print("Arrêt du programme...")
        client.disconnect()
        print("✓ Déconnexion propre effectuée")
        print("=" * 60)

if __name__ == "__main__":
    main()