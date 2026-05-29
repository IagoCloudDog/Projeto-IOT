# main.py - Sistema de Automacao Residencial IoT
# ESP32 + MicroPython + MQTT + Serial
# Comunicacao bidirecional: MQTT + Serial (Flask)

import time
import json
import machine
import dht
import network
import sys
import select
from machine import Pin, PWM, ADC, I2C

try:
    import ssd1306
    OLED_OK = True
except:
    OLED_OK = False

# ============================================================
# CONFIGURACAO DE PINOS
# ============================================================
# Sensores
dht_sensor = dht.DHT22(Pin(4))
ldr_sensor = ADC(Pin(34))
ldr_sensor.atten(ADC.ATTN_11DB)
pir_sensor = Pin(27, Pin.IN)
gas_sensor = ADC(Pin(35))
gas_sensor.atten(ADC.ATTN_11DB)

# Atuadores
led_sala = Pin(16, Pin.OUT)
led_quarto = Pin(18, Pin.OUT)
servo = PWM(Pin(19), freq=50, duty=77)
buzzer = PWM(Pin(23), freq=1000, duty=0)

# OLED
oled = None
if OLED_OK:
    try:
        i2c = I2C(0, scl=Pin(22), sda=Pin(21))
        oled = ssd1306.SSD1306_I2C(128, 64, i2c)
    except:
        pass

# ============================================================
# ESTADO DO SISTEMA
# ============================================================
estado = {
    "temperatura": 0.0,
    "umidade": 0.0,
    "luminosidade": 0,
    "presenca": 0,
    "gas": 0,
    "led_sala": 0,
    "led_quarto": 0,
    "servo": 0,
    "buzzer": 0,
    "alerta": "Nenhum"
}

# ============================================================
# FUNCOES ATUADORES
# ============================================================
def set_led_sala(valor):
    estado["led_sala"] = valor
    led_sala.value(1 if valor else 0)

def set_led_quarto(valor):
    estado["led_quarto"] = valor
    led_quarto.value(1 if valor else 0)

def set_servo_angle(angle):
    estado["servo"] = angle
    duty = int(26 + (angle / 180) * 102)
    servo.duty(duty)

def set_buzzer_on(valor):
    estado["buzzer"] = valor
    buzzer.duty(512 if valor else 0)

# ============================================================
# LEITURA DE SENSORES
# ============================================================
def ler_sensores():
    try:
        dht_sensor.measure()
        estado["temperatura"] = dht_sensor.temperature()
        estado["umidade"] = dht_sensor.humidity()
    except:
        pass

    estado["luminosidade"] = int((ldr_sensor.read() / 4095) * 100)
    estado["presenca"] = pir_sensor.value()
    estado["gas"] = int((gas_sensor.read() / 4095) * 100)

    # Alertas
    if estado["gas"] > 60:
        estado["alerta"] = "Vazamento de Gas!"
        set_buzzer_on(1)
    elif estado["presenca"] == 1:
        estado["alerta"] = "Movimento Detectado!"
    else:
        estado["alerta"] = "Nenhum"
        if estado["buzzer"] and estado["gas"] <= 60:
            set_buzzer_on(0)

# ============================================================
# OLED
# ============================================================
def atualizar_oled():
    if oled is None:
        return
    oled.fill(0)
    oled.text("=CASA SMART=", 15, 0)
    oled.text("T:{:.1f}C U:{:.0f}%".format(estado["temperatura"], estado["umidade"]), 0, 12)
    oled.text("Luz:{}% Gas:{}%".format(estado["luminosidade"], estado["gas"]), 0, 24)
    oled.text("Mov:{}".format("SIM" if estado["presenca"] else "NAO"), 0, 36)
    oled.text("Sala:{} Qt:{}".format("ON" if estado["led_sala"] else "OFF", "ON" if estado["led_quarto"] else "OFF"), 0, 48)
    if estado["alerta"] != "Nenhum":
        oled.text("!ALERTA!", 30, 56)
    else:
        oled.text("Portao:{}g".format(estado["servo"]), 0, 56)
    oled.show()

# ============================================================
# MQTT
# ============================================================
mqtt_client = None

