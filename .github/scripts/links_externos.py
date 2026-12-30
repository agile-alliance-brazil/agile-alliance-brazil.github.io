#!/usr/bin/env python3
"""Faz os links para outros sites abrirem em nova aba (target="_blank").

Uso: python3 .github/scripts/links_externos.py 2019 [2018 ...]

Externo é todo endereço http(s) fora de agilebrazil.com, www.agilebrazil.com e do
endereço do Pages. Os sistemas à parte (submissoes., inscricoes.) contam como externos.
Só o atributo target muda: comentários, <script> e <style> ficam como estão. Rodar de
novo não altera nada.
"""
import html
import os
import re
import sys
from urllib.parse import urlparse

PROPRIOS = {"agilebrazil.com", "www.agilebrazil.com", "agile-alliance-brazil.github.io"}

# Bytes, e não texto: as edições antigas têm codificações diferentes.
TRECHO = re.compile(
    rb"<!--.*?-->|<(script|style|textarea)\b.*?</\1\s*>"
    rb"|(?P<link><a(?=\s)(?:[^>\"']|\"[^\"]*\"|'[^']*')*>)",
    re.I | re.S)
ATRIBUTO = re.compile(
    rb"\s*([^\s=>\"'/]+)(?:\s*=\s*(\"[^\"]*\"|'[^']*'|[^\s>\"']+))?|.", re.S)


def externo(href):
    try:
        url = urlparse(html.unescape(href.decode("utf-8", "replace")).strip())
        host = url.hostname
    except ValueError:
        return False
    return url.scheme in ("", "http", "https") and bool(host) and host not in PROPRIOS


def ajustar(m):
    tag = m.group("link")
    # "<" dentro da tag é sinal de aspas sem fechar: melhor não mexer.
    if tag is None or b"<" in tag[1:]:
        return m.group(0)
    href = alvo = None
    for a in ATRIBUTO.finditer(tag, 2, len(tag) - 1):
        nome = (a.group(1) or b"").lower()
        if nome == b"href" and href is None and a.group(2):
            href = a.group(2).strip(b"\"'")
        elif nome == b"target" and alvo is None:
            alvo = a
    if not href or not externo(href):
        return tag
    if alvo is None:
        return tag[:2] + b' target="_blank"' + tag[2:]
    if (alvo.group(2) or b"").strip(b"\"'").lower() == b"_blank":
        return tag
    return tag[:alvo.start(1)] + b'target="_blank"' + tag[alvo.end():]


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for pasta in sys.argv[1:]:
        paginas = links = 0
        for raiz, _, nomes in os.walk(pasta):
            for nome in nomes:
                if not nome.lower().endswith((".html", ".htm")):
                    continue
                caminho = os.path.join(raiz, nome)
                with open(caminho, "rb") as f:
                    antes = f.read()
                trocas = 0

                def contar(m):
                    nonlocal trocas
                    novo = ajustar(m)
                    trocas += novo != m.group(0)
                    return novo

                depois = TRECHO.sub(contar, antes)
                if trocas:
                    with open(caminho, "wb") as f:
                        f.write(depois)
                    paginas += 1
                    links += trocas
        print(f"{pasta}: {links} links em {paginas} páginas")


if __name__ == "__main__":
    main()
