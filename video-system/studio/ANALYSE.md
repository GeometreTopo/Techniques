# Analyse de Higgsfield (étape 1, lue le 29 décembre 2026)
Sources : ses pages officielles seulement (`higgsfield.ai/…`, chemin entre parenthèses). Ce sont ses promesses : rien n'a été essayé, son offre gratuite donne 0 crédit par mois (`pricing.md`).
Prix : 19 $ (270 crédits), 59 $ (1 200), 129 $ (3 000) par mois sans engagement. Ce qu'il est : **une vitrine de modèles** (Kling, Seedance, Veo, Wan, MiniMax…) avec, par-dessus, des réglages prêts à l'emploi.
La leçon : sa force est **le mot qui suffit** (« Crash Zoom In »), plus que le modèle. C'est cela que nous copions.

## Ses fonctions et les nôtres
État : **oui** = nous l'avons ; **en partie** ; **non**. Le numéro renvoie à l'étape de la feuille de route.

| Higgsfield | Ce que cela fait | Chez nous | État |
|---|---|---|---|
| Camera Controls (`camera-controls`) | plus de 50 mouvements par leur nom, sur une image | `reel.py` : zoom et panoramique à plat ; vraie caméra 3D seulement dans nos décors dessinés | en partie : 2 à 6 |
| Image → vidéo (`ai-video`) | la scène bouge vraiment (personnes, eau, feuilles) | Cosmos 3, à montrer au propriétaire d'abord ; Wan 2.2 refusé par lui le 30 décembre | en attente : 13 |
| Cinema Studio (`cinematic-video-generator`) | genre, rythme et caméra au choix ; 1080p, 30 s d'un coup | nos plans générés : 480 × 832, 3,4 s ; étalonnage et grain dans `cinema.py` | en partie : 15 |
| Soul Cast (`soul-cast-intro`) | le même acteur dans toutes les scènes | personnages « figé » en poses fixes ; rien ne mesure la ressemblance | en partie : 14 |
| Popcorn (`storyboard-generator`) | une idée → 8 images de scènes cohérentes | storyboard écrit par Claude, images Qwen-Image une par une | en partie : 14, 18 |
| Effects, Mixed Media (`effects/`, `mixed-media-intro`) | 87 effets et 33 rendus artistiques au catalogue | 15 styles à nous (`marque/styles/`) | oui, autrement |
| Transitions (« Flying Cam », « Through Object ») | passer d'un plan à l'autre par un mouvement | fondu, pousse, volet, flash, coupe | en partie : 16 |
| Bullet Time (`apps/bullet-time-scene`) | arrêt du temps, la caméra tourne | arrêt sur image à plat ; orbite à venir | non : 4, puis 16 |
| Relight (`apps/relight`) | changer la lumière d'une photo | étalonnage des couleurs, pas de lumière déplacée | non |
| Angles (`apps/angles`) | un autre point de vue depuis une photo | rien au-delà du léger déplacement à venir | non |
| Layers (`higgsfield-layers`) | image séparée en calques modifiables | SAM 2.1 (`detourage.py`) ; le fond derrière n'est pas refait | en partie : 5 |
| Reframe (`ai-video-reframer`) | paysage → vertical, bords inventés | recadrage ; image entière sur fond flou | en partie |
| Upscale | agrandir image et vidéo | Real-ESRGAN pour les images | en partie : 15 |
| Motion Design (`ai-motion-design`) | texte et chiffres animés par du code | notre moteur (`rendu.py`, `geant.py`) | **oui** |
| Shorts Studio (`shorts-studio-intro`) | nos rushes + un texte → reel monté, titré | `medias.py`, `reel.py`, sous-titres mot à mot ; storyboard à écrire | en partie : 18 |
| Faceless Studio (`faceless-studio-intro`) | script → scènes, voix, musique, sous-titres | le cycle du calendrier, fait par Claude ; pas en une commande | en partie : 18 |
| Voix (`ai-voice-generator`) | plus de 100 voix, par ElevenLabs et d'autres | VoxCPM2, Qwen3-TTS, Chatterbox | en partie : 8 à 12 |
| Traduction (`ai-video-translator`) | doublage en 18 langues, lèvres calées | rien | non : 19, 20 (sans les lèvres) |
| Bruitages `/sfx` (`epidemic-sfx-intro`) | un son placé sur chaque choc et chaque coupe | Earshot, `orchestre.py`, placés à la main | en partie : 21 |
| Marketing Studio, URL to Video | publicités de produits, fausses vidéos de clients | contraire à « ne rien inventer » | écarté |
| Face Swap, AI Influencer, avatars parlants | visages remplacés ou inventés | contraire à nos règles d'images | écarté |

