#!/bin/bash
# appliquer.sh "chemin/Tengai Makyo - Ziria (Japan).img"
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"; IMG="$(readlink -f "${1:?indiquez le fichier .img}")"
ATTENDU=86c4fc7e8fe48729f50f7a2281581707f01ff0a7
[ "$(sha1sum "$IMG" | cut -d' ' -f1)" = "$ATTENDU" ] || { echo "Ce dump ne correspond pas (SHA-1 attendu $ATTENDU)."; exit 1; }
SRC="$(dirname "$IMG")"; OUT="$SRC/Tengai Ziria FR"; mkdir -p "$OUT"
PATCH="Tengai_Ziria_FR_v0.9.xdelta"
if command -v xdelta3 >/dev/null; then
  xdelta3 -d -f -B 370047216 -s "$IMG" "$ICI/$PATCH" "$OUT/Tengai Ziria FR.img"
else   # SteamOS n'a pas xdelta3 : on passe par un conteneur
  podman run --rm -v "$SRC:/src:ro" -v "$OUT:/out" -v "$ICI:/patch:ro" docker.io/library/debian:stable-slim bash -c \
    'apt-get update -qq && apt-get install -yqq xdelta3 >/dev/null && xdelta3 -d -f -B 370047216 -s "/src/$1" "/patch/$2" "/out/Tengai Ziria FR.img"' _ "$(basename "$IMG")" "$PATCH"
fi
cp "${IMG%.img}.ccd" "$OUT/Tengai Ziria FR.ccd"
[ -f "${IMG%.img}.sub" ] && cp "${IMG%.img}.sub" "$OUT/Tengai Ziria FR.sub"
echo "Terminé : $OUT/Tengai Ziria FR.ccd"
