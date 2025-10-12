from flask import Blueprint, render_template, request, redirect, url_for, flash

public_bp = Blueprint('public', __name__)

@public_bp.route('/')
def home():
    """Página inicial do site"""
    return render_template('public/home.html')

@public_bp.route('/transparencia')
def transparencia():
    """Portal da transparência com dados públicos"""
    # Dados mockados para exemplo
    dados = {
        'total_voluntarios': 547,
        'total_horas': 15280,
        'economia_gerada': 2800000,
        'satisfacao': 98.5
    }
    return render_template('public/transparencia.html', dados=dados)

@public_bp.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    """Formulário de cadastro para novos voluntários"""
    if request.method == 'POST':
        # Pegar dados do formulário
        nome = request.form.get('nome')
        email = request.form.get('email')
        telefone = request.form.get('telefone')
        disponibilidade = request.form.get('disponibilidade')
        area_interesse = request.form.get('area_interesse')
        
        # Aqui vocês podem salvar no banco de dados
        # Por enquanto só mostra mensagem de sucesso
        flash('Cadastro realizado com sucesso! Em breve entraremos em contato.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('public/cadastro.html')