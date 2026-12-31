#!/usr/bin/env bash
# Junta o build da loja (dist/) com a página do Active Kids.
#   dist/index.html -> dist/loja.html  (a loja segue nas rotas antigas)
#   active-kids/*   -> dist/           (vira a página inicial)
set -euo pipefail
cd "$(dirname "$0")/.."

[ -f dist/index.html ] || { echo "Falta dist/index.html: rode o build antes."; exit 1; }

# Nunca publicar a página com arquivo faltando
faltando=0
for f in $(grep -oE '(src|href|poster)="(img|fonts)/[^"]+"|(src|href)="[a-z0-9_-]+\.mp4"|url\((img|fonts)/[^)]+\)' active-kids/index.html \
           | sed -E 's/^[a-z]+="//; s/^url\(//; s/["\)]$//' | sort -u); do
  case "$f" in *.mp4) [ -s "active-kids/$f" ] || echo "Sem active-kids/$f: entra a imagem de capa no lugar do vídeo."; continue;; esac
  [ -s "active-kids/$f" ] || { echo "Falta active-kids/$f"; faltando=1; }
done
[ "$faltando" = 0 ] || exit 1

mv dist/index.html dist/loja.html
cp -R active-kids/. dist/
python3 scripts/video-por-capa.py dist
echo "Site montado: $(find dist -type f | wc -l) arquivos."
