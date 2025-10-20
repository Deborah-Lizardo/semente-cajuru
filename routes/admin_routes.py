from flask import Blueprint, render_template, session, redirect, url_for, request, flash

admin_bp = Blueprint('admin', __name__)

def verificar_login_admin():
    if not session.get('usuario_logado') or session.get('tipo') != 'admin':
        return redirect(url_for('auth.login'))
    return None

@admin_bp.route('/dashboard')
def dashboard():
    redirect_response = verificar_login_admin()
    if redirect_response:
        return redirect_response
    
    estatisticas = {
        'total_voluntarios': 547,
        'voluntarios_ativos': 489,
        'horas_mes': 2180,
        'atividades_mes': 45,
        'satisfacao': 98.2
    }
    
    return render_template('admin/dashboard.html', stats=estatisticas)

@admin_bp.route('/voluntarios')
def gestao_voluntarios():
    redirect_response = verificar_login_admin()
    if redirect_response:
        return redirect_response
    voluntarios = [
        {
            'id': 1,
            'nome': 'Maria Silva Santos',
            'email': 'maria.silva@email.com',
            'telefone': '(41) 99999-1111',
            'area': 'Acompanhamento',
            'status': 'Ativo',
            'horas_total': 145
        },
        {
            'id': 2,
            'nome': 'João Pedro Oliveira',
            'email': 'joao.pedro@email.com',
            'telefone': '(41) 99999-2222',
            'area': 'Recreação',
            'status': 'Ativo',
            'horas_total': 89
        },
        {
            'id': 3,
            'nome': 'Lena Müller',
            'email': 'lena.mueller@email.com',
            'telefone': '(41) 99999-3333',
            'area': 'Acompanhamento de pacientes',
            'status': 'Ativo',
            'horas_total': 120
        },
        {
            'id': 4,
            'nome': 'Maximilian Schmidt',
            'email': 'maximilian.schmidt@email.com',
            'telefone': '(41) 99999-4444',
            'area': 'Acolhimento e escuta solidária',
            'status': 'Pendente',
            'horas_total': 15
        },
        {
            'id': 5,
            'nome': 'Anna Becker',
            'email': 'anna.becker@email.com',
            'telefone': '(41) 99999-5555',
            'area': 'Orientação a pacientes e familiares',
            'status': 'Inativo',
            'horas_total': 40
        },
        {
            'id': 6,
            'nome': 'Felix Wagner',
            'email': 'felix.wagner@email.com',
            'telefone': '(41) 99999-6666',
            'area': 'Atividades com pacientes',
            'status': 'Ativo',
            'horas_total': 90
        },
        {
            'id': 7,
            'nome': 'Sophie Fischer',
            'email': 'sophie.fischer@email.com',
            'telefone': '(41) 99999-7777',
            'area': 'Música e arte no hospital',
            'status': 'Pendente',
            'horas_total': 5
        },
        {
            'id': 8,
            'nome': 'Paul Weber',
            'email': 'paul.weber@email.com',
            'telefone': '(41) 99999-8888',
            'area': 'Acompanhamento de pacientes',
            'status': 'Inativo',
            'horas_total': 60
        },
        {
            'id': 9,
            'nome': 'Mia Hoffmann',
            'email': 'mia.hoffmann@email.com',
            'telefone': '(41) 99999-9999',
            'area': 'Atividades com pacientes',
            'status': 'Ativo',
            'horas_total': 110
        },
        {
            'id': 10,
            'nome': 'Jonas Schäfer',
            'email': 'jonas.schaefer@email.com',
            'telefone': '(41) 99999-1010',
            'area': 'Orientação a pacientes e familiares',
            'status': 'Ativo',
            'horas_total': 80
        },
        {
            'id': 11,
            'nome': 'Laura Braun',
            'email': 'laura.braun@email.com',
            'telefone': '(41) 99999-1112',
            'area': 'Acolhimento e escuta solidária',
            'status': 'Inativo',
            'horas_total': 30
        },
        {
            'id': 12,
            'nome': 'Niklas Koch',
            'email': 'niklas.koch@email.com',
            'telefone': '(41) 99999-1314',
            'area': 'Música e arte no hospital',
            'status': 'Pendente',
            'horas_total': 10
        }
    ]
    
    return render_template('admin/voluntarios.html', voluntarios=voluntarios)

@admin_bp.route('/atividades')
def gestao_atividades():
    redirect_response = verificar_login_admin()
    if redirect_response:
        return redirect_response
    
    # Lista mockada de atividades
    atividades = [
        {
            'id': 1,
            'titulo': 'Acompanhamento na UTI Pediátrica',
            'data': '20/01/2025',
            'horario': '14:00 - 18:00',
            'local': '3º andar - UTI Pediátrica',
            'voluntarios_necessarios': 3,
            'voluntarios_inscritos': 2,
            'status': 'Agendada'
        }
    ]
    
    return render_template('admin/atividades.html', atividades=atividades)

@admin_bp.route('/transparencia', methods=['GET', 'POST'])
def admin_transparencia():
    redirect_response = verificar_login_admin()
    if redirect_response:
        return redirect_response
    
    if request.method == 'POST':
        flash('Dados da transparência atualizados com sucesso!', 'success')
        return redirect(url_for('admin.admin_transparencia'))

    dados_transparencia = {
        'total_voluntarios': 547,
        'total_horas': 15280,
        'economia_gerada': 2800000,
        'satisfacao': 98.5
    }
    
    return render_template('admin/transparencia.html', dados=dados_transparencia)