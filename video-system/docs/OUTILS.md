# Connecteurs disponibles et outils du dépôt : comparaison

État vérifié en direct le 24 décembre 2026, à la demande du propriétaire (« faites également une comparaison des outils disponibles, connecteurs et ceux installés
dans le dépôt »). À refaire quand un connecteur est ajouté ou qu'une offre change.

## Par fonction
| Fonction | Connecteurs | Installé dans le dépôt | Ce qui sert chaque jour, et pourquoi |
|---|---|---|---|
| **Voix** | **Fish Audio** (Manon : la plus naturelle, 1 crédit par octet) et **ElevenLabs** (Rose, Tony). Offres gratuites : **usage personnel seulement**, aucune vidéo d'entreprise | **VoxCPM2** (voix E), **Chatterbox** (grand-père), **Qwen3-TTS** (Voix du Nord) : gratuits, publiables, environ 30 s de calcul par phrase, contrôlés mot à mot | **Dépôt, voix E.** Manon dès que l'offre Fish Plus est prise (15 $ par mois) |
| **Personnages, dessins** | **Canva** (par Composio) : une planche de 8 poses en 1 min, même dessin d'une planche à l'autre, usage commercial permis. **Quota gratuit** : refusé après 6 planches le 24 décembre | **Qwen-Image** : 8 à 14 min par image, sans compte ni quota ; `--style fige` pour une planche de personnages | **Canva** pour les personnages ; Qwen-Image pour les décors, ou si Canva refuse |
| **Vidéo générée par IA** | **Kling** (dans Fish Audio) : refusé sans l'offre Plus. **Higgsfield** : payant, connexion inachevée | `video_ia.py` (NVIDIA Cosmos, LTX) : gratuit, mais il faut un compte Hugging Face, gratuit lui aussi | Aucun pour l'instant : notre moteur anime tout |
| **Mise en scène, montage** | Canva sait monter, mais pas suivre une voix mot à mot | **Notre moteur** : 16 styles (`marque/styles/`), 3D, Blender, lettres géantes, personnages figés | **Dépôt** : aucun connecteur ne le remplace |
| **Titres, schémas, écrans animés** (28 décembre) | — | **Hyperframes** (`studio-hf`, `docs/PLUGINS.md`) : une page HTML devient une vidéo, sur notre machine | Notre moteur ; Hyperframes quand un schéma s'écrit mieux en page Web |
| **Images fidèles d'un personnage** (28 décembre) | **GPT** (l'atelier) | **Qwen-Image-Edit 2511** : gratuit, 27 min par image, même homme gardé d'une scène à l'autre ; FLUX.2 klein 4B refusé | **GPT** quand il livre, **Qwen** sinon ; comparaison et votes du public dans `docs/IMAGES-IA.md` |
| **Musique, bruitages** | Fish Audio (bruitages, crédits) ; ElevenLabs (connecteur restreint, sans musique) | `orchestre.py` et **Earshot** (922 sons) : originaux, gratuits, sans droits à payer | **Dépôt** |
| **Contrôle de la voix** | Fish : 500 à 3 000 crédits par minute | **Whisper large-v3** : gratuit | **Dépôt** |
| **Images de terrain** | **Google Drive** du propriétaire (par Composio) : 3 vidéos et 86 photos au 24 décembre | `medias.py` : recadrage 9:16, position GPS retirée, visages écartés | **Les deux** : le Drive est relu à chaque cycle (`references/banque-images.md`) |
| **Agrandir, découper** | Canva (fond retiré) | Real-ESRGAN, SAM 2.1, `fige.py` | **Dépôt** : contour blanc et poses à la même échelle |
| **Recherche** | Composio (chaque recherche est payante) | Recherche et lecture du Web de Claude (comprises) ; Agent Reach (lecture seule ; YouTube refuse souvent) | **Recherche de Claude**, et les textes officiels téléchargés à leur source |
| **Publier** | **Buffer** : Instagram et TikTok (offre gratuite : 3 comptes, 10 publications programmées par compte). Composio : TikTok en privé seulement | `publier.py` : Facebook chez Meta, secours Instagram | **Les deux** : `publier.py` pour Facebook, Buffer pour Instagram et TikTok |
| **Statistiques** | Buffer (totaux) ; Composio (vues et J'aime TikTok) | `statistiques.py` : durée regardée et courbe d'abandon, chez Meta | **Dépôt** pour Facebook et Instagram, Composio pour TikTok |
| **Travail programmé** | Tâches planifiées de Claude | — | **Une tâche chaque nuit à 3 h** (`docs/CYCLE-QUOTIDIEN.md`) |

## État de chaque connecteur
| Connecteur | État le 24 décembre 2026 |
|---|---|
| Buffer | relié, offre gratuite |
| Fish Audio | relié, offre gratuite, 5 181 crédits |
| ElevenLabs | relié, offre gratuite, 8 940 crédits utilisés sur 10 000 (retour à zéro le 9 janvier) |
| Composio | relié ; dedans : Canva, TikTok, TikTok Ads (aucun compte publicitaire), Facebook, **Google Drive (lu depuis le 24 décembre)**, Google Photos, Notion, GitHub |
| Meta (Facebook, Instagram) | jeton de la Page dans l'environnement : publier et lire les statistiques |
| Hugging Face | relié le 24 décembre (compte gratuit, 5 min de calcul par jour), mais ce connecteur ne fait que lire le site. Pour générer : **connecteur personnalisé à ajouter par le propriétaire** (`docs/VIDEO-IA.md`) |
| Google AI Studio (Gemini) | **clé enregistrée dans les secrets réseau, mais sous l'en-tête `Authorization`** : le texte passe, les voix sont refusées (401) tant que le propriétaire n'a pas mis `x-goog-api-key`, sans préfixe, depuis un navigateur (`docs/VOIX.md`). Offre gratuite, lue le 24 décembre : **voix** (`gemini-3.8-flash-tts` et `-lite`, 30 voix, français compris) et texte ; ni images (Nano Banana), ni vidéo (Veo), ni musique (Lyria). Usage professionnel permis, Google ne revendique pas le résultat, le Cameroun est servi. Contrepartie : Google lit et réemploie ce qu'on lui envoie, donc **jamais de client, de plan ni de document** |
| Antigravity CLI et Gemini CLI, de Google (demandés le 25 décembre) | **installés** (`installer-plugins.sh`, versions 1.6.4 et 0.74.1) et essayés : ils démarrent, mais Google refuse la clé (401) tant que l'en-tête du secret réseau n'est pas `x-goog-api-key`. Ce sont des assistants de code, comme Claude Code : rien de lu ne dit qu'ils font des images, des vidéos ou des voix. Une clé Gemini suffit ([page officielle](https://antigravity.google/docs/install/)). Par prudence, **jamais avec le compte Google du propriétaire** : les règles de décembre laissent un autre assistant appeler ce programme mais interdisent de réemployer sa connexion ([InfoWorld](https://infoworld.com/article/4255695/google-limits-antigravity-bans-to-the-coding-tool-spells-out-banned-agent-setups.html)) |
| Anijam (demandé le 25 décembre) | **aucun branchement possible** : c'est un site à utiliser à la main, sans API ni connecteur trouvés le 25 décembre. Offre gratuite : filigrane, et usage commercial interdit ([conditions](https://www.anijam.ai/terms)), donc rien pour la Page ; le premier prix est de 16 $ par mois ([tarifs](https://www.anijam.ai/pricing)) |
| GPT-6.3 Astra d'OpenAI (demandé deux fois le 25 décembre) | **non relié** : il comprend la vidéo et le son mais [n'en fabrique pas](https://www.anijam.ai/blog/gpt-6-3-astra-review/), et il est [payant](https://www.androidheadlines.com/2026/12/openai-gpt-6-3-astra-persistent-mode-features.html) (abonnement ChatGPT, sauf les offres Free et Go ; ou 8 $ et 40 $ le million de jetons, en entrée et en sortie). Les sites tiers qui le promettent gratuit ne sont pas d'OpenAI : ne rien leur envoyer |
| Adspirer (demandé le 28 décembre) | relié, offre gratuite : 15 appels par mois (5 employés, retour à zéro le 27 janvier). Sert aux **volumes de recherche de Google** (`google_ads_read`, `research_keywords`) ; jamais aux annonces |
| Opus Growth (demandé le 28 décembre) | relié à Meta Ads seulement. Sert à l'**audit d'une page** (`seo_read`, `seo_audit`) ; Search Console et la fiche Google attendent que le propriétaire les relie (`get_connection_status` donne les liens) ; jamais aux annonces |
| Higgsfield, Google Drive (direct) | connexion commencée, jamais finie |
| Gmail, Google Agenda | non reliés, inutiles ici |

## Ce que la comparaison montre
- **Le dépôt fait presque tout, gratuitement et sans quota.** Les connecteurs servent là où il ne peut rien : dessiner vite des personnages (Canva), publier (Buffer, Meta).
- **Doublons** : ElevenLabs et Fish Audio (un seul suffit : Fish) ; Kling et Higgsfield ; Google Drive relié par Composio et commencé en direct. Rien à payer ni à finir de ce côté.
- **Trois manques**, par ordre d'intérêt :
  1. **des images de terrain fraîches** : c'est ce que le public regarde le plus (5 000 à 10 000 vues) et aucun outil ne les invente ; son Drive en fournit, il suffit qu'il y dépose ses
     vidéos ;
  2. une voix comme Manon avec le droit de publier : Fish Plus (payant), ou les voix gratuites de Google AI Studio, à écouter dès que l'en-tête de la clé est changé ;
  3. de la vidéo générée gratuite (compte Hugging Face ; MiniMax H3 : règles et alerte dans `docs/VIDEO-IA.md`).
- Personne n'écoute à l'oreille : la voix et le mixage sont contrôlés par transcription et par mesure.
