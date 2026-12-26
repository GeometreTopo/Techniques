#!/bin/bash
# 022 · bruitages calculés par Earshot : ceux de la 018, plus ceux de la maison. Dossier sons/ non versionné.
cd "$(dirname "$0")" && mkdir -p sons; A=../018-le-vendeur-presse
[ -f $A/sons/pouf.wav ] || bash $A/sons.sh
for f in $A/sons/*.wav; do ln -sf "../$f" sons/; done
mk(){ earshot make --sound "$2" -o "$PWD/sons/$1.wav" >/dev/null 2>&1 || echo "ÉCHEC $1 ($2)"; }
mk inter toggle/up & mk eteint toggle/down & mk drap cloth/rustle & mk drapeau cloth/flag & wait
mk bouchon cork/bottle & mk carton land/wood & mk coffret cupboard/shut & mk juge gavel/strike & wait
