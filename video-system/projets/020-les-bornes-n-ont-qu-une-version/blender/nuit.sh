#!/bin/bash
# Rendu HD par tranches : nuit.sh SECONDES [plans]. Reprend là où le rendu s'est arrêté ; 720 × 1280, 8 échantillons, environ 35 s par image sur 4 cœurs.
S=${B3D:-/tmp/claude-0/s/735348525586/scratchpad/b3d}; B=~/blender/blender-5.2.6-linux-x64/blender; F=$(cd "$(dirname "$0")" && pwd)/film.py; FIN=$(( $(date +%s) + $1 )); shift; mkdir -p $S/rendu
[ -f $S/rendu/coins-p9.json ] || $B -b --factory-startup -P $F -- 9 --sortie $S/rendu --coins > /dev/null 2>&1
for p in ${@:-3 1 2 7 4 5 6 8 9}; do
  [ $(date +%s) -lt $FIN ] || break
  nice -n 5 $B -b --factory-startup -P $F -- $p --sortie $S/rendu --larg 720 --ech 8 --ecrans $S/ecrans --fin $FIN 2>&1 | grep -E "Error|Traceback|File \"|v-scène|v-pause|assert" | cut -c1-200
  echo "plan $p : $(ls $S/rendu | grep -c "^p${p}_[0-9]*.png") images, $(date +%H:%M)"
done
