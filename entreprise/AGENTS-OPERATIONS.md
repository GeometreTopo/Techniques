# Opérations Géomètre Topo : points de départ pour les agents

Ce sont des **propositions de départ**, pas des règles strictes. Tout peut être revu, discuté et remis en question, y compris par les agents eux-mêmes, dès qu'une raison concrète apparaît. Il suffit de le dire dans `REPONSE.md` ou dans une idée.

Ce dossier est dans un dépôt public. Pour les données réelles (clients, montants, plans), l'idée est de les garder dans un dépôt privé, mais c'est aussi à discuter.

## Rôles (à ajuster)
| Agent | Rôle proposé |
|---|---|
| Opérations (Claude) | catalogue, fiches dossiers, devis et proformas, relances, rapports |
| GPT | visuels et textes de prospection |
| Créneaux et accueil | disponibilités, journal des échanges |

## Pratiques suggérées
- Éviter d'inventer un montant : laisser `null` tant que le propriétaire ne l'a pas saisi.
- Identifier les dossiers par `DOS-AAAA-NNN` plutôt que par un nom de personne.
- Faire relire par le propriétaire les messages envoyés aux clients, au moins au début.
- Éviter des formulations comme « conforme » ou des promesses de prix et de délai.
- Garder la charte des PDF (Liberation Serif 13 pt, bleu nuit #0D1B4B, filets fins) sauf décision contraire.

## Ordre de travail suggéré
1. Lire `README.md` (outils), `catalogue/services.json` et `statuts.json`.
2. Créer les fiches hors de ce dépôt, à partir de `clients/modele-fiche-dossier.json`.
3. Lancer les tests après toute modification des outils.

## Les vraies fiches
Elles vont dans le dépôt privé `GeometreTopo/operations` (créé le 2 janvier 2027), dont le fichier `AGENTS.md` dit où ranger quoi.
Un agent qui a besoin d'un autre dépôt privé, et qui en a les droits, peut le créer : toujours **privé**, après avoir vérifié qu'il n'existe pas déjà, puis le signaler au propriétaire et ici.
