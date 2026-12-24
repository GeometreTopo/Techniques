#!/bin/bash
# 019 · bruitages calculés par Earshot : ceux de la 014, plus quatre propres à ce film. Dossier sons/ non versionné.
cd "$(dirname "$0")" && mkdir -p sons; A=../014-un-piege-ne-se-voit-pas
[ -f $A/sons/oeil.wav ] || bash $A/sons.sh
for f in $A/sons/*.wav; do ln -sf "../$f" sons/; done
mk(){ earshot make --sound "$2" -o "$PWD/sons/$1.wav" >/dev/null 2>&1 || echo "ÉCHEC $1 ($2)"; }
mk pas step/twigs & mk canne land/dirt & mk bip notify/single & mk fini success/triad & wait
