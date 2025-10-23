from flask import Blueprint, render_template, request, session, redirect, url_for

ponto_bp = Blueprint('ponto', __name__)

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated

@ponto_bp.route('/ponto', methods=['GET', 'POST'])
@login_required
def bater_ponto():
    msg = None
    if request.method == 'POST':
        tipo = request.form.get('tipo')
        # Aqui vai a lógica pra salvar no banco
        msg = f"Ponto de {tipo} registrado com sucesso!"
    return render_template('ponto.html', msg=msg)
