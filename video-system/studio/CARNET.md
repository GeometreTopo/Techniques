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
