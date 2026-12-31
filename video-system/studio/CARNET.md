# Carnet du studio
Trois lignes par séance : fait, mesuré, à reprendre. La plus récente en bas.

## 29 décembre 2026 (mardi) : étape 1, analyse de Higgsfield
- **Fait** : `ANALYSE.md`, 21 fonctions en face des nôtres, neuf manques classés ; lu sur ses pages officielles, aucun essai de leur outil (0 crédit gratuit).
- **Mesuré** : 47 lignes sur 60 permises ; `python3 video-system/studio/test_analyse.py` : les 19 pages sources répondent.
- **À reprendre** : étape 2, le relief d'une image ; lire d'abord la licence du modèle Small. Une photo seule ne permet qu'une orbite de quelques degrés (étape 4).

## 29 décembre 2026 (mardi, à la demande du propriétaire) : étape 2, le relief d'une image
- **Fait** : `relief.py photo.jpg -o relief.png --apercu planche.jpg` (Depth Anything V2 Small, Apache 2.0, sans PyTorch) ; dépendances : `installer.sh` ; licences lues : `LICENCES.md`.
- **Mesuré** : 0,9 à 1,4 s par photo 1080 × 1920, modèle chargé ; `python3 video-system/studio/test_relief.py` : 4 cas sur 4. Sept images regardées : borne, canne et feuilles bien séparées, dessin plat compris.
- **À reprendre** : étape 3, l'avancée, avec `from relief import relief`. Le filtre guidé hérisse les contours : retiré. Sur `borne.jpg` (026), le pied de la borne se fond dans le sol : c'est juste, elle y est plantée.

## 30 décembre 2026 (mercredi) : étape 3, l'avancée
- **Fait** : `plan.py image.jpg avancee --duree 3 -o plan.mp4 --planche planche.jpg` ; `--force` (0,15) et `--centre` au choix. Le fond découvert derrière un objet est le reflet du fond voisin, perpendiculaire au bord : aucun modèle n'invente rien.
- **Mesuré** : environ 30 s de calcul pour 3 s de plan ; `python3 video-system/studio/test_plan.py` : 5 points sur 5 (12 s). Dernière image regardée sur quatre photos (canne, borne, layon, canne vue d'en haut) : ni trou ni bord déchiré à taille réelle.
- **À reprendre** : étape 4, dix mouvements ; `lu()` dans le nuanceur est le seul endroit à généraliser (translation, orbite), et le recul demandera une marge autour de la photo. Agrandi, il reste de fines traces sous le récepteur du layon ; à force 0,2, elles se voient davantage : étape 5.

## 30 décembre 2026 (mercredi, à la demande du propriétaire) : étape 7 en avance, ElevenLabs ; Astra et Google Flow
- **Fait** : `ANALYSE.md`, à la suite de Higgsfield, sur les pages officielles ; « Astra » séparé en deux produits (OpenAI, Topaz Labs) ; feuille de route : étapes 11 et 15 précisées.
- **Mesuré** : prix, crédits et limites relevés ce jour ; aucun de ces outils n'a été essayé, rien n'a été dépensé.
- **À reprendre** : étape 4, les dix mouvements. Usage commercial de Google Flow gratuit : non tranché, lire ses conditions avant toute publication.

## 30 décembre 2026 (mercredi, à la demande du propriétaire) : les meilleurs modèles comparés, et notre chaîne
- **Fait** : `ANALYSE.md`, dernière partie : Seedance, Muse, Nano Banana, Veo et Grok face à Kling ; ce qui fait leur force, d'après leurs rapports techniques ; notre système en six ateliers ; étapes 13 a et 13 b ajoutées, juge joint à la 14.
- **Mesuré** : notes d'Artificial Analysis relevées ce jour (45 modèles vidéo, 87 modèles d'images) ; prix et limites sur les pages officielles. Quota Hugging Face du jour épuisé : aucun essai en ligne.
- **Essai** : Ming-Image 0.2 sur notre machine (stable-diffusion.cpp, `--mmap`, 6,9 Go de mémoire au plus), 576 × 1024, 11 étapes, 22 à 27 min par image. Même graine : phrase courte 5 sur 20, consigne tirée de `atelier/FIDELITE.md` 14 sur 20
  (`essais/13a-consigne.jpg`, note du studio, non aveugle). Défauts : borne deux fois trop haute, canne double, récepteur bombé, fausses lettres.
- **Refusé** : SeedVR2 3B sur notre machine, 20 min par image et il repeint la terre et le béton (`essais/15-seedvr2.jpg`) ; Real-ESRGAN et une version en ligne restent à comparer (étape 15).
- **Outil** : `installer-image.sh` (vérifié de bout en bout, 18 min de compilation, modèles déjà là), `image.py` ; `python3 video-system/studio/test_image.py` : ok, 140 s.
- **La chaîne sur une scène** : 5, 14, refusée, puis 17 sur 20 après reprise et une retouche ; leçons à la fin d'`ANALYSE.md`. Le texte de `essais/13a-consigne.txt` a été corrigé après coup pour le récepteur : pas encore redessiné.
- **À reprendre** : étape 4, les dix mouvements ; puis 13 a sur deux autres scènes. `docs/IMAGES-IA.md` et `CLAUDE.md` disent encore que Muse n'a pas d'API : c'est faux depuis le 16 décembre (API officielle, payante).

## 31 décembre 2026 (jeudi) : étape 4, les dix mouvements
- **Fait** : `mouvements.json` (onze mouvements avec l'avancée, quelques valeurs chacun) ; `plan.py image.jpg orbite --centre 0.45 0.55 --force 1 -o plan.mp4`. La marge autour de la photo se calcule seule ; un trou large prend la couleur du fond alentour et le grain du reflet, sans miroir visible.
- **Mesuré** : `python3 video-system/studio/test_plan.py`, 14 points sur 14 (40 s) : chaque mouvement fait ce que dit son nom (orbite : sujet immobile, fond 63 px ; vertige : sujet × 1,00, fond × 1,15). Quarante images regardées sur quatre photos : ni trou ni
  bord déchiré (`essais/04-mouvements.jpg`). Environ 1 min de calcul pour 3 s de plan.
- **À reprendre** : étape 5, les trous. Agrandi, le vertige laisse de fines rayures à côté du récepteur du layon. Décisions du propriétaire du 30 décembre reportées dans la feuille de route : Wan 2.2 et Klein refusés, jamais de flou, ses images telles quelles : lui montrer les mouvements avant tout emploi.
