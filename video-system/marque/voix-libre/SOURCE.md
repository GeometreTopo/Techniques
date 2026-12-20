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
