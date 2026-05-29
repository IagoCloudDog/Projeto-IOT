# Como Rodar o Projeto - Automação Residencial IoT

## Pré-requisitos

- VS Code com extensão **Wokwi Simulator** (licença ativa)
- Python 3 instalado no **Windows** (com pip)
- Node.js instalado (para Node-RED)
- Conta Google (para Google Sheets)

## Dependências (instalar uma vez no PowerShell do Windows)

```powershell
pip install flask pyserial paho-mqtt
```

## Passo a Passo Completo

### 1. Iniciar o Simulador Wokwi

1. Abra a pasta do projeto no VS Code
2. Pressione `F1` → digite **"Wokwi: Start Simulator"**
3. Aguarde o terminal do Wokwi mostrar o prompt `>>>`
4. **IMPORTANTE:** Nunca clique no botão de Restart (🔄) do Wokwi — ele apaga a memória flash

### 2. Enviar Arquivos para o ESP32 (PowerShell do Windows)

Abra um terminal PowerShell e navegue até a pasta do projeto:

```powershell
cd \\wsl.localhost\Ubuntu\home\iagolucas\meu-projeto\iot
```

Envie a biblioteca OLED:
```powershell
python upload_manual.py ssd1306.py ssd1306.py rfc2217://localhost:4000
```

Envie o código principal:
```powershell
python upload_manual.py main.py main.py rfc2217://localhost:4000
```

Aguarde "Upload concluído com sucesso" em cada um.

### 3. Iniciar o Sistema no ESP32 (Wokwi Terminal)

1. Clique na tela do **Wokwi Terminal** no VS Code
2. Pressione **Ctrl+B** (sai do Raw REPL)
3. Pressione **Ctrl+D** (soft reboot — executa boot.py + main.py)
4. Deve aparecer:
   ```
   MPY: soft reboot
   Conectando ao WiFi...
   WiFi conectado!
   Conectado ao HiveMQ e inscrito em comandos!
   ESP32 pronto para receber comandos pela serial.
   Sistema rodando...
   ```

### 4. Iniciar o Servidor Web Flask (PowerShell)

No mesmo terminal PowerShell (ou outro):
```powershell
python app.py
```

Deve aparecer:
```
CASA SMART IoT - Interface Web
Acesse: http://localhost:5000
* Running on http://127.0.0.1:5000
```

### 5. Acessar a Interface Web

1. Abra o navegador: **http://localhost:5000**
2. Clique em **Conectar** (já vem selecionado "WOKWI - Simulador Wokwi TCP 4000")
3. Os dados dos sensores aparecem em tempo real
4. Use os botões para controlar os atuadores

### 6. Iniciar o Node-RED

Em outro terminal:
```bash
node-red
```

1. Acesse **http://localhost:1880**
2. Importe o arquivo `nodered_flow.json` (Menu ☰ → Import)
3. Clique **Deploy**
4. Acesse o dashboard: **http://localhost:1880/ui**

### 7. Google Sheets (já configurado)

- O Node-RED envia dados a cada 2 horas automaticamente
- Alertas são registrados imediatamente
- URL do Apps Script já está configurada no node "Enviar Google Sheets"

### 8. Testar Alertas

- No Wokwi, clique no **sensor de gás (MQ2)** e aumente o valor
- Quando o gás passar de 60%, o buzzer liga e o alerta é disparado
- O Node-RED registra no Google Sheets e envia email

---

## Estrutura dos Arquivos

| Arquivo | Descrição |
|---------|-----------|
| `main.py` | Código MicroPython do ESP32 (sensores, atuadores, MQTT, serial) |
| `boot.py` | Configuração WiFi do ESP32 |
| `ssd1306.py` | Driver do display OLED |
| `app.py` | Servidor Flask (interface web no computador) |
| `templates/index.html` | Página HTML do painel de controle |
| `diagram.json` | Esquema do circuito (Wokwi) |
| `wokwi.toml` | Configuração do simulador |
| `micropython.bin` | Firmware MicroPython para ESP32 |
| `upload_manual.py` | Script para enviar arquivos ao ESP32 via serial |
| `nodered_flow.json` | Fluxo completo do Node-RED (importar) |
| `google_apps_script.js` | Código para colar no Google Apps Script |
| `requirements.txt` | Dependências Python (flask, pyserial, paho-mqtt) |

---

## Pinagem do ESP32

| GPIO | Componente | Função |
|------|-----------|--------|
| 4 | DHT22 | Temperatura e Umidade |
| 34 | LDR | Luminosidade (ADC) |
| 27 | PIR | Presença/Movimento |
| 35 | MQ-2 | Gás/Fumaça (ADC) |
| 16 | LED Vermelho | Luz da Sala |
| 18 | LED Amarelo | Luz do Quarto |
| 19 | Servo Motor | Portão (PWM) |
| 23 | Buzzer | Alarme Sonoro |
| 21 | OLED SDA | Display (I2C) |
| 22 | OLED SCL | Display (I2C) |

---

## Tópicos MQTT (HiveMQ - broker.hivemq.com:1883)

**ESP32 publica:**
- `casa/iago/sensores` → JSON com todos os dados

**ESP32 se inscreve (recebe comandos):**
- `casa/iago/cmd/led_sala` → "ON" ou "OFF"
- `casa/iago/cmd/led_quarto` → "ON" ou "OFF"
- `casa/iago/cmd/servo` → "0" a "180"
- `casa/iago/cmd/buzzer` → "ON" ou "OFF"

---

## Comunicação Bidirecional

```
Node-RED Dashboard → MQTT → ESP32 → Atuador liga/desliga
Página Web (Flask) → Serial TCP 4000 → ESP32 → Atuador liga/desliga
ESP32 → MQTT → Node-RED (atualiza dashboard)
ESP32 → Serial → Flask (atualiza página web)
```

---

## Dica para o Vídeo

1. Faça os passos 1-4 ANTES de gravar
2. No vídeo, comece mostrando o Wokwi já rodando
3. Mostre a página web controlando atuadores
4. Mostre o Node-RED dashboard recebendo dados
5. Simule um alerta (aumente o gás) e mostre o email/planilha
6. Explique brevemente o código
