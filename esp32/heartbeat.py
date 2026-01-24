'''
Scripts de publicatio de données cardiques via MQTT
'''
import machine
from neopixel import NeoPixel
from umqtt.simple import MQTTClient
from wifi import connect
from time import sleep
from machine import Pin, I2C

print("=== Démarrage du système de détection cardiaque ===")

# Configuration de la LED RGB NeoPixel
pin = machine.Pin(8, machine.Pin.OUT)
np = NeoPixel(pin, 1)
# Allume la LED rouge pour signaler le démarrage
np[0] = (16, 0, 0)
np.write()
sleep(3)

# ========================================
# Configurations : Wifi, IP du broker MQTT, topic, adresse du grove 
# ========================================
WIFI_SSID = "A2s-13"     
WIFI_PASSWORD = "123456789"
MQTT_SERVER = "172.20.10.4"
MQTT_TOPIC = "heartbeat"
CAPTEUR_ADRESSE_I2C = 80

# ========================================
# Connexion WiFi
# ========================================
print(f"Connexion au WiFi '{WIFI_SSID}'...")
np[0] = (16, 8, 0)  # LED Orange = Connexion WiFi en cours
np.write()
sleep(3)
try:
    connect(WIFI_SSID, WIFI_PASSWORD)
    print(" WiFi connecté avec succès")
except Exception as e:
    print(f"Erreur WiFi: {e}")
    np[0] = (16, 0, 0)  # Rouge = Erreur de connexion wifi
    np.write()
    raise

# ========================================
# Connexion MQTT
# ========================================
print(f"Connexion au broker MQTT {MQTT_SERVER}...")
np[0] = (16, 16, 0)  # LED Jaune = Connexion MQTT en cours# bleue (0,0,16)
np.write()
sleep(3)
try:
    print(" test connecté avec succès")

    client = MQTTClient("esp32_heartbeat", MQTT_SERVER)
    client.connect()
    print(" MQTT connecté avec succès")
except Exception as e:
    print(f" Erreur MQTT: {e}")
    np[0] = (16, 0, 0)  # Rouge = Erreur de conexxion MQTT
    np.write()
    raise

# ========================================
# Initialisation du capteur I2C
# ========================================
print("Initialisation du capteur Grove...")
i2c = I2C(0, scl=Pin(7), sda=Pin(6))
capteur= i2c.scan()
print(f"Capteurs I2C détectés: {capteur}")

#Vérification de détection de capteur
if CAPTEUR_ADRESSE_I2C not in capteur:
    print(f" Capteur {CAPTEUR_ADRESSE_I2C} non détecté!")
else:
    print(f" Capteur Grove détecté à l'adresse {CAPTEUR_ADRESSE_I2C}")
# LED Verte = Tout fonctionne bien
#np[0] = (0, 16, 0)
#np.write()


# ========================================
# Lecture des données captées par Grove
# ========================================
print("\n=== Début de la lecture des battements cardiaques ===")
compteur = 0

try:
    while True:
        try:
            # Lecture de 1 octet depuis le capteur
            data = i2c.readfrom(CAPTEUR_ADRESSE_I2C, 1)
            valeur = int(data[0])
            #valeur = int.from_bytes(data, 'big')
            
            compteur += 1
            print(f"[{compteur}] Battement cardiaque: {valeur}")
            
            # Envoi vers MQTT
            client.publish(MQTT_TOPIC.encode(), str(valeur).encode())
            
            # LED verte clignotante si lecture OK
            if compteur % 2 == 0:
                couleur = (0, 16, 0)  # Vert
            else:
                couleur = (0, 8, 0)   # Vert faible
            np.write()
            
            #sleep(1)  # Lecture toutes les secondes
            
        #gestion des erreurs specifiques à la lecture du capteur    
        except OSError as e:
            print(f"Erreur de lecture I2C: {e}")
            couleur = (0, 0, 16)  # Si le capteur ne répond pas LED bleue = Avertissement
            #np.write()
            #sleep(1) # Reprendre la lecture apres une seconde sans planter le programme
        
        # Mettre à jour la LED une seule fois par boucle
        np[0] = couleur
        np.write()
        sleep(1)
        
# capture l'interruption du programme par l'user            
except KeyboardInterrupt:
    print("\n\n=== Arrêt du programme ===")
    np[0] = (0, 0, 0)  # Éteindre la LED
    np.write()
    client.disconnect() # déconnecter le clinet MQTT
    print("Déconnexion propre effectuée")
