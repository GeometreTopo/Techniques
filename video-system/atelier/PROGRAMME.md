# Le programme de GPT, soir par soir

**À lire après `FIDELITE.md`.** Chaque ligne renvoie à une demande qui décrit chaque image : la caméra (côté, hauteur, distance, objectif, inclinaison), la place de chaque chose dans l'image, les personnages, les objets, le lieu, la lumière, et le mouvement que le studio fera.

## Un soir de travail, à 20 h
1. **D'abord ce qui est « à refaire »** : lire `retours` dans la demande, corriger seulement ce qui est dit.
2. **Puis la ligne du jour.** Charger la photo maîtresse (s'il y a le géomètre) et les fiches des personnages dans ImageGen, une image à la fois.
3. **Noter, refaire sous 19, trois essais au plus** (`FIDELITE.md`, section 9).
4. **Écrire** `manifeste.json` et `README.md` dans `livraisons/<demande>/`, puis dire au propriétaire quelles images déposer dans son Drive si elles ne sont pas passées dans GitHub.

Un soir manqué ? Le rattraper le lendemain, dans l'ordre. Limite d'images atteinte ? Livrer ce qui est fait, l'écrire dans `README.md`, et reprendre le lendemain.
Un jour sans ligne : les reprises, puis une avance sur le lendemain. **Il y a toujours deux semaines d'avance ici** : le studio ajoute la suite chaque dimanche.

## La semaine type
| Soir | Travail |
|---|---|
| Lundi, mardi | les images des films du jeudi et du week-end |
| Mercredi | les reprises, puis un décor de la bibliothèque (demande 010) |
| Jeudi, vendredi | les images du film suivant ; pour un personnage nouveau, sa fiche d'abord |
| Samedi, dimanche | la suite du film, les idées, et cinq lignes de bilan dans le `README.md` de la dernière demande : ce qui a marché, ce qui a coincé, la consigne qui a donné la meilleure image |

## Le tableau
Écrit par le studio à partir des demandes (`moteur/atelier.py programme`) : ne pas le modifier à la main.

<!-- tableau -->
### Semaine du 28 décembre 2026

| Soir | Demande | À faire |
|---|---|---|
| lundi 28 décembre | [001-references-du-geometre](demandes/001-references-du-geometre.json) | `1-borne-et-chaussure`, `2-mesure` |
| mardi 29 décembre | [001-references-du-geometre](demandes/001-references-du-geometre.json) | `3-accroupi`, `4-carnet`, `5-dos-debout`, `6-recepteur` |
| mercredi 30 décembre | [002-mangues-du-voisin](demandes/002-mangues-du-voisin.json) | `0-fiche-voisine`, `0-fiche-voisin`, `0-decor` |
| jeudi 31 décembre | [002-mangues-du-voisin](demandes/002-mangues-du-voisin.json) | `1-mur`, `2-chute`, `3-regards` |
| vendredi 1er janvier | [002-mangues-du-voisin](demandes/002-mangues-du-voisin.json) | `4-branche`, `5-racine`, `6-limite`, `7-partage` |
| samedi 2 janvier |  | reprises : toutes les images « à refaire », puis l'avance sur le lendemain |
| dimanche 3 janvier | [003-idees-du-trimestre](demandes/003-idees-du-trimestre.json) | 3 idées |

### Semaine du 4 janvier 2027

| Soir | Demande | À faire |
|---|---|---|
| lundi 4 janvier | [004-deux-titres-un-terrain](demandes/004-deux-titres-un-terrain.json) | `1-deux-chemises`, `2-fil-rouge`, `3-deux-mains`, `4-chute` |
| mardi 5 janvier | [003-idees-du-trimestre](demandes/003-idees-du-trimestre.json) | 2 idées |
| mardi 5 janvier | [005-contrat-sur-le-capot](demandes/005-contrat-sur-le-capot.json) | `1-capot`, `2-etude` |
| mercredi 6 janvier | [010-decors-du-pays](demandes/010-decors-du-pays.json) | `1-rue-du-quartier` |
| jeudi 7 janvier | [006-cinquante-premiers-metres](demandes/006-cinquante-premiers-metres.json) | `1-drone`, `2-laisse-de-mer` |
| vendredi 8 janvier | [006-cinquante-premiers-metres](demandes/006-cinquante-premiers-metres.json) | `3-geometre-plage`, `4-zenithal` |
| samedi 9 janvier | [007-vendu-deux-fois](demandes/007-vendu-deux-fois.json) | `0-fiche-acheteur`, `0-fiche-acheteuse`, `1-aube` |
| dimanche 10 janvier | [007-vendu-deux-fois](demandes/007-vendu-deux-fois.json) | `2-lui`, `3-elle` |

### Semaine du 11 janvier 2027

| Soir | Demande | À faire |
|---|---|---|
| lundi 11 janvier | [007-vendu-deux-fois](demandes/007-vendu-deux-fois.json) | `4-face-a-face`, `5-vendeur`, `6-deux-clotures`, `7-porte` |
| mardi 12 janvier | [010-decors-du-pays](demandes/010-decors-du-pays.json) | `2-piste-du-village` |
| mercredi 13 janvier | [010-decors-du-pays](demandes/010-decors-du-pays.json) | `3-parcelle-nue`, `4-bureau` |
| jeudi 14 janvier | [008-titre-foncier-perdu](demandes/008-titre-foncier-perdu.json) | `0-fiche-proprietaire`, `0-fiche-chevre`, `0-decor` |
| vendredi 15 janvier | [008-titre-foncier-perdu](demandes/008-titre-foncier-perdu.json) | `1-chevre`, `2-tiroir` |
| samedi 16 janvier | [008-titre-foncier-perdu](demandes/008-titre-foncier-perdu.json) | `3-recherche`, `4-tribunal` |
| dimanche 17 janvier | [008-titre-foncier-perdu](demandes/008-titre-foncier-perdu.json) | `5-ordonnance`, `6-guichet`, `7-coffre` |

### Semaine du 18 janvier 2027

| Soir | Demande | À faire |
|---|---|---|
| lundi 18 janvier |  | reprises : toutes les images « à refaire », puis l'avance sur le lendemain |
| mardi 19 janvier | [010-decors-du-pays](demandes/010-decors-du-pays.json) | `5-marche` |
| mercredi 20 janvier | [010-decors-du-pays](demandes/010-decors-du-pays.json) | `6-chantier` |
| jeudi 21 janvier | [009-quatre-panneaux](demandes/009-quatre-panneaux.json) | `1-service-foncier`, `2-sous-prefecture`, `3-mairie` |
| vendredi 22 janvier | [009-quatre-panneaux](demandes/009-quatre-panneaux.json) | `4-chefferie`, `5-doigt` |
| samedi 23 janvier |  | reprises : toutes les images « à refaire », puis l'avance sur le lendemain |
| dimanche 24 janvier |  | reprises : toutes les images « à refaire », puis l'avance sur le lendemain |
<!-- fin -->
