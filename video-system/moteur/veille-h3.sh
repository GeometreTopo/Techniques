#!/bin/bash
# Alerte demandée par le propriétaire (24 décembre 2026) : le jour où MiniMax H3 pourra servir et se montrer partout dans le monde.
# Lancé à chaque cycle (docs/CYCLE-QUOTIDIEN.md, étape 1). Règles et raisons : docs/VIDEO-IA.md, « MiniMax H3 ».
connu='the European Union, the United Kingdom, the Republic of Korea and the United States of America.'
licence=$(curl -sfL -m 30 "${1:-https://huggingface.co/MiniMaxAI/MiniMax-H3/resolve/main/LICENSE}") || { echo "MiniMax H3 : licence illisible aujourd'hui, recontrôler demain"; exit 2; }
exclus=$(sed -n 's/.*“Excluded Territories” means \(.*[^ ]\) *$/\1/p' <<<"$licence")
if [ "$exclus" = "$connu" ]; then echo "MiniMax H3 : rien de nouveau, toujours interdit dans l'Union européenne, au Royaume-Uni, en Corée du Sud et aux États-Unis"
else echo "ALERTE MiniMax H3 : la licence a changé. Pays exclus maintenant : ${exclus:-aucun trouvé, relire la licence en entier}"; exit 1; fi
