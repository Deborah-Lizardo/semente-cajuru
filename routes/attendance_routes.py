import mysql.connector
from flask import Blueprint, request, render_template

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
    # Mock de usuário para teste
    usuario_mock = {'id': 1, 'nome': 'Maria Silva'}
    return render_template('ponto/home.html', user_name=usuario_mock['nome'], user_id=usuario_mock['id'])

# ----------------------------
# Registrar ponto via POST
# ----------------------------
@attendance_bp.route('/registrar', methods=['POST'])
def registrar():
    dados = request.get_json()
    tipo = dados['tipo_ponto']
    usuario_id = dados['usuario_id']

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
        return {'message': 'Entrada já registrada!'}, 400
    if tipo == 'saida' and (not ultimo or ultimo[0] != 'entrada'):
        cursor.close()
        conn.close()
        return {'message': 'Não é possível registrar saída sem entrada!'}, 400

    # Insere registro
    cursor.execute(
        "INSERT INTO registro_ponto (usuario_id, tipo) VALUES (%s,%s)",
        (usuario_id, tipo)
    )
    conn.commit()
    cursor.close()
    conn.close()

    return {'message': f'{tipo.capitalize()} registrada com sucesso!'}

# ----------------------------
# Histórico de registros
# ----------------------------

from flask import jsonify

@attendance_bp.route('/historico')
def historico():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT tipo, data_hora FROM registro_ponto WHERE usuario_id=%s ORDER BY data_hora DESC",
        (1,)
    )
    registros = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(registros)

import io
import qrcode
from flask import send_file

@attendance_bp.route('/qr_code')
def qr_code():
    # Pode personalizar o dado do QR Code, aqui usamos o ID do usuário mock
    data = "http://192.168.192.201:5000/registrar_ponto?usuario=1"


    qr = qrcode.QRCode(box_size=10, border=4)
    qr.add_data(data)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")

    # Retorna a imagem como PNG
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    buf.seek(0)
    return send_file(buf, mimetype='image/png')

@attendance_bp.route('/registrar_entrada_qr')
def registrar_entrada_qr():
    usuario_id = request.args.get('usuario')

    if not usuario_id:
        return "ID do usuário não informado!", 400

    conn = get_db_connection()
    cursor = conn.cursor()

    # Verifica último registro
    cursor.execute(
        "SELECT tipo FROM registro_ponto WHERE usuario_id=%s ORDER BY data_hora DESC LIMIT 1",
        (usuario_id,)
    )
    ultimo = cursor.fetchone()

    if ultimo and ultimo[0] == 'entrada':
        cursor.close()
        conn.close()
        return "Entrada já registrada!", 400

    # Insere registro de entrada
    cursor.execute(
        "INSERT INTO registro_ponto (usuario_id, tipo) VALUES (%s, %s)",
        (usuario_id, 'entrada')
    )
    conn.commit()
    cursor.close()
    conn.close()

    return "Entrada registrada com sucesso!"



