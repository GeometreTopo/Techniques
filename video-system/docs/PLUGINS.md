# Plugins et outils tiers pour Claude

Le 20 décembre 2026, le propriétaire a demandé d'installer les « 5 plugins pour bien régler Claude » d'une publication
Facebook. Chacun a été lu (README, licence) et analysé avec SkillSpector (NVIDIA) avant toute installation.

**Point propre à cet environnement** : le jeton de la Page Facebook et du compte Instagram est ajouté par le proxy à toute
requête vers graph.facebook.com, quel que soit le programme qui l'envoie. Un code tiers qui tourne ici peut donc publier au nom
de Géomètre Topo. On n'installe rien qui tourne en permanence (crochets, barre d'état) et rien qui ne serve pas aux vidéos.

| Outil | Décision | Pourquoi |
|---|---|---|
| **Lemo-Opuscar** (`lemomo-ai/lemo-opuscar`) | **Installé** (plugin Claude Code) | 99 styles de films faits en code (canvas, WebGL), utiles pour varier nos vidéos. SkillSpector : 2 alertes, sans danger réel (un `rm` dans un script d'installation). Ne s'exécute que sur demande. |
| **SkillSpector** (`NVIDIA/SkillSpector`, Apache 2.0) | **Installé** (outil, par session) | Scanner de sécurité des skills et plugins : à passer sur tout nouveau skill ou plugin avant de l'installer. |
| **Ponytail** (`DietrichGebert/ponytail`, MIT) | Non installé | Règles « écrire le moins de code possible » pour les projets de programmation : peu utile ici. Il pose des crochets qui tournent à chaque message et remplace la barre d'état. SkillSpector : « DO_NOT_INSTALL » (alertes surtout dans ses tests et ses bancs d'essai). |
| **Agent Reach** (`Panniantong/Agent-Reach`, MIT) | Non installé | Lit X, Reddit, YouTube, Facebook, Instagram… avec un navigateur anti-détection et les sessions connectées du navigateur de l'utilisateur : risque pour les comptes Meta (Page, Instagram). Ce qui marche sans connexion (pages web, GitHub) est déjà disponible. SkillSpector : « DO_NOT_INSTALL ». |
| **FreeLLMAPI** (`tashfeenahmed/freellmapi`, MIT) | Non installé | Ce n'est pas un plugin : un serveur (Docker) qui remplace Claude par des modèles gratuits de 87 fournisseurs, avec des dizaines de clés à créer. Les textes de nos clients partiraient chez ces fournisseurs, qui s'en servent souvent pour entraîner leurs modèles. |

Le propriétaire peut demander malgré tout Ponytail ou Agent Reach : les installer alors à part, jamais dans l'environnement
qui porte le jeton Meta.

## Lemo-Opuscar
- **Installation** : déclarée dans `.claude/settings.json` (place de marché `lemolab`, plugin `lemo-opuscar@lemolab`). Les
  sessions suivantes devraient l'installer d'elles-mêmes (à vérifier au prochain chat avec `claude plugin list`). À la main : `claude plugin marketplace add lemomo-ai/lemo-opuscar` puis
  `claude plugin install lemo-opuscar@lemolab`. Au premier usage, il copie sa bibliothèque dans `~/lemo-opuscar` (hors du
  dépôt). Il demande Node 20+, Python 3.11+ et **ffmpeg 7+** (la machine a ffmpeg 6.1 : prendre une version statique).
- **Quand s'en servir** : seulement quand le propriétaire nomme un style Lemo-Opuscar ou le demande. Pour un texte sans autre
  consigne, on suit notre skill `video-motion-geometre-topo`.
- **Nos règles restent valables** : format 9:16 (1080 × 1920, à demander : le défaut est 1920 × 1080), voix de la vidéo selon
  `CLAUDE.md` (voix E, pas Kokoro), marque, vouvoiement, rien d'inventé, sous-titres, contrôle Whisper avant livraison.
  Un film prend 30 à 60 minutes.
- **Licence** : les films que nous faisons sont à nous, usage commercial compris. Ses textes de styles (`STYLE.md`, guides)
  sont sous CC BY-NC 4.0, avec une permission en plus pour faire nos propres films. **Ne jamais les copier dans ce dépôt**
  (il est public) ni les diffuser. Les six voix de ses démonstrations ne se réutilisent pas.

## SkillSpector
```bash
uv tool install --python 3.13 skillspector          # une fois par session
skillspector scan DOSSIER_DU_SKILL --no-llm          # analyse statique, sans envoyer le code à un modèle
```
Lire les alertes graves une par une : beaucoup viennent des tests et des exemples (faux positifs), mais un crochet, un
téléchargement de script ou un accès aux identifiants dans le code installé est un vrai signal.
