#!/usr/bin/env python3
"""Troca links absolutos para o próprio site por caminhos a partir da raiz.

Uso:
    python3 normalizar_links.py PASTA [PASTA...]        (ex.: 2016 2017 2018)

As edições feitas em WordPress escrevem todos os endereços por extenso
(http://www.agilebrazil.com/2016/wp-content/...). Numa página servida por HTTPS o
navegador bloqueia CSS e JavaScript pedidos por http://, e a página aparece sem estilo.
Com o caminho a partir da raiz (/2016/wp-content/...) a página funciona em qualquer
domínio em que o repositório esteja publicado.

Só mexe em endereços do próprio site que apontam para a raiz ou para a pasta de uma
edição (/20xx/...). Endereços canônicos e de compartilhamento (rel="canonical",
og:url) continuam por extenso, agora com https.

Páginas que pedem recursos de outros sites por http:// (jQuery do Google, vídeos do
Vimeo e do YouTube) ganham uma linha no <head> que manda o navegador pedir tudo por
https; sem ela esses recursos também são bloqueados.
"""
import os
import re
import sys

SITE = r"https?:(?:\\?/){2}(?:www\.)?agilebrazil\.com"
# /20xx/…, ou a raiz quando o endereço termina logo depois do domínio
ALVO = re.compile(SITE + r"(?P<resto>(?:\\?/)20\d\d(?=[\\/\"'?#\s)<]|$)|(?:\\?/)?(?=[\"'\s)<]|$))")
MANTER = re.compile(r"<(?:link|meta)\b[^>]*(?:rel=[\"'](?:canonical|shortlink)[\"']|property=[\"']og:url[\"'])[^>]*>", re.I)


def normalizar(texto):
    guardados = []

    def guarda(m):
        guardados.append(re.sub(r"http://((?:www\.)?agilebrazil\.com)", r"https://\1", m.group(0)))
        return f"\x00{len(guardados) - 1}\x00"

    texto = MANTER.sub(guarda, texto)

    def troca(m):
        resto = m.group("resto")
        if resto in ("", "/", "\\/"):
            return "\\/" if "\\/" in m.group(0) else "/"
        return resto

    texto, n = ALVO.subn(troca, texto)
    texto = re.sub(r"\x00(\d+)\x00", lambda m: guardados[int(m.group(1))], texto)
    return texto, n


RECURSO_HTTP = re.compile(r"<(?:script|iframe|img|link|embed|source|object)\b[^>]*\b(?:src|href|data)\s*=\s*[\"']http://", re.I)
CABECA = re.compile(r"<head\b[^>]*>", re.I)
META_HTTPS = '<meta http-equiv="Content-Security-Policy" content="upgrade-insecure-requests">'


def pedir_tudo_por_https(texto):
    """Insere no <head> a instrução para o navegador trocar http:// por https:// nos recursos."""
    if "upgrade-insecure-requests" in texto or not RECURSO_HTTP.search(texto):
        return texto, 0
    m = CABECA.search(texto)
    if not m:
        return texto, 0
    return texto[: m.end()] + "\n" + META_HTTPS + texto[m.end():], 1


def main():
    pastas = sys.argv[1:]
    if not pastas:
        sys.exit(__doc__)
    total_arquivos = total_trocas = total_https = 0
    for pasta in pastas:
        for raiz, _, nomes in os.walk(pasta):
            for nome in nomes:
                if not nome.lower().endswith((".html", ".htm", ".css", ".js")):
                    continue
                caminho = os.path.join(raiz, nome)
                with open(caminho, encoding="utf-8", errors="surrogateescape", newline="") as f:
                    original = f.read()
                novo, n = normalizar(original)
                h = 0
                if nome.lower().endswith((".html", ".htm")):
                    novo, h = pedir_tudo_por_https(novo)
                    total_https += h
                if (n or h) and novo != original:
                    with open(caminho, "w", encoding="utf-8", errors="surrogateescape", newline="") as f:
                        f.write(novo)
                    total_arquivos += 1
                    total_trocas += n
    print(f"{total_trocas} endereços normalizados em {total_arquivos} arquivos; "
          f"{total_https} páginas passaram a pedir recursos externos por https")


if __name__ == "__main__":
    main()
