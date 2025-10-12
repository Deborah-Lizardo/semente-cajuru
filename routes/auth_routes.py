from flask import Blueprint, render_template, request, redirect, url_for, session, flash

auth_bp = Blueprint('auth', __name__)

# Usuários mockados para teste
usuarios_teste = {
    'voluntario@exemplo.com': {
        'senha': '123456',
        'nome': 'Maria Silva',
        'tipo': 'voluntario'
    },
    'admin@hospital.com': {
        'senha': '123456',
        'nome': 'João Santos',
        'tipo': 'admin'
    }
}

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Página de login"""
    if request.method == 'POST':
        email = request.form.get('email')
        senha = request.form.get('senha')
        
        # Verificar se usuário existe
        if email in usuarios_teste and usuarios_teste[email]['senha'] == senha:
            # Salvar dados na sessão
            session['usuario_logado'] = True
            session['email'] = email
            session['nome'] = usuarios_teste[email]['nome']
            session['tipo'] = usuarios_teste[email]['tipo']
            
            # Redirecionar baseado no tipo de usuário
            if usuarios_teste[email]['tipo'] == 'admin':
                return redirect(url_for('admin.dashboard'))
            else:
                return redirect(url_for('volunteer.dashboard'))
        else:
            flash('Email ou senha incorretos!', 'error')
    
    return render_template('auth/login.html')

@auth_bp.route('/logout')
def logout():
    """Fazer logout"""
    session.clear()
    flash('Logout realizado com sucesso!', 'success')
    return redirect(url_for('public.home'))