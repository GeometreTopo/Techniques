# Entreprise Géomètre Topo : mode d'emploi

Dépôt **public** : ici, des outils, des modèles et un exemple fictif. Les vraies fiches restent hors du dépôt (dossier local ou dépôt privé).

## Ce qui fonctionne
| Besoin | Commande (Python 3) |
|---|---|
| Relances dues | `python3 entreprise/outils/relances.py DOSSIER_DES_FICHES` |
| Devis en PDF | `python3 entreprise/outils/devis.py FICHE.json SORTIE.pdf` (il faut `pip install reportlab` et la police Liberation Serif) |
| Tests | `python3 -m unittest discover -s entreprise/tests` |

Le devis est refusé tant qu'un montant, sa validation, la validité, les conditions ou la commune manquent.
Après une relance envoyée, ajouter le palier (3, 7 ou 15) à `relances_faites` dans la fiche.

## Modèles seulement, sans outil pour l'instant
Demandes (`intake/`), créneaux (`creneaux/`), journal des échanges (`echanges/`). Rapports et proformas : à construire.

## Limites connues
- Rien n'est envoyé automatiquement : les outils listent et produisent, un humain envoie.
- Le devis n'a pas encore le logo.
- Les agents qui travaillent sur la branche vidéo ne voient pas ce dossier : leur `AGENTS.md` n'en parle pas.
