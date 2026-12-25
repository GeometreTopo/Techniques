# 020 · la 019 recommencée de zéro

**Consigne du propriétaire (24 décembre 2026, 20 h 30)** : « Nous allons tout recommencer cette vidéo […] tu vas utiliser Happy Wan après avoir eu toute la scène grâce à Blender, tu vas analyser tous les
modèles que je t'ai envoyés […] ensuite tu vas faire une comparaison de qualité HD avec tous les outils dont tu disposes capables de produire ce style réaliste […] rendre les scènes cohérentes et la succession
d'images fluide et logique […] se rapprocher le plus de la réalité […] éviter les textes inutiles, ça étouffe […] cinématique, corriger les lumières, l'environnement […] les détails au millimètre […] le personnage
doit être le même durant toute la vidéo, le géomètre lève les bornes l'une après l'autre et la caméra est réglée de façon à rendre la narration logique, pas besoin de dire ce que fait le géomètre ou de l'écrire,
tu peux dire autre chose dans la même logique, je compte sur toi pour la fidélité, c'est la consigne pour noter les différents résultats. »

**Ses deux corrections du 25 décembre** (15 h 20 et 15 h 30, heure du Cameroun) :
- le texte : « Pour cette vidéo faisons simple pour le texte : vous avez un terrain avec un voisinage pas clair, les superficies ne sont pas claires, appelez le géomètre, même en brousse il marche, il fait le tour et en quelques
  heures vous avez vos bornes au bon endroit et une superficie exacte, contact Géomètre Topo ». Le premier texte (« Le vendeur a sa version… ») est gardé dans `voix-v1/` ;
- la police : « voici le style police à utiliser pour cette vidéo », un Reel de Kienobi (facebook.com/share/r/18q8CSKBvu).

## Ce que l'on voit, ce que l'on dit
Un seul homme (casquette noire ; de dos, de profil, mains ; jamais son visage de face), un seul terrain de 936 m², quatre bornes levées dans l'ordre.

| Plan | Durée | Image | Voix E |
|---|---|---|---|
| 1 | 3,4 s | borne 1 au ras du sol, il arrive, la pointe se pose sur le fer ; titre « Terrain pas clair ? » | « Vous avez un terrain. Le voisinage n'est pas clair. » |
| 2 | 2,7 s | de dos en lisière (son image) : il touche l'écran, relève le mât | « La superficie n'est pas claire. » |
| 3 | 3,1 s | on le suit sur le sentier, maïs à gauche, forêt à droite | « Appelez le géomètre. Même en brousse, il marche, |
| 4 | 2,8 s | du récepteur, on descend le mât jusqu'à la borne 2 | il fait le tour. » |
| 5 | 2,4 s | l'écran du contrôleur : le deuxième point se relie au premier | bip |
| 6 | 2,8 s | à travers les feuilles de maïs, vers la borne 3 | « Et en quelques heures, |
| 7 | 1,6 s | très gros plan : la pointe sur le fer de la borne 3 | vous avez vos bornes au bon endroit, |
| 8 | 2,6 s | accroupi à la borne 4, comme sur sa photo ; deux tapes sur le béton | musique |
| 9 | 7 s | le drone monte à la verticale : le trait jaune relie les quatre bornes pendant que la superficie se compte jusqu'à 936 m² (« exemple ») | et une superficie exacte. » Accord. « Contactez Géomètre Topo. » |

La musique suit : une note de piano par borne, l'accord complet quand le trait se ferme.

