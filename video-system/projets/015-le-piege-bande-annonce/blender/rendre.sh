#!/bin/bash
# 015 · sols en latérite (Blender 5.2 officiel, Cycles sur processeur, environ 12 min sur 4 cœurs) -> medias/sol/*.jpg
cd "$(dirname "$0")"; T=${TMPDIR:-/tmp}/sol015; mkdir -p "$T"; BL=${BLENDER:-$HOME/blender/blender-5.2.6-linux-x64/blender}
python3 masque.py "$T" 2>/dev/null; B="$BL -b --factory-startup -P sol.py --"; j(){ ffmpeg -v error -y -i "$T/$1.png" -q:v 2 "../medias/sol/$1.jpg"; }
$B "$T/m_piege.npy" "$T/plat.png" 0.0 1296 2304 20 && j plat
$B "$T/m_piege.npy" "$T/trou.png" -0.75 1296 2304 20 && j trou
$B "$T/m_lettres.npy" "$T/chute_{:02d}.png" -0.75 810 1440 14 24 218 "$T/temps.csv" && for i in $(seq -w 0 12); do j chute_$i; done
$B "$T/m_nom.npy" "$T/nom.png" 0.55 1296 2304 24 && j nom
