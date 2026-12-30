# Vidéo générée par des modèles libres (alternative à Kling et Higgsfield)

**30 décembre 2026, décision du propriétaire** : « Les image de wan et Klein sont inacceptables donc pour le moment inutilisable ». Plus aucun plan de Wan 2.2 dans un film. Un autre modèle se montre à lui d'abord, sur un seul plan, avant tout emploi.

Demande du propriétaire (24 décembre 2026) : trouver sur GitHub une alternative à Kling et Higgsfield, comparer, installer la
meilleure et l'essayer. Outil : `moteur/video_ia.py`.

```bash
python3 moteur/video_ia.py "Slow cinematic crane shot over the building site…" sortie.mp4 --image depart.jpg
python3 moteur/video_ia.py "…" sortie.mp4 --image depart.jpg --modele ltx --duree 4      # avec le son, 832 × 1472
```

## Comparatif (vérifié le 24 décembre 2026)
Notes du classement indépendant Artificial Analysis, image → vidéo (plus haut = préféré par les votants).

| Modèle | Note | Licence | Décision |
|---|---|---|---|
| Kling 4.5 Preview, Kling 4.0 | 1246, 1134 (avec son) | fermé, payant | par Fish Audio, offre Plus (`docs/CINEMA.md`) |
| MiniMax H3 (libre) | 1131 (avec son), 1er des libres sans son | interdit d'utiliser **ou de montrer** ses vidéos aux États-Unis, dans l'Union européenne, au Royaume-Uni et en Corée | **essai privé seulement**, voir « MiniMax H3 » ; jamais dans nos films tant que la licence n'a pas changé |
| **NVIDIA Cosmos 3 Super**, 4 étapes | 1275 sans son, 2e des libres après H3 | OpenMDW 1.1 : usage commercial, aucune limite sur les vidéos | **retenu** (`cosmos`), 480 × 832, 1 à 7,8 s |
| **LTX-2.5** (Lightricks) | 912 (avec son) | gratuit sous 10 millions de dollars de revenus par an | **retenu** pour le son et la définition (`ltx`), 832 × 1472 |
| Wan 2.2 14B (Alibaba) | plus classé | Apache 2.0 | secours (`wan`) |
| SANA-Video 2.5 (NVIDIA) | pas encore classé | Apache 2.0 | n'anime pas une image : pas retenu |

Les projets GitHub « Open Higgsfield » ne sont que des vitrines vers l'API payante MuAPI (`docs/IMAGES-IA.md`).

## Où cela tourne
Ces modèles demandent une carte graphique de 48 à 96 Go : notre serveur n'en a pas (un essai sur processeur, Wan 2.2 5B, n'a pas fini un plan de 3,4 s en 50 min : abandonné le 24 décembre).
Ils tournent sur les démonstrations gratuites de Hugging Face, avec le compte gratuit du propriétaire : **5 min de calcul par jour**, partagées avec ses essais depuis le téléphone, remises à
zéro 24 h après la première utilisation.

