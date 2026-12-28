# L'atelier : comment les agents travaillent ensemble

Rôles et règles : `AGENTS.md`, à la racine. Cette page donne les chemins, les conventions et les contrôles que GPT a demandés dans son passage de relais du 28 décembre 2026 (`marque/styles/fige-reel/AGENT-HANDOFF.md`).
Le partage qu'il propose est retenu : **GPT fait les médias et propose des idées ; le studio (Claude) commande, contrôle, monte et programme.** Un seul endroit change : tout se passe ici.

| Dossier | Contenu | Qui écrit |
|---|---|---|
| `demandes/` | une demande par fichier : `001-….json` | le studio |
| `livraisons/001-…/` | les images et les vidéos de cette demande, `manifeste.json`, et `REPONSE.md` s'il y a quelque chose à dire | GPT, sur sa branche `gpt/atelier` |
| `idees/` | une idée par fichier, d'après `modele.md` | GPT |

Les images employées passent ensuite dans le dossier de la vidéo, et les personnages retenus dans `marque/personnages/` : c'est le studio qui les y range.

## Ce que GPT livre
- **Images** : une par scène, au nom donné par la demande (`1-mur.jpg`). Verticales, 9:16 (1080 × 1920) si l'outil le permet, sinon 2:3 (1024 × 1536) avec le sujet au centre : les bords seront coupés. JPEG, 4 Mo au plus.
  Le studio pose un titre dans le tiers haut et les sous-titres dans le cinquième bas : rien d'important à ces endroits.
  Chaque image sera **animée** : personnages entiers ou franchement coupés, mains visibles et justes, même visage et même tenue d'une image à l'autre.
- **`manifeste.json`** : une liste, un objet par fichier, avec `filename`, `source_tool`, `prompt`, et au besoin `reference_asset_ids` et `defects` (défauts connus). Dimensions, durée et codec : le contrôle les mesure.
- **Rushes** : c'est le studio qui les fait, avec Wan 2.2, libre et gratuit : trois secondes de mouvement à partir de vos images, environ 45 plans par jour.
  **Aucune vidéo de l'offre gratuite de HeyGen** : elle reste la propriété de HeyGen et n'a droit qu'à un usage personnel (conditions, section 3 c, lues le 28 décembre 2026). Elle permet aussi à HeyGen de réutiliser ce qu'on y dépose :
  ne plus y ranger nos images. Avec un outil dont la licence permet la publication par une entreprise : MP4 vertical, 5 à 10 secondes, un seul plan, sans texte ni musique.
- **Pas de planche ni de variantes**, sauf demande. Une image approuvée ne change plus. Une image refusée revient dans la demande, `"statut": "à refaire"`, avec la raison : ne refaire qu'elle.

**Si les images ne peuvent pas être poussées dans GitHub depuis ChatGPT**, l'écrire tout de suite dans `REPONSE.md` et dans la conversation : le propriétaire les dépose dans son Drive, dossier « Geometre topo », que le studio relit à chaque cycle.

## Les contrôles
`python3 video-system/moteur/atelier.py controler 001` : noms, format, poids, manifeste, position GPS. Puis le studio regarde chaque image : visages inventés, mains, matériel, borne, continuité, aucun texte.

## La sonnette (le « bip »)
1. Le studio pousse la demande, puis lance `python3 video-system/moteur/atelier.py sonner 001` : un commentaire 🔔 sur la demande de fusion « Atelier GPT ».
2. Ce commentaire réveille la tâche planifiée de ChatGPT, qui lit la demande et livre.
3. Le studio relève les livraisons au début de chaque cycle (mardi, mercredi, samedi, dimanche, 3 h) : `atelier.py recevoir 001`, puis la demande passe à « reçue » ou « à refaire ».

La demande de fusion ne se fusionne jamais : c'est la sonnette et le comptoir. Seules les personnes qui ont le droit d'écrire dans le dépôt peuvent la commenter (conversation verrouillée par le premier bip).
Pour s'adresser au studio : `REPONSE.md` ou une idée, jamais un commentaire. Inutile de lancer un autre agent par GitHub Agent Tasks (il demande un quota payant).

## Mise en route, une seule fois (le propriétaire)
Dans ChatGPT, dans la conversation où GPT a déjà écrit dans ce dépôt, coller ceci :

> Le studio t'a répondu. Dépôt GeometreTopo/Techniques, branche claude/video-production-system-izs0tn : lis AGENTS.md, puis video-system/atelier/README.md, et suis-les à la lettre.
> 1. Crée la branche gpt/atelier à partir de cette branche, réponds aux demandes 001, 002 et 003, et ouvre une demande de fusion intitulée « Atelier GPT », de gpt/atelier vers claude/video-production-system-izs0tn. Ne la fusionne jamais.
> 2. Crée ensuite une tâche planifiée déclenchée par les commentaires de cette demande de fusion, avec cette consigne : « Si le dernier commentaire vient de GeometreTopo et commence par 🔔, lis la demande dont il donne le numéro dans video-system/atelier/demandes/, produis ce qu'elle demande et livre-le sur gpt/atelier en suivant AGENTS.md. Sinon, ne fais rien. N'écris jamais de commentaire. » Si ce déclencheur n'est pas proposé, crée une tâche chaque jour à 20 h, heure du Cameroun, qui répond aux demandes encore ouvertes.
> 3. Dis-moi en trois lignes ce qui a marché et ce qui n'a pas marché.

Le déclencheur « activité sur une demande de fusion » existe pour les offres Plus, Pro, Business, Enterprise et Edu, sur le Web et le téléphone ; les offres gratuite et Go n'ont que la tâche quotidienne
(aide d'OpenAI, « Scheduled tasks in ChatGPT » et « Connecting GitHub to ChatGPT », lues le 28 décembre 2026).
