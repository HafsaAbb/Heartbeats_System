#Lecture des données du capteur I2C:
#------------------
#Initialiser le bus I2C sur l'ESP32
from machine import Pin, SoftI2C

i2c = SoftI2C(scl=Pin(7), sda=Pin(6), freq=100000)

#Scanne du bus pour détecter l'adresse du capteur device[0]
devices = i2c.scan() #liste les adresses i2C détectées en hexadecimal
print("Périphériques I2C détectés:", [hex(d) for d in devices])


#Lire l'adresse en 4 bytes
i2c.readfrom(adress_trouvee_avec_scan, 4) #le cap renvoi un tableau de bytes a convertir en BPM

#Envoyer de commandes depuis ESP32 vers capteur
#Lire le BPM
#envoyer au MQTT
