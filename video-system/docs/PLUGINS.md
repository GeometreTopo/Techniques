# Plugins et outils tiers pour Claude

Le 20 décembre 2026, le propriétaire a demandé d'installer les outils de deux publications Facebook (« 5 plugins pour bien
régler Claude », puis « Lemo-Opuscar, Blender Skills et Earshot »). Chacun a été lu (README, licence) et analysé avec
SkillSpector (NVIDIA). Trois avaient d'abord été écartés (Ponytail, Agent Reach, FreeLLMAPI) ; le propriétaire a répondu
« j'ai déjà vérifié, aucun souci » et demandé de les installer : c'est fait, avec les précautions ci-dessous.

**Point propre à cet environnement** : le jeton de la Page Facebook et du compte Instagram est ajouté par le proxy à toute
requête vers graph.facebook.com, quel que soit le programme qui l'envoie. Aucun de ces outils ne doit publier, se connecter
à un compte Meta ni remplacer Claude.

## Ce qui est installé
| Outil | Forme | Ce qu'il apporte | SkillSpector (statique) |
|---|---|---|---|
| **Lemo-Opuscar** (`lemomo-ai/lemo-opuscar`) | plugin Claude Code | 99 styles de films faits en code (canvas, WebGL), musique d'échantillons libres | 2 alertes, sans danger réel |
| **Ponytail** (`DietrichGebert/ponytail`, MIT) | plugin Claude Code (crochets, barre d'état) | règles « écrire le moins de code utile » pour la programmation | « DO_NOT_INSTALL » : alertes dans ses tests et ses bancs d'essai |
| **Earshot** (`Leonxlnx/earshot`, MIT) | outil `earshot` + plugin (2 skills, serveur MCP, `/earshot:make`) | 922 bruitages calculés sur processeur, sans modèle | « DO_NOT_INSTALL » : faux positifs (tests qui exécutent du code généré, le mot « keyring » d'un bruit de clés, données binaires) |
| **Blender Skills** (`arjun988/blender-skills`, MIT) | plugin (95 skills en texte) + Blender 4.0 (apt) | pilotage de Blender, modélisation, rendu 3D | « DO_NOT_INSTALL » : dépendances vulnérables de son site de documentation, qui n'est pas installé |
| **Agent Reach** (`Panniantong/Agent-Reach`, MIT) | outil `agent-reach` + skill | lecture seule de pages web, GitHub, YouTube, Reddit… | « DO_NOT_INSTALL » : navigateur anti-détection et réutilisation des sessions connectées |
| **FreeLLMAPI** (`tashfeenahmed/freellmapi`, MIT) | serveur Node dans `~/freellmapi`, arrêté | un point d'accès unique vers des modèles gratuits d'autres fournisseurs | non analysé (pas un skill) |
| **motionmaxxing** (`Tejashmakwana/motionmaxxing`, Apache 2.0), 24 décembre | skill | méthode de films motion design (lancement, typographie animée) rendus par navigateur | « CRITICAL » : lu ligne par ligne, sans danger ; il ne cherche une clé ElevenLabs que pour appeler ElevenLabs, et nous n'en mettons pas |
| **Cinetic Studio** (`Leonxlnx/cinetic`, MIT), 24 décembre | skill | même famille : publicités, films de produit, musique et bruitages | 32/100, moyen : appels à ffmpeg |
| **reanimate** (`NiazMorshed2007/reanimate`, MIT), 24 décembre | skill + Bun | reproduire l'animation d'une page ou d'une vidéo de référence | 48/100, moyen : deux « HIGH » dues à une limite de l'analyseur (fonctions mathématiques) |
| **Hyperframes** (`heygen-com/hyperframes`, Apache 2.0), 28 décembre (« Ajoutez le ») | outil `studio-hf` (version 0.10.80 fixée) | une page HTML animée devient une vidéo : textes, schémas, écrans en mouvement ; le mieux noté de sa famille sur GitHub (115 625 étoiles) | « DO_NOT_INSTALL » (93 et 100 sur 100) : lu ligne par ligne, fausses alertes ; deux vrais points, coupés : collecte d'usage et mise à jour automatique |
| **FFmpeg 8.1** (BtbN, GPL), 28 décembre | `ffmpeg8`, `ffprobe8`, à côté du 6.1 d'Ubuntu | voir « Plus puissant que FFmpeg ? » | empreinte SHA-256 vérifiée |
| **CLI-Anything** (`HKUDS/CLI-Anything`, Apache 2.0), 31 décembre (« Installe CLI- Anything ») | plugin Claude Code (5 commandes, aucun crochet, aucun serveur) | une méthode pour donner une commande à un logiciel **dont on a le code** ; n'ouvre pas les services fermés (Flow, Higgsfield, Astra…) : voir plus bas | 18/100, « SAFE » : cinq remarques mineures dans sa documentation |
| **SkillSpector** (`NVIDIA/SkillSpector`, Apache 2.0) | outil `skillspector` | analyse de sécurité d'un skill ou d'un plugin | — |

Les plugins sont déclarés dans `.claude/settings.json` : les sessions suivantes devraient les installer d'elles-mêmes (à vérifier
avec `claude plugin list`). Les programmes hors plugin s'installent à chaque session avec `bash video-system/installer-plugins.sh`.

## Commandes « / » pour une vidéo cinématographique (recensement du 23 décembre 2026)
| Commande | Ce qu'elle apporte | Emploi chez nous |
|---|---|---|
| `/video-motion-geometre-topo` | notre studio : texte, voix, mise en scène, lettres géantes, livraison | **toutes nos vidéos** |
| `/earshot:make`, `/earshot:make-set`, `/earshot:real-sound` | impacts, souffles, montées de tension, ambiances | bande-son (014) |
| `/lemo-opuscar:lemo-opuscar` | 99 styles, dont ceux fondés sur la lettre : Swiss Motion Graphics, 60s Spy Title Sequence, Dark Tech Keynote | en observation : seulement s'il le redemande |
| `/motionmaxxing`, `/cinetic-studio`, `/reanimate` | films de graphisme animé calculés dans un navigateur | textes et interfaces en mouvement ; **pas d'images réalistes** : pour cela, Blender (`projets/020-…/blender/`) |
| **3D blocking** (demandé le 24 décembre) | une méthode, pas un logiciel : maquette 3D simple, trajet de la caméra et durées réglés d'abord, l'IA n'ajoute que matière et lumière | appliquée à la 020 (`blender/film.py`, puis `photo.py`) ; page d'origine dans `references/liens-24-decembre.md` |
| `/blender-skills:camera-cinematography`, `lighting`, `lookdev`, `rendering`, `compositing`, `animation`, `vfx-fx`, `geometry-nodes`, `scene-assembly` | règles de cadrage, de lumière et de rendu pour Blender | conseils de mise en scène ; un film réaliste de 27 s demande environ 10 h de calcul sur ce serveur (020) |

## CLI-Anything (31 décembre 2026)
Demande : « utiliser le pour les accès compliqué comme Google lab flow, veo, nano banana, Astra, Elevenlabs, Higgsfield, Muse, étudie leur mode de fonctionnement et immite ».
- **Ce qu'il fait** : `/cli-anything:cli-anything DOSSIER_DU_CODE` étudie un logiciel libre et lui écrit une commande pour agents. Son README le dit : il s'appuie sur le code source, et les services web fermés sont encore à l'état de projet.
- **Ce que nous en avons tiré** : sa méthode, appliquée à nos propres outils. `video-system/studio/studio.py` réunit en une commande ce que font ces services ; l'étude de chacun est dans `studio/SERVICES.md`, et le skill `studio` la fait trouver par les prochaines sessions.
- **Écarté de sa méthode** : le paquet Python à publier et la console interactive (personne n'en aurait l'usage ici). **Écarté de son catalogue** : `notebooklm` et ses semblables, qui passent par une session Google ouverte.

## Précautions qui restent
- **Agent Reach** : canaux par défaut seulement, **jamais de connexion** à Facebook, Instagram ou un autre compte du
  propriétaire (risque pour la Page). Lecture seule ; il ne publie rien.
- **FreeLLMAPI** : installé mais **ni démarré, ni branché sur Claude Code** (`npx freellmapi setup-claude` ou `launch` sont
  exclus : ils remplaceraient Claude). Il ne sert qu'avec des clés que le propriétaire crée chez les fournisseurs ; elles se
  saisissent dans le formulaire sécurisé de l'environnement, jamais dans le chat. Les textes des clients n'y passent pas.
- **Ponytail** tourne à chaque message (crochets) : il ne concerne que le code ; nos protocoles vidéo restent prioritaires.
- **Blender** : `blender -b -P script.py` (sans écran) fonctionne ici. La connexion en direct (BlenderMCP) demande Blender
  ouvert avec son écran : seulement sur l'ordinateur du propriétaire.
  Le serveur MCP du plugin est écrit pour Windows (`cmd /c uvx blender-mcp`) : ici il échoue (« cmd » introuvable), sans conséquence.
- Avant tout **nouveau** skill ou plugin : `skillspector scan DOSSIER --no-llm`, lire les alertes graves une par une.

## Hyperframes
```bash
studio-hf init essai --skip-skills --non-interactive --resolution portrait && cd essai   # puis écrire index.html
studio-hf check --json && studio-hf render --output film.mp4 --fps 30 --quality delivery
```
**Tout reste sur notre machine** : jamais `share`, `publish`, `cloud`, `auth`, `media-use` ni `skills` (ses skills ne sont pas installés). Il ne filme rien et n'invente aucune image : il sert aux titres, aux schémas et aux écrans animés. Notre moteur
reste la règle. `check` signale un texte sous y 1248 ou à moins de 124 px du bord gauche : là se posent les boutons de TikTok et d'Instagram. Essai du 28 décembre : 10 s, envoyé au propriétaire.

## Plus puissant que FFmpeg ? (28 décembre 2026, « recherche et installe »)
**Rien ne le remplace** : les outils les mieux notés de GitHub s'appuient dessus (Hyperframes 115 625 étoiles, OpenCut 101 271, OpenMontage 91 642, Remotion 82 116 ; FFmpeg 70 949). Le seul vrai pas possible était sa version récente, la 8.1 au lieu de
la 6.1 : installée. Mesuré sur le même extrait, mêmes réglages : 19,1 s contre 19,8 s, même poids, même fidélité (SSIM 0,989). Le moteur garde donc la 6.1. OpenMontage n'est pas installé : licence AGPL, et presque tout y passe par des services payants.

## Lemo-Opuscar
- Au premier usage, il copie sa bibliothèque dans `~/lemo-opuscar` (hors du dépôt) : `sh <plugin>/scripts/setup.sh` puis
  `… setup.sh deps`. Il réclame ffmpeg 7 pour son mixage final ; nous n'en avons pas besoin : le mastering se fait avec
  notre ffmpeg (voir `projets/013-lemo-iso-argent-conseils/film/tools/master.sh`).
- **Quand s'en servir** : quand le propriétaire nomme un style Lemo-Opuscar ou le demande. Pour un texte sans autre consigne,
  on suit notre skill `video-motion-geometre-topo`.
- **Nos règles restent valables** : format 9:16 (`--size 1080x1920`), voix selon `CLAUDE.md` (voix E), marque, vouvoiement,
  rien d'inventé, sous-titres, contrôle `controle_voix.py` avant livraison.
- **Licence** : les films que nous faisons sont à nous, usage commercial compris. Ses textes de styles (`STYLE.md`, guides)
  sont sous CC BY-NC 4.0 : **ne jamais les copier dans ce dépôt** (il est public). Le code des démos est MIT : on peut le
  reprendre avec sa mention (013 : `film/engine.js`).
- Exemple complet : la vidéo 013 (style Isometric Infographic), avec `build.sh` qui refait tout en une commande.

## Earshot
- `earshot make "a coin dropping on a wooden table" -o coin.wav` : un bruitage en quelques secondes (sortie à −14 LUFS).
- Dans Claude Code : `/earshot:make MOTS`, `/earshot:make-set film`. L'écoute (décrire, comparer) demande le module `listen`
  (torch, environ 1 Go) : pas installé.
- Ses sons sont calculés par du code (les réalistes appris sur des enregistrements du domaine public) : utilisables dans nos
  vidéos ; les citer dans les crédits.

## SkillSpector
```bash
uv tool install --python 3.13 skillspector          # fait par installer-plugins.sh
skillspector scan DOSSIER_DU_SKILL --no-llm          # analyse statique, sans envoyer le code à un modèle
```
Beaucoup d'alertes viennent des tests, des exemples et des sites de documentation (faux positifs). Un crochet, un
téléchargement de script ou un accès aux identifiants dans le code **installé** est un vrai signal.

## Buffer (21 décembre 2026)
Connecteur officiel de l'annuaire de claude.ai, relié par le propriétaire : programme Instagram et TikTok (`docs/PUBLICATION.md`).
Il agit sur tout le compte Buffer (Page Facebook, Instagram, TikTok) : ne jamais y programmer Facebook, déjà programmé chez Meta.

## Composio (21 décembre 2026, essayé pour TikTok, abandonné pour publier)
TikTok refuse la publication publique par son application (non auditée). Le connecteur Composio de claude.ai, ajouté par le
propriétaire, sert encore à lire (`TIKTOK_LIST_VIDEOS`, vidéos publiques seulement).
- **Clé de projet** dans l'environnement par défaut (secret réseau de `backend.composio.dev`, en-tête `x-api-key`), saisie par
  le propriétaire dans le formulaire sécurisé. Une première clé en `ck_` a été refusée par Composio (« Invalid API key ») :
  il faut la clé de **projet** (https://dashboard.composio.dev/~/project/settings/api-keys).
- **TikTok relié** par la connexion gérée par Composio : compte `ca_Cx3f401yfGgK`, utilisateur `geometre-topo`.
- **CLI Composio** (`~/.local/bin/composio`, installé et connecté à la demande du propriétaire) : il ne fonctionne pas ici,
  car il envoie sa clé utilisateur (`x-user-api-key`) et le proxy ajoute la clé de projet ; Composio refuse les deux à la fois
  (« Multiple authentication modes »). Sans connexion, il refuse de démarrer.
- Son installeur a ajouté seul le **plugin** `composio@composio` (SkillSpector : « DO_NOT_INSTALL », crochet de démarrage
  qui met le plugin à jour en silence) : **désactivé**. Le **skill** `composio-cli` a été remis à la demande du propriétaire ;
  il dépend du CLI, donc du même conflit. Les deux sont propres à ce conteneur (pas dans `.claude/settings.json`).
