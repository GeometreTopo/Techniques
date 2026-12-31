# Voix libre : référence féminine française

| | |
|---|---|
| Fichier | `reference-fr-f1.flac` (6,6 s, FLAC mono 32 kHz) |
| Origine | Référence française de la démo officielle de Chatterbox Multilingual (Resemble AI) : `multilingual_app.py`, langue `fr` |
| Adresse | https://storage.googleapis.com/chatterbox-demo-samples/mtl_prompts/fr_f1.flac |
| SHA-256 | `dbb98ac119e217b7c6c328b4ce3ba4fd691aa6c52f100cfa94b92972f1fa96a6` |
| Texte lu | « Quant à ce feu, il fallait prendre garde de ne plus le laisser éteindre et conserver toujours quelques braises sous la cendre. » |
| Voix | Féminine, hauteur médiane 187 Hz, léger bruit de fond |
| Récupérée le | 9 décembre 2026 |

Le texte, un extrait de roman, laisse penser à un livre audio libre, mais Resemble AI ne publie pas de licence propre à ce
fichier. Avant une diffusion commerciale large, le propriétaire peut préférer sa propre voix ou celle d'une personne qui a
donné son accord. Il suffit de remplacer le fichier et de mettre à jour `voix_libre.reference` dans `marque.json`
(`docs/VOIX-LIBRE.md`).

# Voix libre : référence du propriétaire (voix masculine)

| | |
|---|---|
| Fichier | `reference-proprietaire.flac` (26,7 s, FLAC mono 24 kHz, −20 LUFS) |
| Origine | Notes vocales WhatsApp du propriétaire, 14 décembre 2026, envoyées pour la vidéo 007 avec sa demande de copier sa voix (Chatterbox) |
| Contenu | Trois extraits, de la plus vive à la plus posée : notes 0006, 0009 et 0005 (« Et si tu achètes des bornes… », « Si ce contenu t'a intéressé… », « Si tu as de l'argent… »), silences de début et de fin retirés |
| SHA-256 | `f089bb12132ecf1c7448b4cbff11dcd4aaaed4bf528270ec9f1d3c5072531661` |
| Voix | Masculine, grave (hauteur médiane 90 Hz). Son compressé par WhatsApp (15 à 18 kbit/s) : un enregistrement au dictaphone, au calme, donnerait une copie plus nette |
| Réglages retenus | expressivité 0,7, cfg 0,5, graine 1 (essais du 14 décembre : plus vive qu'à 0,5, ressemblance mesurée 0,93) |

Utilisée seulement pour les vidéos où le propriétaire veut sa propre voix (`--reference marque/voix-libre/reference-proprietaire.flac`).

`reference-proprietaire-courte.flac` (modèle `proprietaire-voxcpm`, 31 décembre 2026, « essayez aussi ma voix à moi ») : deux des mêmes notes vocales, silences raccourcis,
15,2 s, FLAC mono, SHA-256 `a8d08e41b40399faa9dd31086e147d3941c80afdad35e1e4e08095ff469a49ea`. VoxCPM2 met trois fois plus de temps par phrase avec la référence de 26,7 s.
Les notes d'origine ne sont pas versionnées.

# Voix libre : référence « père âgé » (voix de synthèse)

| | |
|---|---|
| Fichier | `reference-pere-age.flac` (11,7 s, FLAC mono 24 kHz, −20 LUFS) |
| Origine | Voix **de synthèse**, créée le 20 décembre 2026 pour la vidéo 012 : le propriétaire ne voulait ni sa voix ni l'offre payante d'ElevenLabs (« Utilisez les moyens à votre disposition… pourvu que ce ne soit pas ma voix ») |
| Modèle | Parler-TTS mini multilingual v1.1 (`parler-tts/parler-tts-mini-multilingual-v1.1`, Hugging Face), licence Apache 2.0 : usage commercial permis |
| Description | « An elderly man with a low-pitched, slightly husky voice speaks calmly and slowly, with a reassuring tone. The recording is of very high quality, with the speaker's voice sounding clear and very close up. » (graine 2) |
| Texte lu | « Quand on achète un terrain, il faut prendre son temps et bien se renseigner. Je vous le dis comme un père : vérifiez les limites, les bornes et les papiers avant de payer. » |
| Choix | 6 prises (3 descriptions × 2 graines), toutes graves (94 à 117 Hz) ; celle-ci : 101 Hz, 97 % des mots compris par Whisper large-v3 ; avec Chatterbox, « Géomètre Topo » bien dit dès la première prise |
| SHA-256 | `37607ac4921157f8d79f77bb15dd86845c6c8da83d66dfbdfdaafe490a20d046` |
| Réglages retenus | expressivité 0,5, cfg 0,4, graine 1 |

La voix est décrite par un texte, sans nom de locuteur : elle n'est la copie d'aucune personne réelle. Pour une vraie voix
d'homme âgé, enregistrer une personne de l'entourage du propriétaire, avec son accord écrit (`docs/VOIX-LIBRE.md`).
Pour créer une autre voix de synthèse : `bash installer-voix-synthese.sh`, puis `moteur/voix_synthese.py`.

# Voix libre : voix de VoiceStudio (voix de synthèse, 20 décembre 2026)

Le propriétaire a demandé d'essayer VoiceStudio. Ses moteurs dont les poids sont sous licence Apache 2.0 (usage commercial
permis) ont créé quatre voix **décrites par un texte**, sans nom de locuteur : elles ne copient aucune personne réelle.
Il a écouté les extraits A à E. Sa préférée parmi les nouvelles voix est la **E** (`voxcpm-femme`), à essayer pour les
prochaines vidéos. Les commandes sont dans `docs/VOIX-LIBRE.md`, sections « VoiceStudio » et « Chatterbox et VoiceStudio ».

