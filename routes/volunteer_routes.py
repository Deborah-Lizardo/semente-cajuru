from flask import Blueprint, render_template, session, redirect, url_for, request, flash

volunteer_bp = Blueprint('volunteer', __name__)

def verificar_login_voluntario():
    """Verificar se usuário está logado como voluntário"""
    if not session.get('usuario_logado') or session.get('tipo') not in ['voluntario', 'admin']:
        return redirect(url_for('auth.login'))
    return None

@volunteer_bp.route('/dashboard')
def dashboard():
    """Dashboard do voluntário"""
    redirect_response = verificar_login_voluntario()
    if redirect_response:
        return redirect_response
    
    # Dados mockados do voluntário
    dados_voluntario = {
        'nome': session.get('nome'),
        'horas_mes': 18,
        'horas_total': 145,
        'atividades_mes': 7,
        'proximas_atividades': [
            {
                'titulo': 'Acompanhamento na UTI Pediátrica',
                'data': '20/01/2025',
                'horario': '14:00 - 18:00',
                'local': '3º andar - Ala Pediátrica'
            },
            {
                'titulo': 'Recreação para Crianças',
                'data': '22/01/2025',
                'horario': '09:00 - 12:00',
                'local': 'Brinquedoteca'
            }
        ]
    }
    
    return render_template('volunteer/dashboard.html', dados=dados_voluntario)

@volunteer_bp.route('/comunicacao')
def comunicacao():
    """Central de comunicação - avisos"""
    redirect_response = verificar_login_voluntario()
    if redirect_response:
        return redirect_response
    
    # Avisos mockados
    avisos = [
        {
            'titulo': 'Nova Área de Recreação Inaugurada',
            'conteudo': 'Temos o prazer de anunciar a inauguração da nova área de recreação no 2º andar.',
            'data': '15/01/2025',
            'prioridade': 'info'
        },
        {
            'titulo': 'Alteração nos Horários de Acesso',
            'conteudo': 'A partir de segunda-feira (20/01), os horários de acesso serão alterados.',
            'data': '14/01/2025',
            'prioridade': 'importante'
        }
    ]
    
    return render_template('volunteer/comunicacao.html', avisos=avisos)

@volunteer_bp.route('/perfil', methods=['GET', 'POST'])
def perfil():
    """Perfil do voluntário"""
    redirect_response = verificar_login_voluntario()
    if redirect_response:
        return redirect_response
    
    if request.method == 'POST':
        # Atualizar dados do perfil
        flash('Perfil atualizado com sucesso!', 'success')
        return redirect(url_for('volunteer.perfil'))
    
    # Dados mockados do perfil
    dados_perfil = {
        'nome': session.get('nome'),
        'email': session.get('email'),
        'telefone': '(41) 99999-9999',
        'disponibilidade': 'Manhãs de terça e quinta',
        'area_interesse': 'Acompanhamento de pacientes',
        'horas_total': 145,
        'data_ingresso': '15/01/2024'
    }
    
    return render_template('volunteer/perfil.html', dados=dados_perfil)