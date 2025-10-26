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
from flask import session, jsonify

@attendance_bp.route('/auto_qr', methods=['GET', 'POST'])
def auto_qr():
    if 'usuario_id' not in session:
        return jsonify({"message": "Usuário não logado!"}), 401

    usuario_id = session['usuario_id']
    dados = request.get_json()
    tipo = dados.get('tipo_ponto')

    if not tipo:
        return jsonify({"message": "Tipo de ponto não informado!"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    # Verifica último registro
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

    # Insere registro
    cursor.execute(
        "INSERT INTO registro_ponto (usuario_id, tipo) VALUES (%s,%s)",
        (usuario_id, tipo)
    )
    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({"message": f"{tipo.capitalize()} registrada com sucesso!"})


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
    if 'usuario_logado' not in session:
        return "Faça login para gerar QR Code.", 403

    usuario_id = session.get('id')
    data = f"http://192.168.192.201:5000/registrar_ponto/auto_qr?usuario={usuario_id}"

    qr = qrcode.QRCode(box_size=10, border=4)
    qr.add_data(data)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    buf.seek(0)
    return send_file(buf, mimetype='image/png')
