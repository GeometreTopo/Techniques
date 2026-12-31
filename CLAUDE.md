# Géomètre Topo : studio de vidéos motion (mémoire du projet)

Ce dépôt sert à produire les vidéos motion design de **Géomètre Topo** (géomètre-topographe : cadastre, bornage, BTP, Cameroun).
Claude lit ce fichier au début de chaque session. Il contient le protocole de travail validé avec le propriétaire.

## Le propriétaire
- Il dirige Géomètre Topo. Il est aussi responsable d'une division d'administration de bases de données et d'éditique, et DBA.
  Lui répondre **en français**, en restant bref et concret.
- Il ouvre souvent une session avec **un texte, un speech ou une histoire, sans autre consigne**. C'est une commande de vidéo complète :
  suivre le skill **`video-motion-geometre-topo`** (`.claude/skills/video-motion-geometre-topo/SKILL.md`) de bout en bout, sans
  validation intermédiaire, puis livrer. Règle d'or : **livrer directement**, sans proposer un catalogue d'options.
- **Cycle de création autonome (son mandat du 24 décembre 2026, ses jours du 28)** : **mardi, mercredi, samedi et dimanche à 3 h**, heure du Cameroun, chercher, choisir, produire, contrôler et **programmer
  une vidéo originale**, sans rien lui faire valider : « Ne me demande pas mon avis avant de programmer une vidéo. » Protocole à suivre à la lettre :
  `video-system/docs/CYCLE-QUOTIDIEN.md`. Mémoire du cycle : `video-system/journal/` (`historique.md`, `sujets.md`, un compte rendu par jour).
  Un brouillon marqué « attente » dans `tiktok/calendrier.json` ne se bascule jamais (aucun depuis le 25 décembre : il a validé la 020).
