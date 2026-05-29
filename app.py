# app.py - Servidor Flask para interface web do sistema IoT
# Comunica com ESP32 via serial (Wokwi TCP 4000)

from flask import Flask, render_template, jsonify, request
import serial
import time
import json
import threading

app = Flask(__name__)

# Conexao serial
ser = None
connected = False
last_data = {
    "temperatura": 0, "umidade": 0, "luminosidade": 0,
    "presenca": 0, "gas": 0, "led_sala": 0,
    "led_quarto": 0, "servo": 0, "buzzer": 0, "alerta": "Nenhum"
}
lock = threading.Lock()


def serial_reader():
    """Thread que le dados do ESP32 continuamente"""
    global last_data, ser, connected
    while True:
        if ser and connected:
            try:
                if ser.in_waiting:
                    line = ser.readline().decode(errors="ignore").strip()
                    if line.startswith("DATA:"):
                        try:
                            data = json.loads(line[5:])
                            with lock:
                                last_data.update(data)
                        except:
                            pass
                    elif line:
                        print(f"[ESP32] {line}")
            except Exception as e:
                print(f"Erro serial: {e}")
                connected = False
        time.sleep(0.05)


def enviar_comando(cmd):
    """Envia comando para o ESP32 via serial"""
    global ser, connected
    if ser and connected:
        try:
            ser.write((cmd + "\n").encode())
            time.sleep(0.1)
            return True
        except:
            return False
    return False


def solicitar_status():
    """Pede status atualizado ao ESP32"""
    enviar_comando("STATUS")


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/connect", methods=["POST"])
def connect():
    global ser, connected
    porta = request.json.get("porta", "rfc2217://localhost:4000")
    try:
        if ser:
            ser.close()
        ser = serial.serial_for_url(porta, baudrate=115200, timeout=1)
        time.sleep(1)
        connected = True
        # Pede status inicial
        solicitar_status()
        return jsonify({"ok": True, "status": f"Conectado em {porta}"})
    except Exception as e:
        connected = False
        return jsonify({"ok": False, "status": f"Erro: {e}"}), 500


@app.route("/status")
def status():
    """Retorna dados atuais dos sensores"""
    solicitar_status()
    time.sleep(0.3)
    with lock:
        return jsonify({"connected": connected, "data": last_data})


@app.route("/cmd", methods=["POST"])
def cmd():
    """Envia comando para o ESP32"""
    comando = request.json.get("cmd", "")
    if enviar_comando(comando):
        time.sleep(0.2)
        solicitar_status()
        time.sleep(0.3)
        with lock:
            return jsonify({"ok": True, "data": last_data})
    return jsonify({"ok": False, "status": "Nao conectado"}), 400


if __name__ == "__main__":
    # Inicia thread de leitura serial
    reader = threading.Thread(target=serial_reader, daemon=True)
    reader.start()

    print("\n" + "="*50)
    print("  CASA SMART IoT - Interface Web")
    print("  Acesse: http://localhost:5000")
    print("="*50 + "\n")

    app.run(host="127.0.0.1", port=5000, debug=False)
