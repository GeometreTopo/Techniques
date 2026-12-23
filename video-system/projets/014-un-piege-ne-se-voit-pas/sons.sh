#!/bin/bash
# 014 · bruitages du film, calculés par Earshot (plugin installé, aucun enregistrement tiers). Dossier sons/ non versionné.
cd "$(dirname "$0")" && mkdir -p sons && cd sons
mk(){ earshot make --sound "$2" -o "$1.wav" ${3:-} >/dev/null 2>"$1.err" && rm -f "$1.err" || echo "ÉCHEC $1 ($2): $(tail -1 $1.err)"; }
mk boom boom/deep & mk choc impact/classic & mk choc2 impact/deep & mk slam impact/slam & mk metal impact/metal & wait
mk grille gate/metal & mk tampon stamp/press & mk marteau gavel/strike & mk arrache paper/rip & mk toile cloth/tear & wait
mk souffle whoosh/fast & mk souffle_grave whoosh/deep & mk grue whoosh_big/deep & mk vif whoosh_fast/crisp & mk glisse whoosh/soft & wait
mk porte door/opening & mk clochette bell/shop & mk scintille shine/glint & mk bulle pop/mouth & mk punaise dart/hit & wait
mk loquet lock/latch & mk livre book/open & mk page page/turn & mk livre_ferme book/shut & mk bois tick/wood & wait
mk coup_bois knock/hollow & mk clou hammer/nail & mk feutre marker/whiteboard & mk pieces coins/floor & mk declic camera/shutter & wait
mk declic2 shutter/dslr & mk message notify/pair & mk bandes stop/tape & mk scratch record/scratch & mk braam braam/brass & wait
mk braam2 braam/hit & mk montee riser/build & mk tension riser/tension & mk cymbale_inv cymbal/reverse & mk sub sub_drop/long & wait
mk grondement rumble/quake & mk vent wind/open & mk oiseaux forest/morning & mk rouleau slide/panel & mk retour reverse_swell/dark & wait
mk caisse cash_register/open & mk coeur heartbeat/pulse & mk machoire ratchet/wrench & mk presse_m land/heavy & mk oeil water/plop & wait