Descriptions :
- homme : « An elderly man in his seventies with a deep, slightly husky voice speaks French calmly and slowly, with a
  warm, reassuring, fatherly tone. Clear, close-up studio recording. »
- femme : « A woman in her thirties with a warm, clear voice speaks French at a natural pace, with a friendly, confident
  and reassuring tone, like a professional narrator. Clear, close-up studio recording. »

Texte de l'extrait : « Bonjour, nous sommes Géomètre Topo. Avant d'acheter un terrain, faites-le vérifier par un géomètre. »

Les quatre références sont en FLAC mono, à −20 LUFS. Le tableau suivant les décrit ; la ressemblance est mesurée par
l'encodeur de locuteur de Chatterbox.

| Fichier (modèle du catalogue) | Extrait | Origine | Durée | SHA-256 |
|---|---|---|---|---|
| `reference-voxcpm-femme.flac` (`voxcpm-femme`) | E | VoxCPM2 (`openbmb/VoxCPM2`), description « femme », graine 1. Suivie de 0,45 s de silence et d'une deuxième phrase dite par VoxCPM2 en copie de la première : « Nous vous accompagnons à chaque étape, du bornage de votre parcelle jusqu'à la construction de votre maison. » (graine 1, ressemblance 0,92 avec la voix E) | 12,5 s, 48 kHz | `6f9d1e0db25eb4e393a0fe19558d0d09cc60a906eb8ade21a4bad780ede3b68b` |
| `reference-qwen-homme-age-grave.flac` (`qwen-homme-age-grave`) | B | Qwen3-TTS 1.7B VoiceDesign (`Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign`), description « homme », graine 1 ; hauteur médiane 82 Hz | 7,4 s, 24 kHz | `14ddf502aa89725c4f5637e141232d95c89a3e66165fabf01db6f379575199d5` |
| `reference-qwen-homme-age.flac` (`qwen-homme-age`) | C | Qwen3-TTS VoiceDesign, description « homme », graine 2 ; 110 Hz | 7,8 s, 24 kHz | `58809a43e838fb05a4f9f1672d7abe77c0252a76aa3ada5d6ba8b81221ae47ec` |
| `reference-qwen-femme.flac` (`qwen-femme`) | D | Qwen3-TTS VoiceDesign, description « femme », graine 1 ; 280 Hz | 5,4 s, 24 kHz | `746e8b2e542143d9f0229cfd83dde35949de2c2c5f7aaea98c6b139196002081` |

