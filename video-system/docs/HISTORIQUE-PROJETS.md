# Historique des vidéos et des décisions

Déplacé de `CLAUDE.md` le 28 décembre 2026 (la mémoire du projet se relit à chaque session : plus courte, elle coûte moins). Une entrée par vidéo ou par décision, la plus récente à la fin.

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
- `022-qui-sait-ou-est-le-papier-du-terrain` (26 au 28 décembre 2026) : « Qui, chez vous, sait où est le papier du terrain ? », 32 s, style Maquette et Figé : une maison de poupée filmée d'une seule prise dans Blender, la grand-mère en
  papier qui savait, le matin du nouvel an. Voix E. Programmée le 1er janvier 2027. Cycle interrompu par la limite d'usage hebdomadaire de Claude, repris le 28.
- **28 décembre 2026, ses demandes** : jours de création (mardi, mercredi, samedi, dimanche), heures variées, pause quand une vidéo décolle, stories ; atelier commun avec GPT et deux autres agents ; alerte un mois avant la fin du calendrier ;
  accueil du site : sa vidéo « Aucun travail n'est à négliger » d'abord, **puis les autres** (retirées par erreur, remises le même jour). **PlugKit** (plugkit.co) : payant, 490 $ par an, même usage que Meta et Buffer : écarté.
  **Blow Up** : application de téléphone sur abonnement, sans accès par programme. **HeyGen** gratuit : ses vidéos restent à HeyGen, usage personnel seulement.
- `023` à `028` (28 décembre 2026), **six vidéos « Filmé »** : « je veux dans le calendrier qu'il y ait des vidéos uniquement via caméra, filmées par un homme […] vérifier les rushes dans Drive et utiliser celles qui n'ont pas encore été publiées », puis
  « les autres » (un second album). 13 à 17 s chacune, rien que ses images de téléphone, une question en légende blanche dès la première image, la réponse montrée par la caméra, le son du terrain et une musique originale. Ni voix ni image créée par IA,
  donc pas d'étiquette. Le 3 janvier, puis chaque lundi jusqu'au 8 février, **en plus** des sujets prévus : `023-la-borne-sous-les-herbes`, `026-ce-mur-n-est-pas-la-limite` (11), `025-cette-pierre-n-est-pas-une-borne` (18),
  `028-avant-de-mesurer-on-marche` (25), `024-ou-finit-ce-terrain` (1er février), `027-l-appareil-a-la-fenetre` (8). Pourquoi ce rythme : trois de ses quatre vidéos les plus vues sur Facebook sont des vidéos brutes (9 900, 6 600 et 5 200 vues).
  Écartés : visages, plaque de voiture, gilet d'une autre entreprise, capture WhatsApp, plans nommés, et les rushes déjà publiés (chaque plan comparé à toutes ses vidéos en ligne, puis à l'œil). **Refusées le 29 décembre** : « Je n'aime pas la façon avec laquelle vous avez utilisé les rushes ». Aucune n'est sortie : remplacées aux mêmes dates par 029 à 034.
