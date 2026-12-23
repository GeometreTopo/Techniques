#!/bin/bash
# 015 · bruitages de la bande-annonce, calculés par Earshot (aucun enregistrement tiers). Dossier sons/ non versionné.
cd "$(dirname "$0")" && mkdir -p sons && cd sons
mk(){ [ -s "$1.wav" ] || earshot make --sound "$2" -o "$1.wav" >/dev/null 2>"$1.err" && rm -f "$1.err" || echo "ÉCHEC $1 ($2): $(tail -1 $1.err)"; }
mk boom boom/deep & mk choc impact/classic & mk slam impact/slam & mk metal impact/metal & wait
mk roche break/rock & mk terre land/dirt & mk grondement rumble/quake & mk pas step/gravel & wait
mk spray spray_can/spray & mk marteau gavel/strike & mk crayon pencil/write & mk page page/turn & wait
mk souffle whoosh/fast & mk souffle_grave whoosh/deep & mk grue whoosh_big/deep & mk vif whoosh_fast/crisp & wait
mk braam braam/brass & mk braam2 braam/swell & mk sub sub_drop/long & mk cymbale_inv cymbal/reverse & wait
mk montee riser/air & mk montee2 riser/swell & mk tension riser/tension & mk bandes stop/tape & wait
mk faisceau laser/beam & mk scintille shine/glint & mk vent wind/open & mk oiseaux forest/morning & wait
mk declic camera/shutter & mk declic2 shutter/dslr & mk coeur heartbeat/pulse & mk bois tick/wood & wait
mk presse_m land/heavy & mk rouleau slide/panel & mk message notify/pair & mk tampon stamp/press & wait
