#!/bin/bash
# Outils de cinéma (docs/CINEMA.md), idempotent : OpenCV pour moteur/cinema.py ; OpenCV et torchvision pour moteur/detourage.py
# (dans .venv-voix : lancer d'abord installer-voix-libre.sh) ; Blender 5.2 officiel dans ~/blender (400 Mo, somme vérifiée).
set -e; cd "$(dirname "$0")"
python3 -c "import cv2" 2>/dev/null || python3 -m pip install -q --break-system-packages opencv-python-headless
if [ -x .venv-voix/bin/python ]; then
  .venv-voix/bin/python -c "import cv2" 2>/dev/null || uv pip install -q --python .venv-voix/bin/python opencv-python-headless
  .venv-voix/bin/python -c "import torchvision" 2>/dev/null || uv pip install -q --python .venv-voix/bin/python "torchvision==0.21.0" --index-url https://download.pytorch.org/whl/cpu
else echo "détourage : lancer d'abord installer-voix-libre.sh"; fi
V=5.2.6; B=$HOME/blender/blender-$V-linux-x64; F=blender-$V-linux-x64.tar.xz; U=https://download.blender.org/release/Blender5.2
if [ ! -x "$B/blender" ]; then
  mkdir -p "$HOME/blender"; cd "$HOME/blender"; curl -fsS -O "$U/$F"; curl -fsS "$U/blender-$V.sha256" | grep " $F\$\| \*$F\$" | sha256sum -c -; tar xf "$F"; rm "$F"
fi
echo "Cinéma : OpenCV $(python3 -c 'import cv2; print(cv2.__version__)'), $("$B/blender" --version 2>/dev/null | head -1)"
