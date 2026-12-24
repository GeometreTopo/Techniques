# Vidéo générée par des modèles libres (alternative à Kling et Higgsfield)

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
Ces modèles demandent une carte graphique de 48 à 96 Go : notre serveur n'en a pas. Ils tournent sur les démonstrations
gratuites de Hugging Face (ZeroGPU), que l'outil appelle directement.
- **Sans compte** : 2 min de calcul par jour pour toute l'adresse réseau, partagée, donc presque toujours épuisées.
- **Compte gratuit** : 5 min par jour. Un plan Cosmos de 4 s en consomme environ 1 min 30 : 3 plans par jour.
- **PRO** (9 $ par mois) : 40 min par jour.

**Le connecteur « Hugging Face » de l'annuaire de claude.ai** (relié par le propriétaire le 24 décembre 2026) sait seulement lire le site : il est réglé sur `gradio=none` et refuse de lancer une
démonstration (« The invoke operation is disabled »). Pour générer, il faut un **connecteur personnalisé** avec cette adresse, essayée le même jour (les outils `…_generate` apparaissent), puis se connecter avec le
même compte : `https://huggingface.co/mcp?login&gradio=hugging-apps/cosmos3-super-image2video-4step,Upsampler/wan-2-2-14b-image-to-video`.
L'image de départ se donne par son adresse publique : celle du fichier versionné (`raw.githubusercontent.com/…/<commit>/…`), jamais une image privée.

Autre voie, avec `video_ia.py` : le jeton du compte (huggingface.co/settings/tokens, type « Read »), donné seulement par le formulaire sécurisé
(`request_credential`, un par serveur, en-tête `X-HF-Authorization`, préfixe `Bearer`). Hugging Face le lit pour compter le quota et ne
le transmet pas à la démonstration. Jamais dans la conversation ni dans le dépôt.
Quota : 5 min par jour pour tout le compte, remis à zéro 24 h après la première utilisation ; un essai fait depuis le téléphone compte dedans.

## Sur notre serveur, sans compte ni quota (`--modele local`)
**Wan 2.2 TI2V 5B Turbo** (Apache 2.0, 4 étapes), par stable-diffusion.cpp, le même programme que nos images. Rien ne sort du serveur, aucun quota ; en échange, c'est lent (plus de 25 min pour 3,4 s, durée exacte à mesurer) et en 480 × 832.
Installé et employé pour la première fois pour la 019, le 24 décembre 2026.
```bash
bash moteur/installer-images-ia.sh video                                 # programme et modèles (une fois par conteneur, environ 10 Go de plus)
python3 moteur/video_ia.py "The surveyor walks away along the trail…" brut.mp4 --image depart.jpg --modele local --duree 3.4 --graine 21
python3 moteur/cinema.py brut.mp4 projets/<p>/medias/plan.mp4 --vitesse 0.8        # 1080 × 1920, 30 i/s, ralenti sans saccade  ; --duree 8 --queue 16 : la fin rejouée en va-et-vient
```
Jamais en même temps qu'une image, une voix ou un rendu : 9 Go de mémoire. Lancer en arrière-plan avec une limite de 2 h.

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
