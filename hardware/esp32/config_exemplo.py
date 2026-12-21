# Copie este arquivo para config.py, preencha e envie os dois para a ESP32 pelo Thonny.
# O config.py fica fora do Git, porque guarda a senha do Wi-Fi.

WIFI_SSID = "nome-da-rede"
WIFI_SENHA = "senha-da-rede"

# IP do computador onde roda o broker MQTT (ex.: Mosquitto), na mesma rede da placa
MQTT_BROKER = "192.168.0.10"
MQTT_PORTA = 1883
MQTT_USUARIO = ""   # deixe vazio se o broker não pede login
MQTT_SENHA = ""

MQTT_TOPICO = "hospital/rfid/leitura"
MQTT_TOPICO_RESPOSTA = "hospital/rfid/resposta"