## Les manques, du plus utile au moins utile pour nos vidéos
1. **Mouvements en relief sur nos photos** (2 à 5) : servent à chaque vidéo filmée, sur le vrai terrain, sans rien inventer ni quota.
2. **Le mouvement commandé par un mot dans le storyboard** (6) : sans cela, le point 1 ne servira pas au cycle.
3. **Raccords par le mouvement** (16) : balayage et zoom à travers ; ils se calculent, sans modèle.
4. **Plans générés en série et finition** (13, 15) : Wan existe déjà ; il manque la file, le quota et la netteté.
5. **Même personnage d'un plan à l'autre** (14) : pour les histoires seulement.
6. **Bruitages calés seuls sur les coupes et les chocs** (21) : le storyboard connaît déjà leurs instants.
7. **Une commande du texte au clip** (18), puis **doublage anglais** (19, 20) pour la diaspora.
8. **Lumière déplacée** (hors feuille) : une carte de profondeur (2) en donne une version simple ; à essayer si le temps le permet.
9. **Nouvel angle, bords inventés** (hors feuille) : à éviter sur un terrain réel, où l'image inventée passerait pour une preuve.

## Ce que l'étape 4 retient de ses mouvements
- **Par le relief** : Dolly In/Out/Left/Right, Crane Up/Down, Arc Left/Right, Crash Zoom In, Dolly Zoom (vertige), Handheld, Focus Change (le regard qui se pose). Ce sont nos onze, avancée comprise.
- **Faciles ensuite** : Whip Pan, Dutch Angle, YoYo Zoom, Rapid Zoom, Tilt.
- **Hors de portée d'une seule photo** : 360 Orbit, Aerial Pullback, Through Object, Bullet Time complet. Il faut Wan, Blender ou une vraie prise de vues ; notre « orbite » restera de quelques degrés.

# Analyse d'ElevenLabs (étape 7, lue le 30 décembre 2026)
Sources : `elevenlabs.io` (`/pricing`, `/v4`, `/docs/overview/models`, `/terms-of-use`). Prix : 0 $ (10 000 crédits), 6 $ (30 000), 22 $ (121 000), 99 $ (600 000) par mois.
**L'offre gratuite est réservée à un usage non commercial** (conditions d'utilisation, relues ce jour) : rien de ce qu'elle produit ne se publie pour l'entreprise.

| ElevenLabs | Ce que cela fait | Chez nous | État |
|---|---|---|---|
| Eleven v4 | voix jouée : `[rire]`, `[chuchote]`, `[longue pause]` écrits dans le script ; plus de 90 langues | VoxCPM2, Qwen3-TTS, Chatterbox ; pas d'indications de jeu dans le script | en partie : 10 |
| Lecture longue sans couture | même ton du début à la fin, une phrase refaite sans changer de voix | phrase par phrase, prises réécoutées par Whisper | en partie : 11 |
| Dialogue à plusieurs voix | deux personnes se répondent dans un même fichier | une voix par vidéo (notre règle) | non, sans besoin |
| Voice Design, clonage | voix créée par un texte, ou copiée | VoxCPM2 et Qwen3-TTS, avec accord écrit de la personne | **oui** |
| Dictionnaire de prononciation | sigles et noms propres dits justes | corrections à la main dans chaque script | non : 9 |
| Scribe v3 | transcription | Whisper large-v3 | **oui** |
| SFX v3, Eleven Music | bruitages et musique par une phrase | Earshot, `orchestre.py` | en partie : 21 |
| Voice Isolator | voix nettoyée du vent et du bruit | rien pour ses rushes parlés | non : 11 |
| Dubbing, Lipsync | doublage, lèvres recalées sur la voix | rien | non : 20 (sans les lèvres) |

Les manques, du plus utile au moins utile : **1.** prononciation (9) ; **2.** jeu écrit dans le script (10) ; **3.** choix de la prise et mastering (11) ; **4.** nettoyage du son de ses rushes (à joindre à 11) ; **5.** anglais et doublage (19, 20).

