import io
import qrcode
from flask import Blueprint, render_template, session, redirect, url_for, request, flash, send_file
from datetime import datetime

attendance_bp = Blueprint('attendance', __name__, url_prefix='/ponto')

# Lista mockada de registros de ponto
pontos = []

# Função de verificação de login
def verificar_login():
    if 'usuario_logado' not in session:
        flash('Você precisa estar logado para acessar esta página.', 'error')
        return False
    return True

@attendance_bp.route('/', methods=['GET', 'POST'])
def home():
    if not verificar_login():
        return redirect(url_for('auth_bp.login'))

    usuario_id = session.get('email')

    if request.method == 'POST':
        tipo = request.form.get('tipo_ponto')  # 'entrada' ou 'saida'
        ultimo_registro = next((p for p in reversed(pontos) if p['usuario_id'] == usuario_id), None)

        # Bloqueios de entrada/saída
        if tipo == 'entrada' and ultimo_registro and ultimo_registro['tipo'] == 'entrada':
            flash('Você já registrou a entrada. Registre a saída primeiro.', 'error')
            return redirect(url_for('attendance.home'))

        if tipo == 'saida' and (not ultimo_registro or ultimo_registro['tipo'] != 'entrada'):
            flash('Você não pode registrar saída sem ter registrado entrada.', 'error')
            return redirect(url_for('attendance.home'))

        # Registrar ponto
        registro = {
            'usuario_id': usuario_id,
            'nome': session.get('nome'),
            'tipo': tipo,
            'data_hora': datetime.now().strftime('%d/%m/%Y %H:%M:%S')
        }
        pontos.append(registro)
        flash(f'{tipo.capitalize()} registrada com sucesso!', 'success')
        return redirect(url_for('attendance.home'))

    return render_template(
        'ponto/home.html',
        user_name=session.get('nome'),
        user_id=usuario_id
    )

# Rota para gerar QR Code automático para o usuário logado
@attendance_bp.route('/qr_code')
def qr_code():
    if not verificar_login():
        return redirect(url_for('auth.login'))

    # Pega o ID do usuário logado da sessão
    usuario_id = session.get('email')

    # Dados que o QR Code vai ter (pode ser token, ID ou URL para registrar ponto)
    qr_data = f"PONTO:{usuario_id}"

    # Gera QR Code
    qr_img = qrcode.make(qr_data)

    # Converte para bytes e envia para o navegador
    img_io = io.BytesIO()
    qr_img.save(img_io, 'PNG')
    img_io.seek(0)
    return send_file(img_io, mimetype='image/png')


@attendance_bp.route('/historico')
def historico():
    if not verificar_login():
        return redirect(url_for('auth_bp.login'))

    # Admin vê todos os registros
    if session.get('tipo') == 'admin':
        registros = pontos
    else:
        # Voluntário vê apenas os próprios registros
        registros = [p for p in pontos if p['usuario_id'] == session.get('email')]

    return render_template('ponto/historico.html', registros=registros)