| `reference-voxcpm-femme-percutante.flac` (`voxcpm-femme-percutante`) | F | VoxCPM2, description « femme percutante » ci-dessous, création en graine 2 (25 décembre 2026) ; 216 Hz, relief de 14,6 demi-tons | 11,5 s, 48 kHz | `4c1f7a37dcfe8dd9d5bef3e44e8d751de300898c3ece308f5a5d2a4c87ad8d17` |

| `reference-voxcpm-femme-vive.flac` (`voxcpm-femme-vive`) | G | VoxCPM2, description « jeune femme vive » du catalogue, création en graine 3 (31 décembre 2026) ; 213 Hz, relief de 16,7 demi-tons, la plus vivante de neuf essais | 8,4 s, 48 kHz | `1810bab6837a5200a88830ba57a4301b95c50fbda617929ec97d2cfeddaee76d` |
| `reference-voxcpm-femme-chaude.flac` (`voxcpm-femme-chaude`) | H | VoxCPM2, description « femme d'une quarantaine d'années, voix chaude » du catalogue, création en graine 1 (31 décembre 2026) ; 190 Hz, la plus basse des neuf | 9,7 s, 48 kHz | `23d167cda805b7f09fc2cfd1b083b868fa9b54710878505dfeed721eaa7a3b3f` |

- **La voix F** répond à « utilisez la voix percutante » (25 décembre 2026). Description : « A self-assured woman with a rich, slightly low and powerful voice speaks French with impact and authority, dynamic
  and striking, with crisp articulation, like a premium TV commercial. Clear, close-up studio recording. » Onze créations comparées ; celle-ci a la hauteur et le relief les plus proches de Manon
  (205 Hz, 13,8 demi-tons) sans être une copie : aucun son de Manon n'a servi. Première aussi à l'écoute de Gemini.
- L'extrait A (`voxcpm-pere-age`) n'a pas de fichier à lui : c'est `reference-pere-age.flac` dite par VoxCPM2. Sa
  ressemblance avec la référence est de 0,95, comme pour Chatterbox (0,95).
- Une voix décrite par un texte change à chaque génération. La prise retenue devient donc la référence, et chaque vidéo
  la copie, scène par scène.

# Voix libre : « Voix du Nord » (personne réelle)

| | |
|---|---|
| Fichier | `reference-voix-du-nord.flac` (8,6 s, FLAC mono 24 kHz, −20 LUFS). Dans ce dépôt public à la demande du propriétaire (« Enregistre ces voix dans le repo actuel », 23 décembre 2026), prévenu que n'importe qui peut l'y télécharger. Si la personne change d'avis : retirer le fichier, ses extraits et l'entrée du catalogue |
| Origine | Note vocale WhatsApp de 2 min 07, reçue du propriétaire le 22 décembre 2026 |
| Accord | « Il est au courant, il a enregistré l'audio exprès pour qu'on puisse en faire une synthèse vocale » (le propriétaire, 22 décembre 2026). Vaut pour les vidéos de Géomètre Topo. Ne jamais écrire son nom ici |
| Passage | 32,86 à 41,46 s : une phrase complète, presque sans saturation |
| Voix | Masculine, hauteur médiane 117 Hz |
| Réglages retenus | Qwen3-TTS (`qwen`), graine 1 : « Géomètre Topo » bien dit dès la première prise, ressemblance 0,92 (deux passages de sa note se ressemblent entre eux à 0,89 à 0,93) |
| Écarté | VoxCPM2, avec un passage coupé au milieu d'une phrase : plus ressemblant (0,955), mais « Géomètre Topo » et « Contactez » mal dits après trois prises |
