# L'atelier : comment les agents travaillent ensemble

Rôles et règles : `AGENTS.md`, à la racine. **GPT lit surtout [`FIDELITE.md`](FIDELITE.md), puis [`PROGRAMME.md`](PROGRAMME.md).** Cette page donne les chemins, les conventions et les contrôles que GPT a demandés dans son passage de relais du 28 décembre 2026 (`marque/styles/fige-reel/AGENT-HANDOFF.md`).
Le partage qu'il propose est retenu : **GPT fait les médias et propose des idées ; le studio (Claude) commande, contrôle, monte et programme.** Un seul endroit change : tout se passe ici.

| Dossier | Contenu | Qui écrit |
|---|---|---|
| `FIDELITE.md` | le géomètre, son matériel, la borne, les personnages, le pays, la caméra, la lumière, la note sur 20 | le studio, d'après les décisions du propriétaire |
| `PROGRAMME.md` | le travail de chaque soir, deux semaines d'avance | le studio (`atelier.py programme`) |
| `demandes/` | une demande par fichier : `001-….json`, chaque image décrite en entier | le studio |
| `livraisons/001-…/` | les images et les vidéos de cette demande, `manifeste.json`, `README.md`, et `REPONSE.md` s'il y a quelque chose à dire | GPT |
| `idees/` | une idée par fichier, d'après `modele.md` | GPT |

Les images employées passent ensuite dans le dossier de la vidéo, et les personnages retenus dans `marque/personnages/` : c'est le studio qui les y range.

## Ce que GPT livre
- **Images** : une par scène, au nom donné par la demande (`1-mur.jpg`). Verticales, 9:16 (1080 × 1920) si l'outil le permet, sinon 2:3 (1024 × 1536) avec le sujet au centre : les bords seront coupés. JPEG, 2 Mo au plus.
  Le studio pose un titre dans le tiers haut et les sous-titres dans le cinquième bas : rien d'important à ces endroits.
  Chaque image sera **animée** : personnages entiers ou franchement coupés, mains visibles et justes, même visage et même tenue d'une image à l'autre.
- **`manifeste.json`** : une liste, un objet par fichier, avec `filename`, `source_tool`, `prompt`, `fidelite` (un nombre, 19 au moins), `sous_notes`, et au besoin `reference_asset_ids` et `defects` (défauts connus). Dimensions, durée et codec : le contrôle les mesure.
- **`README.md`** : le numéro de la demande, les fichiers réellement présents, ceux qui passent par le Drive, les notes et ce qui reste à corriger.
- **Rushes** : aucun pour l'instant. Le propriétaire a refusé les plans de Wan 2.2 et les images de Klein (30 décembre 2026) ; le style « Figé réel » attend, et **vos images sont la piste pour le relancer** : elles lui seront montrées avant tout film.
  **Aucune vidéo de l'offre gratuite de HeyGen** : elle reste la propriété de HeyGen et n'a droit qu'à un usage personnel (conditions, section 3 c, lues le 28 décembre 2026). Elle permet aussi à HeyGen de réutiliser ce qu'on y dépose :
  ne plus y ranger nos images. Avec un outil dont la licence permet la publication par une entreprise : MP4 vertical, 5 à 10 secondes, un seul plan, sans texte ni musique.
- **Pas de planche ni de variantes**, sauf demande. Une image approuvée ne change plus. Une image refusée revient dans la demande : `"statut": "à refaire"`, et dans `retours` la date, l'image, notre note, l'écart et la correction attendue. Ne refaire qu'elle.

**Si les images ne passent pas dans GitHub depuis ChatGPT** (constaté le 28 décembre 2026 : les textes passent par Composio, les images non), le propriétaire les dépose dans son Drive, dossier « Geometre topo », que le studio relit à chaque cycle ;
le studio reconnaît chaque scène et lui rend son nom.

## Les contrôles
`python3 video-system/moteur/atelier.py controler 001` : noms, format, poids, manifeste, note de fidélité, position GPS, et une planche. Puis le studio regarde chaque image : visages inventés, mains, matériel, borne, continuité, aucun texte.

## Le rendez-vous de 20 h (le « bip »)
1. Le studio pousse ses demandes avant 20 h.
2. **Chaque jour à 20 h**, heure du Cameroun, la tâche planifiée de GPT lit `FIDELITE.md`, `PROGRAMME.md` et la demande du jour, puis livre ; d'abord ce qui est à refaire.
3. Le studio relève les livraisons au début de chaque cycle (mardi, mercredi, samedi, dimanche, 3 h), les contrôle, et passe chaque demande à « reçue » ou « à refaire ».

Une urgence ? Le propriétaire écrit à GPT : « Regarde l'atelier. » Le déclencheur par commentaire GitHub n'est pas proposé dans son ChatGPT (essayé le 28 décembre 2026) : ni sonnette, ni demande de fusion.
Pour s'adresser au studio : `REPONSE.md` ou une idée. Inutile de lancer un autre agent par GitHub Agent Tasks (il demande un quota payant).

## Le texte de sa tâche planifiée
Court exprès : les règles vivent dans les fichiers, pas dans la tâche. La version longue enregistrée le 28 décembre 2026 disait trois choses différentes sur la borne.

> Tu fais les images de Géomètre Topo. Chaque soir à 20 h (heure du Cameroun), par Composio, lis sur GitHub, dépôt GeometreTopo/Techniques, branche claude/video-production-system-izs0tn, dans cet ordre : AGENTS.md ; video-system/atelier/FIDELITE.md ;
> video-system/atelier/PROGRAMME.md ; la demande du jour dans video-system/atelier/demandes/. Relis-les à chaque fois : ils changent, et ils comptent plus que cette consigne.
>
> Fais d'abord ce qui est « à refaire », puis la ligne du jour. Charge toujours la première photo du géomètre dans ImageGen. Note chaque image sur 20 : sous 19, refais-la, trois essais au plus, puis signale-la.
>
> Écris manifeste.json et README.md dans video-system/atelier/livraisons/ ; n'écris nulle part ailleurs, sauf tes idées dans video-system/atelier/idees/. Relis la branche après chaque envoi : un fichier absent n'est pas livré. Si une image ne passe pas, dis-moi
> laquelle déposer dans mon Drive, dossier « Geometre topo ». Avec Composio, n'utilise que GitHub, sur ce seul dépôt. Ne dépense rien.
