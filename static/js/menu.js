// Recolhe o menu do topo num botão quando os links não cabem ao lado do logo.
// Funciona para qualquer menu (público, voluntário ou admin) e qualquer largura de janela.
(function () {
    'use strict';

    const header = document.querySelector('.header');
    if (!header) return;
    const conteudo = header.querySelector('.header-content');
    const logo = header.querySelector('.logo');
    const nav = header.querySelector('.nav-menu');
    const botao = header.querySelector('.menu-toggle');
    if (!conteudo || !logo || !nav || !botao) return;

    function fechar() {
        header.classList.remove('menu-aberto');
        botao.setAttribute('aria-expanded', 'false');
        botao.setAttribute('aria-label', 'Abrir menu');
    }

    function ajustar() {
        // Mede com o menu na linha, como ele ficaria aberto ao lado do logo
        const estavaAberto = header.classList.contains('menu-aberto');
        header.classList.remove('menu-compacto', 'menu-aberto');
        const espacoEntre = 16;   // mesmo espaço do CSS entre logo e menu
        const naoCabe = logo.offsetWidth + nav.scrollWidth + espacoEntre > conteudo.clientWidth;
        header.classList.toggle('menu-compacto', naoCabe);
        if (naoCabe && estavaAberto) header.classList.add('menu-aberto');
        if (!naoCabe) fechar();
    }

    botao.addEventListener('click', function () {
        const aberto = header.classList.toggle('menu-aberto');
        botao.setAttribute('aria-expanded', String(aberto));
        botao.setAttribute('aria-label', aberto ? 'Fechar menu' : 'Abrir menu');
    });

    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') fechar();
    });

    document.addEventListener('click', function (e) {
        if (!header.contains(e.target)) fechar();
    });

    window.addEventListener('resize', ajustar);
    window.addEventListener('load', ajustar);   // ícones e o número de chamados mudam a largura
    ajustar();

    // Permite que outros scripts (ex.: a demo) peçam uma nova medição
    window.ajustarMenu = ajustar;
})();
