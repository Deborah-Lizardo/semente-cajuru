"""Configurações lidas das variáveis de ambiente (arquivo .env).

Copie .env.example para .env e preencha os valores. O .env nunca vai para o Git.
"""
import os

from dotenv import load_dotenv

load_dotenv()


def _obrigatoria(nome):
    valor = os.getenv(nome)
    if not valor:
        raise RuntimeError(
            f"A variável de ambiente {nome} não foi definida. "
            "Copie .env.example para .env e preencha os valores."
        )
    return valor


SECRET_KEY = _obrigatoria("SECRET_KEY")

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER", "semente_app")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "controle_ponto")

# Endereço que vai dentro do QR Code. Para ler com o celular na mesma rede,
# use o IP do computador, por exemplo http://192.168.0.10:5000
BASE_URL = os.getenv("BASE_URL", "http://localhost:5000").rstrip("/")

DEBUG = os.getenv("FLASK_DEBUG", "0") == "1"

# Leitor de crachá RFID (ESP32 via MQTT). Deixe MQTT_BROKER vazio para desligar.
MQTT_BROKER = os.getenv("MQTT_BROKER", "")
MQTT_PORTA = int(os.getenv("MQTT_PORTA", "1883"))
MQTT_USUARIO = os.getenv("MQTT_USUARIO", "")
MQTT_SENHA = os.getenv("MQTT_SENHA", "")
MQTT_TOPICO = os.getenv("MQTT_TOPICO", "hospital/rfid/leitura")
MQTT_TOPICO_RESPOSTA = os.getenv("MQTT_TOPICO_RESPOSTA", "hospital/rfid/resposta")
