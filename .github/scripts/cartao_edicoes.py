#!/usr/bin/env python3
"""Põe em cada página de uma edição a linha que carrega o cartão "Ver todas as edições".

Uso: python3 .github/scripts/cartao_edicoes.py 2019 [2018 ...]

O cartão fica no canto inferior esquerdo, com o logo, o ano da edição e o link para o
site principal. Quem o desenha é /assets/js/cartao-edicoes.js; aqui só entra a linha
<script> logo antes de </body>, ou no fim do arquivo quando o tema não fecha o <body>
(caso de 2012 e 2013). Páginas que só redirecionam e arquivos sem <body> ficam como
estão. Rodar de novo não altera nada.
"""
import os
import re
import sys

LINHA = b'<script src="/assets/js/cartao-edicoes.js" defer></script>\n'
MARCA = b"/assets/js/cartao-edicoes.js"

# Bytes, e não texto: as edições antigas têm codificações diferentes.
FIM_DO_CORPO = re.compile(rb"</body\s*>", re.I)
COMECO_DO_CORPO = re.compile(rb"<body\b", re.I)
REDIRECIONA = re.compile(rb"<meta[^>]+http-equiv\s*=\s*[\"']?refresh", re.I)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for pasta in sys.argv[1:]:
        postas = ja_tinham = sem_corpo = redirecionam = 0
        for raiz, _, nomes in os.walk(pasta):
            for nome in nomes:
                if not nome.lower().endswith((".html", ".htm")):
                    continue
                caminho = os.path.join(raiz, nome)
                with open(caminho, "rb") as f:
                    conteudo = f.read()
                if MARCA in conteudo:
                    ja_tinham += 1
                    continue
                if REDIRECIONA.search(conteudo):
                    redirecionam += 1
                    continue
                fins = list(FIM_DO_CORPO.finditer(conteudo))
                if fins:
                    onde = fins[-1].start()
                    novo = conteudo[:onde] + LINHA + conteudo[onde:]
                elif COMECO_DO_CORPO.search(conteudo):
                    novo = conteudo + (b"" if conteudo.endswith(b"\n") else b"\n") + LINHA
                else:
                    sem_corpo += 1
                    continue
                with open(caminho, "wb") as f:
                    f.write(novo)
                postas += 1
        print(
            f"{pasta}: cartão posto em {postas} páginas"
            f" ({ja_tinham} já tinham, {redirecionam} só redirecionam, {sem_corpo} sem <body>)"
        )


if __name__ == "__main__":
    main()
