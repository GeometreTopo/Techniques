#!/usr/bin/env bash
# Agrandissement ×4 des illustrations (moteur/illustrations.py agrandir) : environnement Python à part, hors du dépôt.
# torch CPU + torchvision CPU (même index, sinon erreur « torchvision::nms ») + spandrel, et le modèle Real-ESRGAN anime 6B
# (BSD-3, xinntao/Real-ESRGAN) dont l'empreinte est vérifiée. Idempotent. Environ 1 Go sur le disque.
set -euo pipefail
D="${XDG_CACHE_HOME:-$HOME/.cache}/geometre-topo/agrandir"
mkdir -p "$D"
if [ ! -x "$D/bin/python" ]; then python3 -m venv "$D"; fi
if ! "$D/bin/python" -c "import torch, torchvision, spandrel" 2>/dev/null; then
  "$D/bin/pip" install -q --upgrade pip
  "$D/bin/pip" install -q torch torchvision --index-url https://download.pytorch.org/whl/cpu
  "$D/bin/pip" install -q spandrel pillow numpy
  "$D/bin/pip" install -q --force-reinstall --no-deps torchvision --index-url https://download.pytorch.org/whl/cpu
fi
M="$D/RealESRGAN_x4plus_anime_6B.pth"
EMP="f872d837d3c90ed2e05227bed711af5671a6fd1c9f7d7e91c911a61f155e99da"
if [ ! -f "$M" ] || [ "$(sha256sum "$M" | cut -d' ' -f1)" != "$EMP" ]; then
  curl -sSL -o "$M.tmp" https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.2.4/RealESRGAN_x4plus_anime_6B.pth
  [ "$(sha256sum "$M.tmp" | cut -d' ' -f1)" = "$EMP" ] || { rm -f "$M.tmp"; echo "empreinte du modèle inattendue" >&2; exit 1; }
  mv "$M.tmp" "$M"
fi
"$D/bin/python" -c "import torch, spandrel; print('torch', torch.__version__, '· spandrel', spandrel.__version__)"
echo "Python à utiliser : $D/bin/python -I moteur/illustrations.py agrandir|preparer …"
