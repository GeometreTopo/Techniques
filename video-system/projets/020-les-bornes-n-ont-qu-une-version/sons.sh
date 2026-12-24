#!/bin/bash
# 020 · bruitages calculés par Earshot : ceux de la 014, plus ceux du terrain. Dossier sons/ non versionné.
cd "$(dirname "$0")" && mkdir -p sons; A=../014-un-piege-ne-se-voit-pas
[ -f $A/sons/oeil.wav ] || bash $A/sons.sh
for f in $A/sons/*.wav; do ln -sf "../$f" sons/; done
mk(){ earshot make --sound "$2" -o "$PWD/sons/$1.wav" >/dev/null 2>&1 || echo "ÉCHEC $1 ($2)"; }
mk feuilles1 step/leaves & mk feuilles2 step/grass & mk brindilles step/twigs & mk terre land/dirt & wait
mk pointe tick/metal & mk doigt tap/fingertip & mk bip countdown/beep & mk ok notify/single & mk frotte cloth/rustle & mk plein_vent wind/open & mk arbres wind/trees & mk foret forest/morning & mk tape book/place & wait
