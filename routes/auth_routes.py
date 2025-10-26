# auth.py
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from db import get_db_connection 

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        senha = request.form.get('senha')

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM usuario WHERE email=%s", (email,))
        usuario = cursor.fetchone()
        cursor.close()
        conn.close()

        if usuario and usuario['senha_hash'] == senha:
            session['usuario_logado'] = True
            session['usuario_id'] = usuario['id']
            session['nome'] = usuario['nome']
            session['tipo'] = usuario['tipo']

            if usuario['tipo'] == 'admin':
                return redirect(url_for('admin.dashboard'))
            else:
                return redirect(url_for('volunteer.dashboard'))
        else:
            flash('Email ou senha incorretos!', 'error')

    return render_template('auth/login.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('Logout realizado com sucesso!', 'success')
    return redirect(url_for('public.home'))
