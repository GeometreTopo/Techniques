# Opérations Géomètre Topo : règles pour les agents

Ce dossier prépare le fonctionnement de l'entreprise. **Dépôt public** : aucune donnée client, aucun montant réel, aucun plan de terrain réel, aucun numéro complet.

## Rôles
| Agent | Rôle |
|---|---|
| Opérations (Claude) | catalogue, fiches dossiers, devis et proformas, relances, rapports |
| GPT | visuels et textes de prospection, dans `contenus/` seulement |
| Créneaux et accueil | disponibilités, journal des échanges, sans données personnelles |

## Règles
- Aucun montant n'est inventé. Un prix absent vaut `null` et reste « à définir » jusqu'à la saisie d'Alain.
- Aucun nom de client dans un titre, un nom de fichier ou une branche. Identifiant seulement : `DOS-AAAA-NNN`.
- Toute réponse à un client est relue par Alain avant envoi.
- Ne jamais écrire « conforme », ni promettre un prix, un délai ou une issue juridique.
- Les PDF suivent la charte : Liberation Serif 13 pt, bleu nuit #0D1B4B sur blanc, filets fins.
- Le dépôt privé `operations` recevra les vraies fiches. Ce dossier ne contient que des modèles.

## Ordre de travail
1. Lire `catalogue/services.json` et `modeles/`.
2. Créer une fiche dans le dépôt privé, jamais ici.
3. Mettre à jour `relances/calendrier.md` seulement avec des identifiants.
