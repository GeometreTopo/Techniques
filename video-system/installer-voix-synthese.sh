#!/usr/bin/env bash
# Parler-TTS (voix de synthèse décrite par un texte, licence Apache 2.0) dans video-system/.venv-synthese/ (hors dépôt).
# Sert seulement à créer une nouvelle voix de référence pour Chatterbox (moteur/voix_synthese.py). Sans risque à relancer.
set -e
cd "$(dirname "$0")"
V=.venv-synthese
[ -x "$V/bin/python" ] || python3 -m venv "$V"
"$V/bin/python" -c "import torch" 2>/dev/null || \
  "$V/bin/pip" install -q torch==2.6.0 torchaudio==2.6.0 --index-url https://download.pytorch.org/whl/cpu
"$V/bin/python" -c "import parler_tts" 2>/dev/null || "$V/bin/pip" install -q parler-tts==0.2.3 soundfile
# Le tokenizer du modèle demande un protobuf récent ; pip signale un conflit avec descript-audiotools, sans effet ici.
"$V/bin/pip" install -q -U "protobuf>=5.26" 2>/dev/null || true
"$V/bin/python" -c "import parler_tts, torch; print('Voix de synthèse prête : Parler-TTS, PyTorch', torch.__version__)"
