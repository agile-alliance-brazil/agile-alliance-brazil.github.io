#!/usr/bin/env python3
"""Prepara um site antigo feito em PHP para ser servido como arquivos estáticos.

Uso:
    python3 ajustar_php.py PASTA [PASTA...]        (ex.: 2011)

O GitHub Pages entrega arquivos .php como download, não como página. Para cada
página X.php (que na cópia recuperada já é HTML pronto), este script:

1. grava o conteúdo em X.html;
2. troca, em todas as páginas da pasta, os links para X.php por X.html
   (só quando X.html existe: links para xmlrpc.php e afins não são tocados);
3. deixa em X.php/ uma página mínima que redireciona para X.html, para o
   endereço antigo continuar funcionando;
4. se a pasta não tiver página inicial mas tiver pt/, cria um index.html que
   leva para pt/ (era o que o site original fazia).
"""
import os
import re
import shutil
import sys
from urllib.parse import unquote

LINK_PHP = re.compile(r"""(?P<attr>\b(?:href|src|action)\s*=\s*)(?P<q>["'])(?P<url>[^"']*?)\.php(?P<fim>(?:[?#][^"']*)?)(?P=q)""", re.I)
EXTERNO = re.compile(r"^(?:[a-z][a-z0-9+.-]*:)?//|^[a-z][a-z0-9+.-]*:", re.I)
PROPRIO = re.compile(r"^https?://(?:www\.)?agilebrazil\.com/", re.I)


def parece_html(dados):
    inicio = dados[:4000].lower()
    return any(m in inicio for m in (b"<html", b"<!doctype", b"<body", b"<head"))


def redireciona(destino):
    return (
        '<!doctype html>\n<html lang="pt-BR">\n<head>\n<meta charset="utf-8">\n'
        "<title>Agile Brazil</title>\n"
        f'<link rel="canonical" href="{destino}">\n'
        f'<meta http-equiv="refresh" content="0; url={destino}">\n'
        "</head>\n<body>\n"
        f'<p>Esta página mudou de endereço: <a href="{destino}">continuar</a>.</p>\n'
        "</body>\n</html>\n"
    )


def troca_links(texto, pasta_da_pagina, raiz_do_site):
    """Troca X.php por X.html só quando X.html existe de fato (página convertida).

    Links para .php que não é página nossa (xmlrpc.php do WordPress, página que
    não foi recuperada) ficam como estão.
    """
    trocas = 0

    def f(m):
        nonlocal trocas
        url = m.group("url")
        if EXTERNO.match(url) and not PROPRIO.match(url):
            return m.group(0)
        caminho = unquote(PROPRIO.sub("/", url))
        if caminho.startswith("/"):
            alvo = os.path.join(raiz_do_site, caminho.lstrip("/"))
        else:
            alvo = os.path.normpath(os.path.join(pasta_da_pagina, caminho))
        if not os.path.isfile(alvo + ".html"):
            return m.group(0)
        trocas += 1
        return f'{m.group("attr")}{m.group("q")}{url}.html{m.group("fim")}{m.group("q")}'

    return LINK_PHP.sub(f, texto), trocas


def ajustar(pasta):
    paginas = []
    for raiz, _, nomes in os.walk(pasta):
        for nome in nomes:
            if nome.lower().endswith(".php"):
                caminho = os.path.join(raiz, nome)
                with open(caminho, "rb") as f:
                    if parece_html(f.read()):
                        paginas.append(caminho)
    # 1 e 3: X.php -> X.html, e X.php/ passa a redirecionar
    for caminho in paginas:
        base = caminho[:-4]
        nome = os.path.basename(base)
        destino_html = base + ".html"
        if not os.path.exists(destino_html):
            shutil.copyfile(caminho, destino_html)
        os.remove(caminho)
        os.makedirs(caminho)
        alvo = "../" if nome.lower() == "index" else f"../{nome}.html"
        with open(os.path.join(caminho, "index.html"), "w", encoding="utf-8") as f:
            f.write(redireciona(alvo))
    # 2: links em todas as páginas
    raiz_do_site = os.path.dirname(os.path.abspath(pasta))
    trocas = 0
    for raiz, _, nomes in os.walk(pasta):
        if raiz.lower().endswith(".php"):
            continue
        for nome in nomes:
            if not nome.lower().endswith((".html", ".htm")):
                continue
            caminho = os.path.join(raiz, nome)
            with open(caminho, encoding="utf-8", errors="surrogateescape", newline="") as f:
                original = f.read()
            novo, n = troca_links(original, raiz, raiz_do_site)
            if n and novo != original:
                with open(caminho, "w", encoding="utf-8", errors="surrogateescape", newline="") as f:
                    f.write(novo)
                trocas += n
    # 4: página inicial
    criou_inicio = False
    inicio = os.path.join(pasta, "index.html")
    if not os.path.exists(inicio) and os.path.exists(os.path.join(pasta, "pt", "index.html")):
        with open(inicio, "w", encoding="utf-8") as f:
            f.write(redireciona("pt/"))
        criou_inicio = True
    print(f"{pasta}: {len(paginas)} páginas .php viraram .html, {trocas} links trocados"
          + (", página inicial criada (leva para pt/)" if criou_inicio else ""))


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for pasta in sys.argv[1:]:
        ajustar(pasta.rstrip("/"))


if __name__ == "__main__":
    main()
