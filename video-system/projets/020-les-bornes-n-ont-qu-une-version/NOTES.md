# 020 · la 019 recommencée de zéro

**Consigne du propriétaire (24 décembre 2026, 20 h 30)** : « Nous allons tout recommencer cette vidéo […] tu vas utiliser Happy Wan après avoir eu toute la scène grâce à Blender, tu vas analyser tous les
modèles que je t'ai envoyés […] ensuite tu vas faire une comparaison de qualité HD avec tous les outils dont tu disposes capables de produire ce style réaliste […] rendre les scènes cohérentes et la succession
d'images fluide et logique […] se rapprocher le plus de la réalité […] éviter les textes inutiles, ça étouffe […] cinématique, corriger les lumières, l'environnement […] les détails au millimètre […] le personnage
doit être le même durant toute la vidéo, le géomètre lève les bornes l'une après l'autre et la caméra est réglée de façon à rendre la narration logique, pas besoin de dire ce que fait le géomètre ou de l'écrire,
tu peux dire autre chose dans la même logique, je compte sur toi pour la fidélité, c'est la consigne pour noter les différents résultats. »

## Ce que l'on voit, ce que l'on dit
Un seul homme (casquette noire, barbe courte ; de dos, de profil, mains ; jamais son visage de face), un seul terrain de 936 m², quatre bornes levées dans l'ordre. Aucun texte à l'image, sauf le logo et le
numéro à la fin. La voix dit autre chose, dans la même logique : chacun a sa version, les bornes n'en ont qu'une.

| Plan | Durée | Image | Son |
|---|---|---|---|
| 1 | 3,4 s | borne 1 au ras du sol, il arrive, la pointe se pose sur le fer | « Sur ce terrain, le vendeur a sa version. » |
| 2 | 2,7 s | de dos en lisière (son image) : il touche l'écran, relève le mât | « Le voisin a la sienne. » |
| 3 | 3,1 s | on le suit sur le sentier, maïs à gauche, forêt à droite | « La famille aussi. » |
| 4 | 2,8 s | du récepteur, on descend le mât jusqu'à la borne 2 | musique, pointe |
| 5 | 2,4 s | l'écran du contrôleur : le deuxième point se relie au premier | bip |
| 6 | 2,8 s | à travers les feuilles de maïs, vers la borne 3 | « Les bornes, elles, |
| 7 | 1,6 s | très gros plan : la pointe sur le fer de la borne 3 | n'en ont qu'une. » |
| 8 | 2,6 s | accroupi à la borne 4, comme sur sa photo ; deux tapes sur le béton | « Avant de payer, faites-les parler. » |
| 9 | 5,8 s | le drone monte à la verticale : la parcelle entière, le trait jaune relie les quatre bornes | accord, « Géomètre Topo. » |

La musique suit : une note de piano par borne, l'accord complet quand le trait se ferme.

## Modèles à respecter (la note, c'est la fidélité)
| Modèle | Où | À retenir |
|---|---|---|
| Homme | `marque/personnages/homme-casquette/` | casquette noire unie (ouverture en arc, sangle, boucle laiton), chemise claire lavande à manches courtes, gilet jaune-vert à bandes grises (2 verticales, 2 horizontales, liseré noir), jean bleu, chaussures gris-brun, montre noire au poignet gauche |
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
   - `montage.py --matiere DOSSIER` : même montage, avec ces images à la place de celles de Blender.
3. **Comparatif** avec les outils de vidéo par IA gratuits de Hugging Face (5 min de calcul par jour ; remise à zéro le 25 décembre vers 18 h 30), par `dynamic_space` du connecteur « Huggingface_MCP » :
   `josetopi/previs-vace-2` (profondeur de Blender + 2 images de référence), `hugging-apps/wan2-2-animate-2-14b` (image de l'homme + vidéo de mouvement), `hugging-apps/ltx25-multi-subject-reference`
   (4 sujets + décor, 704 × 1280), Wan 2.2 14B et Cosmos 3 (outils `gr2`, `gr1`). Même plan (le 3), mêmes modèles, note sur la fidélité.
4. **Happy Wan** : payant partout (vérifié le 24 décembre). Vercel AI Gateway : 0,05 $ la seconde en 480p, 0,10 $ en 720p, 0,20 $ en 1080p, 10 $ de crédit d'avance. Fish Audio : offre Plus (15 $ par mois),
   17 250 crédits les 5 s. Site officiel : gratuit avec filigrane et 720p, à la main. Higgsfield : 2 essais offerts, filigrane.

## Pièges rencontrés
- Un clip de mouvement peut avoir une autre pose de repos que l'avatar (`crouch_idle`) : toujours calculer les rotations par rapport au squelette de l'homme (`jeu.Clip`).
- Remettre position et échelle de chaque os à zéro à chaque image : sinon la déformation s'accumule et Cycles se bloque dans Embree après une dizaine d'images.
- Whisper saute « Géomètre Topo », dit seul après cinq secondes de musique : `controle_voix.py` réécoute désormais ces trous à part. La phrase attend aussi que l'attaque de l'accord soit passée.
- Trois calculs à la fois (deux Blender et la voix) dépassent les 15 Go de mémoire : la voix seule avec un rendu, pas plus.

## État
**Version 1 (Blender) montée le 25 décembre à 6 h** : 27,2 s, 1080 × 1920, 29 mots sur 29 entendus, −15,0 LUFS, crête −2,3 dBTP. Envoyée au propriétaire pour validation ; rien ne part le 29 décembre sans son accord. La passe photographique suit.