def mqtt_callback(topic, msg):
    topic = topic.decode()
    msg = msg.decode()
    if "led_sala" in topic:
        set_led_sala(1 if msg in ["1", "ON", "on"] else 0)
    elif "led_quarto" in topic:
        set_led_quarto(1 if msg in ["1", "ON", "on"] else 0)
    elif "servo" in topic:
        try:
            set_servo_angle(int(msg))
        except:
            pass
    elif "buzzer" in topic:
        set_buzzer_on(1 if msg in ["1", "ON", "on"] else 0)
    print("MQTT CMD: {} = {}".format(topic, msg))

def conectar_mqtt():
    global mqtt_client
    try:
        from umqtt.simple import MQTTClient
        mqtt_client = MQTTClient("esp32_iago_001", "broker.hivemq.com", port=1883)
        mqtt_client.set_callback(mqtt_callback)
        mqtt_client.connect()
        mqtt_client.subscribe("casa/iago/cmd/#")
        print("Conectado ao HiveMQ e inscrito em comandos!")
        return True
    except Exception as e:
        print("MQTT erro:", e)
        return False

def publicar_mqtt():
    if mqtt_client:
        try:
            dados = json.dumps(estado)
            mqtt_client.publish("casa/iago/sensores", dados)
        except:
            pass

# ============================================================
# COMANDOS SERIAL (para o Flask)
# ============================================================
def processar_comando_serial(cmd):
    """Processa comandos recebidos via serial do Flask"""
    cmd = cmd.strip().upper()

    if cmd == "STATUS":
        # Retorna JSON com todos os dados
        print("DATA:" + json.dumps(estado))
    elif cmd == "SALA_ON":
        set_led_sala(1)
        print("OK:SALA_ON")
    elif cmd == "SALA_OFF":
        set_led_sala(0)
        print("OK:SALA_OFF")
    elif cmd == "QUARTO_ON":
        set_led_quarto(1)
        print("OK:QUARTO_ON")
    elif cmd == "QUARTO_OFF":
        set_led_quarto(0)
        print("OK:QUARTO_OFF")
    elif cmd == "BUZZER_ON":
        set_buzzer_on(1)
        print("OK:BUZZER_ON")
    elif cmd == "BUZZER_OFF":
        set_buzzer_on(0)
        print("OK:BUZZER_OFF")
    elif cmd.startswith("SERVO_"):
        try:
            angle = int(cmd.split("_")[1])
            set_servo_angle(angle)
            print("OK:SERVO_{}".format(angle))
        except:
            print("ERR:SERVO")
    elif cmd == "PING":
        print("PONG")
    else:
        print("ERR:CMD_DESCONHECIDO")

# ============================================================
# SETUP INICIAL
# ============================================================
print("Performing initial setup")
print("Configurando sensores e atuadores...")

# WiFi
print("Conectando WiFi...")
wlan = network.WLAN(network.STA_IF)
wlan.active(True)
if not wlan.isconnected():
    wlan.connect("Wokwi-GUEST", "")
    for i in range(15):
        if wlan.isconnected():
            break
        time.sleep(1)

if wlan.isconnected():
    print("Conectado ao Wi-Fi! IP:", wlan.ifconfig()[0])
else:
    print("WiFi FALHOU")

# MQTT
conectar_mqtt()

# OLED inicial
atualizar_oled()

print("\nESP32 pronto para receber comandos pela serial.")
print("Sistema rodando...\n")

# ============================================================
# LOOP PRINCIPAL
# ============================================================
ultimo_sensor = 0
ultimo_mqtt = 0
ultimo_oled = 0
buffer_serial = ""

while True:
    agora = time.ticks_ms()

    # Verifica MQTT
    if mqtt_client:
        try:
            mqtt_client.check_msg()
        except:
            pass

    # Le sensores a cada 2 segundos
    if time.ticks_diff(agora, ultimo_sensor) > 2000:
        ler_sensores()
        ultimo_sensor = agora

    # Publica MQTT a cada 5 segundos
    if time.ticks_diff(agora, ultimo_mqtt) > 5000:
        publicar_mqtt()
        ultimo_mqtt = agora

    # Atualiza OLED a cada 3 segundos
    if time.ticks_diff(agora, ultimo_oled) > 3000:
        atualizar_oled()
        ultimo_oled = agora

    # Verifica comandos serial (do Flask)
    if sys.stdin in select.select([sys.stdin], [], [], 0)[0]:
        char = sys.stdin.read(1)
        if char == '\n' or char == '\r':
            if buffer_serial:
                processar_comando_serial(buffer_serial)
                buffer_serial = ""
        else:
            buffer_serial += char

    time.sleep_ms(50)
