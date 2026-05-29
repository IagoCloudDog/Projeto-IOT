# boot.py - Configuracao inicial do ESP32
# Automacao Residencial IoT
# Autor: Iago Lucas

import network
import time

def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        print("Conectando ao WiFi...")
        wlan.connect("Wokwi-GUEST", "")
        timeout = 10
        while not wlan.isconnected() and timeout > 0:
            time.sleep(1)
            timeout -= 1
    if wlan.isconnected():
        print("WiFi conectado!")
        print("IP:", wlan.ifconfig()[0])
    else:
        print("Falha na conexao WiFi")
    return wlan

wlan = connect_wifi()
