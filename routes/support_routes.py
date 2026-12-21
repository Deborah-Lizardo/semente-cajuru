"""Chamados de suporte para quando o QR Code falha.

A voluntária abre um chamado na tela de ponto; o administrador vê o chamado
na tela "Chamados" e registra a entrada ou a saída por ela (origem 'manual').
"""
from flask import (Blueprint, jsonify, redirect, render_template, request,
                   session, url_for)

from db import get_db_connection
from routes.attendance_routes import registrar

support_bp = Blueprint('suporte', __name__)

MOTIVOS = [
    'O QR Code não abre no celular',
    'O QR Code expirou antes de eu conseguir ler',
    'Estou sem internet ou sem bateria no celular',
    'Outro problema',
]


def _iso(valor):
    return valor.isoformat() if valor else None


def contar_chamados_abertos():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM chamado_suporte WHERE status = 'aberto'")
    total = cursor.fetchone()[0]
    cursor.close()
    conn.close()
    return total


def eh_admin():
    return session.get('usuario_logado') and session.get('tipo') == 'admin'


# ----------------------------
# Voluntária: abrir chamado e acompanhar
# ----------------------------
@support_bp.route('/abrir', methods=['POST'])
def abrir_chamado():
    if 'usuario_id' not in session:
        return jsonify({"message": "Usuário não logado!"}), 401
    if session.get('tipo') == 'admin':
        return jsonify({"message": "Administradores registram o ponto pela tela de Chamados."}), 403

    dados = request.get_json(silent=True) or {}
    motivo = (dados.get('motivo') or '').strip()
    if motivo not in MOTIVOS:
        return jsonify({"message": "Escolha o motivo do chamado."}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT id FROM chamado_suporte WHERE usuario_id = %s AND status = 'aberto'",
            (session['usuario_id'],)
        )
        if cursor.fetchone():
            return jsonify({"message": "Você já tem um chamado aberto. O suporte já foi avisado."}), 409

        cursor.execute(
            "INSERT INTO chamado_suporte (usuario_id, motivo) VALUES (%s, %s)",
            (session['usuario_id'], motivo)
        )
        conn.commit()
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Chamado aberto! O suporte foi avisado e vai registrar seu ponto."}), 201


@support_bp.route('/meu_chamado')
def meu_chamado():
    """Último chamado da pessoa logada, para a tela de ponto mostrar o andamento."""
    if 'usuario_id' not in session:
        return jsonify({"message": "Usuário não logado!"}), 401

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT id, motivo, status, criado_em, resolvido_em, resolucao
        FROM chamado_suporte
        WHERE usuario_id = %s
        ORDER BY criado_em DESC, id DESC
        LIMIT 1
    """, (session['usuario_id'],))
    chamado = cursor.fetchone()
    cursor.close()
    conn.close()

    if chamado:
        chamado['criado_em'] = _iso(chamado['criado_em'])
        chamado['resolvido_em'] = _iso(chamado['resolvido_em'])
    return jsonify({"chamado": chamado})


# ----------------------------
# Administrador: ver e resolver chamados
# ----------------------------
@support_bp.route('/chamados')
def chamados():
    if not eh_admin():
        return redirect(url_for('auth.login'))
    return render_template('admin/chamados.html')


@support_bp.route('/chamados/dados')
def chamados_dados():
    if not eh_admin():
        return jsonify({"message": "Acesso restrito ao administrador."}), 403

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT c.id, c.motivo, c.criado_em, u.nome, u.email,
               (SELECT r.tipo FROM registro_ponto r
                 WHERE r.usuario_id = c.usuario_id
                 ORDER BY r.data_hora DESC, r.id DESC LIMIT 1) AS ultimo_tipo
        FROM chamado_suporte c
        JOIN usuario u ON u.id = c.usuario_id
        WHERE c.status = 'aberto'
        ORDER BY c.criado_em, c.id
    """)
    abertos = cursor.fetchall()

    cursor.execute("""
        SELECT c.id, c.motivo, c.criado_em, c.resolvido_em, c.resolucao,
               u.nome, a.nome AS resolvido_por
        FROM chamado_suporte c
        JOIN usuario u ON u.id = c.usuario_id
        LEFT JOIN usuario a ON a.id = c.resolvido_por
        WHERE c.status = 'resolvido'
        ORDER BY c.resolvido_em DESC, c.id DESC
        LIMIT 20
    """)
    resolvidos = cursor.fetchall()
    cursor.close()
    conn.close()

    for c in abertos:
        c['criado_em'] = _iso(c['criado_em'])
        # Sugestão: se a última batida foi entrada, agora é saída
        c['tipo_sugerido'] = 'saida' if c.pop('ultimo_tipo') == 'entrada' else 'entrada'
    for c in resolvidos:
        c['criado_em'] = _iso(c['criado_em'])
        c['resolvido_em'] = _iso(c['resolvido_em'])

    return jsonify({"abertos": abertos, "resolvidos": resolvidos})


@support_bp.route('/chamados/<int:chamado_id>/resolver', methods=['POST'])
def resolver_chamado(chamado_id):
    if not eh_admin():
        return jsonify({"message": "Acesso restrito ao administrador."}), 403

    acao = (request.get_json(silent=True) or {}).get('acao')
    if acao not in ('entrada', 'saida', 'nenhum'):
        return jsonify({"message": "Ação inválida."}), 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT usuario_id, status FROM chamado_suporte WHERE id = %s", (chamado_id,)
        )
        chamado = cursor.fetchone()
        if not chamado:
            return jsonify({"message": "Chamado não encontrado."}), 404
        if chamado['status'] != 'aberto':
            return jsonify({"message": "Este chamado já foi resolvido."}), 409

        if acao == 'nenhum':
            resolucao = 'Resolvido sem registro de ponto'
        else:
            mensagem, status = registrar(chamado['usuario_id'], acao, origem='manual', chamado_id=chamado_id)
            if status != 200:
                return jsonify({"message": mensagem}), status
            resolucao = f"{'Entrada' if acao == 'entrada' else 'Saída'} registrada manualmente"

        cursor.execute("""
            UPDATE chamado_suporte
            SET status = 'resolvido', resolvido_em = NOW(), resolvido_por = %s, resolucao = %s
            WHERE id = %s
        """, (session['usuario_id'], resolucao, chamado_id))
        conn.commit()
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": f"Chamado resolvido: {resolucao.lower()}."})


def registrar_contexto(app):
    """Deixa o número de chamados abertos disponível no menu do administrador."""
    @app.context_processor
    def chamados_no_menu():
        if eh_admin():
            try:
                return {"chamados_abertos": contar_chamados_abertos()}
            except Exception:
                return {"chamados_abertos": 0}
        return {}

    # Lista de motivos disponível na tela de ponto
    @app.context_processor
    def motivos_chamado():
        return {"motivos_chamado": MOTIVOS}

    return app

