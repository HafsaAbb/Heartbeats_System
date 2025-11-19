import machine
from neopixel import NeoPixel
import network
from umqtt.simple import MQTTClient
import requests
from wifi import connect, test_online
from time import sleep
from machine import Pin, I2C
import machine
from umqtt.simple import MQTTClient
import logging

log = logging.getLogger(__name__)
logging.basicConfig(level=logging.WARNING)

# Controle la led multicolore
pin = machine.Pin(8, machine.Pin.OUT)   # set GPIO8 to output to drive NeoPixels
np = NeoPixel(pin, 1)   # create NeoPixel driver 
np[0] = (0, 0, 16)  	    # set the pixel colors (RGB)
np.write()              # write data to all pixels

# Connexion au hotspot
connect('a2sMac', '123456789')
print("connected")

# Envoie un message au MQTT
server = "10.42.0.54"
c = MQTTClient("heartbeat", server)
c.connect()
print("serveur trouvé")
i2c = I2C(0, scl=7, sda=6)

print(i2c.scan())


#lire les données du capteur
#values=[]
while True:
    a = i2c.readfrom(80, 1)    
    a = int.from_bytes(a)
    print(a)
    #values.append(a)
    c.publish(b"heartbeat", str(a).encode())
    sleep(1)
c.disconnect()

# Test si on a accès à internet
response = requests.get("http://google.fr")
if response.status_code == 200:
    print("Success !")
    

