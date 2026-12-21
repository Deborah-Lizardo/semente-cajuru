// Demo estática do Projeto Semente Cajuru (GitHub Pages).
// Faz o papel do Flask: login, sessão e mensagens, com dados fictícios no navegador.
(function () {
    'use strict';

    // Usuárias fictícias (as mesmas do database/seed.sql). Senha de todas: 123456
    const USUARIOS = [
        { nome: 'Ada Lovelace', email: 'ada.lovelace@exemplo.com', tipo: 'admin' },
        { nome: 'Grace Hopper', email: 'grace.hopper@exemplo.com', tipo: 'voluntario' },
        { nome: 'Katherine Johnson', email: 'katherine.johnson@exemplo.com', tipo: 'voluntario' },
        { nome: 'Margaret Hamilton', email: 'margaret.hamilton@exemplo.com', tipo: 'voluntario' },
        { nome: 'Marie Curie', email: 'marie.curie@exemplo.com', tipo: 'voluntario' },
        { nome: 'Hedy Lamarr', email: 'hedy.lamarr@exemplo.com', tipo: 'voluntario' }
    ];
    const SENHA_DEMO = '123456';

    const body = document.body;
    const papel = body.dataset.demoPapel;          // publico | voluntario | admin
    const raiz = body.dataset.demoRaiz || '.';     // caminho relativo até docs/

    function url(caminho) {
        return raiz === '.' ? caminho : raiz + '/' + caminho;
    }

    function usuarioAtual() {
        try {
            return JSON.parse(sessionStorage.getItem('demoUsuario'));
        } catch (e) {
            return null;
        }
    }

    function avisar(mensagem, tipo) {
        sessionStorage.setItem('demoAviso', mensagem);
        sessionStorage.setItem('demoAvisoTipo', tipo || 'success');
    }

    // Mesma aparência das mensagens flash do Flask
    function mostrarMensagem(mensagem, tipo) {
        const main = document.querySelector('.main-content');
        if (!main) return;
        let caixa = document.getElementById('demo-mensagens');
        if (!caixa) {
            caixa = document.createElement('div');
            caixa.id = 'demo-mensagens';
            caixa.className = 'container';
            main.prepend(caixa);
        }
        caixa.innerHTML = '';
        const div = document.createElement('div');
        div.className = 'alert alert-' + (tipo === 'error' ? 'error' : 'success');
        div.textContent = mensagem;
        caixa.appendChild(div);
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }

    // ---------- Controle de acesso (como os verificar_login do Flask) ----------
    const usuario = usuarioAtual();
    if (papel === 'admin' && (!usuario || usuario.tipo !== 'admin')) {
        avisar('Entre como administradora para ver esta página.', 'error');
        location.replace(url('login.html'));
        return;
    }
    if (papel === 'voluntario' && !usuario) {
        avisar('Você precisa estar logado para acessar esta página.', 'error');
        location.replace(url('login.html'));
        return;
    }

    // ---------- "Banco de dados" da demo (localStorage) ----------
    // Mesmas regras do Flask (routes/attendance_routes.py e routes/support_routes.py)
    const MINUTO = 60 * 1000;

    function ler(chave, criar) {
        try {
            const salvo = JSON.parse(localStorage.getItem(chave));
            if (Array.isArray(salvo)) return salvo;
        } catch (e) { /* recria abaixo */ }
        const inicial = criar();
        localStorage.setItem(chave, JSON.stringify(inicial));
        return inicial;
    }

    function gravar(chave, lista) {
        localStorage.setItem(chave, JSON.stringify(lista));
    }

    function registrosIniciais() {
        // Alguns registros fictícios nos últimos dias, para o histórico não começar vazio
        const exemplos = [
            ['grace.hopper@exemplo.com', 3, '08:02', '12:05'],
            ['katherine.johnson@exemplo.com', 3, '13:58', '18:01'],
            ['margaret.hamilton@exemplo.com', 2, '09:00', '11:30'],
            ['marie.curie@exemplo.com', 2, '14:10', '17:45'],
            ['grace.hopper@exemplo.com', 1, '08:05', '12:00'],
            ['hedy.lamarr@exemplo.com', 1, '15:00', '18:20']
        ];
        const lista = [];
        exemplos.forEach(([email, diasAtras, entrada, saida]) => {
            [['entrada', entrada], ['saida', saida]].forEach(([tipo, hora]) => {
                const d = new Date();
                d.setDate(d.getDate() - diasAtras);
                const [h, m] = hora.split(':');
                d.setHours(Number(h), Number(m), 0, 0);
                lista.push({ email, tipo, data_hora: d.getTime(), origem: 'automatico' });
            });
        });
        return lista;
    }

    function chamadosIniciais() {
        // Um chamado aberto, para a tela de Chamados do admin não começar vazia
        return [{
            id: 1,
            email: 'hedy.lamarr@exemplo.com',
            motivo: 'O QR Code não abre no celular',
            status: 'aberto',
            criado_em: Date.now() - 8 * MINUTO,
            resolvido_em: null,
            resolvido_por: null,
            resolucao: null
        }];
    }

    const registros = () => ler('demoRegistros', registrosIniciais);
    const chamados = () => ler('demoChamados', chamadosIniciais);

    function nomeDe(email) {
        const u = USUARIOS.find(x => x.email === email);
        return u ? u.nome : email;
    }

    function ultimoTipo(email) {
        const meus = registros().filter(r => r.email === email).sort((a, b) => b.data_hora - a.data_hora);
        return meus.length ? meus[0].tipo : null;
    }

    function registrar(email, tipo, origem) {
        const ultimo = ultimoTipo(email);
        if (tipo === 'entrada' && ultimo === 'entrada') return { ok: false, msg: 'Entrada já registrada!' };
        if (tipo === 'saida' && ultimo !== 'entrada') return { ok: false, msg: 'Não é possível registrar saída sem entrada!' };

        const lista = registros();
        lista.push({ email, tipo, data_hora: Date.now(), origem: origem || 'automatico' });
        gravar('demoRegistros', lista);
        return { ok: true, msg: `${tipo === 'entrada' ? 'Entrada' : 'Saida'} registrada com sucesso!` };
    }

    function salvarChamados(lista) {
        gravar('demoChamados', lista);
    }

    window.DemoSemente = {
        USUARIOS, usuarioAtual, mostrarMensagem, nomeDe,
        registros, chamados, salvarChamados, ultimoTipo, registrar
    };

    document.addEventListener('DOMContentLoaded', function () {
        // ---------- Faixa avisando que é uma demonstração ----------
        const faixa = document.createElement('div');
        faixa.className = 'demo-faixa';
        faixa.setAttribute('role', 'note');
        faixa.innerHTML =
            '<span><strong>Demonstração com dados fictícios.</strong> ' +
            'Nada é enviado a um servidor: os registros ficam só neste navegador.</span>';
        const reiniciar = document.createElement('button');
        reiniciar.type = 'button';
        reiniciar.textContent = 'Reiniciar demo';
        reiniciar.addEventListener('click', function () {
            localStorage.removeItem('demoRegistros');
            localStorage.removeItem('demoChamados');
            sessionStorage.clear();
            location.href = url('index.html');
        });
        faixa.appendChild(reiniciar);
        body.appendChild(faixa);

        // ---------- Nome e e-mail de quem entrou ----------
        if (usuario) {
            document.querySelectorAll('[data-demo="nome"]').forEach(el => { el.textContent = usuario.nome; });
            document.querySelectorAll('[data-demo="email"]').forEach(el => { el.textContent = usuario.email; });
            document.querySelectorAll('[data-demo-valor]').forEach(el => { el.value = usuario[el.dataset.demoValor] || ''; });

            // Nas páginas públicas, o botão "Entrar" leva direto ao painel
            if (papel === 'publico') {
                const entrar = document.querySelector('.nav-menu a.btn-primary');
                if (entrar) {
                    entrar.textContent = 'Meu painel';
                    entrar.href = url(usuario.tipo === 'admin' ? 'admin/dashboard.html' : 'voluntario/dashboard.html');
                }
            }
        }

        // ---------- Número de chamados abertos no menu do admin ----------
        atualizarBadge();

        // ---------- Mensagem guardada da página anterior ----------
        const aviso = sessionStorage.getItem('demoAviso');
        if (aviso) {
            mostrarMensagem(aviso, sessionStorage.getItem('demoAvisoTipo'));
            sessionStorage.removeItem('demoAviso');
            sessionStorage.removeItem('demoAvisoTipo');
        }

        // ---------- Formulários ----------
        document.querySelectorAll('form').forEach(function (form) {
            if (form.id === 'form-chamado') return;   // tratado pelo ponto.js
            form.addEventListener('submit', function (evento) {
                evento.preventDefault();

                if (form.querySelector('[name="senha"]')) {
                    entrar(form);
                } else if (form.querySelector('[name="disponibilidade"]') && papel === 'publico') {
                    avisar('Cadastro realizado com sucesso! (Demonstração: nenhum dado foi enviado.)');
                    location.href = url('login.html');
                } else {
                    mostrarMensagem('Dados atualizados com sucesso! (Demonstração: nada foi salvo.)');
                }
            });
        });

        // Botões "Entrar como..." ao lado das credenciais de teste
        document.querySelectorAll('.demo-credentials p').forEach(function (p) {
            const email = (p.textContent.match(/[\w.]+@exemplo\.com/) || [])[0];
            if (!email) return;
            const botao = document.createElement('button');
            botao.type = 'button';
            botao.className = 'demo-entrar';
            botao.textContent = 'Usar';
            botao.addEventListener('click', function () {
                document.getElementById('email').value = email;
                document.getElementById('senha').value = SENHA_DEMO;
                document.getElementById('senha').form.requestSubmit();
            });
            p.appendChild(botao);
        });
    });

    function atualizarBadge() {
        const link = document.querySelector('.nav-chamados');
        if (!link) return;
        const antigo = link.querySelector('.nav-badge');
        if (antigo) antigo.remove();
        const abertos = chamados().filter(c => c.status === 'aberto').length;
        if (abertos) {
            const badge = document.createElement('span');
            badge.className = 'nav-badge';
            badge.title = 'Chamados abertos';
            badge.textContent = abertos;
            link.append(' ', badge);
        }
        if (window.ajustarMenu) window.ajustarMenu();   // o número muda a largura do menu
    }
    window.DemoSemente.atualizarBadge = atualizarBadge;

    function entrar(form) {
        const email = form.querySelector('[name="email"]').value.trim().toLowerCase();
        const senha = form.querySelector('[name="senha"]').value;
        const encontrado = USUARIOS.find(u => u.email === email);

        if (!encontrado || senha !== SENHA_DEMO) {
            mostrarMensagem('Email ou senha incorretos!', 'error');
            return;
        }
        sessionStorage.setItem('demoUsuario', JSON.stringify(encontrado));
        location.href = url(encontrado.tipo === 'admin' ? 'admin/dashboard.html' : 'voluntario/dashboard.html');
    }
})();
