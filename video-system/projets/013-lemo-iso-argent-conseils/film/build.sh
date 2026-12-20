#!/bin/sh
# 013 · rebuild the whole film in one command: timeline from the voice, picture, score + foley + voice, master.
# Needs the Lemo-Opuscar library (sh <plugin>/skills/lemo-opuscar/scripts/setup.sh, then … setup.sh deps).
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
LIB=${LIB:-$HOME/lemo-opuscar}; export LIB
[ -f "$LIB/core/render/video.mjs" ] || { echo "set LIB to the Lemo-Opuscar library folder"; exit 1; }
python3 "$HERE/tools/timeline.py"
cd "$LIB"
"$LIB/.venv/bin/python" core/audio/sampler.py --need "$HERE/mix.py"
node core/render/events.mjs "$HERE" --size 1080x1920
node core/render/video.mjs "$HERE" --fps 24 --workers 3 --size 1080x1920 --out "$HERE/out/video.mp4"
"$LIB/.venv/bin/python" "$HERE/mix.py"
sh "$HERE/tools/master.sh" "$HERE/out/video.mp4" "$HERE/out/mix.wav" "$HERE/out/013-lemo-iso-argent-conseils.mp4"
python3 "$HERE/tools/srt.py"
