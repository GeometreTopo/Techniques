#!/usr/bin/env bash
# Images générées pour illustrer les détails des scènes (moteur/images_ia.py) : Qwen-Image, licence Apache 2.0 (usage
# commercial permis), sur processeur, sans carte graphique. Tout est hors du dépôt, dans le cache. Idempotent.
#  - moteur : stable-diffusion.cpp (licence MIT, leejet), compilé à une version fixée ;
#  - modèles : Qwen-Image allégé Q3_K_S (QuantStack), lecteur de texte Qwen2.5-VL-7B Q3_K_S (mradermacher), VAE,
#    accélérateur Qwen-Image-Lightning 4 étapes V2.0 (lightx2v, Apache 2.0). Empreintes SHA-256 vérifiées. Environ 13,5 Go.
# Machine de la session (4 processeurs, 15 Go de mémoire) : la version complète du modèle (40 Go) n'y tient pas.
set -euo pipefail
D="${XDG_CACHE_HOME:-$HOME/.cache}/geometre-topo/images-ia"
VERSION_SD="f5917dd27b6297f65683d1d8aaabf1990dc21e60"
mkdir -p "$D/modeles"

if [ ! -x "$D/sdcpp/build/bin/sd-cli" ]; then
  if [ ! -d "$D/sdcpp/.git" ]; then
    git clone --recurse-submodules https://github.com/leejet/stable-diffusion.cpp "$D/sdcpp"
  fi
  git -C "$D/sdcpp" fetch -q origin "$VERSION_SD" 2>/dev/null || true
  git -C "$D/sdcpp" checkout -q "$VERSION_SD"
  git -C "$D/sdcpp" submodule update -q --init --recursive
  cmake -S "$D/sdcpp" -B "$D/sdcpp/build" -DCMAKE_BUILD_TYPE=Release -DGGML_NATIVE=ON > "$D/compilation.log"
  cmake --build "$D/sdcpp/build" -j"$(nproc)" --target sd-cli >> "$D/compilation.log"
fi

H=https://huggingface.co
while read -r EMP CHEMIN; do
  F="$D/modeles/$(basename "$CHEMIN")"
  if [ -f "$F" ] && [ "$(sha256sum "$F" | cut -d' ' -f1)" = "$EMP" ]; then continue; fi
  curl -sSL --retry 4 -C - -o "$F.tmp" "$H/$CHEMIN"
  [ "$(sha256sum "$F.tmp" | cut -d' ' -f1)" = "$EMP" ] || { rm -f "$F.tmp"; echo "empreinte inattendue : $CHEMIN" >&2; exit 1; }
  mv "$F.tmp" "$F"
done <<'LISTE'
64c7bc4206b892379b2f1594fd48da1279c1ae2bd0e3e5709794cbbd01eb5154 QuantStack/Qwen-Image-GGUF/resolve/main/Qwen_Image-Q3_K_S.gguf
a70580f0213e67967ee9c95f05bb400e8fb08307e017a924bf3441223e023d1f QuantStack/Qwen-Image-GGUF/resolve/main/VAE/Qwen_Image-VAE.safetensors
852490ed88a9ba349f4e97797c84f30114388a4b5eb68efa93834eb056493513 mradermacher/Qwen2.5-VL-7B-Instruct-GGUF/resolve/main/Qwen2.5-VL-7B-Instruct.Q3_K_S.gguf
3e43b9796143ef178dba96707a7c4ec6f882b8ca8afa37577186100d11ad67c5 lightx2v/Qwen-Image-Lightning/resolve/main/Qwen-Image-Lightning-4steps-V2.0-bf16.safetensors
LISTE

"$D/sdcpp/build/bin/sd-cli" --version 2>/dev/null | head -1 || true
echo "Prêt : python3 -I moteur/images_ia.py generer|lot …"
