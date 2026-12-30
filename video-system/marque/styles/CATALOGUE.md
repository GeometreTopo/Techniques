# Catalogue des styles de vidéo

Dites le nom du style avec votre texte (« fais-la en Illustrepolice »). Sans précision, on prend celui qui sert le mieux le sujet,
jamais le même deux jours de suite. Les styles se mélangent : la 016 est un Terrain avec des lettres Illustrepolice.

## 1. Figé
*Modèle : avatar du géomètre, 017*

Des personnages découpés, avec un contour blanc. Ils sont immobiles, mais on les déplace, on change leur pose, ils entrent, marchent et se parlent.

- **Pourquoi le choisir** : Un visage attire l'œil avant tout le reste, et la situation se comprend même sans le son.
- **Pour quels sujets** : Scènes de vie, dialogues, erreurs à éviter, humour : vendeur, notaire, famille, voisin…
- **À savoir** : Chaque nouveau personnage se dessine une seule fois. Prêts : le géomètre (8 poses), le grand-père, la grand-mère, la petite-fille, la voisine, le chef du village, le vendeur, le notaire.
- Moteur : élément `fige`, dossiers `marque/personnages/` ; docs/STORYBOARD.md, « Personnages figés »

## 2. Carte
*Modèle : 005, 007*

On part d'un plan général illustré, puis la caméra plonge dans chaque lieu et en ressort. Tout se passe sur la même carte.

- **Pourquoi le choisir** : Le spectateur sait toujours où il en est : une démarche compliquée devient un trajet.
- **Pour quels sujets** : Démarches en plusieurs étapes : cadastre, conservation foncière, notaire.
- **À savoir** : Il faut une carte et une illustration par étape.
- Moteur : `"fond": "video"`, plans `portail` et `retour` ; modèle : projets/005-acheter-terrain-cadastre/storyboard.json

## 3. Classique
*Modèle : 002*

Une ville dessinée en bleu nuit, des titres surlignés, des étiquettes et des étapes numérotées.

- **Pourquoi le choisir** : Tout est nommé et numéroté : on retient la liste. C'est le ton d'une administration sérieuse.
- **Pour quels sujets** : Listes (« les 5 éléments »), vérifications avant achat, rappels de règles.
- **À savoir** : Vous l'avez trouvé trop sombre pour la 005 : on l'éclaircit ou on choisit un autre style quand le sujet est positif.
- Moteur : `"monde": {"style": "iso"}` ; modèle : projets/002-achat-terrain-5-elements/storyboard.json

## 4. Illustrepolice
*Modèle : 014 (voix de grand-père)*

Des lettres géantes qui jouent leur sens : l'ombre de TERRAIN dit PIÈGE, l'Œ de ŒIL regarde, les mots tombent, se barrent, s'ouvrent.

- **Pourquoi le choisir** : On lit le message même sans le son, et chaque mot frappe : c'est le style qu'on retient.
- **Pour quels sujets** : Messages forts, slogans, synthèses, idées qui tiennent en peu de mots.
- **À savoir** : Phrases courtes obligatoires. Trop de texte tue l'effet.
- Moteur : `geant.py`, `lettres.py`, `lettres3d.py` ; modèle : projets/014-un-piege-ne-se-voit-pas/storyboard.json

## 5. GTA
*Modèle : 020*

Un seul homme, vu de dos, parcourt un lieu en 3D rendu comme une photographie. La caméra le suit, descend sur la borne, puis monte au-dessus du terrain. Les mots de la voix arrivent un par un, en grosses lettres serrées.

- **Pourquoi le choisir** : On est sur le terrain avec lui : le travail se comprend sans qu'on l'explique, et c'est notre image la plus proche du réel sans tournage.
- **Pour quels sujets** : Le métier sur le terrain : levé, bornage, implantation, visite d'une parcelle, terrain pas clair.
- **À savoir** : Le plus long à fabriquer : environ une nuit de calcul. L'homme, le récepteur GNSS, la borne, la forêt et le maïs sont prêts ; un nouveau lieu se construit une seule fois. Jamais de visage de face.
- Moteur : Blender, puis photographies transportées image par image ; modèle et méthode : projets/020-les-bornes-n-ont-qu-une-version/NOTES.md

## 6. Drone
*Modèle : 003, 012*

Un vol au-dessus d'un quartier et d'un chantier en 3D, en plein soleil, avec les étapes nommées au sol.

