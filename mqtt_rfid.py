"""Recebe as leituras de crachá RFID enviadas pela ESP32 via MQTT.

Fluxo:
  1. A ESP32 lê o crachá e publica "uid:d659157e" no tópico hospital/rfid/leitura.
  2. Este módulo, rodando junto com o Flask, está inscrito nesse tópico.
  3. Ele procura no banco a quem pertence o crachá e registra a entrada ou a
     saída (a mesma regra do QR Code: se a última batida foi entrada, agora é saída).
  4. Publica o resultado em hospital/rfid/resposta, para a placa mostrar ao voluntário.

Só liga se MQTT_BROKER estiver preenchido no .env. Sem ele, o site funciona normalmente,
apenas sem o leitor de crachá.
"""
import logging
import os
from datetime import datetime

import config
from db import get_db_connection
from routes.attendance_routes import registrar, ultimo_tipo

log = logging.getLogger("mqtt_rfid")

HEXADECIMAL = set("0123456789abcdef")


def extrair_uid(payload):
    """Transforma 'uid:D659157E' em 'd659157e'. Devolve None se a mensagem não for um UID."""
    texto = payload.strip().lower()
    if texto.startswith("uid:"):
        texto = texto[4:].strip()
    if not texto or len(texto) > 32 or not set(texto) <= HEXADECIMAL:
        return None
    return texto


def processar_leitura(payload):
    """Registra o ponto do dono do crachá. Devolve (mensagem, status) como o registrar()."""
    uid = extrair_uid(payload)
    if uid is None:
        return "Leitura inválida.", 400

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id, nome FROM usuario WHERE chip_rfid = %s", (uid,))
        usuario = cursor.fetchone()
        if usuario is None:
            return "Crachá {} não cadastrado.".format(uid), 404
        usuario_id, nome = usuario
        tipo = "saida" if ultimo_tipo(cursor, usuario_id) == "entrada" else "entrada"
    finally:
        cursor.close()
        conn.close()

    mensagem, status = registrar(usuario_id, tipo, origem="rfid")
    if status == 200:
        # Mesmo formato do terminal na apresentação: "Saída registrada para Maria Silva (18:04:21)"
        tipo_texto = "Entrada" if tipo == "entrada" else "Saída"
        return "{} registrada para {} ({})".format(tipo_texto, nome, datetime.now().strftime("%H:%M:%S")), status
    return "{}: {}".format(nome, mensagem), status


def iniciar():
    """Conecta ao broker em segundo plano. Devolve o cliente MQTT, ou None se estiver desligado."""
    if not config.MQTT_BROKER:
        log.info("MQTT desligado (MQTT_BROKER vazio no .env).")
        return None

    # Com o modo debug, o Flask sobe o app duas vezes; conecta só no processo que atende o site
    if config.DEBUG and os.environ.get("WERKZEUG_RUN_MAIN") != "true":
        return None

    import paho.mqtt.client as mqtt

    cliente = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="semente-cajuru-flask")
    if config.MQTT_USUARIO:
        cliente.username_pw_set(config.MQTT_USUARIO, config.MQTT_SENHA)

    def ao_conectar(client, userdata, flags, reason_code, properties):
        if reason_code.is_failure:
            log.error("Falha ao conectar no broker MQTT: %s", reason_code)
            return
        client.subscribe(config.MQTT_TOPICO)
        log.info("Conectado ao broker MQTT!")
        log.info("Inscrito no tópico: %s", config.MQTT_TOPICO)

    def ao_receber(client, userdata, msg):
        texto = msg.payload.decode("utf-8", errors="replace")
        log.info("Mensagem recebida: %s", texto)
        try:
            resposta, status = processar_leitura(texto)
        except Exception:
            log.exception("Erro ao processar a leitura %r", texto)
            resposta, status = "Erro no servidor. Procure o suporte.", 500
        log.info(resposta)
        client.publish(config.MQTT_TOPICO_RESPOSTA, resposta)

    cliente.on_connect = ao_conectar
    cliente.on_message = ao_receber
    # connect_async + loop_start: não trava o site e tenta reconectar sozinho se o broker cair
    cliente.connect_async(config.MQTT_BROKER, config.MQTT_PORTA)
    cliente.loop_start()
    return cliente
