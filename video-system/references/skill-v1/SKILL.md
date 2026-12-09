---
name: video-motion-geometre-topo
description: Produit une vidéo motion design verticale (9:16, voix off féminine française, sous-titres, miniature avec logo) pour GÉOMÈTRE TOPO, géomètre-topographe à Yaoundé. À utiliser dès que l'on demande une vidéo, un motion, un reel, une animation, une miniature ou une couverture pour Géomètre Topo (titre foncier, bornage, morcellement, terrain, litige, diaspora, BTP), même si la demande est courte ou ne cite pas le mot « skill ».
---

# Vidéo motion design GÉOMÈTRE TOPO

Ce skill reproduit la gamme de vidéos déjà validée par le propriétaire : vertical 1080x1920, 30 i/s, fond bleu nuit avec grille ou courbes de niveau topographiques, accent jaune, voix off féminine française, sous-titres mot par mot, couverture accrocheuse avec logo. Il fonctionne dans un compte vierge : tout ce qu'il faut est dans ce dossier.

## Règle d'or : livrer directement
Le propriétaire veut la vidéo finie, pas un catalogue d'options ni de longues étapes. Décide, produis, livre : `video.mp4`, `cover.jpg`, `cover.png`, et le script de voix. Si une première version lui plaît, ne change que ce qu'il demande : une refonte complète a déjà été jugée « moins bien » que la version d'origine.

## Identité (ne pas inventer)
- Marque : **Géomètre Topo** (jamais « Wilev »). Voix institutionnelle (« nous »), vouvoiement. Éviter le mot « conforme ». Ne jamais inventer de client, de montant ni de cas ; montants en FCFA.
- Contact : WhatsApp/appel +237 697 813 446 (à conserver tel quel tant qu'il n'a pas confirmé un autre numéro). Site : https://geometre-topo.vercel.app/
- Logo : fichier officiel du propriétaire (`logo-geometre-topo.pdf`). Le convertir en PNG transparent (`pdftoppm -png -r 200` puis détourage si fond blanc) et le placer dans le dossier du storyboard. Si le logo manque, le demander une seule fois ; ne jamais en dessiner un de remplacement. Vérifier l'orthographe sur le logo (« Géomètre » avec accent) et le signaler s'il en manque.
- Cibles : acheteurs de terrain prudents ; familles/héritiers en litige ; diaspora ; BTP et institutions. Tunnel Facebook → WhatsApp.
- Sans visage au départ.

## Déroulé (à suivre dans l'ordre)
1. **Lire les deux catalogues du propriétaire** s'ils sont accessibles (fichiers du projet : `effets-motion-design-10000.md` et `1000-idees-mise-en-scene-motion-design.md`). Ils sont longs : chercher par mots-clés (project_search) plutôt que tout lire. Choisir 1 effet signature récurrent + 2 ou 3 effets de soutien et 2 ou 3 idées de mise en scène qui servent le sujet ; ne pas tout appliquer. Sans accès, utiliser `references/effets-et-scenes.md`.
2. **Écrire le script de voix** (voir `references/charte-voix-et-script.md`) : une phrase-bloc par scène, 25 à 45 s au total pour un post, jusqu'à 2 min 40 pour un sujet pédagogique. Nombres en chiffres.
3. **Voix off** : voir la section ci-dessous. Ne jamais relancer une génération payante.
4. **Illustrations** : donner au propriétaire de courts prompts d'images (un par scène qui en a besoin, style illustration dessinée aux tons clairs, sans texte dans l'image) qu'il génère lui-même ; il renvoie une planche ou des images. Les scènes sans image utilisent texte, chiffre clé ou fond animé : variété visuelle, aucune répétition de mise en page deux scènes de suite.
5. **Storyboard JSON** : écrire `storyboard.json` (schéma dans `references/storyboard-schema.md`), une scène par phrase parlée, chaque phrase visible en sous-titre et illustrée.
6. **Rendu** : `python3 scripts/render_video.py storyboard.json sortie/` (installer au besoin `pip install --break-system-packages skia-python numpy pillow` ; ffmpeg requis ; polices Inter dans `/usr/share/fonts/opentype/inter/`). Environ 3 min de rendu pour 2 min de vidéo.
7. **Vérifier avant de livrer** : extraire 5 à 6 images (`ffmpeg -ss T -i video.mp4 -frames:v 1`), les regarder (texte coupé, chevauchements, logo net), contrôler durée, présence de la piste audio et niveau (-16 LUFS). Écouter n'est pas possible : le dire honnêtement (sous-titres calés par estimation, pas par horodatage mot à mot).
8. **Livrer** : `video.mp4`, `cover.jpg` (et PNG), un rapport de 3 lignes (ce qui a été fait, fichiers, limite connue). Toujours une couverture : visuel accrocheur (accroche en capitales, élément fort comme un certificat ou un tampon, logo), visible à l'accueil de la vidéo ; elle est aussi insérée 0,3 s en première image si le propriétaire la veut.

## Voix off standard
Voix féminine française neuronale, identique d'une vidéo à l'autre. Ordre de préférence :
1. ElevenLabs, voix « Rose » (voice_id `J98ihvzfUhntVxCl0jCF`, modèle `eleven_v4`). Si un outil ElevenLabs est connecté, générer avec ce voice_id, en une seule fois ; sinon donner le script découpé et attendre les MP3 envoyés par le propriétaire (l'environnement ne peut pas les télécharger).
2. HeyGen « Solange » ou Speko quand il fournit l'audio ou le demande explicitement.
3. Jamais edge-tts Denise (bloqué) ni voix robotique. Les crédits sont limités : aucune régénération pour « tester ».
Un MP3 par scène, envoyés dans l'ordre ; le moteur retire le silence de tête, mesure chaque durée et cale la scène dessus. Pour un meilleur calage des sous-titres, demander les horodatages mot à mot.

## Style visuel
- Fond `#0D1B4B` (bleu nuit), grille topographique ou courbes de niveau en filigrane, accent jaune `#F2B705`, texte blanc ; ombre légère sur le texte ; tout est lisible en plein soleil sur téléphone.
- Cadre/fenêtre d'interface uniquement quand il sert (capture, document) ; pas de cadre pour comparer deux documents.
- Transitions entre scènes variées (`fade`, `push`, `wipe`) ; entrées de texte en cascade, `pop` pour l'impact ; Ken Burns doux sur les illustrations.
- Musique de fond discrète, ducking sous la voix, normalisation -16 LUFS / -1,5 dBTP, AAC 192 kbit/s 48 kHz.

## Pièges connus
- Mots élidés (l'imprimé, l'absence) : à cibler tels quels dans les déclencheurs, sans `^`.
- Titres de documents longs : ajuster à la largeur plutôt que réduire la police.
- Fichiers ElevenLabs non téléchargeables par l'environnement : ils viennent du propriétaire.
- Logo fourni parfois sans accent : confirmer.
- Ne pas mélanger deux marques ni deux voix dans une même vidéo.

## Ce que le skill ne fait pas
Publier : la publication Facebook passe par le skill de publication Composio du propriétaire (horaires, CTA 90 % WhatsApp / 10 % Appel). Le skill de communication Géomètre Topo reste la référence pour le texte des posts qui accompagnent la vidéo.