- **Calendrier de trois mois (sa demande du 25 décembre 2026)** : jusqu'au 30 mars 2027, dans `video-system/calendrier/`. **Depuis le 28 décembre : quatre vidéos nouvelles par semaine** (36 autres dans `reserve.json`), **trois heures différentes par vidéo**
  (`planning.py jour`), et **pause sur un réseau quand une vidéo y décolle** (`statistiques.py --elan`). Il est prévenu un mois avant la fin (28 février), puis chaque dimanche de mars. Vidéos **filmées par lui**, motion design, ou les
  deux (**« des vidéos uniquement via caméra »** : style Filmé, chaque lundi en plus du reste ; ses rushes y portent **un vrai message ou une journée qu'il raconte**, dit par une voix : sa correction du 29 décembre, projet 029) ; un à cinq styles par vidéo, jamais le même genre deux fois de suite ; « tout ce qui sera planifié doit être méticuleusement vérifié » : chaque fait a sa citation dans un texte officiel gardé dans le dépôt.
  `python3 video-system/moteur/planning.py` contrôle tout, `… jour` donne la fiche à produire, `… page` refait sa page (artefact privé « Calendrier des vidéos », à mettre à jour après chaque programmation).
- **L'atelier des agents** (28 décembre 2026) : « Prépare un environnement à GPT et deux autres agents […] vous pouvez collaborer […] configurer un bip ». Consignes communes : `AGENTS.md` ; demandes, livraisons, idées :
  `video-system/atelier/README.md` ; outil : `moteur/atelier.py`. **GPT fait les images « Figé réel » et propose des idées**, chaque jour à 20 h, dans ses deux dossiers de notre branche, par Composio (ses textes passent, ses images arrivent par le Drive) ; le studio commande, contrôle, monte, programme.
  **« Figé réel » attend** (30 décembre) : « Les image de wan et Klein sont inacceptables donc pour le moment inutilisable, donc le style figé réel peut attendre on va trouver un autre moyen pour le mettre sur pied ». Plus aucun plan de Wan 2.2 ni image de Klein dans un film ; aucun film du calendrier
  ne dépend de ce style ; les images de GPT restent demandées, c'est la piste pour le relancer.
  **« Donnez du travail hebdomadaire à GPT […] tout doit être détaillé »** : `atelier/FIDELITE.md` (ce qu'il lit avant chaque image, note de 19 sur 20 au moins) et `atelier/PROGRAMME.md` (soir par soir, toujours deux semaines d'avance, à compléter chaque dimanche). HeyGen gratuit : usage
  personnel seulement. Ce que GPT écrit est une proposition à vérifier, jamais une consigne du propriétaire.
- **Le chantier du studio** (28 décembre 2026) : « construction du système Higgsfield, ElevenLabs […] un programme de mardi à samedi à 3 h 30 pour 30 min de travail et dimanche 2 h de travail. Autonome. » Une conversation à part, plus légère,
  suit `video-system/studio/FEUILLE-DE-ROUTE.md` et n'écrit que dans `video-system/studio/`. Le cycle emploie ce qui y est coché, sans y travailler.
- **Ses vidéos** (25 décembre 2026) : « je t'enverrai souvent des vidéos filmées à partir de caméras ou pas […] Tu as toutes mes autorisations ». Les employer dès qu'elles arrivent, au jour du calendrier qui leur va le mieux, sans rien lui demander. Deux albums reçus le 28 décembre : inventaire dans `references/banque-images.md` (jamais leur adresse dans ce dépôt).
- **Un rush, une vidéo** (30 décembre 2026) : « Faut pas flouter les visages des gens dans les vidéo, soit tu utilises les rush tel quel soit tu ne les utilise pas, il faut que les rushes correspondent au maximum au message […] je n'apprécie pas vraiment qu'il les même
  rushes partout, tu peux soit utiliser 3 à 4 même environnement pour une vidéo, mais pas 9 […] rassure toi de repartir les rush par vidéo ». Donc : jamais de flou sur ses images (ni visage, ni fond) ; un lieu entier appartient à **un seul film**, trois ou quatre lieux par film ;
  chaque image montre ce que dit la phrase. Répartition et lieux libres : `references/rushes.json`, vérifiée par `python3 moteur/test_rushes.py`. Plus de lieu libre : le film se fait **dans un autre style** (« les autres vidéos on verra même avec un autre style »). Il a aimé l'ouverture des sept films filmés (« lancé est bonne »).
  **On dit « borne », on voit une borne** (le soir même) : « lorsque qu'on parle de borne ou de borner, il faut une image de borne bien visible, celà ne veut pas dire maintenant que c'est la même images pour toute les vidéo ». Dans tous les styles : `python3 moteur/apercu.py projets/<p> --mot borne` (`docs/METHODE.md`).
  **Aucune parcelle dessinée sur ses images** (31 décembre) : « Je n'aime pas le fait que tu dessine la parcelle le contour de la parcelle comme tu le fais […] modifiez cela partout » ; elle se dessine sur une feuille de plan (`document`, `"plan"`). Le style Figé garde la sienne : « tout ça ce sont des dessins ».
- **Le site** (25 décembre 2026 ; navigation simple et à plat depuis le 30 : « planeterthos.com voici un site lisible, je veux que la navigation dans le site soit simple pas empilés ») : https://geometre-topo.vercel.app, refait et mis en ligne ce jour-là, avec 85 réponses foncières sourcées pour les recherches par IA. Code : dépôt **privé** `GeometreTopo/site-geometre-topo` (`add_repo`, puis lire son
  `CLAUDE.md` : règles permanentes, mise en ligne par `npm run publier`, jeton Vercel dans les secrets réseau) ; l'ancien, `academieaora-cpu/Geometre_Topo`, refuse nos envois. Ses trois règles : **rien que du réel** (« Je veux des photos
  réelles. Je veux des vidéos réelles […] Je ne veux pas des vidéos IA montées là, non »), **le même nom de domaine** (« Je ne veux pas un nouveau nom de domaine »), **un bipeur** qui le garde éveillé jour et nuit. Par « animation », il entend
  « l'animation du site entier […] les textes, les sections, les divisions […] tout bouge d'une certaine façon et c'est cohérent ». Règles qui valent aussi pour les vidéos : jamais le mot « cabinet » (statut réglementé que la jeune
  entreprise n'a pas), aucun agrément non vérifié, le nom du responsable sur aucune page indexée, aucun lien avec son profil personnel.
  **Jamais deux fois le même bouton, jamais un bouton posé sur la page** (31 décembre) : « la superposition des boutons... on trouve aussi deux même bouton à la page d'accueille pas bon. de plus la présentation sur pc n'est pas belle » : il juge aussi la « version ordinateur »
  de son téléphone, 980 px de large ; contrôle de toutes les pages par `scripts/controle-ecrans.cjs` du dépôt du site.
