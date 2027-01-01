# Géomètre Topo : ébauche de plan, entreprise automatisée

Date : 2 janvier 2027. Statut : ébauche à valider par le propriétaire.
Ce dépôt est **public** : ce fichier ne contient aucune donnée client, aucun montant et aucun plan de terrain réel.

## 1. État des lieux du compte GitHub

- Compte : GeometreTopo. Dépôt `Techniques` : branche `main` (README seul) ; le travail vidéo vit sur `claude/video-production-system-izs0tn`.
- Agents déjà décrits dans `AGENTS.md` : Claude « le studio », Claude « le chantier », GPT (images, idées), agents « plans » (tracés anonymes).
- Règle déjà posée : « Le dépôt est public : tout ce qui est poussé ici se lit partout. »

## 2. Points à trancher

1. Les données clients (devis, clients, relances, montants, plans de terrain) vont dans un **dépôt privé séparé**, par exemple `GeometreTopo/operations`. Ne jamais les pousser ici.
2. Routine de 02 h 00 : pas de tâche planifiée de l'assistant sur le forfait actuel. Une action GitHub (`cron`) peut lancer les relances sans IA, mais elle ne s'exécute que depuis la branche par défaut du dépôt qui la contient, et son heure est en UTC : 02 h 00 à Yaoundé s'écrit `0 1 * * *`. Elle peut démarrer en retard.
3. Trois agents à confirmer. Proposition : (a) Claude « opérations » : devis, relances, rapports ; (b) GPT : visuels et textes de prospection ; (c) agent « créneaux et accueil ».

## 3. Architecture proposée (dépôt privé `operations`)

| Module | Contenu | Responsable |
|---|---|---|
| `catalogue/` | services, prix de référence (saisis par le propriétaire seulement), délais | Opérations |
| `prospects/` | une fiche par prospect : source, besoin, statut | Opérations |
| `clients/` | une fiche par dossier : parcelle, étapes, pièces reçues | Opérations |
| `devis/` | devis et proformas : modèle, numéro, montants saisis | Opérations |
| `relances/` | calendrier des relances par dossier (J+3, J+7, J+15) | Opérations |
| `rapports/` | rapports mensuels : contacts, devis acceptés, délais | Opérations |
| `creneaux/` | disponibilités de visites et d'appels, sans données personnelles | Accueil |
| `echanges/` | journal des échanges WhatsApp et Facebook (sans numéros complets) | Accueil |
| `contenus/` | visuels et textes de prospection, validés avant publication | GPT |

Pratiques proposées, révisables :
- Un fichier par dossier, au format Markdown ou JSON, avec un identifiant (`DOS-2027-001`), jamais un nom de personne dans le titre.
- Chaque montant vient du propriétaire ou d'un document signé. Un montant absent reste « à définir ».
- Les PDF (devis, proformas, rapports) suivent la charte : Liberation Serif 13 pt, bleu nuit #0D1B4B, filets fins.

## 4. Feuille de route

- **Semaine 1** : créer le dépôt privé, écrire `AGENTS-OPERATIONS.md` (rôles et règles), saisir le catalogue et les prix de référence.
- **Semaine 2** : modèles de devis et de proformas, calendrier de relances, modèle de fiche dossier.
- **Semaine 3** : intake des demandes (formulaire ou WhatsApp), qualification, calendrier de créneaux.
- **Semaine 4** : rapport mensuel et premier tableau de bord. Test de bout en bout sur un dossier fictif.
- **Ensuite** : action GitHub de 02 h 00 pour les relances, après validation.

## 5. Hors automatisation

- Aucune réponse envoyée à un client sans relecture du propriétaire.
- Aucun engagement de prix, de délai ou de conformité sans validation.
- Aucun nom de client ni cas inventé.

## 6. Décisions attendues du propriétaire

1. Créer le dépôt privé `GeometreTopo/operations`, ou en autoriser la création.
2. Confirmer les trois agents et leurs rôles.
3. Choisir : déclenchement manuel, ou action GitHub de 02 h 00 sans IA.
4. Fournir le catalogue de services et les prix de référence.
