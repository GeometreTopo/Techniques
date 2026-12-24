# 020 · la 019 recommencée de zéro

**Consigne du propriétaire (24 décembre 2026, 20 h 30)** : « Nous allons tout recommencer cette vidéo […] tu vas utiliser Happy Wan après avoir eu toute la scène grâce à Blender, tu vas analyser tous les
modèles que je t'ai envoyés […] ensuite tu vas faire une comparaison de qualité HD avec tous les outils dont tu disposes capables de produire ce style réaliste […] rendre les scènes cohérentes et la succession
d'images fluide et logique […] se rapprocher le plus de la réalité […] éviter les textes inutiles, ça étouffe […] cinématique, corriger les lumières, l'environnement […] les détails au millimètre […] le personnage
doit être le même durant toute la vidéo, le géomètre lève les bornes l'une après l'autre et la caméra est réglée de façon à rendre la narration logique, pas besoin de dire ce que fait le géomètre ou de l'écrire,
tu peux dire autre chose dans la même logique, je compte sur toi pour la fidélité, c'est la consigne pour noter les différents résultats. »

## Ce que l'on voit, ce que l'on dit
Un seul homme (casquette noire, vu de dos, de profil, mains ; jamais son visage de face), un seul terrain, quatre bornes levées dans l'ordre. La voix dit autre chose :
1. « Sur ce terrain, le vendeur a sa version. » 2. « Le voisin a la sienne. » 3. « La famille aussi. » 4. « Les bornes, elles, n'en ont qu'une. » Puis le logo et le numéro. Ni bandeaux ni carnet : le plan
se ferme sur l'écran du contrôleur, dans l'image.

## Modèles à respecter (la note, c'est la fidélité)
| Modèle | Où | À retenir |
|---|---|---|
| Homme | `marque/personnages/homme-casquette/` | casquette noire unie (ouverture en arc, sangle, boucle laiton), chemise claire lavande à manches courtes, gilet jaune-vert à bandes grises (2 verticales, 2 horizontales, liseré noir), jean bleu, chaussures gris-brun, montre noire au poignet gauche |
| GNSS Hi-Target | `marque/gnss/` | dôme blanc, large bande jaune, embase grise, panneau noir à 4 témoins, tube argent, mât de carbone à logo blanc, pince, contrôleur à écran, pointe d'acier ; le récepteur arrive à hauteur de casquette (1,80 m) |
| Borne | `marque/borne/` | 30 cm hors de terre, béton brut, fer, anneau de terre rouge ; la pointe se pose sur le fer |
| Lieu | `homme-casquette/de-dos-borne.jpg` | lisière dense, feuilles en étoile, troncs fins, litière brune sur terre rouge, lumière douce de jour |

## Chaîne de travail
1. **Blender** (`blender/`) : terrain de 936 m², quatre bornes, homme animé, GNSS, végétation, caméras. Sorties : maquette, profondeur, rendu réaliste.
2. **Images clés** réalistes à partir de ses propres images.
3. **Vidéo** par les outils gratuits de Hugging Face (5 min de calcul par jour ; remise à zéro le 25 décembre vers 18 h 30), par `dynamic_space` du connecteur « Huggingface_MCP » : `josetopi/previs-vace-2`
   (profondeur de Blender + 2 images de référence), `hugging-apps/wan2-2-animate-2-14b` (image de l'homme + vidéo de mouvement), `hugging-apps/ltx25-multi-subject-reference` (4 sujets + décor, 704 × 1280),
   Wan 2.2 14B et Cosmos 3 (outils `gr1`, `gr2`), `linoyts/Qwen-Image-Edit-2511-Fast` (images clés), agrandissement `nguyenthanhkhiemvn/seedvr2-restoration-demo` ou `hugging-apps/swift-vr`.
4. **Happy Wan** : payant partout (vérifié le 24 décembre). Vercel AI Gateway : 0,05 $ la seconde en 480p, 0,10 $ en 720p, 0,20 $ en 1080p, 10 $ de crédit d'avance. Fish Audio : offre Plus (15 $ par mois),
   17 250 crédits les 5 s. Site officiel : gratuit avec filigrane et 720p, à la main. Higgsfield : 2 essais offerts, filigrane.
5. Montage 24 i/s, étalonnage, sons réels, voix.
