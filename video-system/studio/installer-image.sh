#!/usr/bin/env bash
# L'image clé chez nous (étape 13 b) : Ming-Image 0.2 (licence MIT) dans stable-diffusion.cpp (MIT), sur processeur. Idempotent.
# Une fois par session : environ 20 min de compilation et 15,4 Go de modèles, hors du dépôt, empreintes vérifiées.
# Un seul téléchargement à la fois : Hugging Face refuse parfois (429), on attend alors une minute, quatre fois au plus.
set -euo pipefail
D="${XDG_CACHE_HOME:-$HOME/.cache}/geometre-topo/images-ia-2"; S="$D/sdcpp"; M="$D/modeles"
VERSION=400a53052b71177602590abfb33f8a39829d7d0a
mkdir -p "$M"
ICI="$(dirname "$(readlink -f "$0")")"; CPU="$(python3 -c "import sys; sys.path.insert(0, '$ICI'); import image; print(image.processeur())")"
if [ -x "$S/build/bin/sd-cli" ] && [ "$(cat "$D/processeur.txt" 2>/dev/null)" != "$CPU" ]; then
  echo "Autre processeur qu'à la compilation : la partie calcul se recompile (quelques minutes)."
  rm -rf "$S/build/ggml/src/CMakeFiles/ggml-cpu.dir" "$S/build/bin/sd-cli"
fi
if [ ! -x "$S/build/bin/sd-cli" ]; then
  [ -d "$S/.git" ] || git init -q "$S"
  cd "$S"; git remote get-url origin >/dev/null 2>&1 || git remote add origin https://github.com/leejet/stable-diffusion.cpp
  GIT_LFS_SKIP_SMUDGE=1 git fetch -q --depth 1 origin "$VERSION"; GIT_LFS_SKIP_SMUDGE=1 git checkout -q "$VERSION"
  git submodule update -q --init --depth 1 ggml thirdparty/libwebp thirdparty/libwebm thirdparty/opus
  cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DGGML_NATIVE=ON > "$D/compilation.log" 2>&1
  cmake --build build -j"$(nproc)" --target sd-cli >> "$D/compilation.log" 2>&1
  printf '%s\n' "$CPU" > "$D/processeur.txt"
fi
X=https://huggingface.co/Xylolabs/Ming-Image-0.2-Design-GGUF/resolve/818784e3b73a4568c24673b8ec197fa378332352
V=https://huggingface.co/Comfy-Org/Ming-Image/resolve/6d403d8d73dcad7de33d60c856ceeb1e6a90e591/vae
prendre() {
  [ ! -f "$M/$2" ] || return 0
  for i in 1 2 3 4 5; do curl -sSfL -C - -o "$M/$2.tmp" "$3" && break; [ "$i" = 5 ] && exit 1; sleep 60; done
  echo "$1  $M/$2.tmp" | sha256sum -c --status || { rm -f "$M/$2.tmp"; echo "empreinte inattendue : $2" >&2; exit 1; }
  mv "$M/$2.tmp" "$M/$2"
}
prendre e7ff01708d504f7bf4dbf7f5815adde57bab9a40e7f563ab6ad1acace4464917 tokenizer.json "$X/tokenizer.json"
prendre 7f5bed402dc8c77dc2e0ab1929a85d4df433b7cf7b599dfa8c353da98db0b90a ming_image_vae_bf16.safetensors "$V/ming_image_vae_bf16.safetensors"
prendre 3a4ee41e91d5dacb68d68a2ca111529a67dac85ce7fdecbd13c4a318ae7a6e48 Ming-Image-0.2-Design-Q6_K.gguf "$X/Ming-Image-0.2-Design-Q6_K.gguf"
prendre ebcff8665d357bc571bd2e1c7bbbe4950027bed4c49fd4a8ebdb5df4bd35f167 Ming-Image-0.2-Design-TE-Q3_K_M.gguf "$X/Ming-Image-0.2-Design-TE-Q3_K_M.gguf"
"$S/build/bin/sd-cli" -M dgl --script "$ICI/image.dgl" --check
echo "image : prête"
