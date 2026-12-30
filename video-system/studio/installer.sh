#!/usr/bin/env bash
# Dépendances du studio ; idempotent. Le modèle de relief (99 Mo) se télécharge seul au premier usage.
set -e
paquets="numpy pillow onnxruntime moderngl"
ldconfig -p | grep -q libEGL.so.1 || { apt-get update -qq || true; apt-get install -y -qq libegl1 libgl1-mesa-dri >/dev/null; }
python3 -c "import numpy, PIL, onnxruntime, moderngl" 2>/dev/null \
  || pip install -q $paquets 2>/dev/null || pip install -q --break-system-packages $paquets
python3 -c "import numpy, PIL, onnxruntime, moderngl; moderngl.create_context(standalone=True, backend='egl'); print('studio : prêt')"
