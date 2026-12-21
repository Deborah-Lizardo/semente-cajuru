import io
import secrets
from datetime import datetime, timedelta

import qrcode
from flask import (Blueprint, flash, jsonify, redirect, render_template,
                   send_file, session, url_for)

import config
from db import get_db_connection

attendance_bp = Blueprint('attendance', __name__)

# Tokens do QR Code guardados em memória: {token: {"usuario_id", "expira"}}
tokens_temp = {}
VALIDADE_TOKEN = timedelta(minutes=5)


def gerar_token(usuario_id):
    token = secrets.token_urlsafe(16)
    tokens_temp[token] = {"usuario_id": usuario_id, "expira": datetime.now() + VALIDADE_TOKEN}
    return token


def usuario_logado():
    return 'usuario_id' in session


def ultimo_tipo(cursor, usuario_id):
    """Tipo do último registro do usuário ('entrada', 'saida' ou None)."""
    cursor.execute(
        "SELECT tipo FROM registro_ponto WHERE usuario_id=%s ORDER BY data_hora DESC, id DESC LIMIT 1",
        (usuario_id,)
    )
    ultimo = cursor.fetchone()
    return ultimo[0] if ultimo else None


def registrar(usuario_id, tipo, origem='automatico', chamado_id=None):
    """Valida a sequência entrada/saída e grava o registro.

    origem: 'automatico' (QR Code), 'rfid' (crachá no leitor da ESP32)
    ou 'manual' (feito pelo suporte em um chamado).
    Retorna (mensagem, status_http).
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        ultimo = ultimo_tipo(cursor, usuario_id)

        if tipo == 'entrada' and ultimo == 'entrada':
            return "Entrada já registrada!", 400
        if tipo == 'saida' and ultimo != 'entrada':
            return "Não é possível registrar saída sem entrada!", 400

        cursor.execute(
            "INSERT INTO registro_ponto (usuario_id, tipo, origem, chamado_id) VALUES (%s,%s,%s,%s)",
            (usuario_id, tipo, origem, chamado_id)
        )
        conn.commit()
        return f"{tipo.capitalize()} registrada com sucesso!", 200
    finally:
        cursor.close()
        conn.close()


# ----------------------------
# Página principal
# ----------------------------
@attendance_bp.route('/')
def home():
    if not usuario_logado():
        flash('Você precisa estar logado para acessar esta página.', 'error')
        return redirect(url_for('auth.login'))

    return render_template('ponto/home.html')


# ----------------------------
# Registrar ponto lendo o QR Code (link com token de 5 minutos)
# ----------------------------
@attendance_bp.route('/auto_qr/<token>', methods=['GET', 'POST'])
def auto_qr_token(token):
    info = tokens_temp.get(token)
    if not info:
        return jsonify({"message": "Token inválido!"}), 401

    if info["expira"] < datetime.now():
        del tokens_temp[token]
        return jsonify({"message": "Token expirado!"}), 401

    usuario_id = info["usuario_id"]

    # Se o último registro foi 'entrada', registra 'saida'; senão registra 'entrada'
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        tipo = 'saida' if ultimo_tipo(cursor, usuario_id) == 'entrada' else 'entrada'
    finally:
        cursor.close()
        conn.close()

    mensagem, status = registrar(usuario_id, tipo)
    if status == 200:
        mensagem = f"{tipo.capitalize()} registrada com sucesso via QR Code!"
    return jsonify({"message": mensagem}), status


# ----------------------------
# Histórico
# ----------------------------
@attendance_bp.route('/historico')
def historico():
    if not usuario_logado():
        flash('Você precisa estar logado para acessar esta página.', 'error')
        return redirect(url_for('auth.login'))

    return render_template('ponto/historico.html')


@attendance_bp.route('/historico/dados')
def historico_json():
    """Registros em JSON: o admin vê todos, o voluntário só os próprios."""
    if not usuario_logado():
        return jsonify({"message": "Usuário não logado!"}), 401

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if session.get('tipo') == 'admin':
        cursor.execute("""
            SELECT r.tipo, r.data_hora, r.origem, u.nome
            FROM registro_ponto r
            JOIN usuario u ON u.id = r.usuario_id
            ORDER BY r.data_hora DESC, r.id DESC
        """)
    else:
        cursor.execute("""
            SELECT r.tipo, r.data_hora, r.origem
            FROM registro_ponto r
            WHERE r.usuario_id = %s
            ORDER BY r.data_hora DESC, r.id DESC
        """, (session['usuario_id'],))

    registros = cursor.fetchall()
    cursor.close()
    conn.close()

    # Data em ISO sem fuso ("2025-10-26T14:30:00"): o navegador mostra
    # o horário exatamente como foi gravado, sem deslocar 3 horas.
    for r in registros:
        r['data_hora'] = r['data_hora'].isoformat()

    return jsonify(registros)


# ----------------------------
# QR Code com o link de registro automático
# ----------------------------
@attendance_bp.route('/qr_code')
def qr_code():
    if not usuario_logado():
        return "Faça login para gerar QR Code.", 403

    token = gerar_token(session['usuario_id'])
    data = f"{config.BASE_URL}{url_for('attendance.auto_qr_token', token=token)}"

    qr = qrcode.QRCode(box_size=10, border=4)
    qr.add_data(data)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    buf.seek(0)
    return send_file(buf, mimetype='image/png')
