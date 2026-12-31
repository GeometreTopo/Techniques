---
name: video-motion-geometre-topo
description: Produit de bout en bout une vidéo motion design verticale (1080x1920, voix off ElevenLabs « Rose », sous-titres mot à mot, couverture avec logo) pour Géomètre Topo, géomètre-topographe au Cameroun. À utiliser dès que le propriétaire envoie un texte, un speech, une histoire ou un sujet (titre foncier, bornage, achat de terrain, litige, cadastre, diaspora, BTP), ou demande une vidéo, un motion, un reel, une animation, une miniature ou une couverture, même sans citer le skill.
---

# Vidéo motion Géomètre Topo : protocole v2

Entrée : un texte, un speech ou une histoire. Sortie : `video.mp4`, `couverture.jpg`, `publication.txt`, envoyés au propriétaire.
Les règles de marque, d'accents, de voix et de sécurité sont dans `CLAUDE.md` (à la racine) : elles s'appliquent toujours.
Commandes lancées depuis `video-system/`. Livrer sans validation intermédiaire.

## 0. Préparer (1 min)
```bash
bash installer.sh
python3 moteur/nouveau.py "titre court du sujet"     # crée projets/NNN-titre-court/ (numéro suivant, sans accents)
```

## 1. Comprendre et vérifier le texte
- **Vidéo du calendrier** : `python3 moteur/planning.py jour AAAA-MM-JJ` donne le message, la mise en scène et les faits, avec leur citation à relire dans `calendrier/textes/` (seize textes officiels en texte brut,
  code civil et code pénal compris : y chercher avant d'aller sur le Web). Dire ce que le fait permet de dire, rien de plus.
- Repérer l'angle : danger concret, conseil, histoire vécue, pédagogie.
- **Ne rien inventer** (lois, prix, délais, cas clients). Garder les affirmations du propriétaire. Noter pour le rapport final ce qui
  mérite une vérification (ex. un article de loi cité sans référence), sans bloquer la production.
- Quand le propriétaire demande de **vérifier, reformuler ou citer des textes de loi** (vidéo 005) : lire les textes dans leur source
  primaire (FAOLEX `faolex.fao.org`, `a-mla.org`, Journal officiel OHADA ; `curl` puis `pdftotext`, fichiers téléchargés dans leur
  propre dossier du scratchpad), recopier les citations mot pour mot, corriger les confusions du texte (cadastre = identité
  physique ; conservation foncière = identité juridique, titre foncier, livre foncier ; notaire = acte authentique) et lister dans
  le rapport chaque correction avec sa source. Textes de base déjà vérifiés : ordonnance n° 74-1 du 6 juillet 1974 (art. 8),
  décret n° 76/165 du 27 avril 1976 modifié par le décret n° 2005/481 (art. 1, 2, 13, 14, 23, 35, 37, 41), loi n° 80-22 du
  14 juillet 1980, Acte uniforme OHADA sur les sûretés de 2010 (art. 192), lettre-circulaire n° 0001/MINDCAF/CAB/LC du 20 février 2026.
  À l'écran : élément `loi` (référence, article, citation exacte, mots clés surlignés).

## 2. Écrire le script (`script-voix.txt`)
Charte : `docs/METHODE.md` et `references/skill-v1/references/charte-voix-et-script.md`.
- Une phrase par scène, 8 à 18 mots (jusqu'à 22 si le texte l'impose), vouvoiement, « nous », nombres en chiffres.
- Structure : accroche (danger ou question) → 3 à 6 phrases d'explication → conseil → appel à l'action.
  Post : « Contactez Géomètre Topo sur WhatsApp. » Histoire : « Je suis Géomètre Topo. Abonnez-vous et partagez cette vidéo. »
- Durée : **15 à 25 s** pour un post court, jusqu'à 2 min 40 pour un sujet pédagogique. Un texte dense peut dépasser : on
  garde tout le fond. Statistiques du 19 décembre 2026 : ses vidéos brutes de 12 à 23 s ont été montrées 5 000 à 10 000 fois,
  les vidéos longues de décembre s'arrêtent vers 250 lectures et sont regardées 2 à 7 s en moyenne.
- **Certaines vidéos s'ouvrent avec le sourire** (sa demande du 29 décembre 2026) : une sur quatre environ, une plaisanterie sur une situation, jamais sur une personne ni sur un sujet qui fait mal : `docs/METHODE.md`, « Ouvrir avec le sourire ».
- Reformuler quand on part d'un post existant. Garder les mots que le propriétaire impose.
- Écrire aussi `publication.txt`, le texte du post : **court, un bref aperçu qui incite à regarder la vidéo**, sans en reprendre
  tout le contenu (ni la liste complète, ni les citations de loi). Dans l'ordre : titre en capitales ; accroche (1 phrase) ;
  « ▶️ Dans la vidéo : » suivi du bref aperçu, puis « Regardez-la jusqu'au bout. » ; appel à commenter s'il y en a un ; contact
  (« 📲 … contactez Géomètre Topo sur WhatsApp / appel : +237 697 813 446 », puis site et e-mail) ; encouragement en **une
  courte phrase** : « 🙏 Encouragez-nous par un dépôt Orange Money au +237 697 813 446. » ; hashtags du propriétaire.
  Modèle : `projets/005-acheter-terrain-cadastre/publication.txt`.

## 3. Choisir la mise en scène
0. **Le style d'abord** (`marque/styles/CATALOGUE.md`, 14 styles, avec un projet modèle pour chacun) : celui que le propriétaire nomme, sinon celui qui sert le mieux le sujet,
   jamais le même que la vidéo de la veille. Style Figé : partir de `projets/017-la-question-a-grand-pere/storyboard.json`.
1. Lire `references/selection-geometre-topo.md` : les idées et effets retenus, avec l'élément du moteur qui les réalise.
2. Chercher dans les catalogues par mots-clés du sujet (ils sont longs, ne pas tout lire) :
   `grep -n -i "tampon\|notaire\|enquête" references/1000-idees-mise-en-scene.md | head -40`
3. Retenir **1 effet signature** (en général le tracé de parcelle avec bornes, jamais sur une vraie image : sur une feuille, `document` avec `"plan"` ; ou la caméra qui voyage dans la ville),
   **2 ou 3 effets de soutien** et **2 ou 3 idées de mise en scène**. Les noter dans `"intentions"` du storyboard.
4. Principes v2 (ce qui fait mieux que les exemples) :
   - **Un seul espace continu** : la ville isométrique des administrations (`"monde": {"style": "iso"}`). Chaque élément ou étape a son
     lieu (conservation foncière, cadastre, notaire, tribunal, banque, la parcelle) et la **caméra voyage** d'un lieu à l'autre au lieu
     de couper. Fonds abstraits (`degrade`, `grille`, `courbes`) seulement pour 1 ou 2 respirations.
   - Le **monde reste derrière les cartes** : `"flou"` et `"voile"` le mettent au second plan quand une interface parle.
   - **Personnages** (`personne`) pour l'émotion : acheteur inquiet, vendeur pressant, géomètre au casque, notaire.
   - **Interfaces** pour l'action : conversation (`chat`), fenêtre d'alerte (`alerte`), champ de commentaire qui s'écrit
     (`commentaire`), boutons (`bouton`), comparaison en barres (`barres`), liste finale cochée (`checklist`).
   - **Étapes visibles** pour les listes (« 5 éléments ») : `"progression"` en haut de l'écran.
   - **Mots-clés surlignés** dans les titres (`"surligne": true`) et dans les sous-titres (`*mot*`).
   - **On dit « borne », on voit une borne** nette à cette seconde, différente d'un film à l'autre (`apercu.py … --mot borne`).
   - Jamais deux mises en page identiques de suite. Rien de coupé : textes dans la zone sûre (y 250 à 1400), sous-titres au-dessus de 1530.
   - Bruitages automatiques (pop, tampon, coche, frappe, clic) : rien à faire, le moteur les place.
   - **Sujets BTP** (implantation, terrassement, pente, nivellement, construction) : décor `chantier` dans la même ville
     (`"monde": {"chantier": {...}}`, couches `relief`, `fil`, `tas`, `plan_sol`, `station`, `implantation`, `pente`, `batiment`,
     cartes `plan` et `profil`). Modèle : `projets/003-implantation-batiment/storyboard.json`.
     Présentation de chantier **filmée par drone en 3D** (`"monde": {"style": "drone3d"}`, version retenue par le propriétaire
     pour la vidéo 003) : quartier ensoleillé en vraie 3D (ombres, ciel), drone à 30 m qui fait le tour complet du chantier,
     caméra `cible` / `distance` / `zoom` / `zoom_vers` (gros plan sur le remblai, la station), couches `terrassement`, `rampe`,
     `amenagement` en plus des couches chantier, une étape nommée par scène avec `annotation` (`ancre`). Modèle :
     `projets/003-implantation-batiment/storyboard.json`. Il préfère un rendu lumineux et ensoleillé, des détails de chantier
     visibles et un chantier bien aménagé. Les versions 2,5D restent possibles (`storyboard-v1-ville.json`, `storyboard-v2-drone.json`).
     Pour « faire voyager » (vidéo 012) : `altitude` par scène, avec un vol d'arrivée à 110 m au-dessus du quartier qui descend
     sur le chantier pendant la première phrase (`depart`, `voyage`). Modèle : `projets/012-argent-ne-suffit-pas-conseils/`.
   - **Retour de terrain avec ses vidéos et photos** (vidéo 004) : images réelles (`"fond": "video"`, `"plans"`), voir
     `docs/STORYBOARD.md`, « Images réelles ». Modèle : `projets/004-leve-bornes-courbes-niveau/storyboard.json`.
     1. Analyser chaque clip (planches toutes les 0,2 s : `ffmpeg … fps=5,scale=180:320,tile`) : noter les passages utiles, les
        déchets à couper et **où apparaissent les visages** (le propriétaire ne veut pas que son visage se voie : cadrer sur
        l'appareil, les mains, la borne, le sol, les pieds ; une personne de dos ou une ombre passe).
     2. Écrire `medias/recette.json` puis `python3 -I moteur/medias.py preparer projets/<p> --sources DOSSIER` (extraits,
        recadrage 9:16, stabilisation, étalonnage) et contrôler **chaque** planche : `python3 -I moteur/medias.py planche projets/<p>`.
        Ne versionner que ces dérivés, jamais les originaux ; ne garder que les plans utilisés (poids du dépôt).
     3. Un plan PDF du client : `python3 -I moteur/plan_pdf.py extraire PLAN.pdf medias/plan-recette.json medias/plan-courbes.json`
        (tracés seulement : aucun texte, aucun nom, aucune coordonnée géoréférencée), puis `plan_pdf.py voir` pour vérifier.
        Le PDF et son nom (qui contient souvent le nom du client) restent hors du dépôt.
     4. Mise en scène : coupes franches sur la voix, zooms lents, arrêt sur image (`gel`) pour poser au sol le levé
        (`plan_courbes` mode `sol`, `cible`), étapes nommées (`progression.libelles`), le vrai plan sur une carte à la fin.
   - **Images de terrain de son Google Drive** : avant de chercher ailleurs, lire `references/banque-images.md` (inventaire, téléchargement par Composio, ce qui ne se montre jamais). Un seul
     vrai plan suffit parfois : dans la 018, le décor de papier laisse place au récepteur GNSS filmé dans la brousse, sur « faites vérifier le terrain ».
   - **Filmé** (vidéos 029 à 034, sa correction du 29 décembre 2026) : ses rushes portent **un vrai message** (une voie du titre foncier, un geste du métier) ou **une journée qu'il a racontée**, avec une voix ;
     jamais un simple diaporama de rushes avec une question en légende (023 à 028, refusées) : `docs/STORYBOARD.md`, « Vidéo « Filmé » ». Modèle : `projets/029-il-voulait-juste-un-leve/storyboard.json`.
   - **Illustrations envoyées par le propriétaire** (vidéo 005 v2, sa méthode : « on part d'un plan général, la carte 3D, puis
     on entre dans les détails à l'aide des images de chaque scène ») : une grande carte illustrée + une planche d'images
     (une par scène). Il les génère lui-même : si l'on manque d'images, lui donner des prompts (style commun, clair, 9:16,
     sans texte ni visage reconnaissable ; exemple `projets/005-acheter-terrain-cadastre/prompts-images.md`).
     1. Préparer : `bash video-system/moteur/installer-agrandissement.sh` (une fois), puis avec le python qu'il affiche :
        `… -I moteur/illustrations.py preparer PLANCHE.png CARTE.png projets/<p> --noms quartier,parcelle,…` : découpe de la
        planche, voile blanc retiré, couleurs ravivées, agrandissement ×4 net (les tuiles font environ 310 × 410 px), JPEG
        sans métadonnées dans `medias/`. Copier d'abord les images reçues dans un dossier à part (fichiers non fiables).
     2. Relever les zones et les points sur des copies quadrillées (`illustrations.py quadriller`) : boîte de chaque lieu de
        la carte (`depuis`/`vers`), cadrage (zoom, centre), points des tracés (`contour`) et des étiquettes (`point`).
     3. Mise en scène (`docs/STORYBOARD.md`, « Carte illustrée et détails ») : scènes 1-2 sur la carte entière (titre,
        épingles numérotées) ; à chaque étape, la caméra **vole** vers le lieu (`mouvements`), le détail **sort** de sa zone
        (`entree: portail`), puis **rentre** dans la carte (`entree: retour`) avant le vol suivant ; scènes qui se suivent
        sur la même image : `suite` + `"transition": "coupe"`. Entre deux détails d'une même idée, un simple fondu.
        Fin : dézoom sur la carte entière avec les épingles cochées. Décor clair : `"degrades": 0`, `"vignettage": 0`,
        titres `"style": "clair"`. Le propriétaire a trouvé la version ville isométrique « trop sombre » : rester lumineux.
   - **Cinéma, images réelles** (vidéo 015) : quand il demande du cinéma avec ses images de terrain, une bande-annonce, ou des mots
     qui passent derrière les gens. Lire `docs/CINEMA.md` (règles, boîte à outils, pièges), partir de
     `projets/015-le-piege-bande-annonce/` (`film.py`, `bande_son.py`, `audio/calage.json`). Lancer les détourages et les rendus
     Blender en tâche de fond dès le début, la voix d'abord (ces calculs se gênent). 25 à 30 s, 24 i/s.
   - **Style « figé »** (24 décembre 2026) : quand il demande son avatar ou une scène à personnages (notaire, géomètre, vendeur, acheteur…) :
     élément `fige`, personnages de `marque/personnages/` (`docs/STORYBOARD.md`, « Personnages figés »). Personnage manquant : reprendre la
     consigne de `marque/personnages/geometre/SOURCE.md`, puis `fige.py decouper`.
   - **Lettres géantes, style américain** (vidéo 014) : quand il demande un film « cinématographique », des lettres géantes ou une
     synthèse. Une phrase = un mot géant qui joue son sens ; fonds unis, italique jaune ou rouge, coupes franches sur la musique, pas de
     sous-titres (les textes portent toute la phrase). Éléments : `docs/STORYBOARD.md`, « Lettres géantes ». Modèle :
     `projets/014-un-piege-ne-se-voit-pas/` (storyboard, `bande_son.py` : musique et bruitages calés sur les mots).
   - **Images générées pour les détails** (demande du propriétaire, 20 décembre 2026) : dès qu'une scène parle d'un
     détail concret (argent, bureau, documents, terrain, chantier) qui gagnerait à être montré, écrire
     `projets/<p>/images-ia.json` puis lancer `bash moteur/installer-images-ia.sh` et `python3 -I moteur/images_ia.py lot
     projets/<p>` **en tâche de fond au début du travail** (plusieurs minutes par image). Contrôler `images_ia.py planche`.
     Utiliser ces images en plans de détail (zoom lent, entrée en portail, fond flouté) ; textes et montants posés par le
     moteur, jamais dans l'image. Règles : `docs/IMAGES-IA.md`.
5. Format complet : `docs/STORYBOARD.md`. Partir du storyboard du projet 002 (foncier) ou 003 (chantier).

## 4. Écrire `storyboard.json`
- Une scène par phrase. `sous_titre` = la phrase exacte du script, avec `*mots clés*`.
- Déclencher les apparitions sur les mots de la voix : `"debut": "@titre"`, `"@foncier+0.2"`. Un élément déclenché sur le dernier mot
  reste trop peu à l'écran : choisir un mot plus tôt ou ajouter `"pause": 0.5` à la scène.
- Couverture obligatoire (`"couverture"`) : accroche en capitales, un élément fort (tampon, document, parcelle), le logo.
  Depuis la 012, **pas de couverture en ouverture** : la vidéo bouge dès la première image, et le titre y est déjà lisible
  (`"debut": -1.2` sur le titre de la scène 1 : entrée et surlignage finis à 0 s). On décide en 1 à 2 s de regarder ou non.
  La couverture reste la vignette du fichier MP4 (automatique), la miniature Facebook et la couverture de la grille
  Instagram (`cover_url` : `--copie-instagram` la copie dans le projet, voir `docs/PUBLICATION.md`).
  `"couverture_en_ouverture": 0.6` (première image fixe pendant 0,6 s, vidéos 004 à 007) reste possible s'il la demande.
- Avant de payer la voix, vérifier le visuel sans encoder (durées estimées) :
  `python3 moteur/apercu.py projets/<p> --couverture` puis regarder `sortie/<p>-apercu/planche.jpg` ;
  `--scene N --pas 0.5` pour le déroulé d'une scène (accroche, chat, commentaire), `--temps 0,0.6` pour la toute première image.
- Pièges déjà rencontrés (à vérifier sur la planche) :
  - pieds des personnages vers `"y": 1290` : leur `nom` reste visible au-dessus des sous-titres ;
  - `"ecran": [dx, dy]` décale le regard de la caméra : la cible apparaît en (540 − dx, 806 − dy) ;
  - un groupe d'épingles près du bord se coupe : recentrer la caméra (`x`, `y`, `ecran`) ;
  - le dernier message d'un `chat` doit arriver au moins 0,9 s avant la fin de la scène ;
  - la première image doit être pleine (pas de bande vide) : c'est elle que l'on voit en premier dans le fil ;
  - deux étiquettes accrochées au même lieu se superposent : les écarter avec `decalage` et `hauteur` ;
  - un personnage repris dans la scène suivante clignote à la coupe : `reste: true`, puis `debut: -1`, `anim: "aucune"`,
    `geste_debut: -1` (voir `docs/STORYBOARD.md`) ;
  - **une borne** est toujours la sienne (`marque/borne/` : tronc de pyramide en béton brut, fer au sommet, terre rouge), jamais un poteau blanc à tête rouge ;
  - un exemple chiffré qui n'est pas dans le texte du propriétaire s'affiche avec le mot « Exemple » et se signale dans le rapport.

## 5. Voix off
**Licence d'abord** (`docs/VOIX.md`) : l'offre gratuite d'ElevenLabs interdit tout usage commercial, et une Page d'entreprise
en est un. Appeler `account_get_usage` : si `tier` vaut `free`, ne rien générer chez ElevenLabs pour une vidéo à publier.
Prendre alors une voix du catalogue Chatterbox (`docs/VOIX-LIBRE.md`, « Catalogue des voix » ; `voix_libre.py --modele NOM`) :
jamais la voix du propriétaire s'il ne la demande pas, jamais une voix ElevenLabs copiée. Le 20 décembre 2026, il a refusé
l'offre payante et sa propre voix pour la 012 (« Utilisez les moyens à votre disposition… pourvu que ce ne soit pas ma voix »).
**Vidéos en français** : **Manon** (Fish Audio, choisie le 24 décembre 2026 ; `text_to_speech`, `s3-pro`, `timestamps: true`, voir `CLAUDE.md`),
publiable seulement avec l'offre Plus. Modèle : `projets/016-montrez-nous-vos-limites/`. Sinon, voix gratuite et publiable :
la **E** (`voxcpm-femme`, voix de synthèse créée par VoxCPM2 de VoiceStudio), sa
préférée parmi les nouvelles, « à essayer » (20 décembre 2026). La 012 garde `pere-age`. Méthode commune à Chatterbox et à
VoiceStudio (`docs/VOIX-LIBRE.md`, « Chatterbox et VoiceStudio ») :
```bash
bash installer-voix-libre.sh && bash installer-voix-studio.sh        # une fois par session (VoxCPM2 : 5 Go au premier usage)
.venv-voix/bin/python moteur/voix_libre.py projets/<p> --modele voxcpm-femme    # phrases réécoutées, reprises, assemblées
```
La voix assemblée est réécoutée d'un bloc par Whisper large-v3 (`--ecoute-finale`, par défaut) : ses mots servent à
l'alignement (« small », qui contrôle chaque prise, entend « l'autisme » pour « lotissement »). Ensuite :
1. Copier la voix et ses mots dans le projet :
   `ffmpeg -i projets/<p>/audio-libre/voix-complete.wav -c:a libmp3lame -q:a 2 projets/<p>/audio/voix-complete.mp3`,
   puis `cp projets/<p>/audio-libre/voix-complete.mots.json projets/<p>/audio/`.
2. `python3 moteur/voix.py aligner projets/<p> audio/voix-complete.mp3 audio/voix-complete.mots.json`.
3. Noter le modèle et le moteur dans `"voix"` du storyboard.
4. Passer `controle_voix.py` sur la vidéo finie. Si le propriétaire n'aime pas la voix E sur une vraie vidéo, revenir à
   `pere-age`, ou proposer `voxcpm-femme-chatterbox` (la même voix dite par Chatterbox).
Avec une offre payante active, la méthode ElevenLabs ci-dessous s'applique :
1. `python3 moteur/voix.py script projets/<p>` : texte complet, une balise `[pause]` entre les scènes.
2. `creative_list_voices` (recherche « Rose », langue fr) pour confirmer `J98ihvzfUhntVxCl0jCF` ; `creative_get_model_guide eleven_v4`
   la première fois dans la session. Si le propriétaire demande une **voix masculine** : « Tony - Warm, Dynamic Podcast Narrator »
   (`M4ZqLOXSFqxSkn9RDxFO`, français, léger accent africain), retenue pour la vidéo 004 ; le noter dans `"voix"` du storyboard.
3. `creative_create_flow` (nom sans accents), puis `creative_generate_speech` avec `estimate_only: true` : vérifier le coût et le
   solde (`account_get_usage`). Ensuite **une seule** génération réelle (même flow_id, `eleven_v4`, voice_id de Rose,
   `generations_count` par défaut : 2 prises). Ne jamais relancer l'appel.
4. Interroger `creative_get_flow_run_status` jusqu'à `all_completed`, puis télécharger les 2 prises avec `curl` dans le scratchpad.
   Ne jamais écrire les URL signées dans le dépôt.
5. Choisir la prise : pauses nettes aux `[pause]` (`ffmpeg -af silencedetect=noise=-40dB:d=0.35`), niveau régulier, aucun mot manquant.
6. `creative_add_flow_asset_node` (generation_id de la prise retenue), puis `creative_transcribe_audio` (`eleven_scribe_v1`, gratuit,
   `connect_from` = ce nœud). Télécharger le JSON des mots.
7. Copier la prise dans `projets/<p>/audio/voix-complete.mp3` et les mots dans `audio/voix-complete.mots.json`, puis :
   `python3 moteur/voix.py aligner projets/<p> audio/voix-complete.mp3 audio/voix-complete.mots.json`
   Attendu : « mots du script retrouvés » ≥ 95 %, un `sceneNN.mp3` et un `sceneNN.json` par scène.
8. Noter dans `"voix"` du storyboard : fournisseur, voix, voice_id, modèle, fichier, generation_id de la prise, flow_id.
Sans connecteur : `ELEVENLABS_API_KEY=… python3 moteur/voix.py generer projets/<p>`, ou des MP3 envoyés par le propriétaire
(`docs/VOIX.md`). Ne jamais demander de coller une clé dans le chat.
Crédits insuffisants (estimation au-dessus du solde) : ne rien générer chez ElevenLabs. Livrer avec la voix libre Chatterbox
(`docs/VOIX-LIBRE.md`, gratuite, environ 5 min de calcul) si le propriétaire l'a déjà validée, sinon livrer la maquette et
joindre un extrait Chatterbox à écouter. Le signaler dans le rapport.

## 6. Rendu
```bash
python3 moteur/rendu.py projets/<p> --brouillon    # demi-résolution, 15 i/s : vérifier la planche
python3 moteur/rendu.py projets/<p>                # final : sortie/<p>/video.mp4, couverture.jpg/png, planche-controle.jpg, rapport.json
```
Le rendu final se répartit en tranches parallèles (cœurs − 1, au plus 4 ; `--parallele N` pour forcer).
Compter environ 5 min pour 75 s de vidéo sur 4 cœurs. Lancer le rendu en arrière-plan et avancer la doc ou la publication pendant ce temps.
Fichier à taille imposée (ex. 28 Mo ou 15 Mo pour un envoi) : `--taille 28 --sortie sortie/<p>-28mo`. Même définition, même
cadence : les tranches sont rendues sans perte, puis un seul encodage H.264 en deux passes (veryslow) répartit le débit (plus
pour le mouvement et les détails, moins pour les textes et les fonds unis). Réglage automatique : « film » s'il y a des plans
filmés, « animation » pour les illustrations et le motion design (`"reglage_compression"` dans le storyboard pour l'imposer).
La miniature d'ouverture reçoit 3 fois plus de débit (première image nette : c'est l'aperçu) et la vignette intégrée est une
copie en 720 px de large. Si l'image tombe sous 1,5 Mbit/s, le son passe de 192 à 128 kbit/s (cas de 15 Mo pour 1 min 38).
Compter 10 à 15 min de plus. `rapport.json` donne la taille, les débits, le réglage et la SSIM par rapport à l'image sans perte
(0,97 ou plus : différence invisible sur téléphone). Les détails fins en mouvement (herbe, feuillage, carte entière qui défile)
sont les plus coûteux : c'est là que la finesse baisse si la taille est très serrée.
Le propriétaire demande « la miniature » : elle est la vignette du fichier, la miniature Facebook et la couverture Instagram
(et la première image 0,6 s si `couverture_en_ouverture`). Le rappeler dans le rapport et joindre aussi `couverture.jpg`.

## 7. Contrôle avant livraison (obligatoire)
- Regarder `planche-controle.jpg` (une image par scène) : aucun texte coupé ou hors cadre, aucun chevauchement, pas deux scènes
  identiques de suite, logo net, sous-titres lisibles.
- Extraire et regarder les images des moments clés (début, tampon, CTA) : `ffmpeg -ss T -i video.mp4 -frames:v 1 x.png`.
- `rapport.json` : voix présente partout, `"horodatage": "reel"` pour toutes les scènes, durée cohérente.
- Niveau sonore : `ffmpeg -i video.mp4 -af ebur128=peak=true -f null -` → environ −16 LUFS, crête ≤ −1,5 dBTP.
- Le rendu doit se terminer sans « déclencheur introuvable ».
- **Voix de la vidéo finale** : `.venv-voix/bin/python moteur/controle_voix.py projets/<p>` (Whisper large-v3 sur la bande son
  de `video.mp4`) doit afficher « Tous les mots du script sont entendus ». Un mot manquant vient souvent de la découpe en
  scènes ou d'un bruitage posé dessus (`"muet": true` sur l'élément) : corriger, refaire le rendu, recontrôler.
- « Géomètre Topo » doit être entendu tel quel : Chatterbox le déforme parfois (« Geometry Topo », « Tupo »). Essayer une
  autre graine (`--scenes N --graine G`) ou une graphie dans `texte_voix` de la scène (le sous-titre ne change pas).
- Écouter n'est pas possible : le calage repose sur la transcription mot à mot. Le dire dans le rapport si une scène est en horodatage estimé.

## 8. Livrer
1. `SendUserFile` : `sortie/<p>/video.mp4`, `sortie/<p>/couverture.jpg` et le texte du post sous un nom qui identifie la vidéo
   (le propriétaire reçoit sinon plusieurs « publication.txt ») : `cp projets/<p>/publication.txt sortie/<p>/<p>-texte-post.txt`.
   Le texte commence par son titre en capitales.
2. Rapport en 3 à 6 lignes, en français : ce qui a été fait (idées et effets retenus), durée, crédits ElevenLabs consommés,
   points à vérifier, limite connue.
3. Versionner le projet : `git add video-system/projets/<p>` (storyboard, script, publication, audio MP3 et JSON), commit, push.

## Ce que le skill ne fait pas
Publier hors de ses deux cas : le propriétaire le dit (« publie la 00X », « programme »), ou **le cycle quotidien de 3 h** l'a produite et contrôlée
(son mandat du 24 décembre 2026, `docs/CYCLE-QUOTIDIEN.md`). Toujours **le même jour sur les trois plateformes** : Facebook avec `moteur/publier.py`,
Instagram et TikTok avec Buffer. Suivre `docs/PUBLICATION.md`, « Programmer une nouvelle vidéo », sans rien lui faire publier à la main.
Publier dans les groupes Facebook : impossible par l'API depuis avril 2024 (Graph API v19). Le propriétaire partage à la main
(Partager › Groupe), avec une phrase différente par groupe ; lui en donner une prête à coller.