# Astra et Google Flow : l'image ultra-réaliste (30 décembre 2026)
**« Astra » désigne deux produits sans rapport.**
- **GPT-6.3 Astra** (OpenAI, page officielle du modèle) : il écrit du texte ; image et son **en entrée seulement**. Il peut appeler un outil d'images à part ; aucune vidéo en sortie. 8 $ et 40 $ le million de jetons. Il ne donne pas d'images ultra-réalistes lui-même.
- **Astra 2** (Topaz Labs) : c'est lui, le rendu « ultra-réaliste ». Il ne crée pas la vidéo, il **agrandit et enrichit** une vidéo générée, jusqu'en 4K, en ajoutant matière et détails. 29 $ par mois pour 200 crédits ; à 10 images par crédit en 1080p (tarif de l'API),
  environ 67 s de vidéo à 30 i/s. Usage commercial permis sous 1 million de dollars de revenus. Il **invente** des détails : jamais sur une borne, un plan ou un écran d'appareil présentés comme réels.
- **Équivalent libre** : SeedVR2 3B (ByteDance, Apache 2.0, fiche Hugging Face), démonstration gratuite déjà repérée dans `docs/VIDEO-IA.md`. Essayé chez nous le jour même et refusé (« Les deux essais », plus bas).

**Google Flow** (`support.google.com/flow`, pages 16526234, 16352836, 16353544, 16353333) : le studio vidéo de Google, **ouvert au Cameroun**, sans connecteur ni API officiels : il s'emploie à la main.
- **Gratuit : 50 crédits par jour**, soit environ 16 s d'Omni Flash 1.2 (3 crédits la seconde, 720p, plans de 3 à 10 s), ou cinq plans Veo 3.1 Lite de 8 s (10 crédits le plan). **Images, sans abonnement et sans crédit : 20 par jour avec Nano Banana 3, jusqu'à 400 avec Nano Banana 2.1** (page 16729550) ; jusqu'à 14 images de référence.
- Omni Flash part d'une phrase, d'images, ou **transforme une vidéo fournie**. Agrandissement en 1080p et plans de 15 s : abonnés seulement. Filigrane invisible SynthID toujours présent ; filigrane visible réglable.
- **Non tranché** : ses pages d'aide ne disent rien de l'usage commercial de l'offre gratuite. Les conditions générales de Google (`policies.google.com/terms`, lues ce jour) disent
  qu'il ne revendique pas la propriété de ce qui est créé, et prévoient des utilisateurs professionnels ; je n'y ai pas vu d'interdiction, ni d'autorisation écrite noir sur blanc pour Flow.

## Ce que nous en faisons
| Besoin | Voie retenue, gratuite | Écarté |
|---|---|---|
| Plan réaliste depuis une photo de terrain | relief (`plan.py`, étape 3), rien d'inventé | |
| Plan généré, en série | en attente d'un modèle qui plaise au propriétaire (Wan 2.2 refusé par lui le 30 décembre), étape 13 | Higgsfield, payant |
| Netteté d'une image ou d'un plan généré | **RealPLKSR** et Real-ESRGAN (`nettete.py`, 31 décembre) | Topaz Astra 2, payant ; SeedVR2 chez nous, refusé |
| Un plan difficile, de temps en temps | Google Flow, lancé par le propriétaire, si ses conditions le permettent | |
| Voix publiable | VoxCPM2, Qwen3-TTS, étapes 8 à 12 | ElevenLabs gratuit, non commercial |

# Les meilleurs modèles comparés, et comment bâtir le nôtre (30 décembre 2026)
Demande du propriétaire : Nano Banana, Veo, Muse, Grok, Seedance ; « repérez ce qui fait de certains les meilleurs et voyez comment construire un système identique ».
Notes : Artificial Analysis, votes à l'aveugle, relevées ce jour (plus haut = préféré). Image → vidéo avec son, 45 modèles ; image depuis un texte, 87 modèles. Prix et limites : pages officielles. 100 points d'écart = préféré 64 fois sur 100 ; 300 points = 85.

| Vidéo | Note (rang) | Un plan | 10 s en 720p | Gratuit ? | Pour nous |
|---|---|---|---|---|---|
| Kling 4.5 Preview (repère) | 1246 (1) | | 2,46 $ | non | le meilleur : premier dans 16 catégories sur 20 |
| **Seedance 2.6** (ByteDance) | 1217 (2) | 4 à 30 s, 50 fichiers de référence | 2,53 $ | non : les crédits du jour ne l'ouvrent pas | premier pour les lèvres et la constance d'une image à l'autre |
| **Muse Video 2** (Meta) | 1185 (4) | 4 à 30 s, 720p, 20 images, 5 vidéos et 5 sons de référence | **0,80 $** | dans l'application Muse ; limites non publiées | trois fois moins cher que Seedance 2.6 ; API officielle depuis le 16 décembre |
| Seedance 2.0 | 1139 (10) | 4 à 15 s | | **120 crédits par jour** sur Dreamina, comptes admis | la meilleure vidéo gratuite, à la main |
| Gemini Omni Flash 1.2 (Google) | 1082 (24) | 3 à 10 s | 0,70 $ | **50 crédits par jour** dans Flow, soit 16 s | remplace Veo |
| Grok Imagine Video 1.5 | 1041 (30) | 1 à 15 s, 1080p | 1,40 $ (Lite 0,30 $) | non : dès l'abonnement à 30 $ par mois | écarté |
| Veo 3.1, Veo 3.1 Lite (Google) | 948, 933 (36, 37) | 4 à 8 s | 4 $, 0,80 $ | Lite dans Flow, 10 crédits | **dépassé** : retiré de l'API Gemini le 22 octobre, Google renvoie à Omni Flash |
| *LTX-2.5, ouvert* | 912 (42) | | chez nous ou en ligne | oui, sous 10 millions de dollars de revenus | à 36 points de Veo 3.1 |

| Image | Note (rang) ; retouche | Prix | Gratuit ? |
|---|---|---|---|
| GPT Image 2.6 (repère) | 1265 (1) ; 1214 | 0,21 $ | |
| **Nano Banana 3** (Google) | 1214 (5) ; 1189 | 0,034 $ | **20 images par jour** dans Flow, sans abonnement ; plus 400 par jour avec Nano Banana 2.1 (1169) |
| Muse Image 2 (Meta) | 1186 (9) ; 1162 | **0,01 $** | dans Meta AI et WhatsApp ; limites non publiées |
| Grok Imagine Image 2.0 | 1166 (15) ; 1118 | 0,06 $ | très limité |
| Seedream 5.5 (ByteDance) | 1134 (19) ; 1154 | 0,02 $ | crédits Dreamina |
| ***Ming-Image 0.2, ouvert, licence MIT*** | **1094** (28) | chez nous | **oui, publiable** ; premier des modèles ouverts |
| *Z-Image-Turbo, Qwen-Image : les nôtres aujourd'hui* | 935, 910 | chez nous ou en ligne | oui |

**Publier pour l'entreprise.** Muse par l'API : prévu pour un usage commercial, Cameroun absent de la liste des pays exclus (paiement à vérifier). Dreamina : son aide dit « compliant outputs are permitted for commercial use », mais ses
conditions (version États-Unis, la seule lue) interdisent un usage commercial : **non tranché** ; filigrane possible en gratuit ; Afrique ouverte en mars 2026, Cameroun non nommé. Google : voir plus haut. **Grok : ses conditions demandent son accord et une mention pour employer un résultat**, et prennent des droits très larges sur ce qu'on lui envoie : ne rien lui confier.
**MAGI-2** (1156, premier modèle ouvert) est interdit à toute entreprise, même pour un essai ; MiniMax H3 et ses dérivés, exclus de plusieurs pays (`docs/VIDEO-IA.md`).

## Ce qui rend les meilleurs meilleurs, d'après leurs propres rapports
| Le secret | Qui le dit | Pouvons-nous ? |
|---|---|---|
| 1. **Des données triées et décrites finement** : plans courts, défauts retirés, chaque action et chaque mouvement de caméra décrits | Seedance 1.0 (arXiv 2506.09113), Kling-Omni (2512.16776), Wan (2503.20314 : « billions of images and videos ») | **non** : hors de portée. On prend un modèle ouvert déjà entraîné |
| 2. **Le goût humain** : des personnes choisissent la meilleure version, le modèle apprend | Seedance (trois juges : fidélité, mouvement, beauté), Kling | en partie : pas d'entraînement, mais **un juge qui refuse et choisit** |
| 3. **La consigne réécrite** avant de générer, dans la langue du modèle | Kling (« significantly boosts »), Seedance, Wan, Ming | **oui, tout de suite** : c'est du texte |
| 4. **Deux étages** : d'abord petit (480p), puis un second modèle ajoute les détails | Seedance (480p → 1080p), Kling | **oui** en principe : un plan en 480p, puis un agrandisseur ; SeedVR2 refusé sur notre machine (essai ci-dessous) |
| 5. **Des références** : visage, lieu, objet, mouvement montrés au lieu d'être décrits | Seedance 2.6 (50), Muse (30) | en partie : première et dernière images, retouche Qwen |
| 6. **Réfléchir, regarder son résultat, corriger** | Muse Image (blog de Meta, 7 juillet 2026) : la note monte avec le temps de réflexion ; tirer plusieurs essais aide au début, puis plafonne | **oui** : c'est Claude qui regarde et corrige |
| 7. Son et image créés ensemble | Seedance 1.5 et 2.0, Muse, MAGI-2 | non, sans besoin : voix off et bruitages posés au montage |
| 8. Moins d'étapes de calcul (Kling : 150 → 10) | Kling, Seedance | déjà dans nos versions rapides (4 à 12 étapes) |

**La leçon** : les cinq premiers du classement vidéo sont tous sortis en décembre 2026, et Veo 3.1, version de janvier, est 36e. Un modèle vieillit en un an. **On construit la chaîne, et on y change le moteur.**

## Notre système : six ateliers en ligne
| Atelier | Ce qu'il fait | Outil | État |
|---|---|---|---|
| 1. La consigne | une phrase → une fiche complète : sujet, action, décor, caméra, lumière, matières, nos règles (borne, terre rouge, aucun texte) | `consigne.py` : éléments nommés, manques complétés ; Claude écrit la scène | outil fait ; prouvé sur une scène ; 13 a |
| 2. L'image clé | la fiche → une image nette ; même personnage par retouche | Ming-Image 0.2, Qwen-Image-Edit 2511 ; Nano Banana 3 à la main dans Flow | outil prêt (`image.py`), qualité à finir : 13 b |
| 3. Le juge | regarde, note sur 20, dit quoi corriger ; trois reprises au plus | `juge.py` (Gemini gratuit, à l'aveugle), puis Claude avec `atelier/FIDELITE.md` | outil fait, éprouvé sur quatre images ; 14 |
| 4. Le mouvement | photo réelle → relief, onze mouvements ; scène générée → en attente d'un modèle (Wan 2.2 refusé par le propriétaire) | `plan.py`, `mouvements.json` | fait : 3 et 4 ; 13 en attente |
| 5. La finition | 480p → 1080p, 30 images par seconde, grain | `nettete.py`, puis `cinema.py` | fait : 15 |
| 6. Le son et le montage | voix, bruitages, sous-titres | `film.py` ; étapes 8 à 12 pour la voix | assemble ; la voix en cours |

**Ce que nous n'aurons pas** : la qualité de Kling 4.5 ou de Seedance 2.6 sur une scène de foule, d'eau ou de visage qui parle. **Ce que nous aurons** : des plans de terrain vrais, animés sans rien inventer, et des scènes illustrées correctes, sans abonnement, publiables.

## Les deux essais du 30 décembre, sur notre machine (4 processeurs, 15 Go, sans carte graphique)
| Essai | Résultat | Décision |
|---|---|---|
| **Ming-Image 0.2** (`essais/13a-consigne.jpg`) : même graine, quatre tours de la chaîne consigne, image, juge | phrase courte 5 sur 20 ; consigne tirée de `atelier/FIDELITE.md` **14** ; corrigée : refusée (un second récepteur sur la casquette) ; reprise et retouchée **17** (notes du studio, non aveugles ; il faut 19 pour publier) ; 22 à 28 min par image de 576 × 1024 ; 7,3 Go de mémoire au plus | **retenu** : la consigne compte plus que le modèle (13 a, 13 b) |
| **SeedVR2 3B** allégé (`essais/15-seedvr2.jpg`) : deux images réduites à 480 × 832, agrandies deux fois, comparées à l'original | plus loin du vrai qu'un simple agrandissement (18 contre 27 dB sur la borne, 27 contre 41 sur l'image générée) ; repeint la terre et le béton, change les couleurs ; **20 min par image**, soit 18 h pour un plan de 3,4 s | **refusé chez nous**, et jamais sur une photo réelle ; la version complète, en ligne, reste à juger sur une scène générée |

**Leçons pour écrire une consigne** (à reprendre dans `consigne.py`) :
- donner la taille en la comparant à ce qui est déjà dans l'image (« lower than his ankle boots »), avec la mesure ;
- ne jamais situer un objet par rapport à un autre qu'il ne touche pas : « just above his cap » a posé un second récepteur sur la casquette ;
- dire la position dans l'espace : sans « lying horizontally », le disque s'est dressé comme un panneau ;
- compter les objets (« one single ») ; ne nommer que ce que l'on veut voir ;
- quand un seul détail est faux, **retoucher** à partir d'un autre essai (une minute) au lieu de redessiner (26 min).
