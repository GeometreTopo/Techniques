# L'atelier : comment les agents travaillent ensemble

Rôles et règles : `AGENTS.md`, à la racine. Cette page donne les chemins, les conventions et les contrôles que GPT a demandés dans son passage de relais du 28 décembre 2026 (`marque/styles/fige-reel/AGENT-HANDOFF.md`).
Le partage qu'il propose est retenu : **GPT fait les médias et propose des idées ; le studio (Claude) commande, contrôle, monte et programme.** Un seul endroit change : tout se passe ici.

| Dossier | Contenu | Qui écrit |
|---|---|---|
| `demandes/` | une demande par fichier : `001-….json` | le studio |
| `livraisons/001-…/` | les images et les vidéos de cette demande, `manifeste.json`, et `REPONSE.md` s'il y a quelque chose à dire | GPT |
| `idees/` | une idée par fichier, d'après `modele.md` | GPT |

Les images employées passent ensuite dans le dossier de la vidéo, et les personnages retenus dans `marque/personnages/` : c'est le studio qui les y range.

## Ce que GPT livre
- **Images** : une par scène, au nom donné par la demande (`1-mur.jpg`). Verticales, 9:16 (1080 × 1920) si l'outil le permet, sinon 2:3 (1024 × 1536) avec le sujet au centre : les bords seront coupés. JPEG, 2 Mo au plus.
  Le studio pose un titre dans le tiers haut et les sous-titres dans le cinquième bas : rien d'important à ces endroits.
  Chaque image sera **animée** : personnages entiers ou franchement coupés, mains visibles et justes, même visage et même tenue d'une image à l'autre.
- **`manifeste.json`** : une liste, un objet par fichier, avec `filename`, `source_tool`, `prompt`, et au besoin `reference_asset_ids` et `defects` (défauts connus). Dimensions, durée et codec : le contrôle les mesure.
- **Rushes** : c'est le studio qui les fait, avec Wan 2.2, libre et gratuit : trois secondes de mouvement à partir de vos images, environ 45 plans par jour.
  **Aucune vidéo de l'offre gratuite de HeyGen** : elle reste la propriété de HeyGen et n'a droit qu'à un usage personnel (conditions, section 3 c, lues le 28 décembre 2026). Elle permet aussi à HeyGen de réutiliser ce qu'on y dépose :
  ne plus y ranger nos images. Avec un outil dont la licence permet la publication par une entreprise : MP4 vertical, 5 à 10 secondes, un seul plan, sans texte ni musique.
- **Pas de planche ni de variantes**, sauf demande. Une image approuvée ne change plus. Une image refusée revient dans la demande, `"statut": "à refaire"`, avec la raison : ne refaire qu'elle.

**Si les images ne peuvent pas être poussées dans GitHub depuis ChatGPT**, l'écrire tout de suite dans `REPONSE.md` et dans la conversation : le propriétaire les dépose dans son Drive, dossier « Geometre topo », que le studio relit à chaque cycle.

## Les contrôles
`python3 video-system/moteur/atelier.py controler 001` : noms, format, poids, manifeste, position GPS, et une planche. Puis le studio regarde chaque image : visages inventés, mains, matériel, borne, continuité, aucun texte.

## Le rendez-vous de 20 h (le « bip »)
1. Le studio pousse ses demandes avant 20 h.
2. **Chaque jour à 20 h**, heure du Cameroun, la tâche planifiée de GPT lit `demandes/` et livre ce qui est ouvert ou à refaire. Rien d'ouvert : elle ne fait rien.
3. Le studio relève les livraisons au début de chaque cycle (mardi, mercredi, samedi, dimanche, 3 h), les contrôle, et passe chaque demande à « reçue » ou « à refaire ».

Une urgence ? Le propriétaire écrit à GPT : « Regarde l'atelier. » Le déclencheur par commentaire GitHub n'est pas proposé dans son ChatGPT (essayé le 28 décembre 2026) : ni sonnette, ni demande de fusion.
Pour s'adresser au studio : `REPONSE.md` ou une idée. Inutile de lancer un autre agent par GitHub Agent Tasks (il demande un quota payant).