**Le bon connecteur** est le connecteur personnalisé « Huggingface_MCP », relié par lui le 24 décembre 2026 (celui de l'annuaire, « Hugging Face », ne fait que lire). Outils :

| Outil (`mcp__Huggingface_MCP__…`) | Modèle | Durée demandée | Consommé, mesuré | Par jour |
|---|---|---|---|---|
| `gr2_wan_2_2_14b_image_to_video_generate_video` | **Wan 2.2 14B** (Apache 2.0), 480 × 832, 16 i/s, 4 étapes, 3,4 s | 48 s | **environ 5,5 s** | environ 45 : **à prendre d'abord** |
| `gr1_cosmos3_super_image2video_4step_generate` | Cosmos 3 Super, 480 × 832, 24 i/s, 81 images | 166 s | environ 126 s | 2 au plus : pour un seul plan difficile |
| `gr3_z_image_turbo_generate` | images | 60 s | environ 33 s par image : neuf dans la journée du 29 décembre, puis refus | personnages « figé » de la 035 (`marque/personnages/SOURCE.md`) |

- Une demande est refusée si le reste du jour est inférieur à la **durée demandée**, même quand le calcul serait court : commencer par les demandes longues.
- L'image de départ se donne par son adresse publique : le fichier versionné (`raw.githubusercontent.com/…/<commit>/…`), jamais une image privée.
- Ensuite : `python3 moteur/cinema.py brut.mp4 projets/<p>/medias/plan.mp4 --vitesse 0.8 --cadence 16` (1080 × 1920, 30 i/s, sans saccade ; `--duree 8.6 --queue 16` : la fin rejouée en va-et-vient).
- Ne pas employer `hf_jobs` ni `hf_sandbox` : ils sont payants.
- Adresse du connecteur, s'il faut le refaire : `https://huggingface.co/mcp?login&gradio=hugging-apps/cosmos3-super-image2video-4step,Upsampler/wan-2-2-14b-image-to-video`.
- Sans connecteur, `video_ia.py` appelle les mêmes serveurs : 2 min par jour pour toute l'adresse réseau, presque toujours épuisées, sauf avec le jeton du compte donné par le formulaire sécurisé
  (en-tête `X-HF-Authorization`, préfixe `Bearer`). Jamais dans la conversation ni dans le dépôt.

### Un plan « GTA » en une minute (comparatif du 25 décembre 2026)
Sur le plan 3 de la 020, avec nos photographies comme première et dernière images, Wan 2.2 garde la casquette, le gilet et le récepteur (8 sur 10, contre 9 pour notre transport de matière, qui demande dix fois plus de calcul).
1. Blender : les plans, puis **deux images par plan** seulement, la première et la dernière.
2. `photo.py` : ces deux images deviennent des photographies (projet 020).
3. Les déposer sur le serveur qui va les lire (les fichiers d'un autre serveur sont refusés, HTTP 403) : `curl -F "files=@depart.jpg" https://upsampler-wan-2-2-14b-image-to-video.hf.space/gradio_api/upload`, puis donner
   `https://upsampler-wan-2-2-14b-image-to-video.hf.space/gradio_api/file=<chemin reçu>` à `input_image` et `end_image`. Rien n'est versionné.
4. `gr2_wan…` : 6 étapes, durée du plan. Pour un plan de marche difficile, Cosmos 3 (première image seulement), 2 par jour.
5. `cinema.py` : 30 i/s et agrandissement. L'image sort en 480 × 832 : la borne en gros plan, l'écran du contrôleur et tout ce qui porte un texte restent à notre méthode, plus nette.

### Autres démonstrations gratuites, repérées le 24 décembre 2026
Le connecteur coupe au bout de 60 s : `dynamic_space` ne convient qu'aux calculs courts (LTX a consommé 100 s de quota sans rendre sa vidéo).

Appel : `dynamic_space`, `operation: invoke`, `space_name`, `tool_name`, `parameters` (texte JSON). Images et vidéos données par leur adresse publique.

| Serveur | Ce qu'il fait | Outil |
|---|---|---|
| `hugging-apps/ltx25-multi-subject-reference` | jusqu'à 4 sujets et un décor donnés en images, 704 × 1280 ; **trop long pour le connecteur** | `ltx25_multi_subject_reference_generate` |
| `hugging-apps/wan2-2-animate-2-14b` | un personnage (image) joue le mouvement d'une vidéo | `wan2_2_animate_2_14b_animate` |
| `linoyts/Qwen-Image-Edit-2511-Fast` | retouche d'une image d'après d'autres | `Qwen_Image_Edit_2511_Fast_infer` |
| `nguyenthanhkhiemvn/seedvr2-restoration-demo`, `hugging-apps/swift-vr` | agrandissement de vidéos | |
| `inclusionAI/invoker-render` | rend en photo un film Blender à partir de sa première image : **interdit** (repose sur MiniMax H3, licence non commerciale) | |

### Google Flow (demandé par le propriétaire le 24 décembre 2026) : gratuit, mais à la main
Pages officielles lues le 24 décembre (support.google.com/flow : 16526234, 16352836, 16353333, 16353544). **Aucun connecteur ni API officiels.** Les connecteurs trouvés ailleurs pilotent sa session Google ouverte
(risque pour son compte) ou coûtent 15 $ par mois (useapi.net) : ne pas les installer.
- Sans abonnement : **50 crédits par jour**, non cumulables ; Cameroun permis, 18 ans au moins ; vidéo parfois fermée de 15 h à 18 h, heure du Cameroun.
- **Omni Flash 1.2** : 3 crédits la seconde en 720p, jusqu'à 10 s ; il sait **transformer une vidéo fournie** (notre plan Blender). **Veo 3.1 Lite** : 10 crédits le plan de 4, 6 ou 8 s en 720p, première et dernière images.
- « Frames to Video » : seulement sur le site, pas dans l'application. Filigrane invisible SynthID ; filigrane visible réglable sous la photo de profil. Usage commercial : la page renvoie aux conditions, sans règle pour l'offre gratuite.
- Marche à suivre : lui préparer un kit (première et dernière images, clip Blender, texte à coller) ; il lance et renvoie la vidéo ici.

### Happy Wan (demandé par le propriétaire le 24 décembre 2026) : payant partout
| Où | Prix vérifié le 24 décembre 2026 |
|---|---|
| Vercel AI Gateway (`alibaba/happywan`) | 0,05 $ la seconde en 480p, 0,10 $ en 720p, 0,20 $ en 1080p ; crédit d'au moins 10 $ d'avance |
| Fish Audio (connecteur déjà relié) | offre Plus, 15 $ par mois ; 17 250 crédits les 5 s |
| Alibaba Model Studio | aucun quota gratuit |
| Site officiel HappyWan | quelques crédits par jour, à la main, 720p, filigrane |
| Higgsfield | 2 essais offerts, filigrane |

Un film de 27 s en 1080p revient à environ 5,40 $ par prise. Règle du propriétaire : « Si c'est payant laissez tomber ».

**Objet exact dans un plan généré** (la borne, le récepteur) : le modèle d'images dessine toujours autre chose. Générer le plan, puis poser le vrai objet, suivi image par image
(`projets/019-le-tour-du-terrain-en-foret/borne.py` : sol reconstruit, objet détouré, terre et ombre, gros plan puis recul de la caméra).

## MiniMax H3 : un essai, des pays permis, une alerte
Demande du propriétaire (24 décembre 2026) : « faire un essai avec MiniMax H3 pour voir à quoi ça ressemble, montrer ce type uniquement dans les continents valides, et garder une alerte pour
quand ce sera validé dans le monde entier ».
- **Ce que dit la licence** (lue le 24 décembre, version du 2 août 2026, articles I.5, II et V.4) : on ne peut ni utiliser le modèle, ni reproduire, ni montrer ses vidéos dans l'**Union européenne**, au
  **Royaume-Uni**, en **Corée du Sud** et aux **États-Unis**. Partout ailleurs, dont l'Afrique : permis, usage commercial compris sous 20 millions de dollars de revenus par an, à condition d'afficher
  « MiniMax H3 » et de dire que l'image est générée (articles III.3 et IV.2, annexe A.12). MiniMax H3 Image suit la même règle.
- **Notre serveur est aux États-Unis** : il ne lance pas H3 et ne monte pas ses vidéos. L'essai se fait depuis le téléphone du propriétaire, au Cameroun, sur la démonstration officielle
  (`huggingface.co/spaces/MiniMaxAI/MiniMax-H3-Turbo-Lora`), avec son compte gratuit.
- **Montrer** : en privé et sur WhatsApp, au Cameroun. **Facebook** sait exclure des pays pour un Reel (`targeting.excluded_countries` de `video_reels`, jamais essayé ici : à tester sur un brouillon
  avant de s'y fier). **Instagram et TikTok** ne le permettent pas : jamais de H3 sur ces deux comptes.
- **Alerte** : `moteur/veille-h3.sh` relit la licence à chaque cycle. Dès que la liste des pays exclus change, il répond « ALERTE » : prévenir le propriétaire le jour même.
- Pour nos films, en attendant : Cosmos 3 et LTX-2.5, permis partout.

## Règles
- L'image de départ part chez Hugging Face : aucun visage, aucun nom de client, aucun plan identifiable, aucune position GPS.
- Ne pas animer la photo d'une personne réelle ; ne pas faire passer une vidéo générée pour un vrai chantier ou un vrai client.
- Aucun texte dans la vidéo générée : titres, montants et logo se posent avec le moteur.
- Ces démonstrations peuvent fermer ou changer : si une commande échoue, lire `https://<serveur>.hf.space/gradio_api/info`.

Sources : artificialanalysis.ai/video/leaderboard/image-to-video, huggingface.co/MiniMaxAI/MiniMax-H3 (LICENSE),
huggingface.co/nvidia/Cosmos3-Super, openmdw.ai/license/1-1, huggingface.co/Lightricks/LTX-2.5,
huggingface.co/docs/hub/spaces-zerogpu, huggingface.co/docs/hub/spaces-agents.
