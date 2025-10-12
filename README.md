# Hospital Cajuru - Sistema de Voluntariado

Sistema web simples para gerenciamento de voluntários do Hospital Cajuru, desenvolvido com HTML, CSS e Flask (Python).

## 📁 Estrutura do Projeto

```
projeto/
├── app.py                          # Arquivo principal do Flask
├── requirements.txt                # Dependências Python
├── routes/                         # Rotas organizadas por funcionalidade
│   ├── __init__.py
│   ├── public_routes.py           # Rotas públicas (home, transparência, cadastro)
│   ├── auth_routes.py             # Rotas de autenticação (login, logout)
│   ├── volunteer_routes.py        # Rotas do voluntário (dashboard, perfil, comunicação)
│   └── admin_routes.py            # Rotas do administrador
├── static/                        # Arquivos estáticos (CSS, JS, imagens)
│   └── css/
│       ├── default/               # CSS base do sistema
│       │   ├── reset.css         # Reset de estilos
│       │   └── base.css          # Estilos base e componentes
│       └── pages/                # CSS específico de páginas
│           ├── home.css          # Página inicial
│           ├── dashboard.css     # Dashboards
│           └── forms.css         # Formulários
└── templates/                     # Templates HTML
    ├── base.html                 # Template base
    ├── public/                   # Páginas públicas
    │   ├── home.html
    │   ├── transparencia.html
    │   └── cadastro.html
    ├── auth/                     # Páginas de autenticação
    │   └── login.html
    ├── volunteer/                # Páginas do voluntário
    │   ├── dashboard.html
    │   ├── comunicacao.html
    │   └── perfil.html
    └── admin/                    # Páginas do administrador
        ├── dashboard.html
        ├── voluntarios.html
        ├── atividades.html
        └── transparencia.html
```

## 🚀 Como executar

1. **Instalar Python** (versão 3.8 ou superior)

2. **Instalar dependências:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Executar o servidor:**
   ```bash
   python app.py
   ```

4. **Acessar no navegador:**
   ```
   http://localhost:5000
   ```

## 👥 Tipos de Usuário

### Visitante (não logado)
- ✅ Página inicial com informações do projeto
- ✅ Portal da transparência com dados públicos
- ✅ Formulário de cadastro para novos voluntários
- ✅ Página de login

### Voluntário (logado)
- ✅ Dashboard com estatísticas pessoais
- ✅ Próximas atividades agendadas
- ✅ Central de comunicação com avisos
- ✅ Perfil pessoal editável

### Administrador (logado)
- ✅ Dashboard administrativo com estatísticas gerais
- ✅ Gestão de voluntários (lista, busca, filtros)
- ✅ Gestão de atividades (criar, editar, remover)
- ✅ Gestão do portal da transparência

## 🔐 Credenciais para Teste

**Voluntário:**
- Email: `voluntario@exemplo.com`
- Senha: `123456`

**Administrador:**
- Email: `admin@hospital.com`
- Senha: `123456`

## 🎨 Design

- **Cores principais:** Branco, bege claro, verde tenista
- **Layout responsivo** para desktop e mobile
- **Design acolhedor** com botões arredondados e espaçamento generoso
- **Tipografia clara** e hierarquia visual bem definida

## 📝 Funcionalidades

### Páginas Públicas
- [x] Home com seções sobre o projeto
- [x] Portal da transparência com gráficos mockados
- [x] Formulário de cadastro de voluntários
- [x] Sistema de login

### Área do Voluntário
- [x] Dashboard personalizado
- [x] Visualização de atividades
- [x] Central de comunicação
- [x] Edição de perfil

### Área Administrativa
- [x] Dashboard com estatísticas
- [x] Gestão completa de voluntários
- [x] Gestão de atividades
- [x] Atualização de dados da transparência

## 🛠️ Tecnologias Utilizadas

- **Backend:** Flask (Python)
- **Frontend:** HTML5, CSS3 puro
- **Estrutura:** Templates Jinja2
- **Dados:** Mockados (sem banco de dados)

## 📚 Para Estudantes

Este projeto foi desenvolvido de forma **simples e didática** para estudantes de Ciência da Computação. 

### Como modificar:

1. **Alterar cores:** Edite as variáveis CSS em `static/css/default/base.css`
2. **Adicionar páginas:** Crie novos templates em `templates/` e rotas em `routes/`
3. **Modificar dados:** Os dados mockados estão nas rotas Python
4. **Alterar layout:** Edite o template base em `templates/base.html`

### Próximos passos para evolução:
- Adicionar banco de dados (SQLite, PostgreSQL)
- Implementar autenticação real
- Adicionar gráficos reais (Chart.js)
- Implementar upload de arquivos
- Adicionar sistema de notificações

## 📄 Licença

Projeto educacional - livre para uso e modificação.