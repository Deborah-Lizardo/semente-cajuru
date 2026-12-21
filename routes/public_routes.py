from flask import Blueprint, render_template, request, redirect, url_for, flash

public_bp = Blueprint('public', __name__)

@public_bp.route('/')
def home():
    return render_template('public/home.html')

@public_bp.route('/transparencia')
def transparencia():
    dados = {
        'total_voluntarios': 547,
        'total_horas': 15280,
        'economia_gerada': 2800000,
        'satisfacao': 98.5
    }

    # Dados fictícios dos gráficos (somam os totais acima: 15.280 horas e 547 voluntários)
    meses = ['Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho',
             'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro']
    horas = [980, 1040, 1150, 1210, 1260, 1300, 1280, 1350, 1390, 1420, 1450, 1450]
    horas_por_mes = [{'mes': m, 'abrev': m[:3], 'horas': h} for m, h in zip(meses, horas)]

    areas = [
        ('Acompanhamento de pacientes', 168),
        ('Acolhimento e escuta solidária', 124),
        ('Recreação', 96),
        ('Orientação a familiares', 82),
        ('Música e arte no hospital', 47),
        ('Apoio administrativo', 30),
    ]
    voluntarios_por_area = [
        {'area': a, 'total': t, 'percentual': round(t / dados['total_voluntarios'] * 100)}
        for a, t in sorted(areas, key=lambda x: -x[1])
    ]

    return render_template(
        'public/transparencia.html',
        dados=dados,
        horas_por_mes=horas_por_mes,
        voluntarios_por_area=voluntarios_por_area,
    )

@public_bp.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    if request.method == 'POST':
        # Pegar dados do formulário
        nome = request.form.get('nome')
        email = request.form.get('email')
        telefone = request.form.get('telefone')
        disponibilidade = request.form.get('disponibilidade')
        area_interesse = request.form.get('area_interesse')
        
        # Salvar no banco de dados
        flash('Cadastro realizado com sucesso! Em breve entraremos em contato.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('public/cadastro.html')