#!/usr/bin/env bash
# Dépendances du studio ; idempotent. Le modèle de relief (99 Mo) et ceux de la netteté (35 Mo) se téléchargent seuls au premier usage.
# --tout : en plus, le moteur de rendu, les voix (environ 2 Go, puis 8 Go de modèles au premier usage) et les bruitages. Les images : installer-image.sh, à part.
set -e
if [ "${1:-}" = --tout ]; then
  ( cd "$(dirname "$0")/.."; bash installer.sh; bash installer-voix-libre.sh; bash installer-voix-studio.sh )
  command -v earshot >/dev/null || [ -x "$HOME/.local/bin/earshot" ] || uv tool install -q "earshot[mcp] @ git+https://github.com/Leonxlnx/earshot"
fi
paquets="numpy pillow onnxruntime moderngl opencv-python-headless"
ldconfig -p | grep -q libEGL.so.1 || { apt-get update -qq || true; apt-get install -y -qq libegl1 libgl1-mesa-dri >/dev/null; }
python3 -c "import numpy, PIL, onnxruntime, moderngl, cv2" 2>/dev/null \
  || pip install -q $paquets 2>/dev/null || pip install -q --break-system-packages $paquets
python3 -c "import numpy, PIL, onnxruntime, moderngl, cv2; moderngl.create_context(standalone=True, backend='egl'); print('studio : prêt')"
