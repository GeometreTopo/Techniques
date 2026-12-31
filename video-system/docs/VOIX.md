# Voix off

Voix standard : **ElevenLabs « Rose »** (voice_id `J98ihvzfUhntVxCl0jCF`), réglages dans `marque/marque.json`.

Fournisseurs possibles : ElevenLabs (par défaut), HeyGen, Speko… Peu importe l'outil : le moteur accepte
tout MP3/WAV. Une seule voix par vidéo ; d'une vidéo à l'autre, elle change (sa répartition du 31 décembre 2026 : `VOIX-LIBRE.md`).

## Licence ElevenLabs (vérifiée le 19 décembre 2026)
- **Offre gratuite** : aucun usage commercial, et la Page d'une entreprise en est un. Même pour un usage non commercial,
  il faut citer « elevenlabs.io » dans le titre. Ce qui est généré hors abonnement payant, avant ou après, garde ces
  limites : s'abonner plus tard ne régularise pas une ancienne prise.
- **Offre payante** (Starter et au-dessus) : licence commerciale pour tout ce qui est généré pendant l'abonnement, sans
  limite de durée, même après résiliation. **Prix lus le 31 décembre 2026** (elevenlabs.io/pricing) : Starter, 1 $ le premier mois jusqu'au 12 janvier 2027, puis 6 $ ; 30 000 crédits par mois ;
  carte bancaire, Apple Pay ou Google Pay. Une vidéo de 45 s coûte environ 835 crédits : les 25 vidéos de Rose jusqu'au 30 mars tiennent dans un seul mois. Lui seul peut la prendre.
- Source : elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform.
- Les voix des 002 à 005 ont été générées avec l'offre gratuite. Le 20 décembre 2026, le propriétaire a décidé de laisser
  la 003 et la 005 telles quelles, aux dates prévues.
- Avant toute génération destinée à une vidéo publiée, vérifier l'offre avec `account_get_usage` : le champ `tier` doit
  valoir autre chose que `free`. Sinon, ne rien générer : signaler le problème, ou utiliser Chatterbox avec une voix
  autorisée (`VOIX-LIBRE.md`).

## MiniMax (voix) et Hailuo (vidéo) : licences vérifiées le 20 décembre 2026
Le propriétaire avait entendu dire que ces services étaient gratuits. Leur offre gratuite est réservée à l'usage personnel :
- **MiniMax Audio** (minimax.io/audio) : 10 000 crédits offerts par mois, soit environ 12 min de voix HD. La FAQ des
  offres dit : « Commercial rights are only available for paid users. Free plans are personal use only. » et « For
  commercial use (such as monetized content or business purposes), please subscribe to our starter plan and above. »
  Les conditions générales disent « personal, non-commercial use only ». Offre Starter : 5 $ par mois, 100 000 crédits,
  licence commerciale (minimax.io/audio/doc/paid-service-terms.html).
- **Hailuo** (hailuoai.video) : des crédits de bienvenue valables 3 jours. Les vidéos téléchargées portent un filigrane,
  et les conditions disent « personal, non-commercial use only ». Il est interdit de retirer, masquer ou modifier le
  filigrane. Pour des vidéos sans filigrane, avec usage commercial : offre Standard, 14,99 $ par mois
  (hailuoai.video/doc/payment-policy.html et terms-of-service.html). Il faut signaler un contenu généré par IA quand
  c'est nécessaire pour ne tromper personne.
- **API MiniMax** (platform.minimax.io) : payée à l'usage, sans crédit d'essai. Ses conditions, en vigueur depuis le
  20 décembre 2026, disent « you retain your ownership rights in Client input and generated content » et ne limitent pas
  l'usage au cadre personnel.
  - Voix : 100 $ (HD) ou 60 $ (Turbo) le million de caractères, soit environ 0,03 $ pour une vidéo de 25 s. Le français est
    pris en charge (`language_boost`).
  - Vidéo : MiniMax-Hailuo-2.3 coûte 0,28 $ le plan de 6 s en 768p et 0,49 $ en 1080p. MiniMax-H3 coûte 0,08 $ la seconde
    en 768p et accepte le format 9:16.
  - Une seule clé sert pour les deux, envoyée dans l'en-tête `Authorization: Bearer` (hôte `api.minimax.io`).
- **Règle** : aucune voix MiniMax ni aucun plan Hailuo de l'offre gratuite dans une vidéo à publier.
- **Décision du propriétaire (20 décembre 2026)** : « Si c'est payant laissez tomber ». MiniMax et Hailuo sont abandonnés.

## Méthode recommandée : connecteur ElevenLabs (une seule voix off complète)

1. `python3 moteur/voix.py script projets/<p>` → texte ; Claude génère la voix complète avec le connecteur
   (voix « Rose », modèle `eleven_v4`, une balise `[pause]` entre les scènes), estimation du coût d'abord.
