#!/usr/bin/env bash
# Moteurs de VoiceStudio dont les poids autorisent l'usage commercial (licence Apache 2.0) : Qwen3-TTS et VoxCPM2,
# dans video-system/.venv-studio/ (hors dépôt). Sert à moteur/voix_studio.py. Sans risque à relancer.
# PyTorch 2.11 : VoxCPM 2.0.3 a besoin de torch.jit.script, qui n'existe plus dans les versions suivantes.
set -e
cd "$(dirname "$0")"
V=.venv-studio
[ -x "$V/bin/python" ] || python3 -m venv "$V"
"$V/bin/python" -c "import torch, torchaudio" 2>/dev/null || \
  "$V/bin/pip" install -q "torch==2.11.*" "torchaudio==2.11.*" --index-url https://download.pytorch.org/whl/cpu
"$V/bin/python" -c "import qwen_tts, voxcpm" 2>/dev/null || \
  "$V/bin/pip" install -q numpy qwen-tts==0.1.1 voxcpm==2.0.3 "torchcodec>=0.14" \
    --extra-index-url https://download.pytorch.org/whl/cpu
"$V/bin/python" -c "import torch, qwen_tts, voxcpm; print('Moteurs VoiceStudio prêts : Qwen3-TTS et VoxCPM2, PyTorch', torch.__version__)" 2>/dev/null
