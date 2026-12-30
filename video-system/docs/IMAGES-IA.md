# Images générées (Qwen-Image)

**30 décembre 2026, décision du propriétaire** : les images de FLUX Klein sont « inacceptables […] pour le moment inutilisables », et le style « Figé réel » « peut attendre ». Pas de fausse photographie dans un film. Les dessins et les personnages de papier découpé restent permis.

Demande du propriétaire (20 décembre 2026) : générer des images pour **garnir les montages** et mieux illustrer les
**détails des scènes** (quand la voix parle d'argent, de bureau, de documents, de terrain…). À utiliser dans l'avenir,
pour chaque vidéo qui en a besoin.

## Pourquoi Qwen-Image
- Il a d'abord demandé Muse (muse.ai) et imagestudio.ai. Muse est l'assistant grand public de Meta : aucune API ; la
  passerelle GitHub « muse2api » contourne les conditions de Meta et mettrait en danger le compte Meta (Page, Instagram),
  donc écartée. imagestudio.ai est un domaine en vente, sans produit. Il a accepté Qwen-Image à la place.
- Il a ensuite demandé **Open Generative AI** (`Anil-matcha/Open-Generative-AI`, MIT ; c'est l'ancien « Open Higgsfield AI »,
  déjà écarté dans `docs/VOIX-LIBRE.md`). C'est une interface : ses 600 modèles (Flux, Midjourney, Kling, Sora, Veo…) passent
  par l'API payante MuAPI. Sa partie locale, réservée à l'application de bureau, utilise **le même moteur que nous**
  (stable-diffusion.cpp). Elle n'apporte donc rien de gratuit en plus : non connectée (vérifié le 20 décembre 2026).
- **Qwen-Image** (Alibaba Qwen) : licence **Apache 2.0**, usage commercial permis. Accélérateur **Qwen-Image-Lightning**
  (lightx2v) : Apache 2.0. Moteur **stable-diffusion.cpp** : MIT. Gratuit et local, rien n'est envoyé à un service.

## Installation et usage
```bash
bash video-system/moteur/installer-images-ia.sh          # une fois par session : compile le moteur, ~13,5 Go de modèles
cd video-system
python3 -I moteur/images_ia.py generer "Stack of CFA franc banknotes on a wooden office desk" essai.jpg --graine 3
python3 -I moteur/images_ia.py lot projets/<p>           # lit projets/<p>/images-ia.json → medias/ia-<nom>.jpg
python3 -I moteur/images_ia.py planche projets/<p>       # planche de contrôle à regarder avant le rendu
```
`images-ia.json` : `{"style": "plat", "images": [{"nom": "argent", "prompt": "…", "graine": 1}]}`.
**Style par défaut : `plat`**, demandé par le propriétaire le 20 décembre 2026 : « très très flat, très très fade, simpliste,
comme les boards » (ses planches d'illustrations des vidéos 005 et 007) : aplats sans dégradé ni texture, couleurs pastel
délavées, fond clair et vide, peu de détails. Autres styles, seulement sur demande : `illustration`, `photo` ; `fige` pour une planche de personnages à découper (`--largeur 1024 --hauteur 640`, 4 poses, environ 10 min).
Un dessin prend 10 à 12 Go de mémoire sur 16 : **ne rien lancer de lourd en même temps** (ni voix, ni rendu), il serait tué. Le style commun (clair, Cameroun, sans texte)
s'ajoute tout seul. Écrire les prompts en anglais (mieux compris).

## Passe photographique (25 décembre 2026) : une image de synthèse devient une photo, sans que rien ne bouge
```bash
bash moteur/installer-images-ia.sh --retouche                                      # 11 Go de plus
python3 -I moteur/images_ia.py retoucher image-blender.png photo.jpg "CONSIGNE"      # 27 min sur 4 cœurs, 576 × 1024
```
**Qwen-Image-Edit 2511** (Apache 2.0), sur notre machine, sans quota ni dépense. Mesuré sur la vidéo 020 (l'homme de dos sur le sentier, rendu Blender) : le cadrage, la pose et chaque feuille restent en place ; le jean, la peau,
le gilet et la terre deviennent vrais. Le juge indépendant passe de 3 à 5 sur 10 en réalisme. Pour un film : retoucher la première et la dernière image de chaque plan, puis laisser Wan 2.2 ou LTX faire le mouvement entre les deux
(`docs/VIDEO-IA.md`). Script complet : `projets/020-les-bornes-n-ont-qu-une-version/photo.py`.
- **Décrire les matières, jamais les objets** : « il tient un mât » lui en a fait ajouter un second. Écrire « do not add, duplicate, move or remove any object ».
- **Donner chaque couleur** : sans précision, la casquette noire est devenue beige et les chaussures marron clair.
- Une trame fine reste visible de près (modèle allégé) : elle disparaît au passage en vidéo.
- Avec Blender en même temps, suspendre l'un des deux (`kill -STOP`, puis `-CONT`) : la mémoire suffit (modèle lu directement sur le disque, `--mmap`), le processeur non.
- Jamais sur la photo d'une vraie personne : seulement des personnages de synthèse.

## Le plus rapide : Z-Image-Turbo, en ligne et gratuit (29 décembre 2026)
Connecteur « Huggingface_MCP », `gr3_z_image_turbo_generate` (Tongyi, **Apache 2.0**, lu à la source) : **20 à 30 s par image, sans charger notre machine** ; **neuf images par jour**, puis « ZeroGPU quota exceeded » jusqu'au lendemain (le même quota que Wan 2.2). Deux usages vérifiés :
- **personnages « figé »** (dessin plat) : même graine et mêmes vêtements décrits mot pour mot, les visages restent les mêmes d'une planche à l'autre (035, `marque/personnages/SOURCE.md`) ;
- **« Figé réel »** : photo verticale 1152 × 2048 d'une femme en pagne sous un manguier, terre rouge, mur de parpaings : crédible au premier regard. À prendre pour les scènes **sans le propriétaire** (voisins, vendeurs, décors), sans attendre GPT.
Il ne prend **pas d'image de référence** : pour l'avatar du propriétaire et son matériel, garder Qwen-Image-Edit 2511 (plus bas). Vérifier la logique de la scène (de quel côté du mur est l'arbre ?), les mains, et l'étiquette « contenu IA » à la publication.

## Remplacer GPT pour les images fidèles (28 décembre 2026)
Sa demande : « Recherche une alternative à GPT dans GitHub, à partir des notes données par le public ». Le besoin : partir d'une image du géomètre et le garder **identique** dans une autre scène. On regarde donc le classement « retouche d'image » d'Artificial
Analysis (votes à l'aveugle), modèles téléchargeables seulement, relevé du 3 novembre 2026.
| Modèle | Votes (Elo) | Droit de publier pour l'entreprise | Chez nous |
|---|---|---|---|
| FLUX 3 Image | 1 123 | — | absent de la page publique de Black Forest Labs le 28 décembre |
| Qwen-Image-2.1 | 1 081 | non (recherche) | écarté |
| **FLUX 3 Image Klein** | **1 072** | **oui, gratuit** sous 5 millions de dollars de chiffre d'affaires | devrait tenir sur notre machine (fichiers de 3,5 à 6 Go, moteur compatible depuis le 16 octobre) ; **pas téléchargé : la licence engage le propriétaire**, voir plus bas |
| HunyuanImage 3.0 Instruct | 1 064 | non étudié | trop lourd pour nous |
| FLUX.2 klein 9B, FLUX.2 dev | 1 016, 1 000 | non (non commercial) | écartés |
| **FLUX.2 klein 4B** | 941 | oui (Apache 2.0) | **essayé** |
| Qwen-Image-Edit | 890 (première version ; nous avons la 2511, plus récente) | oui (Apache 2.0) | **essayé, retenu** ; déjà installé |

En étoiles GitHub, les plus suivis sont des logiciels, pas des modèles (AUTOMATIC1111 165 539, ComfyUI 153 619, Fooocus 54 178) : ils font tourner les modèles ci-dessus et n'apportent rien de plus à notre moteur, stable-diffusion.cpp.

**Essais, même consigne que GPT** (l'homme de dos, pointe de la canne sur la borne) :
- **FLUX.2 klein 4B** : très réaliste, même homme, mêmes vêtements, même récepteur. **Refusé** : trois jambes, la pointe à côté de la borne, un fer trop haut. Compter 22 à 25 min par image, machine libre. Modèle effacé après l'essai.
  Le modèle qui dessine à partir d'un texte (Qwen-Image, 9 Go) a dû l'être aussi, faute de place : `installer-images-ia.sh` le remet quand il faut.
- **Qwen-Image-Edit 2511, le remplaçant retenu** : même homme, même tenue, même récepteur, deux jambes, canne verticale, pointe au centre de sa borne en béton brut, terre rouge. **Un vrai défaut** : personne ne tient la canne ; et une légère trame sur le
  jean (modèle allégé). 16 sur 20 : à corriger avant tout film. Environ 27 min par image, machine libre, sans quota ni compte : `python3 -I moteur/images_ia.py retoucher IMAGE SORTIE "CONSIGNE" --graine N` (modèle à installer : `--retouche`).
  Corriger par petites retouches de la dernière bonne image (« change only his right arm… »), jamais en repartant de zéro.

**La même chose en quelques secondes, à essayer** : l'espace gratuit `linoyts/Qwen-Image-Edit-2511-AnyPose` (Hugging Face, tout sous Apache 2.0) fait tourner Qwen 2511 entier, sans l'allègement que notre machine impose, et prend l'homme et la pose dans deux
images. Refusé le 28 décembre au soir (« ZeroGPU runs limit ») : réessayer quand le quota du jour est revenu, après les plans de Wan 2.2.
1. `curl -F "files=@homme.jpg" -F "files=@borne.jpg" https://linoyts-qwen-image-edit-2511-anypose.hf.space/gradio_api/upload` (noms de fichiers neutres, sans métadonnées) ;
2. connecteur « Huggingface_MCP », `dynamic_space`, `invoke`, outil `Qwen_Image_Edit_2511_AnyPose_infer` : `reference_image` et `pose_image` = `https://…hf.space/gradio_api/file=<chemin reçu>`, `prompt` en anglais, `width` 928, `height` 1664,
   `num_inference_steps` 4, `randomize_seed` faux, `rewrite_prompt` faux.
Les autres espaces du même modèle prennent une galerie ou du base64 : le connecteur ne sait pas les remplir.

**La voie la plus fidèle que nous ayons déjà** : poser la scène dans Blender (l'homme, le récepteur et la borne de la 020 sont prêts), donc une pose et une pointe de canne exactes, puis la passe photographique ci-dessus. Une demi-heure au moins par image, sans quota.

**Licence de FLUX 3 Image Klein**, lue en entier : images à nous, publication permise, à condition de les relire avant et de signaler l'IA (nous faisons les deux). Contrepartie : si quelqu'un attaque Black Forest Labs à cause d'une de nos images, c'est
l'entreprise qui les défend et qui paie ; droit du Delaware ; licence révocable. **À lui de décider.** D'ici là : les images de GPT quand elles arrivent, sinon Qwen 2511.

## Limites de la machine
4 processeurs, 15 Go de mémoire, pas de carte graphique : le modèle complet (40 Go) n'y tient pas. On prend la version
allégée Q3_K_S (9 Go) et le lecteur de texte Q3_K_S (3,5 Go), 4 étapes, petit format 576 × 1024 agrandi en 1080 × 1920.
Durée mesurée : voir « Essais » ci-dessous. Prévoir les images **au début** du travail sur une vidéo, en tâche de fond,
pendant l'écriture du storyboard et la voix.

## Règles
- Aucune personne réelle ni reconnaissable ; jamais le visage du propriétaire ; aucun nom de client ; aucun logo ni marque.
- Aucun texte dans l'image : les textes, montants (FCFA) et titres se posent avec le moteur, pour rester exacts.
- Ne rien faire passer pour une vraie photo de chantier ou de client : ce sont des illustrations.
- Ne versionner que les JPEG utilisés (`projets/<p>/medias/ia-*.jpg`), pas les essais écartés.
- Regarder la planche avant le rendu (mains, billets, objets déformés : changer la graine ou le prompt).

## Essais (20 décembre 2026)
- Durée mesurée sur cette machine : **8 à 9 minutes par image** (492 à 559 s, 576 × 1024, 4 étapes).
- Premier essai en `photo` (terrain borné) : beau rendu, mais bornes trop hautes, comme des piliers. Le propriétaire a
  demandé à la place le style **plat, très pâle, simpliste** de ses planches.
- Trois essais en style `plat` envoyés : terrain borné (petites bornes au sol), argent (billets, pièces, maison, dossier ;
  billets verts qui font penser au dollar : préciser « colorful CFA franc banknotes »), bureau vide (fenêtre, classeur, lampe).