- **Pourquoi le choisir** : Il fait voyager et montre un projet entier d'un seul regard, du terrain nu à la maison finie.
- **Pour quels sujets** : Construction, implantation, pente, lotissement, suivi de projet.
- **À savoir** : Aucune image à fournir : tout est calculé.
- Moteur : `"monde": {"style": "drone3d"}` ; modèles : projets 003 et 012

## 7. Terrain
*Modèle : 004, 016*

Vos vidéos et photos de mission, avec des repères dessinés sur le sol et le vrai plan qui se trace.

- **Pourquoi le choisir** : C'est la preuve du métier. Vos vidéos brutes de terrain de 12 à 23 secondes ont été les plus montrées sur Facebook (5 000 à 10 000 fois).
- **Pour quels sujets** : Retours de mission, matériel, avant et après, erreurs vues sur place.
- **À savoir** : Il faut vos images. Jamais votre visage, ni le nom d'un client, ni une position GPS.
- Moteur : `reel.py`, `medias.py` ; modèle : projets/004-leve-bornes-courbes-niveau/storyboard.json

## 8. Bande-annonce
*Modèle : 015*

Vos images traitées comme au cinéma : ralentis, mots peints sur un mur ou plantés dans la terre, musique de film.

- **Pourquoi le choisir** : Il crée l'attente et donne une image haut de gamme de l'entreprise.
- **Pour quels sujets** : Lancement, annonce, campagne, vidéo de présentation.
- **À savoir** : Le plus long à fabriquer : à garder pour les grandes occasions.
- Moteur : `cinema.py`, `detourage.py`, Blender ; docs/CINEMA.md, projets/015-le-piege-bande-annonce/film.py

## 9. Maquette
*Modèle : 022*

Une maison, un tribunal, un terrain en modèle réduit, filmés d'une seule prise. Le toit s'ouvre comme un couvercle, les personnages de papier y vivent la scène, la caméra passe d'une pièce à l'autre.

- **Pourquoi le choisir** : On regarde dedans par curiosité, puis on suit un objet d'une pièce à l'autre : toute une histoire sans une seule coupe.
- **Pour quels sujets** : Histoires de famille, papiers, succession, voisinage ; montrer un lieu, un trajet, les étapes d'une démarche.
- **À savoir** : Environ une heure et demie de calcul pour 30 secondes. La maison meublée, le tribunal, la famille et les quatre bornes sont prêts. Le plateau de la 013, « pas encore ça », est abandonné.
- Moteur : Blender, textes posés par notre moteur ; modèle et méthode : projets/022-qui-sait-ou-est-le-papier-du-terrain/NOTES.md

## 10. Épuré
*Modèle : 006 (votre montage)*

Un fond crème, une phrase, un petit dessin. Le vide autour laisse toute la place aux mots.

- **Pourquoi le choisir** : Rien ne distrait : on dirait une confidence, et la phrase du vendeur saute aux yeux.
- **Pour quels sujets** : Un conseil unique, une phrase entendue sur le terrain, une question.
- **À savoir** : Monté hors de notre moteur ; à refaire chez nous avec les cartes, les boutons et le fond clair.
- Moteur : à recréer : `texte`, `bouton`, `carte` sur fond clair ; référence : projets/006-on-fera-les-papiers-apres/video.mp4

## 11. Dossier
*Modèle : 008, 009 (vos montages)*

Un dossier d'enquête : image encadrée, tampons rouges, loupe, papiers épinglés, bandeau d'alerte.

- **Pourquoi le choisir** : On a l'impression d'examiner les preuves soi-même : cela rend prudent et donne confiance en vous.
- **Pour quels sujets** : Arnaques, faux papiers, titres retirés, cas pratiques.
- **À savoir** : Monté hors de notre moteur ; à refaire chez nous avec les tampons, les documents et les images encadrées.
- Moteur : à recréer : `document`, `tampon`, `image`, `liste` ; références : projets 008 et 009

## 12. Dessin animé
*Modèle : 010 (votre montage)*

Un décor de dessin animé (ciel, herbe, parcelle) avec de petits personnages et des objets qui parlent d'eux-mêmes : cadenas, balance, panneau.

- **Pourquoi le choisir** : Un sujet de droit fait peur ; en dessin animé, tout le monde le regarde.
- **Pour quels sujets** : Expliquer une clause, une interdiction, un risque au grand public.
- **À savoir** : Monté hors de notre moteur. Le style Figé joue ce rôle avec de plus beaux personnages.
- Moteur : à recréer avec `fige` et un décor de papier ; référence : projets/010-clause-inalienabilite/video.mp4

