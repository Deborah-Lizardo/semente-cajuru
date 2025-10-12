from flask import Blueprint, render_template, session, redirect, url_for, request, flash

admin_bp = Blueprint('admin', __name__)

def verificar_login_admin():
    """Verificar se usuário está logado como admin"""
    if not session.get('usuario_logado') or session.get('tipo') != 'admin':
        return redirect(url_for('auth.login'))
    return None

@admin_bp.route('/dashboard')
def dashboard():
    """Dashboard do administrador"""
    redirect_response = verificar_login_admin()
    if redirect_response:
        return redirect_response
    
    # Dados mockados para o dashboard admin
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
    """Gestão de voluntários"""
    redirect_response = verificar_login_admin()
    if redirect_response:
        return redirect_response
    
    # Lista mockada de voluntários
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
        }
    ]
    
    return render_template('admin/voluntarios.html', voluntarios=voluntarios)

@admin_bp.route('/atividades')
def gestao_atividades():
    """Gestão de atividades"""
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
    """Gestão do portal da transparência"""
    redirect_response = verificar_login_admin()
    if redirect_response:
        return redirect_response
    
    if request.method == 'POST':
        # Atualizar dados da transparência
        flash('Dados da transparência atualizados com sucesso!', 'success')
        return redirect(url_for('admin.admin_transparencia'))
    
    # Dados atuais da transparência
    dados_transparencia = {
        'total_voluntarios': 547,
        'total_horas': 15280,
        'economia_gerada': 2800000,
        'satisfacao': 98.5
    }
    
    return render_template('admin/transparencia.html', dados=dados_transparencia)