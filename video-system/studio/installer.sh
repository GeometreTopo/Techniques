#!/usr/bin/env bash
# Dépendances du studio ; idempotent. Le modèle de relief (99 Mo) se télécharge seul au premier usage.
set -e
python3 -c "import numpy, PIL, onnxruntime" 2>/dev/null \
  || pip install -q numpy pillow onnxruntime 2>/dev/null || pip install -q --break-system-packages numpy pillow onnxruntime
python3 -c "import numpy, PIL, onnxruntime; print('studio : prêt')"