- `029` à `034` (29 décembre 2026), **six vidéos « Filmé », nouvelle manière**, sur sa correction : « la façon dont je demande d'utiliser les vidéos : d'avoir des messages pertinents comme l'immatriculation directe et indirecte, le morcellement et
  toutes les autres approches […] je vous donne un message spécifique, je vous raconte une journée ». Ses rushes portent donc un vrai message, dit par la voix E, chaque phrase sur l'image qui la montre, les étapes numérotées avec leur article :
  `029-il-voulait-juste-un-leve` (3 janvier), **la journée qu'il a racontée** (le client demande un levé, il veut aussi le dossier technique, on part en visite) ; `032-acheter-une-partie-morcellement` (11) ; `031-titre-foncier-voie-indirecte` (18) ;
  `033-acheter-tout-mutation-totale` (25) ; `034-un-lot-a-vendre-regardez-par-terre` (1er février) ; `030-titre-foncier-voie-directe` (8). Onze faits ajoutés à `faits.json`, chacun avec sa citation. La 031 et la 034 s'ouvrent sur une plaisanterie (sa demande du même soir : « des blagues dans certaines vidéos, pas toutes, dans les premières phrases, rien de péjoratif ») :
  le moustique, puis les grillons. Leçon : la réécoute a entendu « cinq ans **ou** plus » pour « cinq ans **au** plus », le contraire de la loi : écrire « cinq ans maximum ».
  **Remontées le 30 décembre**, avec la 037, sur sa correction : « Faut pas flouter les visages […] je n'apprécie pas vraiment qu'il les même rushes partout, tu peux soit utiliser 3 à 4 même environnement pour une vidéo, mais pas 9 […] il ny plus rien de nouveaux […] je dois quand même dire que lancé est bonne ».
  La voix, les mots, la musique et l'ouverture qu'il aime n'ont pas bougé ; les images, si : deux à quatre lieux par film, chaque lieu dans un seul film (`references/rushes.json`), aucun flou, un papier ou un tracé quand rien ne montre la phrase. 029 : le téléphone à la main dès la première seconde, le champ, la station,
  la borne au carnet ; 037 : la voiture, le mur aux arbres, la flaque, la route ; 032 : la parcelle verte, la canne, le prisme ; 031 : les fleurs, la brousse, le champ, l'immeuble en chantier ; 033 : la maison et sa cour, le mur au trépied ; 034 : la prairie, la vallée, la borne ; 030 : la terre aux palmiers, la piste, la route du village.
  **Des bornes que l'on voit** (sa remarque du soir, 30 décembre) : « certaines vidéo qui parle de borne ne sont pas suffisamment représentative, dautre le sont, la vidéo qui pèse 52Mo par exemple ». C'était la 030 : au mot « borne », la borne dans l'herbe haute, puis les deux hommes aux jalons
  (« en présence des voisins »), qui restent sous l'avis de fin de bornage. La 033 en a deux, jamais montrées, retrouvées dans son Drive : au pied d'un poteau de clôture, derrière une planche (« d'une borne à l'autre »). La 029 montre la sienne de près quand « on cherche les bornes ». 022, 032, 034, 035 et 037 étaient déjà bonnes.
  **Plus de contour jaune** (31 décembre, 3 h, capture de la 033) : « Je n'aime pas le fait que tu dessine la parcelle le contour de la parcelle comme tu le fais […] modifiez cela partout ». Treize tracés retirés des 029, 030, 032, 033 et 034 ; quand la phrase parle du plan, de la superficie, d'une part ou des lots, une feuille de plan se dessine en traits fins, bornes numérotées, nord (nouveau : `document`, `"plan"`).
  Les films en papier gardent leur limite, à sa demande. Voix et musique identiques. Son avis : attendu.
  **La 029 refaite entièrement** (31 décembre, 9 h) : elle disait « le dossier technique, c'est ce qu'on lui remet : le plan, les coordonnées, la superficie ». Ses deux corrections : « quand on dit dossier technique, ça engage déjà le cadastre », puis « C'est le cadastre qui compose le dossier
  technique […] un dossier qui regroupe plusieurs éléments […] dossier technique de morcellement, d'immatriculation directe, indirecte par voie de concession, d'abord provisoire, ensuite définitif ». Même ouverture (« lancé est bonne ») et mêmes quatre lieux ; nouveau texte, nouvelle voix
  (H, chaude et posée ; la G des premières heures, il l'a fait supprimer), et une image centrale : une chemise cartonnée tamponnée « Cadastre » où chaque élément tombe sur son mot (nouvel élément `dossier`), à côté d'une vraie borne. Le site disait la même erreur : service, article et pages anglaises réécrits. Règle dans `CLAUDE.md`.
- `035-ils-ont-vendu-le-terrain-de-papa` (29 décembre 2026, rattrapage du cycle) : « Ils ont vendu le terrain de papa. Sans leur sœur. », style Figé, voix E. Trois frères de papier serrent la main de l'acheteur, leur sœur arrive avec ses valises : « Et ma part ? ».
  Loi n° 80-22, article 1er, puis la bonne façon : le partage d'abord, notaire ou tribunal, et la part de chacun bornée. Personnages neufs (`freres`, `soeur`, `papa`) dessinés par Z-Image-Turbo, gratuit, en deux minutes. Pas de plaisanterie : le sujet fait mal.
- `037-votre-telephone-se-trompe` (30 décembre 2026, cycle de 3 h) : « Votre téléphone peut se tromper de cinq mètres », style Terrain, voix E, 28 s, pour le 9 janvier. Aucun plan reçu de lui pour ce jour : un de ses rushes montre une borne derrière une
  voiture, puis son récepteur. L'épingle du téléphone quitte la borne et s'arrête cinq mètres plus loin, au bout d'une règle peinte au sol en vraie perspective (`regle_sol`, `position_sol`) : plus long que la voiture. Puis 20 m × 5 m = 100 m², et la
  pointe du récepteur se pose sur la borne (deux photos au même cadrage). Sources : GPS.gov, relu cette nuit. La 036 (« Les mangues du voisin », 7 janvier) attend cinq images.
