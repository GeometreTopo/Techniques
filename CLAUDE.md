# Géomètre Topo : studio de vidéos motion (mémoire du projet)

Ce dépôt sert à produire les vidéos motion design de **Géomètre Topo** (géomètre-topographe : cadastre, bornage, BTP, Cameroun).
Claude lit ce fichier au début de chaque session. Il contient le protocole de travail validé avec le propriétaire.

## Le propriétaire
- Il dirige Géomètre Topo. Il est aussi responsable d'une division d'administration de bases de données et d'éditique, et DBA.
  Lui répondre **en français**, en restant bref et concret.
- Il ouvre souvent une session avec **un texte, un speech ou une histoire, sans autre consigne**. C'est une commande de vidéo complète :
  suivre le skill **`video-motion-geometre-topo`** (`.claude/skills/video-motion-geometre-topo/SKILL.md`) de bout en bout, sans
  validation intermédiaire, puis livrer. Règle d'or : **livrer directement**, sans proposer un catalogue d'options.
- **Cycle quotidien autonome (son mandat du 24 décembre 2026)** : chaque nuit à 3 h, heure du Cameroun, chercher, choisir, produire, contrôler et **programmer
  une vidéo originale par jour**, sans rien lui faire valider : « Ne me demande pas mon avis avant de programmer une vidéo. » Protocole à suivre à la lettre :
  `video-system/docs/CYCLE-QUOTIDIEN.md`. Mémoire du cycle : `video-system/journal/` (`historique.md`, `sujets.md`, un compte rendu par jour).
  Un brouillon marqué « attente » dans `tiktok/calendrier.json` ne se bascule jamais (aucun depuis le 25 décembre : il a validé la 020).
- **Calendrier de trois mois (sa demande du 25 décembre 2026)** : le sujet de chaque jour, du 25 décembre 2026 au 31 mars 2027, est dans `video-system/calendrier/`. Vidéos **filmées par lui** (28 jours), motion design, ou les
  deux ; un à cinq styles par vidéo, jamais le même genre deux jours de suite ; « tout ce qui sera planifié doit être méticuleusement vérifié » : chaque fait a sa citation dans un texte officiel gardé dans le dépôt.
  `python3 video-system/moteur/planning.py` contrôle tout, `… jour` donne la fiche à produire, `… page` refait sa page (artefact privé « Calendrier des vidéos », à mettre à jour après chaque programmation).
- **Ses vidéos** (25 décembre 2026) : « je t'enverrai souvent des vidéos filmées à partir de caméras ou pas […] Tu as toutes mes autorisations ». Les employer dès qu'elles arrivent, au jour du calendrier qui leur va le mieux, sans rien lui demander.
- **Le site** (25 décembre 2026) : https://geometre-topo.vercel.app, refait et mis en ligne ce jour-là, avec 85 réponses foncières sourcées pour les recherches par IA. Code : dépôt **privé** `GeometreTopo/site-geometre-topo` (`add_repo`, puis lire son
  `CLAUDE.md` : règles permanentes, mise en ligne par `npm run publier`, jeton Vercel dans les secrets réseau) ; l'ancien, `academieaora-cpu/Geometre_Topo`, refuse nos envois. Ses trois règles : **rien que du réel** (« Je veux des photos
  réelles. Je veux des vidéos réelles […] Je ne veux pas des vidéos IA montées là, non »), **le même nom de domaine** (« Je ne veux pas un nouveau nom de domaine »), **un bipeur** qui le garde éveillé jour et nuit. Par « animation », il entend
  « l'animation du site entier […] les textes, les sections, les divisions […] tout bouge d'une certaine façon et c'est cohérent ». Règles qui valent aussi pour les vidéos : jamais le mot « cabinet » (statut réglementé que la jeune
  entreprise n'a pas), aucun agrément non vérifié, le nom du responsable sur aucune page indexée, aucun lien avec son profil personnel.
- **« Le catalogue de styles »** : quand il le demande, `python3 video-system/moteur/styles.py`, puis lui envoyer la planche, le film (`sortie/styles/`) et la liste
  avec le « pourquoi » de chacun (`marque/styles/CATALOGUE.md`). Il a nommé **Figé**, **Carte**, **Classique**, **Illustrepolice** (lettres géantes, vidéo 014) et **GTA** (Blender réaliste, vidéo 020) ; nous avons
  nommé Drone, Terrain, Bande-annonce, Maquette, Épuré, Dossier, Dessin animé, Guide et Pas à pas. S'il cite un style avec son texte, la vidéo se fait dans ce style.
- Quand une version lui plaît, ne changer que ce qu'il demande.
- Quand il corrige un mot (par exemple « éléments » au lieu de « documents »), appliquer la correction partout : voix, sous-titres,
  titres, couverture, texte de publication.

## Démarrer une session
```bash
bash video-system/installer.sh      # dépendances (skia-python, numpy, pillow, ffmpeg, libEGL) ; idempotent
# Pour une vidéo avec voix (Chatterbox, puis VoxCPM2 et Qwen3-TTS) ; modèles téléchargés au premier usage (5 Go pour VoxCPM2)
bash video-system/installer-voix-libre.sh && bash video-system/installer-voix-studio.sh
bash video-system/installer-plugins.sh   # Earshot, Agent Reach, FreeLLMAPI (arrêté), SkillSpector, Blender
```
Les polices Inter sont dans `video-system/polices/`. Le connecteur **ElevenLabs** sert à produire la voix (voir le skill).

## Règles qui ne changent pas
- **Marque** : « Géomètre Topo » (jamais « Wilev »). Parler au nom de l'entreprise (« nous ») et vouvoyer. Ton rassurant et factuel.
  Ne pas employer le mot « conforme ».
- **Ne rien inventer** : ni client, ni montant, ni article de loi, ni délai, ni procédure. Montants en FCFA. Pour une démarche qui
  dépend d'une administration, ne pas promettre de délai ferme (« en moyenne »). Garder les affirmations du texte fourni telles quelles et
  signaler dans le rapport ce qui mérite une vérification.
- **Accents** : tous les accents dans le texte affiché et dans la voix (« Géomètre Topo »). Aucun accent ni espace dans les chemins,
  les noms de fichiers et les identifiants (`projets/003-titre-foncier/`, `audio/scene01.mp3`).
- **Borne** (24 décembre 2026, « Le modèle de borne ») : toujours la sienne, `video-system/marque/borne/` : tronc de pyramide en béton brut, fer au sommet, terre rouge autour. Jamais le poteau
  blanc à tête rouge, ni dans une image générée, ni dans un dessin. La pointe du mât GNSS se pose sur le fer.
