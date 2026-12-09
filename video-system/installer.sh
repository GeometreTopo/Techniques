#!/usr/bin/env bash
# Prépare l'environnement de rendu. Sans risque à relancer : seul ce qui manque est installé.
#   bash video-system/installer.sh
set -e
ICI="$(cd "$(dirname "$0")" && pwd)"
SUDO=""; if [ "$(id -u)" -ne 0 ] && command -v sudo >/dev/null; then SUDO="sudo"; fi

paquets=""
command -v ffmpeg >/dev/null || paquets="$paquets ffmpeg"
ldconfig -p 2>/dev/null | grep -q "libEGL.so.1" || paquets="$paquets libegl1"
ldconfig -p 2>/dev/null | grep -q "libGLESv2.so.2" || paquets="$paquets libgles2"
if [ -n "$paquets" ]; then
  echo "Paquets système :$paquets"
  $SUDO apt-get update -qq && $SUDO apt-get install -y -qq $paquets
fi

if ! python3 -c "import skia, numpy, PIL" 2>/dev/null; then
  pip install -q -r "$ICI/requirements.txt" 2>/dev/null || pip install -q --break-system-packages -r "$ICI/requirements.txt"
fi

python3 -c "import skia, numpy, PIL; print('Environnement prêt : skia', skia.__version__)"
ffmpeg -version | head -1
ls "$ICI/polices/"Inter-*.otf >/dev/null && echo "Polices Inter : ok"
