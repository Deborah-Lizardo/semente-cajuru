"""Gera a demo estática (pasta docs/) para o GitHub Pages.

As páginas são renderizadas a partir dos MESMOS templates do Flask, então o
visual da demo é o mesmo do sistema. Depois, os links viram caminhos
relativos (.html) e o que dependia do banco passa a usar dados fictícios em
JavaScript (demo/demo.js e demo/ponto.js).

Uso (na raiz do projeto):  python demo/gerar_demo.py
Não precisa de MySQL: nenhuma página da demo consulta o banco.
"""
import os
import posixpath
import re
import shutil
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
os.environ.setdefault("SECRET_KEY", "somente-para-gerar-a-demo")

from app import app  # noqa: E402
from routes import support_routes  # noqa: E402

# A demo não usa banco: o número de chamados no menu vem do demo.js
support_routes.contar_chamados_abertos = lambda: 0

DOCS = os.path.join(RAIZ, "docs")
DEMO = os.path.join(RAIZ, "demo")

# Marcadores trocados pelo nome/e-mail de quem "entrou" na demo
NOME, EMAIL = "__DEMO_NOME__", "__DEMO_EMAIL__"

# (arquivo de saída, rota do Flask, papel na sessão)
PAGINAS = [
    ("index.html", "/", None),
    ("transparencia.html", "/transparencia", None),
    ("cadastro.html", "/cadastro", None),
    ("login.html", "/auth/login", None),
    ("voluntario/dashboard.html", "/voluntario/dashboard", "voluntario"),
    ("voluntario/comunicacao.html", "/voluntario/comunicacao", "voluntario"),
    ("voluntario/perfil.html", "/voluntario/perfil", "voluntario"),
    ("voluntario/ponto.html", "/registrar_ponto/", "voluntario"),
    ("voluntario/historico.html", "/registrar_ponto/historico", "voluntario"),
    ("admin/dashboard.html", "/admin/dashboard", "admin"),
    ("admin/voluntarios.html", "/admin/voluntarios", "admin"),
    ("admin/atividades.html", "/admin/atividades", "admin"),
    ("admin/transparencia.html", "/admin/transparencia", "admin"),
    ("admin/ponto.html", "/registrar_ponto/", "admin"),
    ("admin/historico.html", "/registrar_ponto/historico", "admin"),
    ("admin/chamados.html", "/suporte/chamados", "admin"),
]


def destino(rota, papel):
    """Arquivo da demo correspondente a uma rota do Flask."""
    fixas = {
        "/": "index.html",
        "/transparencia": "transparencia.html",
        "/cadastro": "cadastro.html",
        "/auth/login": "login.html",
        "/auth/logout": "sair.html",
        "/suporte/chamados": "admin/chamados.html",
    }
    if rota in fixas:
        return fixas[rota]
    if rota.startswith("/voluntario/"):
        return "voluntario/" + rota.split("/")[2] + ".html"
    if rota.startswith("/admin/"):
        return "admin/" + rota.split("/")[2] + ".html"
    if rota.startswith("/registrar_ponto"):
        pasta = "admin" if papel == "admin" else "voluntario"
        return f"{pasta}/historico.html" if rota.rstrip("/").endswith("historico") else f"{pasta}/ponto.html"
    return None


def relativo(alvo, origem):
    return posixpath.relpath(alvo, posixpath.dirname(origem) or ".")


def ajustar_links(html, arquivo, papel):
    def troca(m):
        attr, rota = m.group(1), m.group(2)
        if rota.startswith("/static/"):
            return f'{attr}="{relativo(rota[1:], arquivo)}"'
        alvo = destino(rota, papel)
        return f'{attr}="{relativo(alvo, arquivo)}"' if alvo else m.group(0)

    return re.sub(r'(href|src|action)="(/[^"]*)"', troca, html)


def trocar_marcadores(html):
    # Em atributos (value="...") fica o texto padrão; o demo.js preenche depois
    html = html.replace(f'value="{NOME}"', 'value="" data-demo-valor="nome"')
    html = html.replace(f'value="{EMAIL}"', 'value="" data-demo-valor="email"')
    html = html.replace(NOME, '<span data-demo="nome"></span>')
    return html.replace(EMAIL, '<span data-demo="email"></span>')


