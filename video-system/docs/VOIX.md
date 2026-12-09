# Voix off

Voix standard : **ElevenLabs « Rose »** (voice_id `J98ihvzfUhntVxCl0jCF`), réglages dans `marque/marque.json`.

Fournisseurs possibles : ElevenLabs (par défaut), HeyGen, Speko… Peu importe l'outil : le moteur accepte
tout MP3/WAV. Une seule voix par vidéo, la même d'une vidéo à l'autre.

Trois façons de fournir la voix — au choix :

1. **Clé API ElevenLabs** (recommandé) : `ELEVENLABS_API_KEY=… python3 moteur/voix.py generer projets/<p>`.
   Un MP3 + un horodatage mot à mot par scène → sous-titres exactement calés.
   Un MP3 déjà présent n'est jamais régénéré (économie de crédits).
2. **Un MP3 par scène** : `audio/scene01.mp3`, `audio/scene02.mp3`… dans l'ordre du `script-voix.txt`.
3. **Un seul MP3** pour tout le texte : `python3 moteur/voix.py decouper projets/<p> voix.mp3`
   (coupe aux plus longues pauses : laisser une vraie pause entre les phrases).

Sans voix, le moteur produit une maquette animée (musique seule, durées estimées) : utile pour valider
le visuel avant de dépenser des crédits.
