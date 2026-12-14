#!/bin/bash
# Reconstruit le jeu patché à partir de dump/ (résultat dans sortie/).
set -euo pipefail
P="$(cd "$(dirname "$0")" && pwd)"
IMG="$P/dump/Tengai Makyo - Ziria (Japan).img"
W="$P/build"
mkdir -p "$W" "$P/sortie"
tar -C "$P/outils/tenmatools" --exclude=.git -cf - . | tar -C "$W" -xf -
python3 -I "$P/outils/verifier.py"
python3 -I "$P/outils/disque.py" extraire "$IMG" "$W/tenma/tenma_02.iso"
rm -rf "$W/tenma/out"
podman run --rm -v "$W:/work" -v "$P/outils:/outils:ro" -v "$P/traduction:/trad:ro" -w /work/tenma tenma-build \
  python3 -I /outils/franciser.py /work/tenma /trad
podman run --rm -v "$W:/work" -w /work/tenma -e CMAKE_POLICY_VERSION_MINIMUM=3.5 tenma-build bash build.sh > "$W/build.log" 2>&1 \
  || { tail -30 "$W/build.log"; exit 1; }
S="$P/sortie/Tengai Ziria"
python3 -I "$P/outils/disque.py" injecter "$IMG" "$W/tenma/tenma_02_build.iso" "$S.img"
cp "${IMG%.img}.ccd" "$S.ccd"
cp "${IMG%.img}.sub" "$S.sub"
if grep -q "^PLEIN " "$W/build.log"; then echo "ATTENTION, textes non insérés (carte pleine) :"; grep "^PLEIN " "$W/build.log"; fi
echo "Prêt : $S.ccd"
