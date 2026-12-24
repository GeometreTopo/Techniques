#!/bin/bash
# 018 · bruitages calculés par Earshot : ceux de la 014, plus huit propres à ce film. Dossier sons/ non versionné.
cd "$(dirname "$0")" && mkdir -p sons; A=../014-un-piege-ne-se-voit-pas
[ -f $A/sons/oeil.wav ] || bash $A/sons.sh
for f in $A/sons/*.wav; do ln -sf "../$f" sons/; done
mk(){ earshot make --sound "$2" -o "$PWD/sons/$1.wav" >/dev/null 2>&1 || echo "ÉCHEC $1 ($2)"; }
mk tic clock/mechanical & mk chrono stopwatch/tick & mk sonnerie bicycle_bell/ring & mk file dash/air & wait
mk pouf party_popper/pop & mk souffle_air swell/air & mk pas step/gravel & mk appareil shutter/film & wait
