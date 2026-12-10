# Système de production vidéo : Géomètre Topo

Produit des vidéos motion design verticales (1080 × 1920, 30 i/s) pour **Géomètre Topo** : voix off ElevenLabs,
sous-titres mot à mot, personnages, interfaces animées, bruitages, logo et couverture.
Une vidéo = un dossier `projets/NNN-titre/` avec un `storyboard.json`.

## Chaîne de production

```
 texte du propriétaire ──► script (une phrase = une scène) ──► storyboard.json ──► voix off (ElevenLabs « Rose »)
                                                                                        │
    video.mp4, couverture.jpg, planche-controle.jpg, rapport.json  ◄── rendu ◄──────────┘
```

## Commandes

```bash
bash installer.sh                                            # dépendances (idempotent)

python3 moteur/nouveau.py "Titre de la vidéo"                # crée projets/NNN-titre/ (squelette v2)
python3 moteur/apercu.py projets/<p> --couverture            # planche d'images fixes, sans encoder (secondes)
python3 moteur/apercu.py projets/<p> --scene 3 --pas 0.5     # déroulé d'une scène

python3 moteur/voix.py script  projets/<p>                   # texte de la voix (à partir des sous-titres)
python3 moteur/voix.py aligner projets/<p> voix.mp3 mots.json   # voix ElevenLabs + transcription : découpe et calage mot à mot
bash installer-voix-libre.sh && .venv-voix/bin/python moteur/voix_libre.py projets/<p>   # secours gratuit (docs/VOIX-LIBRE.md)

python3 moteur/rendu.py projets/<p> --brouillon              # demi-résolution, 15 i/s
python3 moteur/rendu.py projets/<p>                          # version finale, rendue en parallèle sur les cœurs disponibles
python3 moteur/rendu.py projets/<p> --taille 28 --sortie sortie/<p>-28mo   # fichier limité à 28 Mo (ou 15), même définition, miniature intégrée
python3 moteur/publier.py projets/<p> --verifier             # Facebook « Géomètre Topo » et Instagram @geometre_topo_ (docs/PUBLICATION.md)
```

Sorties dans `sortie/<projet>/` (non versionné) : `video.mp4`, `couverture.jpg/png`, `planche-controle.jpg`, `rapport.json`.

## Ce que fait le moteur (v2)
- **Ville des administrations** en isométrique (2,5D) : conservation foncière, cadastre, tribunal, notaire, banque, maisons
  à toits de tôle, palmiers, taxis jaunes, terrains nus en latérite. Le plan cadastral se relève en 3D à l'ouverture.
- **Caméra continue** : elle voyage de lieu en lieu (dézoom, glisse, zoom), avec une poussée lente dans chaque scène.
  Mise au point (flou de profondeur), voile, teinte et effet maquette (tilt-shift).
- **Personnages** vectoriels : rôles (acheteur, vendeur, géomètre, notaire, conservateur…), gestes, émotions, clignements,
  bulles de parole.
- **Interfaces animées** : conversation de messagerie, fenêtre d'alerte, champ de commentaire qui se tape, bouton avec clic,
  notification, comparaison en barres, checklist cochée en cascade, épingles de carte, documents qui sortent des bâtiments,
  signature qui se trace, fil rouge entre deux lieux, tracé de parcelle avec bornes, emprise de route.
- **Titres** avec coup de surligneur sur les mots clés ; barre de progression des étapes ; 32 icônes qui se dessinent.
- **Synchronisation** : chaque élément peut apparaître sur un mot de la voix (`"debut": "@bornage"`).
- **Sous-titres karaoké** dans un cartouche lisible : mots dits en blanc, mots clés surlignés en jaune.
- **Audio** : voix ElevenLabs alignée mot à mot, musique générée sans droits avec ducking, bruitages synthétisés
  et synchronisés (pop, tampon, papier, ding, message, frappe, clic, whoosh…), −16 LUFS / −1,5 dBTP, AAC 192 kbit/s.

Documentation : [docs/STORYBOARD.md](docs/STORYBOARD.md) · [docs/VOIX.md](docs/VOIX.md) · [docs/METHODE.md](docs/METHODE.md) ·
protocole complet : `../.claude/skills/video-motion-geometre-topo/SKILL.md`.
