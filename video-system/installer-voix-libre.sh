#!/usr/bin/env bash
# Voix libre (Chatterbox de Resemble AI, licence MIT) : environnement Python séparé, hors dépôt (video-system/.venv-voix/).
# Sans risque à relancer : seul ce qui manque est installé.
#   bash video-system/installer-voix-libre.sh
# Premier lancement : environ 1 Go de paquets (PyTorch pour processeur) ; les modèles (environ 3 Go) se téléchargent
# au premier usage de moteur/voix_libre.py. Mode d'emploi : docs/VOIX-LIBRE.md.
set -e
ICI="$(cd "$(dirname "$0")" && pwd)"; V="$ICI/.venv-voix"
[ -x "$V/bin/python" ] || python3 -m venv "$V"
"$V/bin/python" -c "import torch, torchaudio" 2>/dev/null || \
  "$V/bin/pip" install -q torch==2.6.0 torchaudio==2.6.0 --index-url https://download.pytorch.org/whl/cpu
"$V/bin/python" -c "import chatterbox, faster_whisper, librosa" 2>/dev/null || \
  "$V/bin/pip" install -q chatterbox-tts==0.1.7 faster-whisper librosa
"$V/bin/python" -c "import torch, chatterbox; print('Voix libre prête : Chatterbox, PyTorch', torch.__version__)"
echo "Usage : $V/bin/python $ICI/moteur/voix_libre.py projets/<projet> [--reference fichier.wav]"