def adaptar_ponto(html):
    """Troca o QR Code e o JavaScript do servidor pela versão de demonstração."""
    html = html.replace(
        '<img src="/registrar_ponto/qr_code" alt="QR Code de Ponto">',
        '<div id="qr-demo" role="img" aria-label="QR Code de Ponto"></div>',
    )
    html = html.replace(
        '<small>O QR Code vale por 5 minutos.</small>',
        '<small id="qr-validade">O QR Code vale por 5 minutos.</small>\n'
        '            <button type="button" class="btn btn-primary" id="btn-simular-qr">'
        'Simular leitura do QR Code</button>\n'
        '            <small class="demo-nota">Na versão real, o celular lê o QR Code e abre o link com o token.</small>',
    )
    return remover_script_da_api(html)


def remover_script_da_api(html):
    """Tira o <script> que chamava a API do Flask (a demo usa os scripts próprios)."""
    return re.sub(r"<script>(?:(?!</script>).)*?(URL_HISTORICO|URL_CHAMADOS_DADOS|ehAdmin).*?</script>", "", html, flags=re.S)


def renderizar(rota, papel):
    cliente = app.test_client()
    if papel:
        with cliente.session_transaction() as s:
            s.update(usuario_logado=True, usuario_id=0, tipo=papel, nome=NOME, email=EMAIL)
    resposta = cliente.get(rota)
    assert resposta.status_code == 200, f"{rota} devolveu {resposta.status_code}"
    return resposta.get_data(as_text=True)


def gerar():
    if os.path.isdir(DOCS):
        shutil.rmtree(DOCS)
    os.makedirs(DOCS)

    shutil.copytree(os.path.join(RAIZ, "static"), os.path.join(DOCS, "static"))
    pasta_demo = os.path.join(DOCS, "static", "demo")
    os.makedirs(pasta_demo)
    for nome in ("demo.js", "demo.css", "ponto.js", "chamados.js", "qrcode.js"):
        shutil.copy(os.path.join(DEMO, nome), pasta_demo)

    for arquivo, rota, papel in PAGINAS:
        html = renderizar(rota, papel)
        if rota.startswith("/registrar_ponto"):
            html = adaptar_ponto(html)
        elif rota == "/suporte/chamados":
            html = remover_script_da_api(html)
        html = ajustar_links(html, arquivo, papel)
        html = trocar_marcadores(html)

        static = relativo("static/demo", arquivo)
        css = f'    <link rel="stylesheet" href="{static}/demo.css">\n</head>'
        html = html.replace("</head>", css, 1)

        papel_attr = papel or "publico"
        html = html.replace("<body>", f'<body data-demo-papel="{papel_attr}" data-demo-raiz="{relativo(".", arquivo)}">', 1)

        scripts = f'<script src="{static}/demo.js"></script>\n'
        if rota.startswith("/registrar_ponto"):
            scripts += f'<script src="{static}/qrcode.js"></script>\n<script src="{static}/ponto.js"></script>\n'
        elif rota == "/suporte/chamados":
            scripts += f'<script src="{static}/chamados.js"></script>\n'
        html = html.replace("</body>", scripts + "</body>", 1)

        caminho = os.path.join(DOCS, *arquivo.split("/"))
        os.makedirs(os.path.dirname(caminho), exist_ok=True)
        with open(caminho, "w", encoding="utf-8", newline="\n") as f:
            f.write(html)
        print("gerado:", arquivo)

    # Página de saída: limpa o "login" da demo e volta ao início
    with open(os.path.join(DOCS, "sair.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(
            '<!DOCTYPE html>\n<html lang="pt-BR"><head><meta charset="UTF-8"><title>Saindo...</title>\n'
            "<script>sessionStorage.removeItem('demoUsuario');"
            "sessionStorage.setItem('demoAviso', 'Logout realizado com sucesso!');"
            "location.replace('index.html');</script>\n"
            '</head><body><a href="index.html">Voltar ao início</a></body></html>\n'
        )

    # Sem isso o GitHub Pages ignora pastas que começam com "_"
    open(os.path.join(DOCS, ".nojekyll"), "w").close()
    print("\nDemo gerada em", DOCS)


if __name__ == "__main__":
    gerar()
