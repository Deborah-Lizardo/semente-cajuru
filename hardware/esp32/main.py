# Leitor de crachá RFID do Projeto Semente Cajuru (ESP32 + MicroPython)
#
# AVISO: o código original da placa se perdeu. Este arquivo foi reconstruído a partir
# da saída do programa mostrada na apresentação do projeto (conexão Wi-Fi, conexão ao
# broker MQTT, leitura da tag e publicação em 'hospital/rfid/leitura'). Ele segue o
# mesmo funcionamento, mas não foi testado de novo em uma placa.
#
# O que faz:
#   1. Conecta no Wi-Fi e no broker MQTT.
#   2. Espera um crachá no leitor RFID (módulo RC522).
#   3. Publica "uid:<número do crachá>" no tópico hospital/rfid/leitura.
#   4. O servidor Flask (mqtt_rfid.py) registra a entrada ou a saída e responde em
#      hospital/rfid/resposta; a placa mostra a resposta no terminal do Thonny.
#
# Arquivos na placa (enviar pelo Thonny):
#   main.py      este arquivo
#   config.py    copiado de config_exemplo.py, com a rede e o broker
#   mfrc522.py   driver do leitor RC522 para MicroPython
#                (projeto micropython-mfrc522, de wendlers, licença MIT)
#   O umqtt.simple já vem no MicroPython para ESP32.
#
# Ligação do RC522 na ESP32 (SPI):
#   SDA/CS -> GPIO 5    SCK  -> GPIO 18    MOSI -> GPIO 23
#   MISO   -> GPIO 19   RST  -> GPIO 22    3.3V -> 3V3    GND -> GND

import time

import network
from umqtt.simple import MQTTClient

import config
from mfrc522 import MFRC522

PINO_SCK = 18
PINO_MOSI = 23
PINO_MISO = 19
PINO_RST = 22
PINO_CS = 5

# Ignora o mesmo crachá lido de novo dentro deste tempo (o leitor lê várias vezes
# enquanto o crachá está encostado)
INTERVALO_MESMA_TAG_MS = 3000


def conectar_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        print("Conectando ao Wi-Fi...")
        wlan.connect(config.WIFI_SSID, config.WIFI_SENHA)
        while not wlan.isconnected():
            print(".")
            time.sleep(1)
    print()
    print("Conexão Wi-Fi estabelecida!")
    print("IP:", wlan.ifconfig()[0])
    return wlan


def ao_receber_resposta(topico, mensagem):
    # Resposta do servidor, ex.: "Grace Hopper: Entrada registrada com sucesso!"
    print("   Servidor:", mensagem.decode())


def conectar_mqtt():
    print("Conectando ao Broker MQTT...")
    id_cliente = "esp32-semente-" + str(time.ticks_ms())
    cliente = MQTTClient(
        id_cliente,
        config.MQTT_BROKER,
        port=config.MQTT_PORTA,
        user=config.MQTT_USUARIO or None,
        password=config.MQTT_SENHA or None,
        keepalive=60,
    )
    cliente.set_callback(ao_receber_resposta)
    cliente.connect()
    cliente.subscribe(config.MQTT_TOPICO_RESPOSTA.encode())
    print("Conectado ao Broker MQTT com sucesso!")
    return cliente


def ler_uid(leitor):
    """Devolve o número do crachá em hexadecimal (ex.: 'd659157e') ou None."""
    estado, _tipo = leitor.request(leitor.REQIDL)
    if estado != leitor.OK:
        return None
    estado, uid_bruto = leitor.anticoll()
    if estado != leitor.OK:
        return None
    # Os 4 primeiros bytes são o UID; o quinto é só um byte de verificação
    return "".join("{:02x}".format(b) for b in uid_bruto[:4])


def main():
    conectar_wifi()
    cliente = conectar_mqtt()

    leitor = MFRC522(PINO_SCK, PINO_MOSI, PINO_MISO, PINO_RST, PINO_CS)
    print()
    print("Leitor RFID pronto. Aproxime a tag...")

    ultima_tag = None
    ultima_leitura = 0

    while True:
        try:
            cliente.check_msg()   # recebe a resposta do servidor, se chegou

            uid = ler_uid(leitor)
            agora = time.ticks_ms()
            repetida = uid == ultima_tag and time.ticks_diff(agora, ultima_leitura) < INTERVALO_MESMA_TAG_MS

            if uid and not repetida:
                ultima_tag, ultima_leitura = uid, agora
                mensagem = "uid:" + uid
                print("-> Tag detectada:", mensagem)
                cliente.publish(config.MQTT_TOPICO.encode(), mensagem.encode())
                print("   ID '{}' publicado no tópico '{}'".format(mensagem, config.MQTT_TOPICO))
                print()
                print("Aproxime a tag...")

            time.sleep_ms(100)

        except OSError as erro:
            # Wi-Fi ou broker caiu: espera um pouco e conecta de novo
            print("Conexão perdida ({}). Reconectando...".format(erro))
            time.sleep(5)
            conectar_wifi()
            cliente = conectar_mqtt()


main()