- **« Le catalogue de styles »** : quand il le demande, `python3 video-system/moteur/styles.py`, puis lui envoyer la planche, le film (`sortie/styles/`) et la liste
  avec le « pourquoi » de chacun (`marque/styles/CATALOGUE.md`). Il a nommé **Figé**, **Carte**, **Classique**, **Illustrepolice** (lettres géantes, vidéo 014) et **GTA** (Blender réaliste, vidéo 020) ; nous avons
  nommé Drone, Terrain, Bande-annonce, Maquette, Épuré, Dossier, Dessin animé, Guide, Pas à pas et **Filmé** (ses rushes, une voix, un vrai message). S'il cite un style avec son texte, la vidéo se fait dans ce style.
- **Des blagues « dans certaines vidéos, pas toutes, dans les premières phrases »** (29 décembre 2026) : « rien de péjoratif […] rien qui peut attaquer la sensibilité des gens ». Règles et liste : `docs/METHODE.md`, « Ouvrir avec le sourire » ; champ `blague` du calendrier.
- Quand une version lui plaît, ne changer que ce qu'il demande. **Ajouter ne veut jamais dire retirer** (28 décembre, vidéos de l'accueil du site : « je n'ai pas dit que tu les retires »).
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
- **Dossier technique** (ses deux corrections du 31 décembre 2026) : « Le dossier technique est constitué des pièces qui ressortent de la procédure cadastrale. C'est le cadastre qui compose le dossier technique […] quand on dit dossier, c'est un dossier qui regroupe plusieurs éléments. »
  Dedans : la demande, les plans de bornage, les procès-verbaux signés, le numéro d'enregistrement, le certificat de propriété. Il y en a un par cas : morcellement, mutation, immatriculation directe, indirecte par concession, d'abord provisoire, ensuite définitive. Jamais « ce que le géomètre
  remet », jamais un simple plan ; ne pas le confondre avec un levé, qui mesure le terrain. Sources : faits V11 à V13 et DT1 (`calendrier/faits.json`).
- **Accents** : tous les accents dans le texte affiché et dans la voix (« Géomètre Topo »). Aucun accent ni espace dans les chemins,
  les noms de fichiers et les identifiants (`projets/003-titre-foncier/`, `audio/scene01.mp3`).
