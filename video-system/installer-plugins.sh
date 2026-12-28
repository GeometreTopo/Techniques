#!/usr/bin/env bash
# Outils tiers installés à la demande du propriétaire (20 décembre 2026, docs/PLUGINS.md), à relancer dans chaque nouvelle
# session (le conteneur est neuf). Les plugins Claude Code (Lemo-Opuscar, Ponytail, Earshot, Blender Skills) sont déclarés
# dans .claude/settings.json ; ce script installe les programmes qu'ils appellent et les outils hors plugin. Idempotent.
set -euo pipefail
command -v uv >/dev/null || { echo "uv manque : curl -LsSf https://astral.sh/uv/install.sh | sh" >&2; exit 1; }

# SkillSpector (NVIDIA, Apache 2.0) : analyse de sécurité d'un skill ou d'un plugin avant de l'installer
command -v skillspector >/dev/null || uv tool install -q --python 3.13 skillspector

# Earshot (Leonxlnx/earshot, MIT) : bruitages calculés sur processeur ; le plugin Claude Code appelle « earshot mcp »
command -v earshot >/dev/null || uv tool install -q "earshot[mcp] @ git+https://github.com/Leonxlnx/earshot"

# Agent Reach (Panniantong/Agent-Reach, MIT) : lecture seule de pages et de plateformes, canaux par défaut, sans connexion
# à un compte. Jamais le paquet PyPI du même nom (un autre projet).
if ! command -v agent-reach >/dev/null; then
  uv tool install -q https://github.com/Panniantong/Agent-Reach/releases/latest/download/agent-reach.zip
  agent-reach setup >/dev/null
fi

# FreeLLMAPI (tashfeenahmed/freellmapi, MIT) : installé dans ~/freellmapi, non démarré et jamais branché sur Claude Code.
# Il ne sert qu'avec des clés de fournisseurs que le propriétaire crée lui-même (formulaire sécurisé, jamais dans le chat).
if [ ! -d "$HOME/freellmapi/node_modules" ]; then
  [ -d "$HOME/freellmapi" ] || git clone -q --depth 1 https://github.com/tashfeenahmed/freellmapi.git "$HOME/freellmapi"
  (cd "$HOME/freellmapi" && npm install --no-audit --no-fund --loglevel=error)
fi
if [ ! -f "$HOME/freellmapi/.env" ]; then
  (umask 077; printf "ENCRYPTION_KEY=%s\nPORT=3001\n" "$(node -e 'console.log(require("crypto").randomBytes(32).toString("hex"))')" > "$HOME/freellmapi/.env")
fi

# Blender (pour Blender Skills, en mode script sans écran : blender -b -P script.py)
command -v blender >/dev/null || { apt-get install -y -q blender >/dev/null 2>&1 || echo "! Blender non installé (apt)"; }

# Trois skills de motion design (sa demande du 24 décembre 2026), à version fixée après analyse (docs/PLUGINS.md) : motionmaxxing (Apache 2.0), Cinetic Studio (MIT), reanimate (MIT)
skill() {                                                                       # dépôt, version, dossier dans le dépôt, nom
  local d="$HOME/.cache/geometre-topo/skills/$4"
  if [ "$(git -C "$d" rev-parse HEAD 2>/dev/null)" != "$2" ]; then
    rm -rf "$d"; git init -q "$d"; git -C "$d" fetch -q --depth 1 "https://github.com/$1" "$2"; GIT_LFS_SKIP_SMUDGE=1 git -C "$d" checkout -q FETCH_HEAD
  fi
  mkdir -p "$HOME/.claude/skills"; ln -sfn "$d/$3" "$HOME/.claude/skills/$4"
}
skill Tejashmakwana/motionmaxxing 8c8ec0f2a6f6c9a0da15cd24f7b1298ab298368c . motionmaxxing
skill Leonxlnx/cinetic 3f7836b6b7b49f09c4b9768d8930b1ca8004164b skills/cinetic-studio cinetic-studio
skill NiazMorshed2007/reanimate 3f7a55a2986a84ca2173e86ee9127eefe31d046d skills/reanimate reanimate
# reanimate a besoin de Bun ; Chromium et ffmpeg sont déjà sur la machine : pas de « playwright install »
command -v bun >/dev/null || npm install -g --silent bun

# Antigravity CLI et Gemini CLI (Google, sa demande du 25 décembre 2026) : avec une clé Gemini, que le proxy ajoute lui-même, jamais avec le compte Google du propriétaire (docs/OUTILS.md)
# Usage : GEMINI_API_KEY=proxy agy -p "…" ; GEMINI_API_KEY=proxy gemini --skip-trust -p "…"
command -v agy >/dev/null || [ -x "$HOME/.local/bin/agy" ] || curl -fsSL https://antigravity.google/cli/install.sh | bash >/dev/null
[ -f "$HOME/.gemini/antigravity-cli/settings.json" ] || { mkdir -p "$HOME/.gemini/antigravity-cli"; echo '{ "modelProvider": "gemini" }' > "$HOME/.gemini/antigravity-cli/settings.json"; }
command -v gemini >/dev/null || npm install -g --silent @google/gemini-cli

# Hyperframes (heygen-com, Apache 2.0, sa demande du 28 décembre 2026) : une page HTML devient une vidéo. Version fixée après analyse (docs/PLUGINS.md), sans script d'installation ; collecte, mise à jour et ajouts automatiques coupés par studio-hf.
if [ "$(hyperframes --version 2>/dev/null)" != 0.10.80 ]; then npm install -g --ignore-scripts --no-audit --no-fund --loglevel=error hyperframes@0.10.80; fi
mkdir -p "$HOME/.local/bin"; printf '#!/bin/sh\nexport HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_NO_UPDATE_CHECK=1 HYPERFRAMES_NO_AUTO_INSTALL=1 HYPERFRAMES_NO_OPTIONAL_INSTALL=1 DO_NOT_TRACK=1\nexec hyperframes "$@"\n' > "$HOME/.local/bin/studio-hf"; chmod +x "$HOME/.local/bin/studio-hf"

# FFmpeg 8.1 (BtbN, GPL, même demande), à côté de celui d'Ubuntu (6.1, 2023) que nos moteurs emploient : ffmpeg8, ffprobe8. Empreinte vérifiée.
if [ ! -x "$HOME/.local/opt/ffmpeg8/bin/ffmpeg" ]; then
  t=$(mktemp -d); n=ffmpeg-n8.1-latest-linux64-gpl-8.1; u=https://github.com/BtbN/FFmpeg-Builds/releases/download/latest
  curl -fsSL -o "$t/$n.tar.xz" "$u/$n.tar.xz"; curl -fsSL "$u/checksums.sha256" | grep " $n.tar.xz\$" | (cd "$t" && sha256sum -c --quiet)
  mkdir -p "$HOME/.local/opt"; tar xJf "$t/$n.tar.xz" -C "$HOME/.local/opt" && mv "$HOME/.local/opt/$n" "$HOME/.local/opt/ffmpeg8"; rm -rf "$t"
fi
for x in ffmpeg ffprobe; do ln -sfn "$HOME/.local/opt/ffmpeg8/bin/$x" "$HOME/.local/bin/${x}8"; done

echo "Prêt : skillspector, earshot, agent-reach, motionmaxxing, cinetic-studio, reanimate, agy, gemini, studio-hf (Hyperframes), ffmpeg8, FreeLLMAPI (~/freellmapi, arrêté), blender $(blender --version 2>/dev/null | head -1 | cut -d' ' -f2)"
