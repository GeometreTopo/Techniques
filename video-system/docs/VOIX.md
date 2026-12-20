# Voix off

Voix standard : **ElevenLabs « Rose »** (voice_id `J98ihvzfUhntVxCl0jCF`), réglages dans `marque/marque.json`.

Fournisseurs possibles : ElevenLabs (par défaut), HeyGen, Speko… Peu importe l'outil : le moteur accepte
tout MP3/WAV. Une seule voix par vidéo, la même d'une vidéo à l'autre.

## Licence ElevenLabs (vérifiée le 19 décembre 2026)
- **Offre gratuite** : aucun usage commercial, et la Page d'une entreprise en est un. Même pour un usage non commercial,
  il faut citer « elevenlabs.io » dans le titre. Ce qui est généré hors abonnement payant, avant ou après, garde ces
  limites : s'abonner plus tard ne régularise pas une ancienne prise.
- **Offre payante** (Starter et au-dessus) : licence commerciale pour tout ce qui est généré pendant l'abonnement, sans
  limite de durée, même après résiliation.
- Source : elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform.
- Les voix des 002 à 005 ont été générées avec l'offre gratuite. Le 20 décembre 2026, le propriétaire a décidé de laisser
  la 003 et la 005 telles quelles, aux dates prévues.
- Avant toute génération destinée à une vidéo publiée, vérifier l'offre avec `account_get_usage` : le champ `tier` doit
  valoir autre chose que `free`. Sinon, ne rien générer : signaler le problème, ou utiliser Chatterbox avec une voix
  autorisée (`VOIX-LIBRE.md`).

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