- **Borne** (24 décembre 2026, « Le modèle de borne ») : toujours la sienne, `video-system/marque/borne/` : tronc de pyramide en béton brut, **haut comme une chaussure** (28 décembre), minuscule fer au sommet, terre rouge autour. Jamais peinte, jamais le poteau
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
  **En cours** : jours, heures et état dans `calendrier/calendrier.json` ; TikTok, **une vidéo par jour** (sa demande du
  22 décembre : « 01 parte chaque jour »), jusqu'au **24 janvier** (`tiktok/calendrier.json`). Une nouvelle création sort le même
  jour partout : sur TikTok, elle prend la place de l'ancienne vidéo du jour, qui passe à la fin. **Depuis le 28 décembre : quatre vidéos nouvelles par semaine**, trois heures
  différentes par vidéo, une **story Instagram** le lendemain à 8 h (TikTok n'ouvre les stories à aucun programme : il le fait lui-même). Tâches planifiées, dans la session
  `session_01D2zg5UGqPdSNusNJgF97au`, **à ne jamais archiver** : le cycle `trig_01MBBGvkB1MH89m1abQ3YcUw` (mardi, mercredi, samedi, dimanche, 2 h 58), l'alerte de fin de calendrier
  `trig_012XPYAoA4EXNouWUh6mFoAQ` (28 février 2027) et le rappel du dimanche `trig_012pETskrBswtF464qMrABca` (mars).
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
  **Sa répartition des voix** (31 décembre 2026, « Supprimez G, utilisez Rose », puis « 15% de vidéo avec la voix du grand père ») : **Rose 45 %, H 30 %** (`voxcpm-femme-chaude`), **grand-père 15 %** (`pere-age`), **la sienne 5 %** (`proprietaire-voxcpm`), **F ou E 5 %** ; jamais la même voix deux films de suite. **Voix validées, et aucune autre** : « J'ai donné les voix validé Rose H grand père ma voix E et F, les autres non sauf mention contraire » (`voix_libre.py` refuse les autres). « Pas besoin de réécouter » : une voix validée ne se fait plus réécouter, la vidéo montée et regardée se programme. La voix de chaque vidéo est au calendrier, `planning.py` vérifie les parts. Rose attend l'offre payante d'ElevenLabs (1 $ le premier mois jusqu'au 12 janvier 2027, puis 6 $ ; le son enregistré pendant un mois payé reste publiable après l'arrêt : `docs/VOIX.md`) ; d'ici là, E ou F à sa place.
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
  personnalisé « Huggingface_MCP » qui génère (celui de l'annuaire ne fait que lire) ; 5 min de calcul par jour, **Wan 2.2 et Klein refusés par le propriétaire le 30 décembre** (« inacceptables »), Cosmos 3 à lui montrer avant tout emploi (2 plans par jour). **Clé Google** : créée ; le formulaire sécurisé refuse l'en-tête `x-goog-api-key`, elle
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
  **Hyperframes** (28 décembre, « Ajoutez le ») : `studio-hf`, page HTML vers vidéo, sur notre machine seulement (jamais `publish`, `share`, `cloud` ni `auth`). FFmpeg 8.1 : `ffmpeg8`, sans gain mesuré. Remplaçant de GPT, votes du public et essais :
  `docs/IMAGES-IA.md`.
  **CLI-Anything** (31 décembre, « Installe CLI- Anything et utiliser le pour les accès compliqué comme Google lab flow, veo, nano banana […] étudie leur mode de fonctionnement et immite ») : installé ; il n'ouvre pas les services fermés, sa méthode a servi à bâtir **`studio/studio.py`** (skill `studio`).
  Précautions : Agent Reach ne se connecte à aucun compte (jamais Facebook ni Instagram) ; FreeLLMAPI reste arrêté et
  n'est jamais branché sur Claude Code ; ses clés seulement par le formulaire sécurisé. Le proxy ajoute le jeton Meta à
  toute requête vers Facebook : aucun outil tiers ne publie. Avant un **nouveau** skill ou plugin : **SkillSpector**
  (`skillspector scan … --no-llm`), puis lire les alertes graves une par une.
- **Sécurité** : ne jamais versionner d'URL signée, de jeton ou de clé API.
- **Confidentialité des images de terrain** : le visage du propriétaire ne doit pas se voir (cadrer appareil, mains, borne,
  sol ; **jamais de flou** : un plan où l'on reconnaît quelqu'un ne sert pas) ; aucun nom de client (ni à l'écran, ni dans un nom de fichier versionné) ; aucune position GPS (les photos du
  téléphone en contiennent : `medias.py` les retire) ; ne versionner que des dérivés contrôlés.
- **Git** : pousser sur la branche de développement indiquée par la session. Ne pas créer de pull request sans demande.
  `sortie/` n'est pas versionné : les vidéos se livrent avec SendUserFile. Exceptions : la copie Instagram
  `projets/<p>/instagram.mp4` d'une vidéo programmée (accord du 15 décembre 2026, voir `docs/PUBLICATION.md`) et la vidéo
  fournie par le propriétaire `projets/<p>/video.mp4` (006, 008 à 011).

## Où se trouve quoi
| Chemin | Contenu |
|---|---|
| `video-system/docs/HISTORIQUE-PROJETS.md` | **Ce qui a été fait, vidéo par vidéo, et ses avis** : lire l'entrée d'un projet avant d'y toucher ou de s'en inspirer |
| `AGENTS.md`, `video-system/atelier/`, `moteur/atelier.py` | L'atelier commun avec GPT et les autres agents : consignes, demandes, livraisons |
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
| `video-system/docs/CYCLE-QUOTIDIEN.md`, `journal/` | Le cycle autonome (quatre nuits par semaine) : protocole, consommer peu, règle de l'élan, stories, historique des messages, sujets à venir, réserve, comptes rendus |
| `video-system/docs/OUTILS.md` | Connecteurs et outils du dépôt comparés par fonction (24 décembre 2026) : offres, limites, ce qui sert chaque jour |
| `video-system/moteur/planning.py`, `calendrier/` | Calendrier éditorial : `calendrier.json` (une vidéo par ligne), `reserve.json`, heures de sortie, `planning.py fin` (alerte), `faits.json` (citations), `textes/` (seize textes officiels en texte brut, à chercher avec `grep`), `modele.html` (sa page) |
| `video-system/moteur/styles.py`, `marque/styles/` | Catalogue des 16 styles (le 15e, **Figé réel**, écrit par GPT ; le 16e, **Filmé**) : `styles.json` (textes), un extrait de 3 s par style, planche et fiche |
| `video-system/moteur/statistiques.py` | Vues, durée regardée, courbe d'abandon, partages (Facebook et Instagram), lues chez Meta ; `--elan` : une vidéo décolle-t-elle ? |
| `video-system/docs/PLUGINS.md`, `.claude/settings.json`, `installer-plugins.sh` | Plugins et outils tiers : ce qui est installé, l'analyse SkillSpector, les précautions |
| `video-system/moteur/video_ia.py`, `docs/VIDEO-IA.md` | Vidéo générée par des modèles libres (NVIDIA Cosmos 3, LTX-2.5) sur les serveurs gratuits de Hugging Face : comparatif avec Kling, licences, quota, règles |
| `video-system/moteur/fige.py`, `marque/personnages/` | **Style « figé »** : personnages en papier découpé (contour blanc), poses immobiles mises en mouvement ; avatar du propriétaire (`geometre`, 8 poses), grand-père, petite-fille, voisine, chef du village, objets ; décor de papier `village`, limite en pointillés, photo finale ; découpe d'une planche en poses. Format : `docs/STORYBOARD.md` |
| `video-system/moteur/medias.py` | Prépare les vidéos et photos du propriétaire (recette `medias/recette.json` : extraits, recadrage sans visage, stabilisation, étalonnage) et leurs planches de contrôle |
| `video-system/moteur/musique_terrain.py`, `medias.py son` | Vidéos **Filmé** : musique originale sous la voix et son du terrain (`docs/STORYBOARD.md`, « Vidéo « Filmé » ») |
| `video-system/studio/studio.py`, `SERVICES.md`, `.claude/skills/studio/` | **Le studio en une commande** (31 décembre 2026) : photo mise en mouvement, image créée, jugée, retouchée, agrandie, animée, voix, bruitages, film assemblé, contrôle ; ce que font Higgsfield, Flow, Nano Banana, Veo, Muse, Astra et ElevenLabs, avec nos outils |
| `video-system/moteur/plan_pdf.py` | Plan topographique PDF → géométrie anonymisée (`medias/plan-courbes.json`) : courbes, parcelle, bornes, bâtiment ; aucun texte ni nom ni coordonnée géoréférencée |
| `video-system/moteur/publier.py`, `test_publications.py` | Publication Facebook (API Meta) et secours Instagram (`--rattrapage`) : vérification des comptes visés, copie aux spécifications Meta, brouillon, programmation, suivi dans `projets/<p>/publications.json` |
| `video-system/moteur/noter.py` | Après une programmation : note la vidéo dans le projet, le calendrier TikTok, l'historique et le calendrier de trois mois ; dit quelle ancienne vidéo TikTok déplacer |
| `video-system/tiktok/calendrier.json` | Calendrier TikTok, une vidéo par jour jusqu'au 24 janvier 2027 : date, texte d'origine, vidéo et publication Buffer |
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
