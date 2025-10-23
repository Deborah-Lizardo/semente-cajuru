from flask import Blueprint, request, session, redirect, url_for

user_bp = Blueprint('user', __name__)

@user_bp.route('/perfil')
def perfil():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    return "Página de perfil - em construção"