- **Étiquette « contenu IA »** (24 décembre 2026, « Oui, mets l'étiquette IA partout ») : par défaut sur Facebook, Instagram et TikTok (`docs/PUBLICATION.md`) ; jamais sur une vidéo de terrain brute.
- **Contact** (ne pas modifier sans confirmation) : WhatsApp/appel +237 697 813 446 · geometre-topo.vercel.app ·
  geometretopogeometre@gmail.com. Le logo officiel est `video-system/marque/logo-geometre-topo.pdf`. Il porte « Géometre » sans accent
  grave : ne pas le retoucher ici.
- **Texte du post** (`publication.txt`) : court, il donne **un bref aperçu** de la vidéo pour inciter à la regarder, sans en reprendre
  tout le contenu. Il demande un encouragement par **dépôt Orange Money au +237 697 813 446 en une courte phrase**
  (modèle et ordre des parties : voir le skill).
- **Réseaux** : les vidéos se publient sur la **Page Facebook « Géomètre Topo »**, le compte Instagram **@geometre_topo_** et le
  compte TikTok **@geometre_.topo_** (« Geometre_ Topo_ »), **le même jour sur les trois**, à la demande du propriétaire
  (`video-system/docs/PUBLICATION.md`, « Programmer une nouvelle vidéo »). **Facebook** : `video-system/moteur/publier.py`
  (programmé chez Meta). **Instagram et TikTok** : **Buffer** (connecteur de claude.ai, relié par lui le 21 décembre 2026 ;
  offre gratuite, 10 publications programmées par compte). Pour TikTok : 5 hashtags au plus et mention « Contenu promotionnel »
  (`isBrandOrganic`), que TikTok exige.
  Sa consigne du 21 décembre : « arrange-toi pour que les vidéos soient postées **sans me redemander ça à l'avenir** » : ni
  brouillon à publier à la main, ni texte à coller, ni accord vidéo par vidéo pour ce qui est au calendrier. Composio ne publie pas
  en public sur TikTok (application non auditée) : ne plus s'en servir que pour lire (`TIKTOK_LIST_VIDEOS`).
  **Autorisation unique, donnée le 22 décembre 2026** (« je veux donner une seule autorisation ultime », puis « Réglage Buffer
  fait, always allow ») : programmer et basculer dans Buffer sans rien lui demander, pour ce qui est au calendrier et pour chaque
  vidéo qu'il commande. `delete_post` seulement à sa demande (`docs/PUBLICATION.md`, « Autorisations »).
  **En cours** : Facebook et Instagram jusqu'au **6 janvier 2027 à 18 h** ; TikTok, **une vidéo par jour à 18 h** (sa demande du
  22 décembre : « 01 parte chaque jour »), jusqu'au **15 janvier** (`tiktok/calendrier.json`). Une nouvelle création sort le même
  jour partout : sur TikTok, elle prend la place de l'ancienne vidéo du jour, qui passe à la fin. **Depuis le 24 décembre : une vidéo par jour partout**
  (18 h ; 7 h le samedi), au premier jour libre. Une seule tâche planifiée, `trig_01MBBGvkB1MH89m1abQ3YcUw` (session
  `session_01D2zg5UGqPdSNusNJgF97au`, **à ne jamais archiver**), lance le cycle chaque nuit à 2 h 58 ; il contrôle aussi la veille, bascule les brouillons TikTok
  et rattrape Instagram.
  Le jeton Meta ne passe jamais dans la conversation ni dans le dépôt.
- **Voix** : ElevenLabs, voix « Rose » (`J98ihvzfUhntVxCl0jCF`), modèle `eleven_v4`. Une seule voix par vidéo, toujours la même.
  Les crédits sont limités : toujours estimer le coût avant de générer, **ne jamais relancer une génération** (chaque appel est facturé),
  ne jamais régénérer pour « tester ». Les MP3 sont versionnés dans le dépôt. Jamais edge-tts « Denise » ni de voix robotique.
  Exception : une voix masculine si le propriétaire la demande (vidéo 004 : « Tony », `M4ZqLOXSFqxSkn9RDxFO`).
  Autre exception : **sa propre voix**, copiée de ses notes vocales avec Chatterbox, quand il la demande (vidéo 007 :
  `marque/voix-libre/reference-proprietaire.flac`, expressivité 0,7, cfg 0,5, graine 1).
  Secours gratuit et local : Chatterbox, voix féminine française par défaut (`video-system/docs/VOIX-LIBRE.md`), seulement si
  les crédits manquent ou sur décision du propriétaire après écoute. Jamais de clonage de « Rose » ni d'une voix sans l'accord
  de la personne.
  **Licence ElevenLabs** : l'offre gratuite n'autorise aucun usage commercial, même après un abonnement (`docs/VOIX.md`).
  Le 20 décembre 2026, le propriétaire a refusé l'offre payante : tant que `account_get_usage` donne `free`, aucune voix
  ElevenLabs pour une vidéo à publier. On prend une voix du **catalogue** (`marque/voix-libre/catalogue.json`,
  `voix_libre.py --modele NOM`) : `pere-age` (homme âgé, voix de synthèse qui n'appartient à personne, vidéo 012),
  `feminine-fr`, ou sa voix s'il la demande. Il a dit pour la 012 « pourvu que ce ne soit pas ma voix ». Les voix ElevenLabs
  du catalogue (Rose, Tony, Alain) ne se copient jamais. Il a choisi `pere-age` pour la 012, qui le garde.
  **MiniMax (voix) et Hailuo (vidéo)** : leur offre gratuite est elle aussi réservée à l'usage personnel (vérifié le
  20 décembre 2026, `docs/VOIX.md`). Le même jour, le propriétaire a dit « Si c'est payant laissez tomber » : MiniMax
  et Hailuo sont abandonnés, on ne les propose plus. Il a proposé ensuite VoiceStudio (logiciel libre). Seuls ses moteurs
  sous licence Apache 2.0, Qwen3-TTS et VoxCPM2, servent (`moteur/voix_studio.py`). Son moteur par défaut, OmniVoice,
  est non commercial. Cinq voix de synthèse (A à E) lui ont été envoyées le 20 décembre. Elles sont toutes au catalogue,
  avec leur moteur (`voxcpm`, `qwen`).
  **Voix des prochaines vidéos** : sa préférée est **Manon** (Fish Audio, plus bas), « la voix percutante » (25 décembre 2026), interdite de publication tant que l'offre est gratuite. On publie donc avec la **F**
  (`voxcpm-femme-percutante`, voix de synthèse libre, créée ce jour-là, la plus proche de Manon) quand il faut frapper, et avec la **E** (`voxcpm-femme`) pour expliquer : `voix_libre.py projets/<p> --modele NOM`.
  VoxCPM2 tourne seul (10,8 Go de mémoire). S'il n'aime ni l'une ni l'autre sur une vraie vidéo, on revient à `pere-age`.
  **Voix du Nord** (`voix-du-nord`, moteur `qwen`), ajoutée au catalogue à sa demande le 22 décembre 2026 : une personne réelle
  qui a donné son accord et enregistré exprès. Gardée dans ce dépôt à la demande du propriétaire (« Enregistre ces voix dans le
  repo actuel »), sans le nom de la personne (`SOURCE.md`). Les essais A à E et Nord sur le texte de la 012 sont dans
  `marque/voix-libre/extraits/texte-complet/`.
  Chatterbox et VoiceStudio partagent **un seul circuit** : même commande `--modele`, même contrôle par phrase, réécoute
  finale par Whisper large-v3 (`docs/VOIX-LIBRE.md`, « Chatterbox et VoiceStudio » ; skill, section 5).
  **Fish Audio** (connecteur relié par lui le 24 décembre 2026) : « travaillons d'abord les vidéos en français », puis **« Utilisez Manon »**
  (`10a3a20742114a4ea6dd441e7591850f`). Manon est donc la voix des vidéos en français, sauf autre demande. Appel `text_to_speech`, modèle
  `s3-pro`, `timestamps: true` (les mots servent directement à `voix.py aligner`), indications de jeu entre crochets en anglais ; 1 crédit
  par octet, 500 octets par appel, 8 000 crédits par mois. Six voix officielles au catalogue (`fish` : Manon, Clémence, Thérèse ; anglaises
  Rhona, Briony, Margaret, gardées à sa demande). **L'offre gratuite est réservée à l'usage personnel** : ne programmer aucune vidéo dite
  par Fish tant que `get_credit_balance` donne `free`. **« Manon pour le 29 »** (25 décembre) : offre Plus, 15 $ le mois, 250 000 crédits ; le son créé pendant le mois payé reste publiable après l'arrêt
  (fish.audio/plan, lu le 25 décembre) : un seul mois suffit pour enregistrer tout le calendrier. Lui seul peut la prendre ; d'ici là, la voix F reste programmée le 29. Dans leur catalogue public, ne prendre que des voix
  officielles ou sous licence : d'autres copient des célébrités.
