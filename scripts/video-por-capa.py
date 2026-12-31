"""Troca por imagem de capa cada <video> cujo .mp4 não está na pasta do site.

Quando o .mp4 é adicionado em active-kids/, o vídeo volta sozinho.
"""
import pathlib
import re
import sys

pasta = pathlib.Path(sys.argv[1])
pagina = pasta / "index.html"
html = pagina.read_text(encoding="utf-8")

ALT = {
    "anim.mp4": "Active Kids sendo preparado",
    "ugc.mp4": "Criança tomando a bebida preparada ao lado da mãe",
}
# A capa do ugc.mp4 é um quadro da apresentadora falando: parada, não serve de foto.
IMAGEM = {"ugc.mp4": "img/final.jpg"}
# Textos que só fazem sentido com o vídeo no ar
SOBRAS = {
    "anim.mp4": r'<span class="tape">Assista[^<]*</span>',
    "ugc.mp4": r'<p class="note">Vídeo de apresentação[^<]*</p>',
}

for video in ("anim.mp4", "ugc.mp4"):
    arquivo = pasta / video
    if arquivo.is_file() and arquivo.stat().st_size:
        continue
    padrao = re.compile(
        r'<video [^>]*poster="([^"]+)"[^>]*>\s*<source src="' + re.escape(video) + r'"[^>]*>\s*</video>'
        r'(\s*<button class="veil".*?</button>)?',
        re.S,
    )
    html, trocas = padrao.subn(
        lambda m: f'<img class="capa" src="{IMAGEM.get(video, m.group(1))}" alt="{ALT[video]}" loading="lazy">', html
    )
    if trocas != 1:
        sys.exit(f"Não achei o vídeo {video} na página ({trocas} trocas).")
    html = re.sub(SOBRAS[video], "", html)

if 'class="capa"' in html:
    html = html.replace(
        "</head>",
        "<style>.vsl .capa,.ugc .player .capa{display:block;width:100%;aspect-ratio:9/16;object-fit:cover}"
        ".ugc .player .capa{aspect-ratio:1/1;max-height:430px}</style>\n</head>",
        1,
    )
pagina.write_text(html, encoding="utf-8")
