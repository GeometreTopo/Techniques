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

## Demandes, créneaux, bilan
`DONNEES` est une copie du dépôt privé `GeometreTopo/operations`.

| Besoin | Commande (`python3 entreprise/outils/gestion.py DONNEES …`) |
|---|---|
| Noter une demande | `demande --source whatsapp --commune X --service SRV-05 --besoin "..."` |
| Ouvrir le dossier | `dossier DEM-2027-001` |
| Ajouter une plage | `creneau 2027-01-05 09:00 10:00 visite` |
| Réserver | `reserver 2027-01-05 09:00 DEM-2027-001` |
| Plages libres | `libres` |
| Bilan du mois en PDF | `bilan 2027-01 SORTIE.pdf` |

Pour le bilan, renseigner `date_envoi_devis` et `date_acceptation` dans les fiches. Après modification, faire un commit dans le dépôt privé.
Le journal des échanges n'a encore qu'un modèle (`echanges/`).

Installation : `pip install -r entreprise/requirements.txt`.

## Limites connues
- Deux appareils hors ligne peuvent créer le même numéro de demande : à régler avant tout usage à plusieurs.
- Les changements de statut ne sont pas contrôlés (un dossier peut sauter des étapes).
- Rien n'est envoyé automatiquement : les outils listent et produisent, un humain envoie.
- La police Liberation Serif est cherchée dans `/usr/share/fonts` (Linux) ; sur Windows, adapter `outils/mise_en_page.py`.
- Les agents qui travaillent sur la branche vidéo ne voient pas ce dossier : leur `AGENTS.md` n'en parle pas.

## Points de départ
- Proforma de morcellement : copier `modeles/proforma-morcellement.json`, saisir les montants et le client.
- Rapport : copier `modeles/rapport-intervention.json`, ajouter les photos à côté du fichier.
- Pièces et étapes par procédure : `parcours/procedures.json` (à vérifier avant dépôt).

Le nom du signataire se met dans le champ `signataire` de la fiche, jamais dans le code : le dépôt est public.
Charte : devis et proformas en bleu nuit (titres, filets) et noir (texte) ; autres documents en bleu nuit.