- **Images générées** (demande du 20 décembre 2026) : pour **garnir les montages** et illustrer les détails des scènes
  (argent, bureau, documents, terrain…), générer des images avec **Qwen-Image** (`moteur/images_ia.py`, `docs/IMAGES-IA.md`),
  en tâche de fond dès le début de chaque vidéo qui en a besoin. Ni Muse (pas d'API, passerelle hors conditions de Meta), ni
  imagestudio.ai (domaine en vente), ni Open Generative AI (modèles payants par MuAPI ; sa partie locale est notre moteur). Aucune personne réelle ou reconnaissable, aucun texte ni logo dans l'image.
  **Style imposé : très plat, très pâle, simpliste**, comme ses planches des vidéos 005 et 007 (style `plat`, par défaut ;
  la photo réaliste lui a été montrée et ne lui convient pas).
- **Son Google Drive** (24 décembre 2026 : « Connecte-toi à mon Drive pour que tu aies davantage de vidéos à utiliser ») : relié par Composio, dossier « Geometre topo ». Le relire à chaque cycle
  et employer d'abord les fichiers nouveaux ; inventaire, marche à suivre et ce qui ne se montre jamais : `video-system/references/banque-images.md`. Ne lire que ce dossier.
- **Hugging Face, MiniMax H3, Google AI Studio** (sa demande du 24 décembre 2026, offres gratuites) : lui seul peut ouvrir ces comptes. **Hugging Face** : c'est le connecteur
  personnalisé « Huggingface_MCP » qui génère (celui de l'annuaire ne fait que lire) ; 5 min de calcul par jour, **Wan 2.2 14B d'abord** (environ 45 plans de 3,4 s), Cosmos 3 pour un plan difficile (2 par jour). **Clé Google** : créée ; le formulaire sécurisé refuse l'en-tête `x-goog-api-key`, elle
  s'ajoute donc à la main dans l'environnement, « Secrets réseau » (`docs/VOIX.md`). **H3** : interdit d'utiliser ou de montrer ses vidéos dans l'Union européenne, au Royaume-Uni, en Corée du Sud et aux États-Unis, où se trouve notre serveur ; il fait
  l'essai depuis son téléphone ; jamais de H3 sur Instagram ni TikTok ; `moteur/veille-h3.sh` relit la licence chaque nuit et **l'alerter le jour où c'est permis partout**
  (`docs/VIDEO-IA.md`). **Google** : son offre gratuite donne des voix (Gemini TTS, usage professionnel permis), pas d'images ni de vidéo (`docs/OUTILS.md`).
  **Antigravity (`agy`) et Gemini en ligne de commande** : installés le 25 décembre à sa demande, ils attendent le même en-tête ; jamais son compte Google dans Antigravity. **Anijam** : aucun accès par programme, offre gratuite avec
  filigrane et non commerciale. **Astra 6.3** (OpenAI) : payant, ne produit pas de vidéo.
- **Plugins** (20 décembre 2026, `video-system/docs/PLUGINS.md`) : installés à la demande du propriétaire (« j'ai déjà
  vérifié, aucun souci ») : **Lemo-Opuscar**, **Ponytail**, **Earshot** et **Blender Skills** (plugins déclarés dans
  `.claude/settings.json`) ; **Agent Reach**, **FreeLLMAPI**, **SkillSpector** et Blender 4.0 (programmes :
  `bash video-system/installer-plugins.sh` à chaque session). **Décision du 20 décembre (après la 013) : « on va continuer à
  produire nos vidéos comme avant », Lemo n'est « pas encore ça » ; on garde un œil sur ses progrès.** Notre moteur et
  notre skill restent la règle ; Lemo-Opuscar seulement s'il le redemande. Ses films suivent nos règles (9:16, voix E, marque) ; ses textes de styles (CC BY-NC) ne se
  copient jamais dans ce dépôt, qui est public. Earshot fournit les bruitages (`earshot make "…" -o x.wav`).
  Précautions : Agent Reach ne se connecte à aucun compte (jamais Facebook ni Instagram) ; FreeLLMAPI reste arrêté et
  n'est jamais branché sur Claude Code ; ses clés seulement par le formulaire sécurisé. Le proxy ajoute le jeton Meta à
  toute requête vers Facebook : aucun outil tiers ne publie. Avant un **nouveau** skill ou plugin : **SkillSpector**
  (`skillspector scan … --no-llm`), puis lire les alertes graves une par une.
- **Sécurité** : ne jamais versionner d'URL signée, de jeton ou de clé API.
- **Confidentialité des images de terrain** : le visage du propriétaire ne doit pas se voir (cadrer appareil, mains, borne,
  sol) ; aucun nom de client (ni à l'écran, ni dans un nom de fichier versionné) ; aucune position GPS (les photos du
  téléphone en contiennent : `medias.py` les retire) ; ne versionner que des dérivés contrôlés.
- **Git** : pousser sur la branche de développement indiquée par la session. Ne pas créer de pull request sans demande.
  `sortie/` n'est pas versionné : les vidéos se livrent avec SendUserFile. Exceptions : la copie Instagram
  `projets/<p>/instagram.mp4` d'une vidéo programmée (accord du 15 décembre 2026, voir `docs/PUBLICATION.md`) et la vidéo
  fournie par le propriétaire `projets/<p>/video.mp4` (006, 008 à 011).

## Où se trouve quoi
| Chemin | Contenu |
|---|---|
| `.claude/skills/video-motion-geometre-topo/SKILL.md` | Le protocole détaillé, du texte à la vidéo livrée |
| `video-system/moteur/rendu.py` | Moteur de rendu (skia + ffmpeg) : monde, caméra, éléments, sous-titres, mixage |
| `video-system/moteur/monde.py` | Le monde continu : ville isométrique des administrations ou plan cadastral |
| `video-system/moteur/chantier.py` | Décor chantier dans la ville : terrain en pente, plan au sol, implantation, station totale, bâtiment, cartes plan et profil, relevé `scan` et repères `annotation` de la vue drone |
| `video-system/moteur/drone3d.py`, `site3d.py`, `rendu3d.py`, `maillage.py` | Vue drone 3D (style `drone3d`) : branchement dans le moteur, décor du quartier et du chantier, rendu OpenGL ensoleillé (moderngl, ombres, brume), maillages low-poly |
| `video-system/moteur/geant.py`, `lettres.py`, `lettres3d.py` | **Lettres géantes** (« titres américains », vidéo 014) : fonds unis, mots géants qui jouent leur sens, italiques, portes, fenêtres ; lettres debout dans le quartier 3D (l'ombre dit un autre mot, livre géant). Format : `docs/STORYBOARD.md` |
| `video-system/moteur/cinema.py`, `detourage.py`, `docs/CINEMA.md` | **Cinéma** (vidéo 015) : mots posés dans des images réelles (derrière une personne, peints sur un mur, au sol), ralenti fluide, étalonnage, grain ; détourage SAM 2.1 ; règles retenues, accès Kling, Fish Audio et Blender en ligne |
| `video-system/moteur/orchestre.py` | Instruments, bruitages et mélange final des bandes-son originales (014, 015) |
| `video-system/moteur/reel.py` | Images réelles (fond `video`) : plans vidéo et photos de terrain, zooms lents, ralentis, arrêt sur image ; éléments `plan_courbes` (plan réel sur carte ou projeté au sol) et `cible` |
| `video-system/moteur/illustrations.py`, `installer-agrandissement.sh` | Illustrations du propriétaire : découpe d'une planche, voile blanc retiré, agrandissement ×4 (Real-ESRGAN anime 6B, CPU, environnement à part), copies quadrillées pour relever les coordonnées |
| `video-system/moteur/images_ia.py`, `installer-images-ia.sh` | Images générées (Qwen-Image, Apache 2.0, local, sur processeur) pour illustrer les détails des scènes : `docs/IMAGES-IA.md` |
| `video-system/docs/CYCLE-QUOTIDIEN.md`, `journal/` | Le cycle autonome de 3 h : protocole, historique des messages, sujets à venir, réserve, comptes rendus |
| `video-system/docs/OUTILS.md` | Connecteurs et outils du dépôt comparés par fonction (24 décembre 2026) : offres, limites, ce qui sert chaque jour |
| `video-system/moteur/planning.py`, `calendrier/` | Calendrier éditorial : `calendrier.json` (un jour par ligne), `faits.json` (citations), `textes/` (seize textes officiels en texte brut, à chercher avec `grep`), `modele.html` (sa page) |
| `video-system/moteur/styles.py`, `marque/styles/` | Catalogue des 14 styles : `styles.json` (textes), un extrait de 3 s par style, planche et fiche |
| `video-system/moteur/statistiques.py` | Vues, durée regardée, courbe d'abandon, partages (Facebook et Instagram), lues chez Meta sans rien enregistrer |
| `video-system/docs/PLUGINS.md`, `.claude/settings.json`, `installer-plugins.sh` | Plugins et outils tiers : ce qui est installé, l'analyse SkillSpector, les précautions |
| `video-system/moteur/video_ia.py`, `docs/VIDEO-IA.md` | Vidéo générée par des modèles libres (NVIDIA Cosmos 3, LTX-2.5) sur les serveurs gratuits de Hugging Face : comparatif avec Kling, licences, quota, règles |
| `video-system/moteur/fige.py`, `marque/personnages/` | **Style « figé »** : personnages en papier découpé (contour blanc), poses immobiles mises en mouvement ; avatar du propriétaire (`geometre`, 8 poses), grand-père, petite-fille, voisine, chef du village, objets ; décor de papier `village`, limite en pointillés, photo finale ; découpe d'une planche en poses. Format : `docs/STORYBOARD.md` |
| `video-system/moteur/medias.py` | Prépare les vidéos et photos du propriétaire (recette `medias/recette.json` : extraits, recadrage sans visage, stabilisation, étalonnage) et leurs planches de contrôle |
| `video-system/moteur/plan_pdf.py` | Plan topographique PDF → géométrie anonymisée (`medias/plan-courbes.json`) : courbes, parcelle, bornes, bâtiment ; aucun texte ni nom ni coordonnée géoréférencée |
| `video-system/moteur/publier.py`, `test_publications.py` | Publication Facebook (API Meta) et secours Instagram (`--rattrapage`) : vérification des comptes visés, copie aux spécifications Meta, brouillon, programmation, suivi dans `projets/<p>/publications.json` |
| `video-system/moteur/noter.py` | Après une programmation : note la vidéo dans le projet, le calendrier TikTok, l'historique et le calendrier de trois mois ; dit quelle ancienne vidéo TikTok déplacer |
| `video-system/tiktok/calendrier.json` | Calendrier TikTok jusqu'au 15 janvier 2027, une vidéo par jour : date, texte d'origine, vidéo et publication Buffer |
| `video-system/moteur/voix.py` | Voix : script, découpage, alignement mot à mot (`aligner`) |
| `video-system/moteur/voix_libre.py`, `installer-voix-libre.sh` | Voix libre Chatterbox (gratuite, locale, contrôlée par transcription) : `docs/VOIX-LIBRE.md` ; `--modele`, `--catalogue`, `--extrait` |
| `video-system/marque/voix-libre/catalogue.json`, `extraits/` | Catalogue des voix : modèles (référence, moteur `chatterbox`, `voxcpm` ou `qwen`, réglages) et voix ElevenLabs déjà utilisées ; un extrait d'écoute par modèle |
| `video-system/moteur/voix_synthese.py`, `installer-voix-synthese.sh` | Voix de synthèse décrite par un texte (Parler-TTS, Apache 2.0) : référence Chatterbox qui n'appartient à personne |
| `video-system/moteur/voix_studio.py`, `installer-voix-studio.sh` | Moteurs de VoiceStudio sous licence Apache 2.0 (Qwen3-TTS, VoxCPM2) : voix décrite par un texte ou copiée d'une référence autorisée ; jamais OmniVoice (non commercial). Essai du 20 décembre 2026 dans `docs/VOIX-LIBRE.md` |
| `video-system/moteur/controle_voix.py` | Contrôle de la vidéo finie : bande son transcrite (Whisper large-v3), mots du script non entendus |
| `video-system/moteur/nouveau.py` | Crée un nouveau dossier de projet numéroté |
| `video-system/docs/STORYBOARD.md` | Format du storyboard et liste de tous les éléments animés |
| `video-system/docs/VOIX.md`, `docs/METHODE.md` | Méthode voix, charte éditoriale, contrôle |
| `video-system/docs/VOIX-LIBRE.md` | Voix gratuite Chatterbox (installation, voix de référence) et évaluation d'Open Higgsfield |
| `video-system/references/` | Catalogues du propriétaire (1000 idées, 10 000 effets), sélection retenue, skill v1, exemples à dépasser, **`banque-images.md`** (inventaire de son Google Drive), `liens-24-decembre.md` (les pages qu'il a envoyées : ce qui marche, ce que l'on garde) |
| `video-system/marque/` | Logo, palette, contact, réglages voix et audio (`marque.json`), présentation de l'entreprise |
| `video-system/projets/NNN-titre/` | Une vidéo par dossier : `storyboard.json`, `script-voix.txt`, `publication.txt`, `audio/`, `medias/` (images réelles préparées) |

## Historique
- `001-bornage-demo` : démonstration muette du moteur.
- `002-achat-terrain-5-elements` : « Acheter un terrain sans ces 5 éléments, c'est acheter un procès ». Voix ElevenLabs (prise B,
  alignée mot à mot). La version 2 du storyboard utilise la ville isométrique, des personnages et des interfaces animées.
- `003-implantation-batiment` : « Vous avez un projet de construction ? … contactez Géomètre Topo ». Voix ElevenLabs (prise B,
  alignée mot à mot). Premier décor `chantier` : le terrain prend sa pente, le plan se projette au sol, piquets posés sous la
  visée laser, compteur de pente (exemple 15 %, signalé « Exemple »), bâtiment qui s'élève.
  Version 2, demandée par le propriétaire : **présentation de chantier vue par drone** (plans plus serrés, orbites, viseur REC,
  étapes nommées sur le terrain, relevé topographique). Même voix. La version ville est gardée dans `storyboard-v1-ville.json`.
  Version 3, demandée par le propriétaire (« recommencez de zéro », rendu trop sombre) : **vraie 3D ensoleillée**, drone à 30 m
  qui fait le tour complet du chantier (360°), zoom sur le remblai, chantier embelli (palissade, stockage rangé, base vie,
  cônes, aménagement paysager final). Même voix, mêmes sous-titres. La v2 est gardée dans `storyboard-v2-drone.json`.
- `004-leve-bornes-courbes-niveau` : « Retour de terrain » d'après les vidéos, photos et le plan PDF du propriétaire (levé :
  bornes repérées puis implantées, levé dense, plan à courbes ; constat : bornes déplacées, voisinage ; conseil). Première vidéo
  en **images réelles** (`fond: video`) : plans recadrés **sans visage** (appareil, mains, borne, sol), aucun nom de client.
  Le vrai plan, anonymisé, se pose au sol puis se trace sur une carte. **Voix masculine à sa demande** : ElevenLabs « Tony »
  (`M4ZqLOXSFqxSkn9RDxFO`, eleven_v4, prise A). Les clips, photos et PDF d'origine ne sont pas versionnés (seulement les dérivés).
- `005-acheter-terrain-cadastre` : « Faut-il vraiment passer par le cadastre avant d'acheter un terrain au Cameroun ? », d'après
  un post du propriétaire, **reformulé en géomètre et vérifié sur les textes** à sa demande : le cadastre (identité physique),
  la conservation foncière (identité juridique) et le notaire (acte authentique) ; risques chiffrés par la loi. Nouvel élément
  `loi` : cartes de citation exacte (ordonnance 74-1 art. 8, décret 76/165 art. 1, 2 et 23, Acte uniforme OHADA sûretés
  art. 192, lettre-circulaire MINDCAF du 20 février 2026). Voix Rose (prise B).
  Version ville isométrique jugée **« trop sombre »** (gardée dans `storyboard-v1-ville.json`). Version 2, sur sa méthode :
  **plan général puis détails** avec ses illustrations (une carte 3D + 12 images, agrandies ×4) : la caméra vole sur la carte,
  chaque détail sort de sa zone puis y rentre ; décor clair, sans dégradés sombres. Même voix, mêmes cartes de loi.
- `006-on-fera-les-papiers-apres` : « On fera les papiers après, c'est le piège n°1 ». **Vidéo fournie par le propriétaire**
  (montage hors moteur, 44,6 s, miniature en ouverture), versionnée dans le projet (`video.mp4`, `couverture.jpg`,
  `video.json`) pour que la session puisse la publier sur Instagram. Elle tutoie et dit « ma page » : laissée telle quelle.
- `007-etapes-morcellement` : « Vous avez l'argent ? Le terrain n'est pas encore à vous », d'après **6 notes vocales** du
  propriétaire (passées du tutoiement au vouvoiement) : acquéreur, plan de bornage, numéro d'enregistrement au cadastre, dossier
  technique, acte de vente chez le notaire ; deux « Mais » (pas encore sécurisé, pas encore à vous). Sur sa méthode « plan général
  puis détails » : sa carte 3D (un chemin relie les lieux) et 12 illustrations (planche découpée, agrandies ×4). Nouvel élément
  `equation` (terme + terme = résultat) et option `ajuste` des plans (illustration entière sur fond flouté).
  **Voix du propriétaire copiée de ses notes avec Chatterbox**, à sa demande (gratuit, local). Ses notes s'arrêtent à l'acte de
  vente : l'inscription à la conservation foncière n'a pas été ajoutée (à proposer s'il le souhaite).
  Il a relevé que « sécurisé », « terrien » et « morcellement » n'étaient pas dits : la découpe en scènes coupait un dernier
  mot mal écrit par la transcription, et des bruitages masquaient « cadastre ». Corrigé (découpe, option `muet`) et
  contrôle ajouté : `controle_voix.py` sur la vidéo finale avant chaque livraison.
- `008` à `011` : **vidéos fournies par le propriétaire** (ses montages hors moteur, envoyés comme exemples le 9 décembre),
  à publier à sa demande du 15 décembre : `008-terrain-perdu-dette-maintenue` (72 s, « Scénario illustratif »),
  `009-titre-foncier-retire` (36 s ; art. 2, al. 3 et 4, du décret 76/165 modifié en 2005 : vérifié),
  `010-clause-inalienabilite` (motion 30 s), `011-immatriculation-directe` (2 min 40 ; **déjà publiée par lui le
  5 décembre** sans sa miniature, republication le 4 janvier confirmée par lui ; la miniature tutoie). Versionnées sans
  réencodage (`video.mp4`), avec couverture,
  `video.json` et texte du post. Laissées telles quelles.
- **Publication (10 décembre 2026)** : jeton de la Page en secret réseau (environnement par défaut, choix du propriétaire), app
  Meta « Geometre Topo Publication » en ligne. Programmé à sa demande : 002 lundi 14 déc. 18 h, 006 mercredi 16 déc. 18 h, 003 mercredi 23 déc. 18 h,
  004 samedi 19 déc. 7 h, 005 lundi 21 déc. 18 h, 007 samedi 26 déc. 7 h (heure du Cameroun). Le 15 déc., sans date donnée,
  dans le même rythme : 008 lundi 28 déc. 18 h, 009 mercredi 30 déc. 18 h, 010 samedi 2 janv. 7 h, 011 lundi 4 janv. 18 h.
  Le 20 déc., à sa demande (« programme ») : 012 mercredi 6 janv. 18 h (Facebook : Reel 4752940128326551 programmé chez
  Meta). Facebook est programmé chez Meta. Suivi : `projets/<p>/publications.json`. Instagram passait par des rappels de
  session ; la 005 a été manquée le 21 décembre à 18 h (limite d'usage de 5 heures de Claude), puis publiée le soir même. **Depuis
  le 22 décembre, Instagram et TikTok sont dans Buffer** : les sept Reels restants (003, 007 à 012) sont programmés, et la première
  vidéo TikTok publique est en ligne. Calendrier TikTok : 26 vidéos (les nôtres et celles de la Page depuis juillet 2026, sans les
  stories ni les doublons ; « Le métier est risqué » retirée de TikTok à sa demande). Les 14 anciens rappels Instagram sont désactivés : ne pas les réactiver.
  14 déc. : l'envoi direct Instagram est refusé au hasard (Meta le réserve aux applications « Facebook Login for Business »).
  L'Instagram de la 002 a été manqué le 14, puis publié le 15 à 8 h (rattrapage). Depuis, avec l'accord du propriétaire, chaque
  vidéo à publier sur Instagram a une **copie versionnée `projets/<p>/instagram.mp4`** (`publier.py --copie-instagram`, 42 Mo
  au plus) : Instagram va la chercher à son adresse GitHub publique (`video_url`). Les Releases GitHub sont refusées (HTTP 403).
  Cette copie ne sert plus que de secours (`publier.py --rattrapage`).
- **Statistiques (19 décembre 2026)** : à sa demande (« je ne reçois pas suffisamment de like »), le jeton de la Page lit aussi
  les statistiques (`read_insights`, `instagram_manage_insights` ; `video_insights` côté Facebook, `insights` côté Instagram).
  Constat : les J'aime suivent les lectures (environ 0,6 % des lectures sur Facebook). Ses vidéos brutes de terrain de 12 à 23 s
  ont été montrées 5 000 à 10 000 fois ; les vidéos longues de décembre (33 s à 2 min 38) s'arrêtent vers 250 lectures,
  car elles sont regardées 2 à 7 s en moyenne. Phrase « Commentez « VÉRIFICATION » et partagez » retirée du texte de la 008
  (Facebook diffuse moins les publications qui réclament un mot en commentaire ou un partage).
- `012-argent-ne-suffit-pas-conseils` (20 décembre 2026) : « Avoir de l'argent ne suffit pas pour réussir un projet de
  sécurité foncière, de lotissement, de construction ou autre » (liste ajoutée par lui) ; « il vous faut de bons conseils… »
  ; « avec Géomètre Topo… » ; WhatsApp. **Vidéo courte (22 s) qui fait « voyager »**, sur les statistiques du 19 décembre :
  vol de drone 3D d'arrivée à 110 m au-dessus du quartier puis descente sur le chantier (`altitude` par scène), étiquettes des
  types de projet, étapes 1-2-3 au sol, liste cochée, maison finie sous le CTA. Titre lisible dès la première image, **sans
  couverture en ouverture** ; la couverture part dans la grille Instagram (`cover_url`, `publier.py`).
  Voix : il voulait « une voix de père âgé » d'ElevenLabs. Deux prises d'Alain ont été générées (564 crédits), puis écartées
  car l'offre gratuite interdit l'usage commercial. Il a refusé l'offre payante, puis sa propre voix. Voix choisie par lui après
  écoute de trois voix de synthèse (« Prends la voix père âgé et programme ») : un homme âgé **de synthèse** (Parler-TTS, voix décrite par un texte, n'appartient à personne), repris par Chatterbox (modèle
  `pere-age`). « Géomètre Topo » et « lotissement » sont bien dits, contrôle Whisper large-v3 : 48 mots sur 48 (Whisper
  « small » entendait à tort « Geometry » et « l'autisme »).
  Même jour : **catalogue des voix** à sa demande ; Swiply abandonné (payant) ; pas de publication dans les groupes
  Facebook par l'API (supprimée par Meta le 22 avril 2024), seulement en partage manuel ; 003 et 005 laissées telles quelles,
  avec la voix Rose de l'offre gratuite (sa décision).
- **Voix (20 décembre 2026, suite)** :
  - MiniMax et Hailuo sont écartés : leur offre gratuite est réservée à l'usage personnel, et il a dit « Si c'est payant
    laissez tomber ».
  - VoiceStudio a été essayé à sa demande. Seuls Qwen3-TTS et VoxCPM2 (Apache 2.0) servent.
  - Cinq voix de synthèse (A à E) sont entrées au catalogue. Sa préférée, la E (`voxcpm-femme`), sera essayée sur les
    prochaines vidéos.
  - Il a demandé que Chatterbox travaille avec VoiceStudio. La méthode commune a été testée sur le script de la 012 :
    48 mots sur 48 avec Whisper large-v3, ressemblance de 0,964 avec la référence. La 012 programmée n'a pas changé.
  - Il a demandé de **continuer dans un nouveau chat**, sur la même branche (`session_01D2zg5UGqPdSNusNJgF97au`). La session du
    20 décembre (`session_01D2zg5WF6mzrd6qgjo3PRVp`) n'a plus aucun rappel depuis le 22 décembre : il peut l'archiver.
  - Avant de publier ou de reprogrammer une vidéo, lire son `publications.json` et la file de Buffer (`list_posts`).
  - Restent sans réponse de sa part : des versions de 15 à 20 s des vidéos déjà programmées, et « UltraCut ».
- `013-lemo-iso-argent-conseils` (20 décembre 2026) : **démonstration de Lemo-Opuscar** à sa demande (« montrez-moi sa
  puissance ») : style **Isometric Infographic** (plateau isométrique pâle, aplats), texte validé de la 012, **première vidéo
  avec la voix E** (`voxcpm-femme`, 48 mots sur 48 avec Whisper large-v3 sur la vidéo finie). 23,5 s, 1080 × 1920, −14 LUFS.
  Des pièces s'empilent seules ; les quatre projets restent gris ; une ligne de conseil les relie (étapes 1-2-3) ; bornes
  posées, lots tracés, maison qui monte ; légende finale avec logo et WhatsApp. Musique originale (marimba, kalimba, shaker,
  échantillons CC0). Source dans `film/` (moteur MIT repris de la démo, `build.sh` refait tout) ; non programmée.
  Son avis : « pour le moment ce n'est pas encore ça ». **Non validée** (22 décembre : « J'ai validé la première version […]
  avec la voix […] du grand-papa ») : la « nouvelle vidéo » valide est la **012**, voix `pere-age`. Ne pas finir ni programmer
  la 013 sans une demande claire. Il a redemandé la 012 (première version, même texte) en plus
  léger : réencodée à 6,6 Mo (CRF 25, 2 Mb/s au plus) au lieu de 22,8 Mo, envoyée sans toucher `instagram.mp4` programmée.
- `014-un-piege-ne-se-voit-pas` (23 décembre 2026) : « Un terrain se voit. Un piège, non. », **synthèse de tous ses messages** (002 à
  012 et vidéos de la Page), à sa demande : « récapitulatifs puissants […] synthèse grandiose sans tautologie », cinéma, lettres géantes,
  « propre style américain », textes qui apparaissent comme dans ses deux Reels de référence (Allsop : bloc qui tombe et rebondit,
  blanc gras + italique jaune ; Fad Edits : mots un à un, mot qui s'ouvre sur des images, rectangle qui devient un mot).
  68 s. Effet signature : le mot TERRAIN debout au soleil, dont l'ombre dit PIÈGE. Chaque phrase porte un seul message, aucun
  n'est répété. Voix `pere-age` (celle de la 012, validée), musique et bruitages originaux (`bande_son.py`, `sons.sh`).
  Il a aussi demandé le recensement des commandes « / » utiles : `docs/PLUGINS.md`.
  Son avis du 24 décembre : **« 014 est mieux »** (que la 015), « utilise un peu la voix E pour voir ce que ça donne ». Essai complet dans
  `014-un-piege-ne-se-voit-pas-voix-e/` : même film, voix E (`voxcpm-femme`), images et musique recalées (`bande_son.py caler`), 63 s.
  La version grand-papa a été réalignée puis programmée le 24 décembre (ses mots dits après une pause arrivaient à l'écran 0,2 à 0,5 s trop tôt).
- `015-le-piege-bande-annonce` (23 décembre 2026) : « Connecte-toi à Kling AI et Fish Audio, Blender en ligne, fais des recherches
  pour les meilleures vidéos cinéma et mets en application », avec deux références (*The Triangle of Editing* ; *How does animation
  work?*). **Bande-annonce de 28 s en 24 i/s**, avec ses images de terrain (004 et vidéos 1080p de sa Page) et des sols en 3D
  (Blender 5.2) : TERRAIN se dresse derrière l'homme à la canne, PIÈGE s'effondre dans la latérite, VENDU est peint trois fois,
  ARRÊTEZ TOUT est marqué sur la route, la vraie borne glisse sous la canne, le chantier passe du croquis au réel, GÉOMÈTRE TOPO
  sort de terre. Montée par `film.py` et `bande_son.py` (calage commun `audio/calage.json`), pas par `rendu.py`.
  **Voix du Nord** à sa demande (« Utilise la nouvelle voix pour cette vidéo »), 50 mots sur 50. « Géomètre Topo » se dit mal en début
  de phrase avec cette voix : faire dire « Chez Géomètre Topo : Géomètre Topo… » et couper. Il lui préfère la 014 (24 décembre) :
  non programmée.
  **Kling et Fish Audio** : un seul connecteur officiel (`https://api.fish.audio/mcp`), **relié par lui le 24 décembre 2026** (offre
  gratuite : 8 000 crédits par mois, usage personnel ; un devis Kling est refusé sans l'offre Plus, 15 $ par mois). Kling en direct
  interdit l'usage commercial sans accord écrit. Ses voix de femme : voir « Voix ». **Alternative libre à Kling et Higgsfield** : `docs/VIDEO-IA.md`. **Blender en
  ligne** : Higgsfield (`https://mcp.higgsfield.ai/mcp`), payant ; le nôtre tourne sur le serveur (`docs/CINEMA.md`).
- `016-montrez-nous-vos-limites` (24 décembre 2026) : « Voici davantage de vidéo, travaillons d'abord les vidéos en français, donc utilise
  Fish pour des voix de femme en français ». Film de 25 s avec **ses cinq nouvelles vidéos de terrain** (terre fraîchement ouverte, récepteur
  GNSS, trépied, chantier ; aucun visage, position GPS retirée) et les lettres géantes de la 014 : « Ce terrain est à vous ? Alors,
  montrez-nous ses limites. Cet arbre ? Ce mur ? Ce chemin ? Aucun n'est une limite sûre. Une vraie limite, c'est une borne… ». **Texte écrit
  par Claude**, à faire valider. La limite se trace en jaune sur la terre, puis s'efface. Voix de Manon (424 crédits), musique et
  bruitages originaux (`bande_son.py`). En réserve du cycle : à redire avec la voix E (publication impossible avec la voix Fish sans l'offre Plus).
- **Avatar et style « figé »** (24 décembre 2026) : « tu vas créer un avatar […] un outline blanc autour […] plusieurs profils du personnage figé, que tu
  pourras mettre en mouvement […] on pourra nommer ce style « figé » ». Avatar `marque/personnages/geometre/` : 8 poses, visage inventé (aucune photo de
  lui), tenue de ses planches ; dessiné par Canva (son compte, relié par Composio), agrandi et découpé ici (`SOURCE.md` : consigne à
  reprendre pour les autres personnages, `marque/personnages/SOURCE.md`). Le même concept servira aux vidéos à plusieurs personnages (notaire, géomètre, vendeur…). **Style validé**
  le jour même : « J'aime vraiment ce style de personnages avec les outline blanc en mouvement, j'ai presque envie de te demander de reprendre
  certaines vidéos… bref on verra ». Ne reprendre une vidéo dans ce style que s'il le demande ; la meilleure candidate est la 007 (acquéreur,
  géomètre, cadastre, notaire).
- `017-la-question-a-grand-pere` (24 décembre 2026) : **première vidéo du cycle autonome** et premier film en style Figé. « Pendant les fêtes, posez une question à votre
  grand-père : où s'arrête notre terrain ? » 35 s, voix E, famille au village, limite de papier qui s'envole avec la mémoire, décret 76/165 (art. 14 : les voisins signent le
  procès-verbal de bornage, lu dans FAOLEX), photo de famille finale. Sujet de saison, choisi sans le consulter, comme il l'a demandé.
- `018-le-vendeur-presse` (24 décembre 2026) : « Fais la vidéo du vendeur pressé pour le 27 décembre ». « Payez en liquide, je repars ce soir ! » ; la phrase qui fait le tri : « Rendez-vous chez le
  notaire. » Style Figé (nouveaux : vendeur, notaire, réveil, billets, étude), voix E, ordonnance 74-1 art. 8 et Code général des impôts art. 90 (plus-value : 5 %, 10 % en espèces). Première
  image de son Drive : le récepteur GNSS remplace le papier quand il faut « faire vérifier le terrain ».
- `019-le-tour-du-terrain-en-foret` (24 décembre 2026) : « voici une vidéo que tu vas devoir reproduire, changer l'avatar et l'environnement, il est en forêt, reproduire simplement » (Reel d'un homme de dos qui
  marche pendant que le plan se dessine). 20 s, **sans voix**, style « Pas à pas » : son avatar au casque jaune (`marque/personnages/homme-gnss/`), plans animés par Cosmos 3 et Wan 2.2, nouvel élément `carnet`
  (le plan se trace, 936 m² à la fin, « Exemple »). Ses corrections : « Il tient un GNSS » (jamais de canne rouge et blanche dans ses mains), « Le modèle de borne » (gros plan : la pointe se pose sur le
  fer, puis la caméra recule ; `borne.py`). Ses vues de dos d'un homme à la casquette noire (`marque/personnages/homme-casquette/`) sont gardées pour un film à part. Remplacée par la 020.
- `020-les-bornes-n-ont-qu-une-version` (24 et 25 décembre 2026) : « Nous allons tout recommencer cette vidéo […] toute la scène grâce à Blender […] le personnage doit être le même durant toute la vidéo, le géomètre lève les
  bornes l'une après l'autre […] éviter les textes inutiles, ça étouffe […] pas besoin de dire ce que fait le géomètre […] je compte sur toi pour la fidélité, c'est la consigne pour noter les différents résultats ». Scène
  entière dans Blender 5.2 d'après ses planches (homme à la casquette noire, GNSS Hi-Target, borne, forêt et maïs) : neuf plans. Le 25 décembre, il donne son texte (« faisons simple […] vous avez un terrain avec un voisinage
  pas clair […] même en brousse il marche, il fait le tour et en quelques heures vous avez vos bornes au bon endroit et une superficie exacte ») et **sa police** (Reel de Kienobi : grotesque grasse très serrée + italique à fort
  contraste, puis les mots de la voix un par un, `texte.py`). **Version 2, « Terrain pas clair ? Appelez le géomètre »**, 28 s : des photographies transportées sur les images de Blender (`photo.py`, `matiere.py`), sans outil de
  vidéo par IA, donc sans rien qui change en route. Le 25 décembre, « Je valide cette vidéo pour le 29 après le
  changement à la voix percutante, on va appeler ce style "GTA" » : **voix F, programmée le 29 décembre à 18 h partout** ; la version dite par Manon lui est envoyée pour comparer. Méthode, pièges et durées : `NOTES.md` ; second avis par
  `juge.py` (Gemini, clé Google).
- **014 programmée le 25 décembre** par le cycle, voix de grand-père : c'est la version qu'il a aimée (« 014 est mieux ») ; la voix a été réalignée avant.
- Les exemples du propriétaire (`video-system/references/exemples/`) sont la barre à dépasser. Leurs points forts : personnages,
  cartes, mots surlignés, CTA en boutons. Leurs défauts : effet diaporama, styles disparates, sous-titres coupés, mises en page répétées.
