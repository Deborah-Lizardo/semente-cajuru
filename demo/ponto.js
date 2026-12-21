// Tela de ponto e histórico da demo: mesmas regras do Flask, com os dados do demo.js.
(function () {
    'use strict';

    if (!window.DemoSemente) return;   // sem login: o demo.js já redirecionou
    const D = window.DemoSemente;
    const usuario = D.usuarioAtual();
    const ehAdmin = usuario.tipo === 'admin';
    const VALIDADE_TOKEN_MS = 5 * 60 * 1000;   // 5 minutos, como no Flask
    const MOTIVOS_VALIDOS = [
        'O QR Code não abre no celular',
        'O QR Code expirou antes de eu conseguir ler',
        'Estou sem internet ou sem bateria no celular',
        'Outro problema'
    ];

    // ---------- Tela ----------
    function mostrarStatus(mensagem, sucesso) {
        const status = document.getElementById('ponto-status');
        if (!status) return;
        status.innerHTML = '';
        const div = document.createElement('div');
        div.className = 'alert ' + (sucesso ? 'alert-success' : 'alert-error');
        div.textContent = mensagem;
        status.appendChild(div);
    }

    function tagTipo(r) {
        let html = r.tipo === 'entrada'
            ? '<span class="tag tag-entrada">Entrada</span>'
            : '<span class="tag tag-saida">Saída</span>';
        if (r.origem === 'manual') html += ' <span class="tag tag-manual" title="Registrado pelo suporte">Manual</span>';
        return html;
    }

    function desenharTabela() {
        const tbody = document.getElementById('registros-tbody');
        const semRegistros = document.getElementById('sem-registros');
        if (!tbody) return;

        // Admin vê todos; voluntária vê só os próprios (mais recentes primeiro)
        let lista = D.registros()
            .filter(r => ehAdmin || r.email === usuario.email)
            .sort((a, b) => b.data_hora - a.data_hora);
        if (document.getElementById('ponto-status') && document.querySelector('.ponto-qr')) {
            lista = lista.slice(0, 5);   // tela de bater ponto: só os 5 mais recentes
        }

        tbody.innerHTML = '';
        semRegistros.style.display = lista.length ? 'none' : 'block';

        lista.forEach(r => {
            const tr = document.createElement('tr');
            if (ehAdmin) {
                const tdNome = document.createElement('td');
                tdNome.className = 'tabela-usuario';
                tdNome.textContent = D.nomeDe(r.email);
                tr.appendChild(tdNome);
            }
            const tdTipo = document.createElement('td');
            tdTipo.innerHTML = tagTipo(r);
            const tdData = document.createElement('td');
            tdData.className = 'tabela-data';
            tdData.textContent = new Date(r.data_hora).toLocaleString('pt-BR');
            tr.append(tdTipo, tdData);
            tbody.appendChild(tr);
        });
    }

    // ---------- QR Code com token de 5 minutos ----------
    let tokenAtual = null;   // { valor, expira }

    function gerarToken() {
        const bytes = new Uint8Array(16);
        crypto.getRandomValues(bytes);
        const valor = btoa(String.fromCharCode(...bytes)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
        tokenAtual = { valor, expira: Date.now() + VALIDADE_TOKEN_MS };

        // No sistema real o QR leva a BASE_URL/registrar_ponto/auto_qr/<token>.
        // Na demo ele aponta para esta página, com o token no endereço.
        const link = location.href.split('#')[0] + '#qr=' + valor;
        const qr = qrcode(0, 'M');
        qr.addData(link);
        qr.make();
        document.getElementById('qr-demo').innerHTML = qr.createSvgTag({ cellSize: 4, margin: 2, scalable: true });
        document.querySelector('.ponto-qr').classList.remove('qr-expirado');
    }

    function atualizarValidade() {
        const texto = document.getElementById('qr-validade');
        if (!texto || !tokenAtual) return;
        const restante = tokenAtual.expira - Date.now();
        if (restante <= 0) {
            texto.textContent = 'QR Code expirado. Recarregue a página para gerar outro.';
            document.querySelector('.ponto-qr').classList.add('qr-expirado');
            return;
        }
        const min = Math.floor(restante / 60000);
        const seg = String(Math.floor((restante % 60000) / 1000)).padStart(2, '0');
        texto.textContent = `O QR Code vale por 5 minutos (restam ${min}:${seg}).`;
    }

    // Faz o que a rota /auto_qr/<token> do Flask faz quando o celular lê o QR
    function simularLeitura() {
        if (!tokenAtual) return mostrarStatus('Token inválido!', false);
        if (tokenAtual.expira < Date.now()) return mostrarStatus('Token expirado!', false);

        const tipo = D.ultimoTipo(usuario.email) === 'entrada' ? 'saida' : 'entrada';
        const resultado = D.registrar(usuario.email, tipo, 'automatico');
        if (resultado.ok) {
            resultado.msg = `${tipo === 'entrada' ? 'Entrada' : 'Saida'} registrada com sucesso via QR Code!`;
        }
        mostrarStatus(resultado.msg, resultado.ok);
        desenharTabela();
    }

    // ---------- Chamado de suporte (voluntária) ----------
    function meuChamado() {
        return D.chamados()
            .filter(c => c.email === usuario.email)
            .sort((a, b) => b.criado_em - a.criado_em)[0] || null;
    }

    function mostrarChamado() {
        const form = document.getElementById('form-chamado');
        const andamento = document.getElementById('chamado-andamento');
        if (!form) return;
        const chamado = meuChamado();

        if (chamado && chamado.status === 'aberto') {
            const hora = new Date(chamado.criado_em).toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' });
            andamento.className = 'chamado-andamento aberto';
            andamento.textContent = `Chamado aberto às ${hora} (${chamado.motivo}). O suporte já foi avisado: aguarde, esta tela se atualiza sozinha.`;
            const dica = document.createElement('small');
            dica.className = 'demo-nota';
            dica.textContent = ' Na demo, saia e entre como Ada Lovelace (admin) para atender este chamado.';
            andamento.appendChild(dica);
            andamento.hidden = false;
            form.hidden = true;
            return;
        }

        form.hidden = false;
        const resolvidoHaPouco = chamado && chamado.status === 'resolvido'
            && (Date.now() - chamado.resolvido_em) < 3 * 60 * 60 * 1000;
        if (resolvidoHaPouco) {
            andamento.className = 'chamado-andamento resolvido';
            andamento.textContent = `Seu último chamado foi resolvido: ${chamado.resolucao.toLowerCase()}.`;
            andamento.hidden = false;
        } else {
            andamento.hidden = true;
        }
    }

    function abrirChamado(evento) {
        evento.preventDefault();
        const motivo = document.getElementById('motivo-chamado').value;
        if (!MOTIVOS_VALIDOS.includes(motivo)) return mostrarStatus('Escolha o motivo do chamado.', false);

        const lista = D.chamados();
        if (lista.some(c => c.email === usuario.email && c.status === 'aberto')) {
            return mostrarStatus('Você já tem um chamado aberto. O suporte já foi avisado.', false);
        }
        lista.push({
            id: Math.max(0, ...lista.map(c => c.id)) + 1,
            email: usuario.email,
            motivo,
            status: 'aberto',
            criado_em: Date.now(),
            resolvido_em: null,
            resolvido_por: null,
            resolucao: null
        });
        D.salvarChamados(lista);
        mostrarStatus('Chamado aberto! O suporte foi avisado e vai registrar seu ponto.', true);
        mostrarChamado();
    }

    function atualizarRelogio() {
        const relogio = document.getElementById('relogio');
        if (!relogio) return;
        const agora = new Date();
        const data = agora.toLocaleDateString('pt-BR', { weekday: 'long', day: '2-digit', month: 'long', year: 'numeric' });
        relogio.textContent = `${data} — ${agora.toLocaleTimeString('pt-BR')}`;
    }

    document.addEventListener('DOMContentLoaded', function () {
        desenharTabela();

        if (document.getElementById('qr-demo')) {
            gerarToken();
            atualizarValidade();
            atualizarRelogio();
            setInterval(function () { atualizarRelogio(); atualizarValidade(); }, 1000);
            document.getElementById('btn-simular-qr').addEventListener('click', simularLeitura);

            if (location.hash.startsWith('#qr=')) {
                mostrarStatus('Este QR Code é de demonstração. No sistema real, abrir o link registra o ponto; aqui, use o botão "Simular leitura do QR Code".', true);
            }
        }

        const form = document.getElementById('form-chamado');
        if (form) {
            form.addEventListener('submit', abrirChamado);
            mostrarChamado();
            // Se o chamado for resolvido em outra aba, a tela se atualiza sozinha
            window.addEventListener('storage', function () { mostrarChamado(); desenharTabela(); });
        }
    });
})();