**Style des textes** (`texte.py`) : une grotesque grasse très serrée (TeX Gyre Heros, dessin d'Helvetica) mariée à une italique à fort contraste (DM Serif Display), toutes deux libres (`polices/`). La grotesque se pose d'un
coup, les lettres de l'italique arrivent de la droite et se resserrent avec leur flou de mouvement, un petit mot se glisse dessous. Ensuite les mots de la voix, un par un, au centre ; blanc, halo sombre très doux, aucune boîte.

## Modèles à respecter (la note, c'est la fidélité)
| Modèle | Où | À retenir |
|---|---|---|
| Homme | `marque/personnages/homme-casquette/` | casquette noire unie (ouverture en arc, sangle, boucle laiton), chemise claire lavande à manches courtes, gilet jaune-vert à bandes grises (2 verticales, 2 horizontales, liseré noir), jean bleu franc, chaussures anthracite (mesuré sur ses photos : `matiere.py`, MODELE), montre noire au poignet gauche |
| GNSS Hi-Target | `marque/gnss/` | dôme blanc, large bande jaune, embase grise, panneau noir à 4 témoins, tube argent, mât de carbone à logo blanc, pince, contrôleur à écran, pointe d'acier ; le récepteur arrive à hauteur de casquette (1,80 m) |
| Borne | `marque/borne/` | 30 cm hors de terre, béton brut, fer, anneau de terre rouge ; la pointe se pose sur le fer |
| Lieu | `homme-casquette/de-dos-borne.jpg` | lisière dense, feuilles en étoile, troncs fins, litière brune sur terre rouge, lumière douce de jour |

## Chaîne de travail
1. **Blender** (`blender/`, 5.2, Cycles sur processeur). `textures.py` (sa planche, la borne, le contrôleur), `ecrans.py` (écran animé), `modeles.py` (homme, GNSS, borne), `decor.py` (lieu, vent), `jeu.py` (marche,
   main sur le mât, index sur la touche, regard), `film.py` (neuf plans), `nuit.sh SECONDES` (rendu HD par tranches, reprend où il s'est arrêté). 720 × 1280, 8 échantillons débruités, environ 35 s par image, 652 images.
   Sources libres : avatars Microsoft Rocketbox (MIT), textures et ciel Poly Haven (CC0).
2. **Montage** : `montage.py` (flou de mouvement par flux optique, étalonnage, agrandissement, grain, trait de la parcelle, logo), `sons.sh`, `bande_son.py` (instruments CC0), voix E (`voix_libre.py`).
   **Passe photographique** (25 décembre), sans outil de vidéo par IA, donc sans rien qui bouge ou change en route :
   - `photo.py` : une à trois images clés par plan deviennent des photographies (Qwen-Image-Edit, local ; `docs/IMAGES-IA.md`) ;
   - `blender/geometrie.py` : position exacte de l'homme, du GNSS et des bornes à chaque image (20 s par plan, sans rendu) ;
   - `matiere.py` : la photo est transportée sur toutes les images du plan. L'homme et le matériel suivent leurs triangles au pixel près, le décor suit le flux optique, et ce que la photo ne montre pas passe par une table de couleurs ;
   - sa dernière étape, `fidele` : chaque plan rejoint les couleurs moyennes de ses photos (jean, chaussures, chemise, verdure) ; résultat dans `SORTIE/final` ;
   - plan 6 : `film.py --devant 2.25` donne le masque du maïs qui passe devant l'homme (`GEO/devant/`) ;
   - `bande_son.py` découpe la voix, la pose sur les plans et écrit `audio/calage.json` ;
   - `montage.py --matiere MATIERE/final --mots audio/calage.json --son audio/mixage.mp3 --sortie …`.
   - les 13 images clés retenues sont gardées dans `photos/` (WebP, 1,9 Mo). Les remettre en PNG avant `matiere.py` :
     `for x in photos/*.webp; do ffmpeg -v error -i $x DOSSIER/$(basename $x .webp).png; done`.
   Durées sur 4 cœurs : 25 min par image clé (13 images, plusieurs refusées et refaites), 4 à 9 min par plan pour le transport, 6 min de montage. Duel à l'aveugle (`juge.py REF A B`, dans les deux ordres) : la version photographique
   gagne 5 fois sur 6 contre Blender seul.
3. **Comparatif** avec les outils de vidéo par IA gratuits de Hugging Face (5 min de calcul par jour ; remise à zéro le 25 décembre vers 18 h 30), par `dynamic_space` du connecteur « Huggingface_MCP » :
   `josetopi/previs-vace-2` (profondeur de Blender + 2 images de référence), `hugging-apps/wan2-2-animate-2-14b` (image de l'homme + vidéo de mouvement), `hugging-apps/ltx25-multi-subject-reference`
   (4 sujets + décor, 704 × 1280), Wan 2.2 14B et Cosmos 3 (outils `gr2`, `gr1`). Même plan (le 3), mêmes modèles, note sur la fidélité.
   **Fait le 25 décembre à 18 h 40** (`sortie/comparatif/020-comparatif-outils.mp4`, envoyé au propriétaire). Image de départ, et de fin pour Wan : nos deux photographies du plan 3.

   | Version du plan 3 | Définition | Finesse mesurée | Fidélité (sur 10, jugée à l'œil) | Ce qui la distingue | Calcul |
   |---|---|---|---|---|---|
   | **Notre film** (Blender + photo) | 720 × 1280, 24 i/s | 284 | **9** | tout est exact, jusqu'au nom écrit sur le mât et à la montre ; bord des manches un peu dentelé | 25 min par image clé, puis 4 à 9 min |
   | **Cosmos 3** | 480 × 832, 24 i/s | 132 | 8,5 | la marche la plus naturelle, contours propres ; le contrôleur disparaît par moments, plus de montre, nom du mât illisible | 1 min, 2 plans par jour |
   | **Wan 2.2** (départ et fin) | 480 × 832, 16 i/s | 97 | 8 | casquette, boucle, gilet et récepteur gardés, arrive exactement sur notre dernière image ; décor plus mou, nom du mât illisible | 1 min, environ 45 plans par jour |
   | Blender seul | 720 × 1280, 24 i/s | 222 | 7 | objets exacts, mais l'œil voit de la 3D | 35 s par image |

   Non jugés : LTX-2.5 (704 × 1280) calcule plus de 60 s, et le connecteur coupe avant la réponse (100 s de quota perdues) ; Wan Animate 2, faute de quota ; le serveur VACE n'existe plus. `inclusionAI/invoker-render` fait exactement ce
   qu'il faudrait (rendu Blender + première image → film), mais il repose sur MiniMax H3 et une licence non commerciale : interdit pour nous.
   **Conclusion** : notre méthode reste la plus fidèle et la plus nette, donc le film validé ne change pas. Pour le prochain film « GTA » : `docs/VIDEO-IA.md`, « Un plan GTA en une minute ».
4. **Happy Wan** : payant partout (vérifié le 24 décembre). Vercel AI Gateway : 0,05 $ la seconde en 480p, 0,10 $ en 720p, 0,20 $ en 1080p, 10 $ de crédit d'avance. Fish Audio : offre Plus (15 $ par mois),
   17 250 crédits les 5 s. Site officiel : gratuit avec filigrane et 720p, à la main. Higgsfield : 2 essais offerts, filigrane.

## Pièges rencontrés
- Un clip de mouvement peut avoir une autre pose de repos que l'avatar (`crouch_idle`) : toujours calculer les rotations par rapport au squelette de l'homme (`jeu.Clip`).
- Remettre position et échelle de chaque os à zéro à chaque image : sinon la déformation s'accumule et Cycles se bloque dans Embree après une dizaine d'images.
- Whisper saute « Géomètre Topo », dit seul après cinq secondes de musique : `controle_voix.py` réécoute désormais ces trous à part. La phrase attend aussi que l'attaque de l'accord soit passée.
- Whisper fait commencer trop tôt un mot dit après une pause (0,3 à 0,5 s) : `bande_son.caler` recale chaque mot sur le son réel.
- Un homme hors de la mise au point ne reçoit pas la matière de la photo : ses contours deviennent des traits (plan 1, `FLOUS`).
- L'IA enlève ou ajoute de petites choses (une manche, une boucle de casquette, une feuille morte) : comparer chaque image clé à Blender, élément par élément.
- Trois calculs à la fois (deux Blender et la voix) dépassent les 15 Go de mémoire : la voix seule avec un rendu, pas plus.

## État
**Version 1** (Blender seul, premier texte) envoyée le 25 décembre à 6 h. **Version 2** (photographique, son texte, police de son Reel) montée le 25 décembre après-midi : 28,4 s.
**Version 3, validée et programmée** (25 décembre) : « Je valide cette vidéo pour le 29 après le changement à la voix percutante, on va appeler ce style "GTA" ». Voix F (`audio/`), 44 mots sur 44. La même vidéo dite par Manon (Fish Audio, 458 crédits)
lui a été envoyée pour comparer ; cette prise n'est pas dans le dépôt, public, car l'offre gratuite est réservée à l'usage personnel. S'il prend l'offre Plus : redire le texte, puis `bande_son.py DOSSIER` et `montage.py`.

**Changer de voix sans tout recalculer** : `montage.py --nu FILM.mp4` écrit le film fini sans aucun texte (3 min 30 en trois `--tranche` parallèles), puis le relit : une nouvelle voix se monte ensuite en 3 à 5 min.
