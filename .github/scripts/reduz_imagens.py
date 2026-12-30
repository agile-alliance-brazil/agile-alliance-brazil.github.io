#!/usr/bin/env python3
"""Reduz imagens grandes: lado maior até 1920 px; JPEG com qualidade 82, PNG regravado sem perdas.

Uso: python3 .github/scripts/reduz_imagens.py [--aplicar] 2025 [2024 ...]
Sem --aplicar só mostra o que faria. Precisa do Pillow (pip install pillow).

Só mexe em JPEG acima de 400 KB e em PNG acima de 400 KB com mais de 1920 px; troca o
arquivo apenas quando o novo fica pelo menos 20% menor. Nomes e caminhos não mudam, e
rodar de novo não altera nada.
"""
import io, os, sys
from PIL import Image, ImageOps
Image.MAX_IMAGE_PIXELS = None
LADO, QUAL, MINIMO = 1920, 82, 400_000

def novo_conteudo(p):
    im = Image.open(p); fmt = im.format; orig = im.size
    if getattr(im, "is_animated", False):
        return None, orig, orig
    icc = im.info.get("icc_profile")
    buf = io.BytesIO()
    if fmt == "JPEG":
        im = ImageOps.exif_transpose(im)
        if im.mode not in ("RGB", "L"):
            im = im.convert("RGB")
        if max(im.size) > LADO:
            im.thumbnail((LADO, LADO), Image.LANCZOS)
        kw = dict(quality=QUAL, optimize=True, progressive=True)
        if icc: kw["icc_profile"] = icc
        im.save(buf, "JPEG", **kw)
    elif fmt == "PNG":
        if max(im.size) <= LADO:
            return None, orig, orig
        if im.mode == "P":
            im = im.convert("RGBA" if "transparency" in im.info else "RGB")
        im.thumbnail((LADO, LADO), Image.LANCZOS)
        kw = dict(optimize=True)
        if icc: kw["icc_profile"] = icc
        im.save(buf, "PNG", **kw)
    else:
        return None, orig, orig
    return buf.getvalue(), orig, im.size

def main():
    aplicar = "--aplicar" in sys.argv
    pastas = [a for a in sys.argv[1:] if not a.startswith("--")]
    antes = depois = 0; linhas = []
    for pasta in pastas:
        for d, _, fs in os.walk(pasta):
            for f in sorted(fs):
                if not f.lower().endswith((".jpg", ".jpeg", ".png")): continue
                p = os.path.join(d, f)
                if os.path.islink(p): continue
                tam = os.path.getsize(p)
                if tam < MINIMO: continue
                try:
                    dados, orig, nova = novo_conteudo(p)
                except Exception as e:
                    linhas.append((0, f"  ERRO {p}: {e}")); continue
                if dados is None or len(dados) > tam * 0.8: continue
                antes += tam; depois += len(dados)
                linhas.append((tam - len(dados), f"  {tam/1e6:5.1f} MB {orig[0]}x{orig[1]} -> {len(dados)/1e3:6.0f} KB {nova[0]}x{nova[1]}  {p}"))
                if aplicar:
                    with open(p, "wb") as fh: fh.write(dados)
    for _, l in sorted(linhas, reverse=True)[:int(os.environ.get("MOSTRAR", "14"))]: print(l)
    print(f"{'alteradas' if aplicar else 'seriam alteradas'}: {len(linhas)} imagens | antes {antes/1e6:.1f} MB | depois {depois/1e6:.1f} MB | economia {(antes-depois)/1e6:.1f} MB")

main()
