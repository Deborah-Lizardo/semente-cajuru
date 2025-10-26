import mysql.connector
from flask import Blueprint, request, render_template, session, jsonify, send_file
import io
import qrcode
from flask import session, jsonify

attendance_bp = Blueprint('attendance', __name__, url_prefix='/registrar_ponto')

# ----------------------------
# Conexão com MySQL
# ----------------------------
def get_db_connection():
    return mysql.connector.connect(
        host='localhost',
        user='root',
        password='***REMOVIDO***',
        database='controle_ponto'
    )

# ----------------------------
# Página principal
# ----------------------------
@attendance_bp.route('/')
def home():
    if 'usuario_logado' not in session:
        return "Acesso negado! Faça login.", 403

    return render_template('ponto/home.html')

# ----------------------------
# Registrar ponto via QR Code ou botão (usa usuário da sessão)
# ----------------------------

@attendance_bp.route('/auto_qr', methods=['POST'])
def auto_qr_session():
    if 'usuario_id' not in session:
        return jsonify({"message": "Usuário não logado!"}), 401

    usuario_id = session['usuario_id']
    dados = request.get_json()
    tipo = dados.get('tipo_ponto')

    if not tipo:
        return jsonify({"message": "Tipo de ponto não informado!"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT tipo FROM registro_ponto WHERE usuario_id=%s ORDER BY data_hora DESC LIMIT 1",
        (usuario_id,)
    )
    ultimo = cursor.fetchone()

    if tipo == 'entrada' and ultimo and ultimo[0] == 'entrada':
        cursor.close()
        conn.close()
        return jsonify({"message": "Entrada já registrada!"}), 400
    if tipo == 'saida' and (not ultimo or ultimo[0] != 'entrada'):
        cursor.close()
        conn.close()
        return jsonify({"message": "Não é possível registrar saída sem entrada!"}), 400

    cursor.execute(
        "INSERT INTO registro_ponto (usuario_id, tipo) VALUES (%s,%s)",
        (usuario_id, tipo)
    )
    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({"message": f"{tipo.capitalize()} registrada com sucesso!"})

from flask import session, jsonify

from datetime import datetime
from flask import request, jsonify

@attendance_bp.route('/auto_qr/<token>', methods=['GET', 'POST'])
def auto_qr_token(token):
    info = tokens_temp.get(token)
    if not info:
        return jsonify({"message": "Token inválido!"}), 401

    if info["expira"] < datetime.now():
        del tokens_temp[token]
        return jsonify({"message": "Token expirado!"}), 401

    usuario_id = info["usuario_id"]

    # Definindo tipo automaticamente (entrada ou saída)
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT tipo FROM registro_ponto WHERE usuario_id=%s ORDER BY data_hora DESC LIMIT 1",
        (usuario_id,)
    )
    ultimo = cursor.fetchone()

    # Determina tipo automaticamente:
    # Se último for 'entrada', registra 'saida'; senão registra 'entrada'
    if ultimo and ultimo[0] == 'entrada':
        tipo = 'saida'
    else:
        tipo = 'entrada'

    # Verifica regras de registro
    if tipo == 'entrada' and ultimo and ultimo[0] == 'entrada':
        cursor.close()
        conn.close()
        return jsonify({"message": "Entrada já registrada!"}), 400
    if tipo == 'saida' and (not ultimo or ultimo[0] != 'entrada'):
        cursor.close()
        conn.close()
        return jsonify({"message": "Não é possível registrar saída sem entrada!"}), 400

    # Inserir no banco
    cursor.execute(
        "INSERT INTO registro_ponto (usuario_id, tipo) VALUES (%s,%s)",
        (usuario_id, tipo)
    )
    conn.commit()
    cursor.close()
    conn.close()

    # Retorna mensagem
    return jsonify({"message": f"{tipo.capitalize()} registrada com sucesso via QR Code!"})


# ----------------------------
# Histórico de registros do usuário logado
# ----------------------------

# Rota que retorna o template
@attendance_bp.route('/historico_page')
def historico():
    return render_template('ponto/historico.html')

# Rota que retorna JSON para JS
@attendance_bp.route('/registrar_ponto/historico', methods=['GET'])
def historico_json():
    usuario_id = session.get('usuario_id')
    tipo_usuario = session.get('tipo')

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if tipo_usuario == 'admin':
        cursor.execute("""
            SELECT r.tipo, r.data_hora, u.nome 
            FROM registro_ponto r
            JOIN usuario u ON u.id = r.usuario_id
            ORDER BY r.data_hora DESC
        """)
    else:
        cursor.execute("""
            SELECT r.tipo, r.data_hora
            FROM registro_ponto r
            WHERE r.usuario_id = %s
            ORDER BY r.data_hora DESC
        """, (usuario_id,))

    registros = cursor.fetchall()
    cursor.close()
    conn.close()

    return jsonify(registros)


# ----------------------------
# Gerar QR Code apontando para rota de registro automático
# ----------------------------
@attendance_bp.route('/qr_code')
def qr_code():
    if 'usuario_id' not in session:
        return "Faça login para gerar QR Code.", 403

    usuario_id = session['usuario_id']
    token = gerar_token(usuario_id)
    data = f"http://192.168.192.201:5000/registrar_ponto/auto_qr/{token}"

    qr = qrcode.QRCode(box_size=10, border=4)
    qr.add_data(data)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    buf.seek(0)
    return send_file(buf, mimetype='image/png')

import secrets
from datetime import datetime, timedelta

# Dicionário em memória para tokens válidos
tokens_temp = {}

def gerar_token(usuario_id):
    token = secrets.token_urlsafe(16)
    expiracao = datetime.now() + timedelta(minutes=5)  # válido 5 minutos
    tokens_temp[token] = {"usuario_id": usuario_id, "expira": expiracao}
    return token
