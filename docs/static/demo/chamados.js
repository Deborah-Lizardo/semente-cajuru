// Tela "Chamados de Suporte" do admin na demo: mesmas regras de routes/support_routes.py.
(function () {
    'use strict';

    if (!window.DemoSemente) return;   // sem login: o demo.js já redirecionou
    const D = window.DemoSemente;
    const admin = D.usuarioAtual();

    function mostrarStatus(mensagem, sucesso) {
        const status = document.getElementById('ponto-status');
        status.innerHTML = '';
        const div = document.createElement('div');
        div.className = 'alert ' + (sucesso ? 'alert-success' : 'alert-error');
        div.textContent = mensagem;
        status.appendChild(div);
    }

    function celula(texto, classe) {
        const td = document.createElement('td');
        if (classe) td.className = classe;
        td.textContent = texto;
        return td;
    }

    function botao(texto, classe, aoClicar) {
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'btn ' + classe;
        b.textContent = texto;
        b.addEventListener('click', aoClicar);
        return b;
    }

    function resolver(id, acao) {
        const lista = D.chamados();
        const chamado = lista.find(c => c.id === id);
        if (!chamado) return mostrarStatus('Chamado não encontrado.', false);
        if (chamado.status !== 'aberto') return mostrarStatus('Este chamado já foi resolvido.', false);

        const nome = D.nomeDe(chamado.email);
        const pergunta = acao === 'nenhum'
            ? `Encerrar o chamado de ${nome} sem registrar ponto?`
            : `Registrar ${acao === 'entrada' ? 'a ENTRADA' : 'a SAÍDA'} de ${nome} agora?`;
        if (!confirm(pergunta)) return;

        let resolucao = 'Resolvido sem registro de ponto';
        if (acao !== 'nenhum') {
            const resultado = D.registrar(chamado.email, acao, 'manual');
            if (!resultado.ok) return mostrarStatus(resultado.msg, false);
            resolucao = `${acao === 'entrada' ? 'Entrada' : 'Saída'} registrada manualmente`;
        }

        chamado.status = 'resolvido';
        chamado.resolvido_em = Date.now();
        chamado.resolvido_por = admin.nome;
        chamado.resolucao = resolucao;
        D.salvarChamados(lista);
        mostrarStatus(`Chamado resolvido: ${resolucao.toLowerCase()}.`, true);
        desenhar();
    }

    function desenhar() {
        const todos = D.chamados();
        const abertos = todos.filter(c => c.status === 'aberto').sort((a, b) => a.criado_em - b.criado_em);
        const resolvidos = todos.filter(c => c.status === 'resolvido')
            .sort((a, b) => b.resolvido_em - a.resolvido_em).slice(0, 20);

        const tAbertos = document.getElementById('abertos-tbody');
        const tResolvidos = document.getElementById('resolvidos-tbody');
        tAbertos.innerHTML = '';
        tResolvidos.innerHTML = '';
        document.getElementById('sem-abertos').style.display = abertos.length ? 'none' : 'block';
        document.getElementById('sem-resolvidos').style.display = resolvidos.length ? 'none' : 'block';

        abertos.forEach(c => {
            const tr = document.createElement('tr');
            tr.append(
                celula(D.nomeDe(c.email), 'tabela-usuario'),
                celula(c.motivo),
                celula(new Date(c.criado_em).toLocaleString('pt-BR'), 'tabela-data')
            );
            const sugerida = D.ultimoTipo(c.email) === 'entrada' ? 'saida' : 'entrada';
            const outra = sugerida === 'entrada' ? 'saida' : 'entrada';
            const nome = t => (t === 'entrada' ? 'Entrada' : 'Saída');
            const acoes = document.createElement('td');
            acoes.className = 'chamado-acoes';
            acoes.append(
                botao(nome(sugerida), 'btn-primary', () => resolver(c.id, sugerida)),
                botao(nome(outra), 'btn-secondary', () => resolver(c.id, outra)),
                botao('Encerrar sem registro', 'btn-link', () => resolver(c.id, 'nenhum'))
            );
            tr.appendChild(acoes);
            tAbertos.appendChild(tr);
        });

        resolvidos.forEach(c => {
            const tr = document.createElement('tr');
            tr.append(
                celula(D.nomeDe(c.email), 'tabela-usuario'),
                celula(c.motivo),
                celula(c.resolucao + (c.resolvido_por ? ` (por ${c.resolvido_por})` : '')),
                celula(new Date(c.resolvido_em).toLocaleString('pt-BR'), 'tabela-data')
            );
            tResolvidos.appendChild(tr);
        });

        D.atualizarBadge();
    }

    document.addEventListener('DOMContentLoaded', function () {
        desenhar();
        // Chamados abertos em outra aba aparecem na hora
        window.addEventListener('storage', desenhar);
    });
})();
