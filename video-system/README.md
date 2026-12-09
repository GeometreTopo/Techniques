# Système de production vidéo — Géomètre Topo

Produit des vidéos motion design verticales (1080×1920, 30 i/s) pour **Géomètre Topo** : voix off,
sous-titres karaoké, logo, couverture. Une vidéo = un dossier `projets/<nom>/` avec un `storyboard.json`.

## Chaîne de production

```
 sujet ──► script (une phrase = une scène) ──► storyboard.json ──► voix off (ElevenLabs « Rose »)
                                                                        │
          couverture.jpg  ◄── rendu (moteur/rendu.py) ◄─────────────────┘
          video.mp4
          planche-controle.jpg (vérification visuelle)
```

## Commandes

```bash
pip install -r requirements.txt          # + ffmpeg ; polices Inter (Debian : fonts-inter)

python3 moteur/voix.py script   projets/001-bornage-demo            # texte à coller dans ElevenLabs
python3 moteur/voix.py generer  projets/001-bornage-demo            # si ELEVENLABS_API_KEY est fournie
python3 moteur/voix.py decouper projets/001-bornage-demo voix.mp3   # si vous envoyez UN seul MP3
python3 moteur/voix.py aligner  projets/<p> voix.mp3 mots.json      # voix complète + horodatage ElevenLabs

python3 moteur/rendu.py projets/001-bornage-demo --brouillon        # aperçu rapide (~15 s)
python3 moteur/rendu.py projets/001-bornage-demo                    # version finale (~1 min 15)
```

Sorties dans `sortie/<projet>/` : `video.mp4`, `couverture.jpg/png`, `planche-controle.jpg`, `rapport.json`.

## Ce que fait le moteur
- **Monde cadastral continu** : un plan de ville vectoriel (îlots, parcelles, routes, rivière, maisons) ;
  la caméra voyage d'une parcelle à l'autre (dézoom → glisse → zoom), mini-carte en haut à gauche.
- **Effet signature** : le tracé du géomètre — le contour de la parcelle se dessine, les bornes B1…B4 tombent.
- **Éléments** : titre, étiquette (bulle), tampon, liste à cocher, chiffre animé, badge, clôture empiétante,
  surbrillance hachurée, logo, contact, illustration (Ken Burns). Chaque élément peut apparaître
  **sur un mot de la voix** (`"debut": "@bornes"`).
- **Fonds** : `monde`, `image` (vos illustrations), `courbes`, `grille`, `degrade`.
- **Transitions** : caméra (dans le monde), `fondu`, `pousse`, `volet`, `flash`, `coupe`.
- **Audio** : voix par scène, musique (fichier fourni ou nappe générée sans droits), whoosh aux changements
  de scène, ducking, normalisation −16 LUFS / −1,5 dBTP, AAC 192 kbit/s.
- **Sous-titres** : mot par mot ; exacts avec l'horodatage ElevenLabs, sinon estimés.

Documentation : [docs/STORYBOARD.md](docs/STORYBOARD.md) · [docs/VOIX.md](docs/VOIX.md) · [docs/METHODE.md](docs/METHODE.md)
