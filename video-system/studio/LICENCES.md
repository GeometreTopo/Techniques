# Licences lues pour le studio
Usage commercial permis pour le code **et** pour le modèle, sinon on ne prend pas.

| Outil | Licence | Où elle a été lue | Décision |
|---|---|---|---|
| Depth Anything V2 **Small** (code et modèle) | Apache 2.0 | dépôt GitHub `DepthAnything/Depth-Anything-V2` (LICENSE et README), fiche Hugging Face, 29 décembre 2026 | **retenu** (`relief.py`) |
| Depth Anything V2 Base, Large, Giant | CC BY-NC 4.0 | même README | interdit : non commercial |
| Conversion ONNX du Small, `onnx-community/depth-anything-v2-small` | Apache 2.0 | fiche Hugging Face, même jour | retenue, version et empreinte figées dans `relief.py` |
| onnxruntime (calcul sur processeur) | MIT | fiche du paquet installé, 29 décembre 2026 | retenu |
| moderngl (calcul des images, par Mesa sur processeur) | MIT | fiche du paquet installé, 30 décembre 2026 | retenu, déjà dans le moteur |
| SeedVR2 3B (agrandissement de vidéo) | Apache 2.0 | fiche Hugging Face `ByteDance-Seed/SeedVR2-3B`, 30 décembre 2026 | licence bonne ; essayé le 30 décembre, refusé pour la qualité et la durée |
| Ming-Image 0.2 Design (InclusionAI) | MIT | fiche Hugging Face `inclusionAI/Ming-Image-0.2-Design`, 30 décembre 2026 ; version allégée `Xylolabs/Ming-Image-0.2-Design-GGUF`, MIT, empreintes vérifiées | **retenu**, étape 13 b |
| stable-diffusion.cpp (moteur) | MIT | dépôt GitHub `leejet/stable-diffusion.cpp`, fichier LICENSE, même jour | retenu, déjà dans le moteur |
| MAGI-2 (Sand AI) | MAGI Community License 1.0 | fiche et fichier LICENSE, même jour | **interdit** : tout usage par une entreprise, essais compris |