## 13. Guide
*Modèle : 011 (votre montage)*

Un pas-à-pas : étapes numérotées, formulaires, délais, pièces à fournir.

- **Pourquoi le choisir** : On l'enregistre pour s'en servir plus tard : c'est la vidéo utile par excellence.
- **Pour quels sujets** : Procédures complètes, comme l'immatriculation directe.
- **À savoir** : Plus long (2 min 40 pour la 011), donc rarement regardé jusqu'au bout : à couper en épisodes.
- Moteur : à recréer : `document`, `liste`, `progression` ; référence : projets/011-immatriculation-directe/video.mp4

## 14. Pas à pas
*Modèle : 019*

Un homme de dos fait le tour du terrain ; dans un coin, le carnet trace le plan à chaque borne. Gros plan sur la borne, puis la caméra recule.

- **Pourquoi le choisir** : On suit quelqu'un et on attend la fin du tracé : une raison de rester, même sans le son.
- **Pour quels sujets** : Montrer le métier : levé, bornage, surface, implantation. Aucun texte à dire.
- **À savoir** : Images réalistes générées par IA : étiquette obligatoire sur les trois réseaux. Le quota vidéo gratuit est limité chaque jour.
- Moteur : élément `carnet`, l'homme en papier découpé (`marque/personnages/`) ; plus aucun plan de Wan 2.2, refusé par le propriétaire le 30 décembre 2026 ; borne et récepteur posés par `projets/019-le-tour-du-terrain-en-foret/borne.py`

## 15. Figé réel
*Modèle : en attente : aucune vidéo pour l’instant*

Une succession de photographies réalistes du géomètre, de ses instruments et de situations foncières camerounaises. Chaque plan est fixe ou animé avec retenue au montage ; l’identité du personnage et le matériel restent cohérents d’une scène à l’autre.

- **Pourquoi le choisir** : Le spectateur reconnaît le métier dans un univers documentaire crédible, proche du terrain et des situations qu’il rencontre.
- **Pour quels sujets** : Levés GNSS, bornage, implantation, lotissement, cadastre, immatriculation foncière, conseils et sensibilisation.
- **À savoir** : Images générées avec ChatGPT ImageGen à partir de références validées. Garder le même géomètre : homme africain, casquette noire, polo gris clair, gilet jaune fluorescent à bandes réfléchissantes grises, jean bleu et chaussures de sécurité. Respecter le GNSS Hi-Target blanc/jaune/gris, la canne et le contrôleur. Ne pas présenter les images synthétiques comme des photos de chantiers réels.
- Moteur : EN ATTENTE depuis le 30 décembre 2026 : le propriétaire refuse les images de Wan et de Klein et veut « un autre moyen ». Piste : les images de ChatGPT ImageGen, à lui montrer d'abord ; montage par le fond `video` (moteur/reel.py). Commande des images : atelier/README.md.

## 16. Filmé
*Modèle : 029 à 034*

Vos plans filmés au téléphone, et une voix qui explique : une journée que vous avez racontée, ou une voie du titre foncier (directe, indirecte, morcellement, mutation). Chaque phrase est dite sur l'image qui la montre ; les mots s'écrivent au milieu de l'écran et chaque étape porte son numéro et son article de loi.

- **Pourquoi le choisir** : On voit le vrai travail et l'on repart avec une réponse utile. Trois de vos quatre vidéos les plus vues sur Facebook sont vos propres images (5 200 à 9 900 vues).
- **Pour quels sujets** : Une journée de travail racontée, immatriculation directe et indirecte, morcellement, mutation, lotissement, bornage.
- **À savoir** : Rien de dessiné, aucune image de synthèse. La voix est créée par ordinateur, donc étiquette « contenu IA ». Les six premières (023 à 028), sans voix ni message, vous ont déplu le 29 décembre : ne pas y revenir. Jamais un rush déjà publié : comparer à l'œil avec les vidéos en ligne. Couper les conversations, les plaques, les enseignes et les visages.
- Moteur : `medias.py` (preparer, son), sous-titres `mots`, éléments `accroche` et `point`, `musique_terrain.py` ; modèle : projets/029-il-voulait-juste-un-leve/storyboard.json
