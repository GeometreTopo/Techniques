# Entreprise Géomètre Topo : mode d'emploi

Dépôt **public** : ici, des outils, des modèles et un exemple fictif. Les vraies fiches restent hors du dépôt (dossier local ou dépôt privé).

## Ce qui fonctionne
| Besoin | Commande (Python 3) |
|---|---|
| Relances dues | `python3 entreprise/outils/relances.py DOSSIER_DES_FICHES` |
| Devis ou proforma en PDF | `python3 entreprise/outils/devis.py FICHE.json SORTIE.pdf` (il faut `pip install reportlab` et la police Liberation Serif) |
| Rapport d'intervention en PDF | `python3 entreprise/outils/rapport.py RAPPORT.json SORTIE.pdf` |
| Tests | `python3 -m unittest discover -s entreprise/tests` |

Le devis est refusé tant qu'un montant, sa validation, la validité, les conditions ou la commune manquent.
Après une relance envoyée, ajouter le palier (3, 7 ou 15) à `relances_faites` dans la fiche.

## Modèles seulement, sans outil pour l'instant
Demandes (`intake/`), créneaux (`creneaux/`), journal des échanges (`echanges/`). 

## Limites connues
- Rien n'est envoyé automatiquement : les outils listent et produisent, un humain envoie.
- Pas encore de bilan mensuel (contacts, devis acceptés).
- La police Liberation Serif est cherchée dans `/usr/share/fonts` (Linux) ; sur Windows, adapter `outils/mise_en_page.py`.
- Les agents qui travaillent sur la branche vidéo ne voient pas ce dossier : leur `AGENTS.md` n'en parle pas.

## Points de départ
- Proforma de morcellement : copier `modeles/proforma-morcellement.json`, saisir les montants et le client.
- Rapport : copier `modeles/rapport-intervention.json`, ajouter les photos à côté du fichier.
- Pièces et étapes par procédure : `parcours/procedures.json` (à vérifier avant dépôt).

Le nom du signataire se met dans le champ `signataire` de la fiche, jamais dans le code : le dépôt est public.
Charte : devis et proformas en bleu nuit (titres, filets) et noir (texte) ; autres documents en bleu nuit.
