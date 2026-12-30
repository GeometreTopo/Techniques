# Analyse de Higgsfield (étape 1, lue le 29 décembre 2026)
Sources : ses pages officielles seulement (`higgsfield.ai/…`, chemin entre parenthèses). Ce sont ses promesses : rien n'a été essayé, son offre gratuite donne 0 crédit par mois (`pricing.md`).
Prix : 19 $ (270 crédits), 59 $ (1 200), 129 $ (3 000) par mois sans engagement. Ce qu'il est : **une vitrine de modèles** (Kling, Seedance, Veo, Wan, MiniMax…) avec, par-dessus, des réglages prêts à l'emploi.
La leçon : sa force est **le mot qui suffit** (« Crash Zoom In »), plus que le modèle. C'est cela que nous copions.

## Ses fonctions et les nôtres
État : **oui** = nous l'avons ; **en partie** ; **non**. Le numéro renvoie à l'étape de la feuille de route.

| Higgsfield | Ce que cela fait | Chez nous | État |
|---|---|---|---|
| Camera Controls (`camera-controls`) | plus de 50 mouvements par leur nom, sur une image | `reel.py` : zoom et panoramique à plat ; vraie caméra 3D seulement dans nos décors dessinés | en partie : 2 à 6 |
| Image → vidéo (`ai-video`) | la scène bouge vraiment (personnes, eau, feuilles) | Wan 2.2, Cosmos 3, un plan à la fois | en partie : 13 |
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
- **Équivalent libre à essayer** : SeedVR2 3B (ByteDance, Apache 2.0, fiche Hugging Face), démonstration gratuite déjà repérée dans `docs/VIDEO-IA.md`. Pas encore essayé : c'est l'étape 15.

**Google Flow** (`support.google.com/flow`, pages 16526234, 16352836, 16353544, 16353333) : le studio vidéo de Google, **ouvert au Cameroun**, sans connecteur ni API officiels : il s'emploie à la main.
- **Gratuit : 50 crédits par jour**, soit environ 16 s d'Omni Flash 1.2 (3 crédits la seconde, 720p, plans de 3 à 10 s), ou cinq plans Veo 3.1 Lite de 8 s (10 crédits le plan). Images : Nano Banana 3, jusqu'à 14 images de référence.
- Omni Flash part d'une phrase, d'images, ou **transforme une vidéo fournie**. Agrandissement en 1080p et plans de 15 s : abonnés seulement. Filigrane invisible SynthID toujours présent ; filigrane visible réglable.
- **Non tranché** : ses pages d'aide ne disent rien de l'usage commercial de l'offre gratuite. Les conditions générales de Google (`policies.google.com/terms`, lues ce jour) disent
  qu'il ne revendique pas la propriété de ce qui est créé, et prévoient des utilisateurs professionnels ; je n'y ai pas vu d'interdiction, ni d'autorisation écrite noir sur blanc pour Flow.

## Ce que nous en faisons
| Besoin | Voie retenue, gratuite | Écarté |
|---|---|---|
| Plan réaliste depuis une photo de terrain | relief (`plan.py`, étape 3), rien d'inventé | |
| Plan généré, en série | Wan 2.2 (Apache 2.0), étape 13 | Higgsfield, payant |
| Netteté d'un plan généré | SeedVR2, étape 15 | Topaz Astra 2, payant |
| Un plan difficile, de temps en temps | Google Flow, lancé par le propriétaire, si ses conditions le permettent | |
| Voix publiable | VoxCPM2, Qwen3-TTS, étapes 8 à 12 | ElevenLabs gratuit, non commercial |