2. Transcription horodatée de la prise retenue (Scribe, gratuite) → `audio/voix-complete.mots.json`.
3. `python3 moteur/voix.py aligner projets/<p> audio/voix-complete.mp3 audio/voix-complete.mots.json`
   → coupe au milieu des vrais silences entre les phrases + `sceneNN.json` : sous-titres et apparitions
   d'éléments calés sur les mots réellement prononcés.
4. Les MP3 sont versionnés dans le dépôt (ils coûtent des crédits) : on ne régénère jamais une voix existante.

Astuce de mise en scène : un élément déclenché sur le **dernier** mot d'une phrase reste trop peu à l'écran ;
le déclencher sur un mot plus tôt, ou ajouter `"pause": 0.5` à la scène.

## Autres façons de fournir la voix

1. **Clé API ElevenLabs** (recommandé) : `ELEVENLABS_API_KEY=… python3 moteur/voix.py generer projets/<p>`.
   Un MP3 + un horodatage mot à mot par scène → sous-titres exactement calés.
   Un MP3 déjà présent n'est jamais régénéré (économie de crédits).
2. **Un MP3 par scène** : `audio/scene01.mp3`, `audio/scene02.mp3`… dans l'ordre du `script-voix.txt`.
3. **Un seul MP3** pour tout le texte : `python3 moteur/voix.py decouper projets/<p> voix.mp3`
   (coupe aux plus longues pauses : laisser une vraie pause entre les phrases).
4. **Voix libre Chatterbox** (gratuite, calculée dans le conteneur, contrôlée par transcription) : voir `VOIX-LIBRE.md`.
   Secours seulement : Rose reste la voix de marque tant que le propriétaire n'en décide pas autrement.

Sans voix, le moteur produit une maquette animée (musique seule, durées estimées) : utile pour valider
le visuel avant de dépenser des crédits.

## Google AI Studio (Gemini 3.8 TTS) : voix gratuites à essayer
Demandé par le propriétaire le 24 décembre 2026 ; pages officielles lues le même jour (aistudio.google.com/docs : pricing, terms, speech-generation).
- **Offre gratuite** : `gemini-3.8-flash-tts` et `gemini-3.8-flash-lite-tts` sont « Free of charge ». Usage « for professional or business purposes », Google « won't claim ownership over that content » ;
  aucune interdiction de publier trouvée, contrairement à ElevenLabs et à Fish en gratuit. Nombre d'appels par jour non publié : le lire dans AI Studio.
- **Contrepartie** : Google garde et fait relire ce qu'on envoie en gratuit. N'envoyer que le texte d'une vidéo destinée au public : jamais de client, de plan ni de document.
- **Clé** : créée par le propriétaire sur aistudio.google.com/apikey, jamais dans la conversation. Le formulaire sécurisé (`request_credential`) refuse l'en-tête `x-goog-api-key` (essai du 24 décembre), et Google refuse la clé en `Authorization: Bearer` pour les voix :
  il l'ajoute donc lui-même sur claude.ai, dans un navigateur, réglages de l'environnement, « Secrets réseau » : hôte `generativelanguage.googleapis.com`, en-tête `x-goog-api-key`, sans préfixe. Elle sert environ une minute après. L'application du téléphone ne sait pas enregistrer cet en-tête (25 décembre). Essayé le même jour sans rien changer : le chemin compatible OpenAI
  (`/v1beta/openai/chat/completions`, `modalities: ["audio"]`) accepte la clé et les voix, mais ne sait pas renvoyer le son (« Unhandled generated data mime type ») : l'en-tête reste nécessaire.
  **État au 24 décembre, 22 h 30** : la clé est enregistrée par le formulaire, donc en `Authorization: Bearer`. Elle marche sur l'adresse compatible (`/v1beta/openai/chat/completions`) : lire des images, écrire, transcrire
  (`projets/020-…/juge.py`, second avis sur la fidélité d'une image). Les voix, elles, ne sortent pas par cette adresse (« Unhandled generated data mime type ») : il faut changer l'en-tête dans ses réglages.
- **Voix** : 30 voix de studio, et des centaines d'autres à filtrer : `GET /v1beta/voices` (langue `fr-FR`, genre, hauteur, contexte). Une voix peut aussi se décrire par un texte (« voice design »).
- **Appel** : `POST /v1beta/interactions`, `{"model": "gemini-3.8-flash-tts", "input": [{"type": "user_input", "content": [{"type": "text", "text": "…", "annotations": [{"type": "speech_metadata",
  "style": "…"}]}]}], "response_format": {"type": "audio"}, "generation_config": {"speech_config": [{"voice": "…"}]}}` ; le WAV est en base64 dans `steps[].content[].data`.
- **Premier essai à faire** : le texte de la 018 avec quatre voix de femme en français, envoyées au propriétaire à côté de la voix E. Le contrôle reste le même (`controle_voix.py`), et l'alignement mot à mot
  passe par Whisper (`voix_libre.py` : une phrase par fichier).
