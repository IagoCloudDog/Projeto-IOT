"""
Upload manual de arquivos para o ESP32 MicroPython via Wokwi
Uso: python upload_manual.py <arquivo_local> <nome_no_esp32> <porta>
Exemplo: python upload_manual.py main.py main.py rfc2217://localhost:4000
"""
import serial
import time
import sys

def main():
    if len(sys.argv) < 4:
        print("Uso: python upload_manual.py <arquivo_local> <nome_destino> <porta>")
        print("Ex:  python upload_manual.py main.py main.py rfc2217://localhost:4000")
        sys.exit(1)

    arquivo_local = sys.argv[1]
    nome_destino = sys.argv[2]
    porta = sys.argv[3]

    print(f"Conectando em {porta}...")
    ser = serial.serial_for_url(porta, baudrate=115200, timeout=2)
    time.sleep(1)

    # Interrompe execucao atual
    ser.write(b"\x03")
    time.sleep(0.3)
    ser.write(b"\x03")
    time.sleep(0.5)

    # Entra no Raw REPL (Ctrl+A)
    ser.write(b"\x01")
    time.sleep(0.5)

    # Limpa buffer
    if ser.in_waiting:
        ser.read(ser.in_waiting)

    # Le o arquivo
    with open(arquivo_local, "r", encoding="utf-8") as f:
        lines = f.readlines()

    print(f"Enviando {arquivo_local} -> {nome_destino} ({len(lines)} linhas)...")

    # Monta o script de upload
    script = f"f = open('{nome_destino}', 'w')\n"
    for line in lines:
        line_clean = line.rstrip('\n').rstrip('\r')
        line_escaped = line_clean.replace("\\", "\\\\").replace("'", "\\'")
        script += f"f.write('{line_escaped}\\n')\n"
    script += "f.close()\n"
    script += "print('OK')\n"

    # Envia no Raw REPL (Ctrl+A mode)
    # No raw repl, enviamos o script e terminamos com Ctrl+D
    ser.write(script.encode())
    time.sleep(0.1)
    ser.write(b"\x04")  # Ctrl+D para executar

    # Espera resposta
    time.sleep(3 + len(lines) * 0.01)
    resp = b""
    while ser.in_waiting:
        resp += ser.read(ser.in_waiting)
        time.sleep(0.1)

    resp_text = resp.decode(errors="ignore")
    if "OK" in resp_text:
        print(f"Upload concluido com sucesso! ({nome_destino})")
    else:
        print(f"Resposta: {resp_text[:500]}")
        print("Upload pode ter falhado. Verifique.")

    ser.close()

if __name__ == "__main__":
    main()
