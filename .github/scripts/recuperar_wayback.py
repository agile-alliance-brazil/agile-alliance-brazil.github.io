#!/usr/bin/env python3
"""Recupera do Wayback Machine o site de uma edição antiga da Agile Brazil.

Uso:
    python3 recuperar_wayback.py ANO [--ate AAAAMMDD] [--desde AAAAMMDD] [--tudo]

Consulta o índice do Wayback Machine (CDX) por tudo o que foi capturado em
agilebrazil.com/ANO/, escolhe para cada endereço a captura mais recente dentro
do período e grava o conteúdo original (sem a barra do Wayback) na pasta ANO/.

Por padrão só grava o que ainda não existe no repositório (arquivo ausente ou
com zero bytes). Com --tudo, regrava também o que já existe.

Não reescreve links: as páginas ficam como eram, apontando para
www.agilebrazil.com/ANO/..., que é onde este repositório é publicado.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = os.environ.get("WAYBACK_BASE", "https://web.archive.org").rstrip("/")
PAUSA = float(os.environ.get("WAYBACK_PAUSA", "0.7"))        # segundos entre downloads
MAX_ARQUIVOS = int(os.environ.get("WAYBACK_MAX", "4000"))
TEMPO_MIN = float(os.environ.get("WAYBACK_TEMPO_MIN", "0"))  # minutos de download; 0 = sem limite
AGENTE = "agilebrazil-recuperacao/1.0 (+https://github.com/agile-alliance-brazil/agile-alliance-brazil.github.io)"

# Endereços que não são conteúdo do site: feeds, API e telas do WordPress, comentários
IGNORAR = re.compile(
    r"/(feed|wp-json|wp-admin|trackback|embed)(/|$)|/xmlrpc\.php|/wp-login\.php|/wp-cron\.php|/wp-comments-post\.php|/comments/feed",
    re.I,
)
EXT_CONHECIDA = re.compile(r"\.[A-Za-z0-9]{1,5}$")


def buscar(url, tentativas=5):
    """GET com novas tentativas e espera crescente (o Wayback limita rajadas)."""
    espera = float(os.environ.get("WAYBACK_ESPERA", "3.0"))
    for n in range(1, tentativas + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": AGENTE, "Accept-Encoding": "identity"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            motivo = f"HTTP {e.code}"
        except Exception as e:  # rede, tempo esgotado
            motivo = type(e).__name__
        if n == tentativas:
            print(f"  ! desisti de {url} ({motivo})", flush=True)
            return None
        time.sleep(espera)
        espera = min(espera * 2, 60)


def listar_capturas(ano, desde, ate):
    consulta = urllib.parse.urlencode(
        {
            "url": f"agilebrazil.com/{ano}/",
            "matchType": "prefix",
            "output": "json",
            "fl": "timestamp,original,mimetype,statuscode,length",
            "filter": "statuscode:200",
            "from": desde,
            "to": ate,
        }
    )
    # sem o índice não há o que baixar: insiste por mais tempo antes de desistir
    bruto = buscar(f"{BASE}/cdx/search/cdx?{consulta}", tentativas=8)
    if bruto is None:
        sys.exit("Não consegui consultar o índice do Wayback Machine.")
    linhas = json.loads(bruto.decode("utf-8") or "[]")
    if not linhas:
        return []
    cab, dados = linhas[0], linhas[1:]
    return [dict(zip(cab, linha)) for linha in dados]


def destino_de(ano, original, mimetype):
    """Endereço original -> caminho do arquivo no repositório (ou None para ignorar)."""
    partes = urllib.parse.urlsplit(original)
    caminho = urllib.parse.unquote(partes.path)
    caminho = re.sub(r"/{2,}", "/", caminho)
    if not (caminho == f"/{ano}" or caminho.startswith(f"/{ano}/")):
        return None
    if IGNORAR.search(caminho) or ".." in caminho.split("/"):
        return None
    eh_html = "html" in (mimetype or "")
    if partes.query and eh_html:
        return None            # variações de página (?p=, ?replytocom=, ?lang=): fica só a versão limpa
    rel = caminho.lstrip("/")
    if rel == str(ano):
        rel += "/"
    if rel.endswith("/"):
        rel += "index.html"
    elif not EXT_CONHECIDA.search(rel):
        if not eh_html:
            return None
        rel += "/index.html"   # /2016/programa -> 2016/programa/index.html
    return rel


def escolher(ano, capturas):
    """Para cada arquivo de destino, a captura mais recente com conteúdo."""
    melhor = {}
    for c in capturas:
        rel = destino_de(ano, c["original"], c.get("mimetype"))
        if not rel:
            continue
        try:
            tamanho = int(c.get("length") or 0)
        except ValueError:
            tamanho = 0
        atual = melhor.get(rel)
        # prefere captura com corpo; entre as com corpo, a mais recente
        chave = (tamanho > 0, c["timestamp"])
        if atual is None or chave > atual[0]:
            melhor[rel] = (chave, c)
    return {rel: c for rel, (_, c) in melhor.items()}


def prioridade(rel):
    """Ordem de download: estilo e scripts, depois páginas, depois imagens, depois o resto.

    Se o tempo acabar no meio, o que já veio abre com o visual do site.
    """
    ext = os.path.splitext(rel)[1].lower()
    if ext in (".css", ".js"):
        return 0
    if ext in (".html", ".htm", ".php"):
        return 1
    if ext in (".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico", ".webp"):
        return 2
    return 3


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ano")
    ap.add_argument("--desde", default="")
    ap.add_argument("--ate", default="")
    ap.add_argument("--tudo", action="store_true", help="regrava também o que já existe")
    args = ap.parse_args()

    if not re.fullmatch(r"20\d\d", args.ano):
        sys.exit("ANO precisa ter quatro dígitos, por exemplo 2016.")
    ano = int(args.ano)
    desde = args.desde or f"{ano}0101"
    ate = args.ate or f"{ano + 1}0630"
    for nome, v in (("--desde", desde), ("--ate", ate)):
        if not re.fullmatch(r"\d{4,14}", v):
            sys.exit(f"{nome} precisa ser uma data no formato AAAAMMDD.")

    print(f"Edição {ano}: capturas de {desde} a {ate}", flush=True)
    capturas = listar_capturas(ano, desde, ate)
    escolhidas = escolher(ano, capturas)
    print(f"{len(capturas)} capturas no índice, {len(escolhidas)} arquivos distintos", flush=True)

    feitos, pulados, falhas, paginas = [], [], [], []
    inicio = time.monotonic()
    fila = sorted(escolhidas.items(), key=lambda item: (prioridade(item[0]), item[0]))
    restantes = 0
    for i, (rel, c) in enumerate(fila):
        if len(feitos) >= MAX_ARQUIVOS:
            print(f"Parei em {MAX_ARQUIVOS} arquivos (limite de segurança).")
            break
        # X.php pode já ter virado X.html (e X.php/ com o redirecionamento) numa rodada anterior
        ja_tem = (os.path.isfile(rel) and os.path.getsize(rel) > 0) or (rel.endswith(".php") and os.path.isdir(rel))
        if not args.tudo and ja_tem:
            pulados.append(rel)
            continue
        if TEMPO_MIN and time.monotonic() - inicio > TEMPO_MIN * 60:
            restantes = sum(
                1 for r, _ in fila[i:]
                if args.tudo or not ((os.path.isfile(r) and os.path.getsize(r) > 0) or (r.endswith(".php") and os.path.isdir(r)))
            )
            print(f"Tempo esgotado ({TEMPO_MIN:g} min): ficaram {restantes} arquivos para a próxima execução.", flush=True)
            break
        original = urllib.parse.quote(c["original"], safe=":/?&=%+,;@~!$'()*")
        corpo = buscar(f"{BASE}/web/{c['timestamp']}id_/{original}")
        time.sleep(PAUSA)
        if not corpo:
            falhas.append(rel)
            continue
        os.makedirs(os.path.dirname(rel) or ".", exist_ok=True)
        with open(rel, "wb") as f:
            f.write(corpo)
        feitos.append(rel)
        if rel.endswith(".html"):
            paginas.append((rel, c["timestamp"]))
        if len(feitos) % 25 == 0:
            print(f"  {len(feitos)} arquivos gravados…", flush=True)

    linhas = [
        f"## Wayback Machine: edição {ano}",
        "",
        f"- Período das capturas: {desde} a {ate}",
        f"- Arquivos gravados: **{len(feitos)}** ({len(paginas)} páginas HTML)",
        f"- Já existiam e foram mantidos: {len(pulados)}",
        f"- Não vieram (falha no download): {len(falhas)}",
    ]
    if restantes:
        linhas.append(f"- **Ficaram para a próxima execução (tempo esgotado): {restantes}.** Rode o workflow de novo para continuar: ele só baixa o que falta.")
    linhas.append("")
    if paginas:
        linhas += ["### Páginas recuperadas", ""] + [f"- `{rel}` (captura de {ts[:8]})" for rel, ts in paginas] + [""]
    if falhas:
        linhas += ["### Falhas", ""] + [f"- `{rel}`" for rel in falhas[:200]] + [""]
    resumo = "\n".join(linhas)
    print(resumo)
    saida = os.environ.get("GITHUB_STEP_SUMMARY")
    if saida:
        with open(saida, "a", encoding="utf-8") as f:
            f.write(resumo + "\n")
    with open(os.environ.get("WAYBACK_RESUMO", "/tmp/wayback-resumo.md"), "w", encoding="utf-8") as f:
        f.write(resumo + "\n")
    if not feitos:
        print("Nada novo para gravar.")


if __name__ == "__main__":
    main()
