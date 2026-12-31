# Format du storyboard (`projets/<nom>/storyboard.json`), version 2

Exemple complet et commenté par l'usage : `projets/002-achat-terrain-5-elements/storyboard.json`.
Squelette prêt à remplir : `python3 moteur/nouveau.py "Titre de la vidéo"`.

```json
{
  "titre": "Achat de terrain : les 5 éléments",
  "graine": 7,                                   // tirage de la ville (même graine = même ville)
  "monde": {"style": "iso", "miniature": true, "terrains_nus": [[2, 3, 2]]},
  "progression": {"etapes": 5},                  // barre d'étapes 1..5 en haut de l'écran (optionnel) ; "libelles": ["Bornes", …] nomme les étapes
  "intentions": {"signature": "…", "soutien": ["…"], "idees": ["…"]},   // numéros des catalogues retenus
  "ecart": 0.35,                                 // silence entre deux scènes quand la voix est découpée
  "voix": {"fournisseur": "ElevenLabs", "voice_id": "J98ihvzfUhntVxCl0jCF", "modele": "eleven_v4", "fichier": "audio/voix-complete.mp3"},
  "tempo": 96,                                   // musique générée (si pas de "musique": "fichier.mp3")
  "bruitages": true,                             // bruitages synchronisés (défaut : oui)
  "couverture_en_ouverture": 0.6,                // la miniature en première image (s), puis fondu de 0,25 s vers la scène 1
  "miniature_integree": true,                    // couverture.jpg intégrée au MP4 comme vignette du fichier (défaut : oui)
  "reglage_compression": "animation",            // --taille : réglage x264 imposé (défaut : « film » s'il y a des plans filmés, sinon « animation »)
  "scenes": [ { … } ],
  "couverture": { "camera": { … }, "elements": [ … ] }
}
```

## Le monde (`"monde"`)
| Clé | Rôle |
|---|---|
| `style` | `iso` : la ville isométrique des administrations (2,5D, bâtiments, palmiers, taxis) ; `plan` : plan cadastral à plat (v1) ; `drone3d` : quartier et chantier en vraie 3D, ensoleillés, filmés par un drone (vidéo 003 v3, voir « Vue drone 3D ») |
| `miniature` | `true` : flou en haut et en bas de l'image (effet maquette, tilt-shift) |
| `terrains_nus` | parcelles `[bx, by, k]` laissées en latérite (terrain à vendre, sans maison) |
| `lieux` | réglages des bâtiments, par exemple `{"notaire": {"bloc": [4, 2]}}` |
| `minicarte` | mini-carte en haut à gauche (par défaut : seulement en style `plan`) |
| `chantier` | un îlot devient un terrain de chantier en pente (`moteur/chantier.py`, vidéo 003) : `{"bloc": [3, 5], "denivele": 130, "emprise": [u0, v0, u1, v1], "hauteur_batiment": 92, "station": [u, v]}` ; lieu `chantier` |
| `drone` | présentation filmée par drone (vidéo 003 v2) : `{"derive": 4, "viseur": true}`. `derive` : léger flottement de la caméra en pixels (0 : caméra fixe) ; `viseur` : coins de cadrage blancs, pastille « REC » qui clignote et minutage réel mm:ss (la couverture garde seulement « REC ») |
| `enseignes` | `true` / `false` : enseignes des lieux (« NOTAIRE »…). Par défaut affichées, sauf en mode `drone` |
| `soleil` | style `drone3d` : `{"azimut": 200, "hauteur": 55}` (degrés ; azimut 0 = est, 90 = nord). Facultatif : `expo` (0,40), `brume` (0,0035) |

**Lieux** (bâtiments repères, chacun sur une place avec enseigne) : `conservation` (Conservation foncière), `cadastre`,
`tribunal`, `notaire`, `banque`. Ils s'utilisent partout : `"camera": {"lieu": "notaire"}`, `"lieu": "cadastre"` dans un
élément, `"depuis": "conservation"` pour un document, `"de"`/`"a"` pour un fil rouge.

**Parcelles** : `[bx, by, k]` = îlot colonne `bx` (0–6), ligne `by` (0–8), parcelle `k` (0–5 : 0 1 / 2 3 / 4 5).
La même référence donne toujours la même parcelle.

## Scène
| Champ | Rôle |
|---|---|
| `sous_titre` | phrase parlée ; `*mot*` = mot clé surligné en jaune (aussi `*plusieurs mots*`) |
| `texte_voix` | optionnel : texte envoyé à la synthèse s'il doit différer du sous-titre |
| `pause` | silence (s) avant la phrase dans la voix complète ; doit correspondre à la voix générée |
| `camera` | voir ci-dessous |
| `voyage` | durée (s) du déplacement de caméra depuis la scène précédente (défaut 1,1) |
| `flou` | flou de profondeur du décor (rayon, par exemple 7–9) pour mettre une interface ou des personnages au premier plan |
| `voile` | 0..1 : assombrit le décor |
| `teinte` | `rouge`, `accent`… : teinte légère du décor (alerte) |
| `etape` | étape courante de la barre de progression (`0` : barre vide ; `k` : 1..k-1 cochées, k en cours ; `n+1` : tout coché) |
| `fond` | `monde` (défaut), `video` (images réelles, voir « Images réelles »), `image`, `courbes`, `grille`, `degrade` |
| `transition` | `auto`, `fondu`, `pousse`, `volet`, `flash`, `coupe` (entre deux scènes « monde », la caméra fait la transition) |
| `duree` | sans voix : durée (s) ; sinon donnée par la voix |
| `sans_habillage` | masque logo et barre de progression |
| `sans_viseur` | mode `drone` : masque le viseur (coins, REC) pour cette scène |
| `elements` | liste d'éléments (ci-dessous) |

Flou, voile et teinte glissent en 0,6 s depuis la valeur de la scène précédente (mise au point, pas de coupe).

### Images réelles (`"fond": "video"`, vidéo 004)
Les vidéos et photos de terrain du propriétaire se préparent d'abord avec `moteur/medias.py` (recette `medias/recette.json` :
extrait, recadrage 9:16 **sans visage**, stabilisation, étalonnage) ; seuls ces dérivés sont versionnés, jamais les originaux.
```json
"fond": "video",
"plans": [{"fichier": "medias/route.mp4", "depart": 0.3, "zoom": [1.0, 1.08], "centre": [0.5, 0.55]},
          {"fichier": "medias/marche.mp4", "debut": "@levé-0.35", "vitesse": 0.5, "fondu": 0.18},
          {"fichier": "medias/parcelle.mp4", "debut": "@levé", "depart": 0.3, "gel": 1.3, "flash": true},
          {"fichier": "medias/photo-canne.jpg", "debut": 2.4, "flou": 16}]
```
| Champ d'un plan | Rôle |
|---|---|
| `fichier` | vidéo (`.mp4`) ou photo (`.jpg`), 1080 × 1920 de préférence |
| `debut` | début du plan dans la scène (s ou `"@mot"`) ; le plan dure jusqu'au suivant. Défaut : 0 pour le premier |
| `depart` | seconde de la vidéo où le plan commence (défaut 0) |
| `vitesse` | 1 = normale ; 0,5 = ralenti (images fondues entre elles). Une vidéo trop courte reste sur sa dernière image |
| `gel` | arrêt sur image à cette seconde de la vidéo (pour poser un repère ou le levé au sol) |
| `zoom`, `centre` | zoom lent `[début, fin]` (défaut `[1, 1.06]`) vers `centre: [x, y]` (0..1 de l'image), ou `[[x0, y0], [x1, y1]]` pour un panoramique |
| `fondu` | fondu enchaîné depuis le plan précédent (s, défaut 0,2 ; 0 = coupe sèche) |
| `flash` | éclair blanc au début du plan |
| `flou` | flou du plan (rayon) : fond d'un écran de contact |

Réglage global `"vignettage": 0.32` (assombrit les bords). Entre deux scènes vidéo, `"transition": "coupe"` (coupe franche)
est la plus naturelle ; avec `fondu`, la scène suivante joue déjà pendant le fondu. Les éléments `cible` et `plan_courbes`
(mode `sol`) se posent en pixels de l'image du plan en cours (`"image": [x, y]`, `"quad"`) et suivent son zoom : les poser sur
une photo ou un arrêt sur image (`gel`), pas sur une vidéo qui bouge.

### Vidéo « Filmé » (vidéos 029 à 034, 29 décembre 2026)
**Un rush, une vidéo** (sa correction du 30 décembre : « je n'apprécie pas vraiment qu'il les même rushes partout, tu peux soit utiliser 3 à 4 même environnement pour une vidéo, mais pas 9 »). Avant d'écrire une ligne de montage :
1. choisir **deux à quatre lieux** dans « libres » (`references/rushes.json`), les passer dans « films », relancer `python3 moteur/test_rushes.py` ; un lieu entier appartient à un seul film ; plus rien de libre qui dise le message : le film se fait dans un autre style ;
2. pour chaque phrase, l'image qui la **montre** : « un client nous appelle », un téléphone à la main ; « la limite », un mur ; « ce que vous avez fait », le bâtiment. Rien ne la montre ? Un papier (`document`) ou une étiquette, jamais une image quelconque, et **jamais une parcelle tracée sur la photo** (refusé le 31 décembre) : elle se dessine sur une feuille de plan (`"plan"`).
   « Borne », « borner », « bornage » : toujours une vraie borne, nette, au-dessus des mots (y vers 800), propre à ce film ; la liste des rushes où l'on en voit une est dans `rushes.json` (« bornes ») et `test_rushes.py` refuse un film qui l'oublie ;
3. **aucun flou**, ni sur un visage ni derrière un papier : « soit tu utilises les rush tel quel soit tu ne les utilise pas ». Les papiers se lisent très bien sur l'image nette ;
4. `"reste": true` sur ce qui doit tenir jusqu'à la coupe (sinon l'élément s'efface 0,3 s avant).

Ses rushes **portent un message**, ils ne se suffisent pas. Les six premières (023 à 028 : une image, une question, une petite musique) lui ont déplu : « Je n'aime pas la façon avec laquelle vous avez utilisé les rushes […] avoir des messages
pertinents comme l'immatriculation directe et indirecte, le morcellement et toutes les autres approches […] je vous donne un message spécifique, je vous raconte une journée ». Donc deux familles :
- **le sujet expliqué** : une voie du titre foncier, un geste du métier, en 30 à 40 s ; étapes numérotées, chacune avec son article (`point`) ;
- **la journée racontée** : ce qu'il nous a dit, avec ses mots, et ce que l'on en apprend. Rien d'inventé : on ne raconte que ce qu'il a raconté.

Chaque phrase se dit **sur l'image qui la montre** (« on cherche les bornes » : un homme penché, sa canne au sol), deux plans par phrase, voix E, ses images seulement, texte de la vidéo 020 (qu'il a validée). La voix est créée par IA : étiquette
« contenu IA » partout. Modèles : `projets/029-il-voulait-juste-un-leve/` (une journée), `projets/030-titre-foncier-voie-directe/` (une voie du titre foncier).
```bash
python3 -I moteur/medias.py preparer projets/<p> --sources DOSSIER    # recette.json ; `glisse` : le cadre se déplace ; `gamma` : photo sombre
python3 -I moteur/medias.py son projets/<p> --sources DOSSIER         # « son » : [rush, début, fin], un passage sans aucune parole -> audio/terrain.mp3
.venv-voix/bin/python moteur/voix_libre.py projets/<p> --modele voxcpm-femme ; puis voix.py aligner, comme d'habitude
python3 moteur/musique_terrain.py projets/<p> chrono && ~/lemo-opuscar/.venv/bin/python moteur/musique_terrain.py projets/<p>      # musique sous la voix, deux notes à chaque étape
```
- Réglages : `"sous_titres": "mots"` (la voix, trois mots au plus, à `mots_y` 1190 ; les mots clés qui se suivent, « titre foncier » et « Géomètre Topo » ne se coupent jamais : `moteur/test_mots.py`), `accroche` sur la première image (`debut: -1`),
  `transition: "coupe"`, `fondu: 0`.
- Avant de choisir un rush : le comparer **à l'œil** aux vidéos déjà en ligne, et regarder chaque photo agrandie : un visage lointain se reconnaît quand même.
- Pas de ralenti par images fondues dans l'herbe (elle se dédouble) : vitesse réelle, ou une image fixe avec un zoom lent.

### Mesurer sur une image réelle (vidéo 037, `moteur/reel.py`)
Une règle, une épingle ou un itinéraire **posés au sol, en vraie perspective**, sur une photo ou un arrêt sur image. Modèle : `projets/037-votre-telephone-se-trompe/`.
```json
{"type": "regle_sol", "sol": {"hauteur": 1.55, "focale": 0.793, "horizon": -0.074, "fuite": 0.565}, "de": [-0.33, 1.0], "longueur": 5, "zero": 0.55, "debut": "@cinq-0.1", "duree": 1.3}
```
- `sol` (le même pour tous les éléments d'une image) : `hauteur` de l'appareil photo en mètres (1,5 debout), `focale` (0,72 à 0,8 pour un téléphone tenu droit et une image entière ; 1,28 pour la hauteur d'une photo horizontale 16:9 ; diviser par la part gardée si l'on
  recadre), `horizon` : la hauteur des yeux dans l'image, négative si elle est au-dessus du cadre (une personne debout au loin : ses yeux sont sur l'horizon), `fuite` : l'abscisse où se rejoignent les bords d'une route ou d'un mur.
  **Vérifier avec un objet connu** : une borne couchée fait 40 cm, une voiture un peu plus de 4 m, un pas 70 cm.
- `de` : [mètres vers la droite, mètres devant]. `regle_sol` : un trait et un chiffre par mètre, le dernier en jaune ; `zero` prolonge le premier trait jusqu'à l'objet ; `"trajet": true` : le ruban bleu d'un itinéraire.
- `position_sol` : l'épingle bleue d'un téléphone dans son cercle d'incertitude (`halo`, en mètres) ; `vers`, `depart`, `duree` : elle se déplace ; `tremble` : elle change d'avis toutes les 0,55 s. `source` : la source en petit sous les mots (`y` 1262).
- Deux photos du même objet se superposent à la coupe : même taille de `recadrage`, l'objet au même endroit du cadre (la borne, puis la pointe posée dessus).

### Lettres géantes (style « titres américains », vidéo 014, `moteur/geant.py`, `lettres.py`, `lettres3d.py`)
Chaque mot fait ce qu'il dit : l'argent est barré, le titre est arraché, la dette s'allonge, la borne quitte son mot. Les textes
portent toute la phrase (`"sous_titres": false` à la racine) ; coupes franches (`"transition": "coupe"`, `"degrades": 0`).
Police : Mona Sans, largeur variable, lettres serrées ; italique : Playfair Display (licence OFL, `polices/`).
- **Fonds unis** : `"fond"` = `papier`, `jaune`, `rouge`, `nuit`, `ciel`, `vert` ; `"fonds": [{"debut": "@mot", "fond": "nuit"}]`
  change de couleur sur un mot. `"poussee"` : zoom lent ; `"choc": 16` sur un élément : la page tremble à l'impact.
- `mot` : mot géant ajusté à `largeur` (980), ligne de base `y`, `hauteur` de capitale facultative (la police s'élargit). `entree` :
  `chute` (défaut, l'impact arrive 0,24 s après `debut` : écrire `"@mot-0.24"`), `frappe`, `droite`, `gauche`, `leve`, `flou`.
  `sortie` : `{"debut", "type": "haut|bas|droite|gauche"}`. Jeux : `barre` (rayé), `fantome` (contour laissé), `presse` (écrasé
  entre deux mâchoires), `etire` (fûts allongés), `remplit` (rempli marche par marche, liste d'instants), `pente` (fondations),
  `borne: 1` (le O devient une borne) + `deplace`, `oeil: 0` + `regard`, `suite` (le O d'abord, le reste du mot à cet
  instant), `lettre_a_lettre`.
- `ligne` : italique (ou `"style": "sans"`) dont les mots sortent du flou avec la voix ; `cascade: 0.06` : un mot toutes les 0,06 s sans attendre la voix (`0` : tous d'un coup) ;
  `sortie`, `ombre` (sur la 3D), `aligne`, `largeur`.
- `bandeau` (rectangle qui devient un mot ; `tampon`, `angle`), `fenetre` (le mot s'ouvre sur nos images), `portes` (trois
  panneaux en accordéon, chaque porte s'ouvre sur une image), `prix`, `bulle`, `guides`, `sol`.
- **Lettres debout dans le quartier 3D** (`"site": {"lettres": true}`) : dans la scène, `"lettres": [{"mot", "ombre", "pos", "hauteur",
  "etire", "couleur", "leve", "pli"}]` (`ombre` : l'ombre portée dit un autre mot), `soleil`, `releve` (l'ombre cernée de jaune),
  `livre` (le livre foncier s'ouvre), `maison`. Caméra par cadrages : `"camera": {"lance": true, "cles": [{"t": "@mot", "cible",
  "distance", "altitude", "cap", "zoom", "ecran"}]}`.
- Mona Sans : écrire en capitales (ses minuscules accentuées ne sortent pas de skia).

### Carnet de terrain (`carnet`, vidéo 019, `moteur/carnet.py`)
L'écran d'un carnet de terrain dans un coin : le plan se trace côté après côté pendant que l'on marche, chaque borne arrive à son instant, puis la surface s'affiche et la carte prend l'écran.
```json
{"type": "carnet", "rect": [36, 210, 400, 560], "rect_grand": [120, 250, 840, 1176], "points": [[0, 0], [31.6, 3.4], [34.2, 29.8], [2.9, 33.1]], "leves": [0.6, 4.4, 8.4, 12.2, 15.0], "grand": 15.5, "exemple": true}
```
`points` en mètres, dans l'ordre de la marche ; `leves` : l'instant de chaque borne, puis le retour à la première (secondes ou `"@mot"`). Longueurs et surface sont calculées. `exemple` reste obligatoire
quand les mesures sont inventées.

### Personnages figés (style « figé », `moteur/fige.py`, `marque/personnages/`)
Des personnages en papier découpé, contour blanc : chaque pose est immobile, le mouvement vient du découpage que l'on déplace. Nom et idée du
propriétaire (24 décembre 2026). Pour son avatar (`geometre`) et, plus tard, pour les scènes à plusieurs personnages (notaire, vendeur…).
```json
{"type": "fige", "personnage": "geometre", "pose": "marche", "x": -330, "y": 1770, "hauteur": 1230, "entree": "fixe",
 "deplace": [{"debut": 0, "x": 520, "duree": 1.5}], "poses": [{"debut": "@borne", "pose": "borne"}]}
```
- `personnage` : `geometre`, `grand-pere`, `petite-fille`, `voisine`, `chef`, `vendeur`, `notaire`, `freres` (et l'acheteur), `soeur`, `papa` (son portrait), et `decor` (manguier, arbre-abattu, rocher, maison, a-vendre, reveil, billets, etude, nuage, loupe) ; ajouter les suivants avec
  `marque/personnages/SOURCE.md`.
- `pose` : `bras-croises`, `montre`, `marche`, `dos`, `borne`, `plan`, `stop`, `pouce` (liste : `poses.json` du personnage). `poses` : changements
  de pose sur un mot, avec un petit rebond. `miroir` : retourne le personnage (deux personnages face à face).
- `x`, `y` : le sol sous ses pieds ; `hauteur` : taille debout (les poses gardent la même échelle, un personnage à genoux est donc plus petit).
- `entree` : `bond` (défaut, monte du bas), `gauche`, `droite`, `pop` (gonfle sur place), `fixe` ; `deplace` : marche en se balançant (vers le même `x`, `cadence` 9 : il tremble, un réveil qui
  sonne) ; `sortie` : `{"debut", "type": "bas|gauche|droite|souffle", "duree"}` (`souffle` : grandit et s'efface, un nuage de poussière) ;
  `"parle": true` : il bouge un peu pendant qu'un mot est dit.
- Un mot géant se place au-dessus (`"y": 530, "hauteur": 240`) et avant le personnage dans la liste, pour passer derrière lui.
- **Décor de papier** : `"fond": "village"` (ciel, soleil, collines, sol de latérite ; horizon à y ≈ 1275, pieds des personnages entre 1600 et 1735, textes au-dessus de 760).
  `"defile": {"px": 1500, "debut", "duree"}` sur la scène : le sol avance, les personnages marchent sur place (`deplace` vers le même `x`) ; `"sol": true` sur un élément
  (`fige`, `limite`, `papier`) l'attache au sol qui défile.
- `limite` : tracé en bandes de papier posées une à une (`points`, `ferme`, `duree`, `epaisseur`, `tirets`) ; `"efface": "@mot"` : les bandes s'envolent ; `"plein": true` et
  `"bornes": 0.95` : la limite devient ferme, avec ses bornes. Petite épaisseur (7) : tracé sur le plan que tient le géomètre.
- `papier` : forme découpée libre (`points`, `lisse`, `couleur`), par exemple un ruisseau. `bulle` : `"queue": [x, y]` (la bouche de celui qui parle), `"ombre": true`.
- `photo` : la scène entière (`fond`, `elements`) devient une photo encadrée à l'éclair `flash` (`rect`, `haut` : où commence le cadrage, `legende`, `angle`).
- Modèles complets : `projets/017-la-question-a-grand-pere/` et `projets/018-le-vendeur-presse/` (storyboard, bande-son, bruitages). Dans la 018, le papier laisse place à une vraie image du terrain
  (`"fond": "video"`, textes en `bandeau` : lisibles sur n'importe quelle image). Une ligne italique au-dessus d'un mot en capitales accentuées : laisser 210 px.

### Carte illustrée et détails (vidéo 005 v2 : « plan général, puis détails »)
Une grande illustration (la carte 3D du propriétaire, `medias/carte.jpg`) sert de monde continu : la caméra y **vole** d'un
lieu à l'autre, le **détail** (une illustration de la scène) **sort de sa zone** de la carte comme une carte photo à bord blanc
qui grandit jusqu'au plein écran, puis **y rentre** quand on repart. Préparer les images avec `moteur/illustrations.py`.
```json
"plans": [{"suite": true, "mouvements": [{"debut": "@Un", "duree": 1.4, "zoom": 1.8, "centre": [0.35, 0.33]}]},
          {"fichier": "medias/03-geometre.jpg", "debut": "@assermenté", "entree": "portail",
           "depuis": [0.075, 0.235, 0.19, 0.385], "fondu": 0.8, "cadre": {"zoom": 1.04, "centre": [0.42, 0.45]}, "mouvements": []},
          {"fichier": "medias/carte.jpg", "debut": "@l'identité", "entree": "retour", "vers": [0.075, 0.235, 0.19, 0.385],
           "fondu": 0.65, "cadre": {"zoom": 1.8, "centre": [0.35, 0.33]}, "derive": 0,
           "mouvements": [{"debut": "@l'identité+0.35", "duree": 1.2, "zoom": 2.2, "centre": [0.443, 0.362]}]}]
```
| Champ d'un plan | Rôle |
|---|---|
| `mouvements` | caméra par étapes : chaque étape part à `debut` (s ou `"@mot"`, depuis le début de la scène), dure `duree` et rejoint `zoom` et `centre` (0..1 de l'image) en douceur. Remplace `zoom`/`centre` |
| `cadre` | cadrage de départ `{"zoom", "centre"}` (zoom 1 = toute l'image à l'écran ; jamais moins de 1) |
| `derive` | zoom lent continu, par seconde (défaut 0,012 avec des mouvements ; 0 = image fixe entre deux mouvements) |
| `suite` | premier plan d'une scène : repart exactement du cadrage de la fin de la scène précédente (même image si `fichier` est absent). Avec `"transition": "coupe"` sur la scène précédente, aucune coupure |
| `entree` | `fondu` (défaut), `portail` (le plan sort de la zone `depuis` du plan précédent et grandit jusqu'au plein écran), `retour` (le plan précédent rentre dans la zone `vers` du nouveau plan) ; durée : `fondu` |
| `depuis`, `vers` | zone `[u0, v0, u1, v1]` en fractions de l'image de la carte |
| `ajuste` | `true` : l'image entière tient en largeur (illustration carrée ou paysage), centrée en `ajuste_y` (px, défaut 960) ; au-dessus et au-dessous, la même image très floutée. Le zoom (`cadre`, `mouvements`) agrandit à partir de là ; les tracés (`contour`, `point`) suivent l'image. Le plan `suite` qui la reprend doit aussi porter `ajuste` (vidéo 007) |

Éléments accrochés à l'image du plan en cours : `"point": [u, v]` (fractions de l'image, indépendant de sa définition) pour
`etiquette`, `epingle`, `tampon`, `cible`… (+ `"decalage": [dx, dy]`) ; ils suivent la caméra. Élément `contour` : tracé posé
sur l'image (limite de parcelle, fissure). Réglages globaux d'un décor clair : `"degrades": 0` (aucun assombrissement en haut
et en bas, aussi par scène) et `"vignettage": 0`. Relever les coordonnées sur une copie quadrillée de l'image (outil
`illustrations.py grille`). Les éléments se dessinent dans l'ordre de la liste : un tracé avant un titre passe dessous.

### Chantier (`"chantier"` dans une scène)
Couches animées de 0 à 1 ; leur valeur passe d'une scène à l'autre. Une valeur seule (`"relief": 1`) anime en 0,9 s depuis le
début de la scène ; sinon `{"a": 1, "debut": "@mot", "duree": 2.5, "de": 0}`. Une couche qui redescend s'efface en fondu.

| couche | effet |
|---|---|
| `relief` | le terrain se soulève et prend sa pente (courbes de niveau, coupe du sol en façade) |
| `fil` | le futur bâtiment en fil de fer lumineux (maquette) |
| `tas` | terrassements : tas de terre et pelleteuse qui creuse |
| `plan_sol` | le plan se dessine sur le sol : emprise, cloisons, mur courbe, axes A-B-C / 1-2-3, cote, rampe |
| `station` | station totale sur trépied et son opérateur |
| `implantation` | emprise tracée en jaune, 9 piquets posés sous la visée laser de la station, chaises et cordeaux |
| `pente` | flèche de pente qui descend le terrain |
| `batiment` | fouille, plateforme, murs qui montent, planchers, fenêtres, toit-terrasse, rampe vers la porte |
| `scan` | relevé du drone : une ligne de balayage descend la pente et allume les courbes de niveau en cyan (qui restent allumées à 1 ; `{"a": 0}` les éteint en fondu) |

En style `drone3d`, les mêmes noms pilotent le chantier 3D (`moteur/site3d.py`), plus trois couches :

| couche (3D) | effet |
|---|---|
| `terrassement` | le terrain naturel devient la plateforme : remblai en couches compactées à l'avant, déblai à l'arrière, rampe d'accès ; la pelle, le camion-benne et le compacteur travaillent puis repartent (départs calés sur la fin de cette couche) |
| `rampe` | chevrons lumineux sur la rampe d'accès |
| `amenagement` | le chantier se replie : pelouse, palmiers, haie, allée pavée, mur de clôture, voiture |

`tas` : engins au travail ; `fil` : hologramme translucide du futur bâtiment ; `plan_sol` : plan du bâtiment dessiné en lumière
cyan sur la plateforme ; `pente` : flèches jaunes sur le terrain naturel ; `scan` : balayage et courbes de niveau sur tout le
quartier ; `station` : station totale, opérateur et porte-prisme (visée laser rouge tant que l'implantation n'est pas finie) ;
`implantation` : 9 piquets, chaises, cordeaux jaunes ; `batiment` : R+1 qui s'élève (dalle, poteaux, murs, planchers, fenêtres,
balcon, citerne, panneaux solaires).

La couverture prend ses propres valeurs fixes : `"couverture": {"chantier": {"relief": 1, "implantation": 1, "station": 1}, …}`.
En `drone3d`, la couverture accepte aussi `"instant"` (temps vu par les engins, défaut 5 s), `"opacite": {"fil": 0.45}` et
`"cap"` dans sa caméra.

### Caméra
```json
{"lieu": "conservation", "zoom": 1.2}
{"parcelle": [2, 3, 2], "zoom": 0.95, "ecran": [-160, -190]}
{"vue": "ensemble", "zoom": 0.36, "ecran": [0, -150]}
{"parcelle": [2, 3, 2], "zoom": 0.95, "depart": {"vue": "ensemble", "iso": 0, "zoom": 0.33, "ecran": [0, -154]}, "voyage": 2.4}
```
- `zoom` : 0,2 (ville entière) à 2 (une parcelle). Une poussée lente de 3,5 % s'ajoute pendant la scène.
- `ecran: [dx, dy]` décale le regard de la caméra en pixels : la cible apparaît en (540 − dx, 806 − dy).
  `[-160, -190]` pousse la parcelle vers le bas à droite pour laisser la place au titre.
- `iso` : 0 = plan vu du dessus, 1 = isométrique. `depart` avec `iso: 0` : le plan se relève en 3D à l'ouverture.
- `dx`, `dy` : décalage en coordonnées du monde. `x`, `y` : point du monde.
- Entre deux scènes éloignées, la caméra dézoome, glisse puis rezoome (vol de drone).

**Caméra de drone sur le chantier** (vidéo 003 v2) :
```json
{"chantier": [0.5, 0.5], "iso": 1, "lacet": -6, "zoom": 1.12, "orbite": 5, "poussee": 0.05, "ecran": [0, -70], "voyage": 2.2,
 "depart": {"chantier": [0.5, 0.5], "iso": 0, "lacet": 45, "zoom": 0.62, "ecran": [0, -40]}}
{"chantier": [0.12, 0.9], "zoom": 3.1, "lacet": -10, "orbite": 8, "ecran": [0, -20], "voyage": 1.2}
```
- `chantier: [u, v]` : vise un point du terrain (u de 0, bord haut, à 1 ; v de 0 à 1, face de la coupe) à sa vraie hauteur, et la
  caméra tourne autour de ce point. `hauteur` impose la hauteur visée ; `relief` (0..1) : part de la pente comptée dans
  cette hauteur (0 tant que le terrain est encore plat).
- `lacet` : rotation de la vue en degrés. Garder `45 × iso + lacet` entre 10 et 80 (au-delà, l'ordre de dessin se trompe).
- `orbite` : degrés de rotation gagnés pendant la scène (le drone tourne autour de la cible) ; signe opposé d'une scène à l'autre
  pour varier.
- `poussee` : avancée pendant la scène (défaut 0,035) ; négative, le drone recule (plan final qui s'élargit).
- `iso` peut dépasser 1 (1,2) pour accentuer la pente ; `depart` avec `iso: 0` : décollage à la verticale puis bascule en oblique.
- `voyage` se met dans la caméra ou dans la scène (défaut 1,1 s). Au zoom 3 et plus, l'opérateur de la station est lisible.

**Vue drone 3D** (`"monde": {"style": "drone3d", "drone": {...}}`, vidéo 003 v3, `moteur/drone3d.py`) :
```json
"drone": {"altitude": 30, "cap_depart": -134, "tours": 1, "derive": 3}
{"cible": "centre", "distance": 44, "zoom": 1.0, "ecran": [0, -130], "voyage": 2.6,
 "depart": {"cible": "centre", "distance": 95, "zoom": 0.9, "ecran": [0, -60]}}
{"cible": "remblai", "distance": 36, "zoom": 1.2, "ecran": [0, -40], "voyage": 1.3,
 "zoom_vers": {"zoom": 2.3, "distance": 30, "debut": "@mouvements", "duree": 2.0}}
```
- Le drone vole à `altitude` mètres au-dessus de la plateforme (affichée « H 30 m » dans le viseur avec le zoom ; une scène
  peut la changer, voir plus bas) et fait le tour du chantier pendant toute la vidéo : `tours` (1 = 360°) depuis `cap_depart` (degrés : direction
  cible → drone ; −90 = côté rue). La vitesse est lissée entre les scènes ; `"orbite"` dans la caméra d'une scène impose les
  degrés parcourus pendant cette scène (le reste se répartit sur les autres).
- `cible` : ancre du site (`centre`, `plateforme`, `remblai`, `talus`, `deblai`, `rampe`, `pente`, `pentes`, `station`,
  `batiment`, `toit`, `fondations`, `implantation`, `plan`, `rue`, `materiaux`, `base_vie`) ou `[x, y]` / `[x, y, z]` en mètres
  (x vers l'est le long de la rue, y vers le haut de la pente ; parcelle x ∈ [−16, 16], y ∈ [−20, 20]).
- `distance` : distance horizontale du drone à la cible (m). `zoom` : 1 = champ de 58° ; 2,5 = gros plan (station lisible).
- `zoom_vers` : zoom (et `distance`, `ecran`, `altitude`) qui changent pendant la scène, à partir d'un mot.
- `altitude` (dans la caméra d'une scène ou dans son `depart`) : hauteur du drone au-dessus de la plateforme pour cette
  scène, au lieu de celle de `"drone"`. Elle change en douceur pendant le `voyage` et s'affiche dans le viseur (« H 110 m »).
  Vol d'arrivée qui fait voyager (vidéo 012) : `"depart": {"cible": [0, -150], "distance": 95, "altitude": 110, "zoom": 0.85}`
  puis `"cible": "centre", "distance": 66, "altitude": 38, "voyage": 4.6` : le drone part de haut, au-dessus du quartier,
  traverse la grande rue et descend sur le chantier. Le quartier s'étend sur environ 235 m autour du chantier.
- `ecran` : comme ailleurs, la cible apparaît en (540 − dx, 806 − dy). `depart` : cadrage d'ouverture (approche du drone).
- Repères `annotation` : `"ancre": "station"` ou `[x, y]` (+ `"dh"` en mètres) au lieu de `chantier`.
- Rendu OpenGL logiciel (moderngl, EGL) : environ 0,5 s par image en 1080 × 1920 ; les tranches parallèles se partagent les
  cœurs.

## Éléments : champs communs
- `debut` : secondes depuis le début de la scène, ou `"@mot"` / `"@mot+0.3"` (au moment où le mot est dit). `fin` : idem.
  `"@mot#2"` : la deuxième fois que le mot est dit dans la scène.
- `anim` : `pop`, `monte`, `gauche`, `fondu` (et `droite` pour un personnage).
- Position : `x`, `y` (écran 1080 × 1920), ou `lieu` / `parcelle` + `decalage: [dx, dy]` (l'élément suit la caméra).
- `reste: true` : l'élément ne s'efface pas à la fin de la scène. Pour garder un personnage d'une scène à l'autre sans clignement :
  `reste: true` dans la première, puis dans la suivante le même personnage (mêmes `x`, `y`, `taille`) avec `debut: -1`,
  `anim: "aucune"` et `geste_debut: -1`.
- **Zone sûre** : contenu entre y 250 et 1400 ; les sous-titres occupent y 1400–1530 ; pieds des personnages vers y 1290.

## Éléments du monde (posés au sol, suivent la caméra)
| type | champs |
|---|---|
| `surbrillance` | `parcelle`, `couleur` : hachures pulsées |
| `trace` | `parcelle`, `duree`, `bornes`, `noms_bornes` : contour tracé, bornes B1…B4 qui tombent |
| `cloture` | `parcelle`, `cote` (0–3), `decalage` : clôture rouge qui empiète |
| `emprise` | `parcelle`, `angle`, `longueur`, `largeur` : bande hachurée rouge (projet routier) |
| `fil` | `de`, `a` (lieu ou parcelle), `couleur`, `courbure`, `duree` : fil rouge en pointillés avec flèche |
| `panneau` | `parcelle` ou `lieu` (+ `position: [dx, dy]` en unités du monde), `texte` (`"TERRAIN\nÀ VENDRE"`), `couleur` : panneau planté qui pousse du sol |

## Éléments à l'écran
| type | champs |
|---|---|
| `titre` | `texte` (`\n`, `*accent*`), `style` (`sombre`, `clair`, `rouge`, `accent`, `vert`), `taille`, `largeur`, `surligne` (coup de surligneur sur les mots clés), `delai_surligne` |
| `etiquette` | `texte`, `style`, `taille`, `pointe` |
| `tampon` | `texte`, `couleur`, `angle`, `taille`, `fond` (couleur de fond, par exemple `"blanc"` sur une image réelle) |
| `document` | `titre`, `numero`, `icone`, `couleur`, `sceau`, `echelle`, `angle`, `depuis` (la fiche sort du bâtiment ou de la parcelle), `signature` (une signature se trace ; sans `icone`, qui la recouvre). `sceau: false` : pas de coche, pour un acte nul. `plan` : au lieu des lignes de texte, une parcelle dessinée comme sur un plan de géomètre, avec ses bornes et le nord : `"parcelle"` (B1 à B5), `"part"` (une part verte se détache : morcellement), `"lots"` (six lots et leur voie). Dessins dans `PLANS`, `moteur/dessins.py` |
| `dossier` | chemise cartonnée qui se remplit (vidéo 029) : `titre` (sur le rabat, `\n` accepté), `items: [{"texte", "debut"}]` (chaque pièce tombe dedans sur son mot, son nom reste visible ; sans texte : une feuille quelconque), `tampon: {"texte", "debut"}` (qui l'a composé), `x` (centre), `y` (haut du rabat), `largeur`, `hauteur`, `pas`, `taille`, `taille_items` |
| `liste` | `items: [{"texte", "icone", "couleur", "debut"}]` (`icone` : `ok`, `non` ou une icône de la bibliothèque), `barre` (texte rayé), `y`, `taille` |
| `checklist` | `titre`, `items: [{"texte", "icone"}]`, `depart`, `pas` : coches en cascade |
| `personne` | `role`, `emotion`, `geste`, `taille`, `miroir`, `nom` (sous les pieds), `bulle` + `bulle_debut` + `bulle_fin`, `geste_debut`, `geste_apres: {"debut", "geste"}`, `emotion_apres: {"debut", "emotion"}`, `anim` (`aucune` : pas d'entrée) |
| `plan` | chantier : carte « PLAN DE FONDATION » (blueprint) dont les axes, longrines et semelles se dessinent ; `vers_sol` : instant où le plan se projette sur le terrain (faisceaux vers l'emprise) ; `titre`, `x`, `y`, `largeur`, `hauteur`, `echelle` (taille de la carte, 1 par défaut) |
| `profil` | chantier : carte « PENTE RÉELLE DU TERRAIN » : coupe, dénivelé et distance, compteur (`valeur`, `compteur`, `duree_compteur`), `formule`, `exemple`, puces `items` à `decisions` ; `y` (haut de la carte), `echelle` |
| `annotation` | chantier, vue drone : repère posé sur le terrain (point qui pulse, trait de rappel, pastille) qui suit la caméra. `texte` (capitales), `chantier: [u, v]` ou `[u, v, dh]` (dh : hauteur au-dessus du sol, pour viser un toit ou la station) ; en `drone3d` : `ancre` (nom ou `[x, y]`) et `dh`, `decalage: [dx, dy]` (pastille par rapport au point, pixels ; défaut `[0, -170]`), `style` (`sombre`, `accent`, `rouge`), `taille` (36), `numero` (rond jaune). Pas plus de 2 ou 3 repères à la fois ; les écarter du titre avec `decalage` |
| `chat` | `titre`, `statut`, `messages: [{"texte", "de": "eux"/"moi", "debut", "alerte"}]`, `y`, `hauteur` : bulles qui arrivent sur les mots, indicateur de frappe |
| `alerte` | `titre`, `texte`, `icone`, `couleur`, `bouton`, `clic` : fenêtre d'alerte qui secoue |
| `commentaire` | `texte` (`ACHAT`), `frappe` (début de la saisie), `pas` (s par lettre), `envoi` (clic sur Envoyer), `invite` |
| `bouton` | `texte`, `icone`, `style`, `taille`, `pulse`, `clic` (curseur et clic sur un mot), `apres` (libellé après le clic) |
| `notification` | `titre`, `texte`, `icone`, `couleur`, `y` : glisse depuis le haut |
| `contour` | tracé sur l'image du plan en cours (vidéo 005 v2) : `points` `[[u, v], …]` en fractions de l'image, `duree` du tracé, `ferme` (polygone), `sommets` (une borne rouge posée au passage du trait), `remplir` (opacité de l'intérieur une fois tracé), `couleur`, `epaisseur`. Fissure, itinéraire ; une limite de parcelle seulement sur une illustration ou un schéma, **jamais sur une photo ni une vidéo** (31 décembre 2026) : `test_rushes.py` le refuse |
| `loi` | carte « texte de loi » (vidéo 005) : `reference` (texte et date, dans le bandeau), `article` (pastille : `ART. 8`, `POINT 9`), `citation` (le texte **exact**, guillemets ajoutés ; `[…]` pour une coupure ; `*mots clés*` surlignés), `surligne` (instant du surlignage, s ou `"@mot"`), `note` (précision en petit, par exemple une réserve), `y` (haut de la carte), `largeur`, `taille`, `icone` (`balance` par défaut). Les lignes de la citation apparaissent l'une après l'autre ; bruitage papier, puis tracé au surlignage. Ne citer qu'un texte lu dans sa source primaire |
| `equation` | addition d'étape (vidéo 007) : `termes: [{"texte", "icone", "debut"}]` (pastilles blanches, signe « + » entre elles), `resultat: {"texte", "icone", "debut", "couleur"}` (« = » et pastille jaune qui frappe, onde lumineuse), `y` (centre de la première ligne, 385 sous la barre d'étapes), `taille` (40). Termes trop larges pour une ligne : l'un sous l'autre. Pour la garder d'une scène à l'autre : `"reste": true`, puis dans la scène suivante les mêmes termes avec `"debut": -3` (déjà là, muets) |
| `barres` | `titre`, `items: [{"label", "valeur", "style", "marque", "debut"}]` : comparaison sans chiffres inventés (longueurs relatives) |
| `epingle` | `lieu`/`parcelle`, `decalage`, `numero` ou `icone`, `texte`, `coche` (instant où elle devient verte et cochée), `taille` |
| `icone` | `nom`, `taille`, `couleur`, `fond`, `anneau`, `legende`, `pulse`, `duree_trace` : icône qui se dessine |
| `chiffre` | `valeur`, `suffixe`, `unite`, `legende`, `y` (uniquement des chiffres fournis par le texte) |
| `badge` | `symbole` (`?`, `!`, `≠`), `couleur`, `rayon` |
| `texte` | `lignes` (cascade), `taille`, `y` |
| `image` | `fichier`, `rect: [x, y, l, h]`, `cadre`, `kenburns` |
| `plan_courbes` | plan topographique réel **anonymisé** (`medias/plan-courbes.json`, produit par `moteur/plan_pdf.py` : aucun texte, mètres relatifs). `mode` : `carte` (carte papier dans `rect`, `titre` en bandeau, nord et `barre_echelle` en m) ou `sol` (projeté au sol d'un plan réel : `quad` = 4 coins en pixels de l'image, haut-gauche, haut-droit, bas-droit, bas-gauche). `cadrage` (`[x0, y0, x1, y1]` en m, défaut : la parcelle + `marge`), `points` (durée de l'apparition des points du levé, 0 = sans), `pas` (m), `courbes` (durée du tracé des courbes, en vague depuis la parcelle), `courbes_debut`, `parcelle_debut`, `duree_parcelle`, `parcelle`, `batiment`, `voies`, `noms_bornes` |
| `cible` | cercle tireté posé au sol (ellipse) qui se trace et pulse : `x`, `y` ou `image: [x, y]` (pixels de l'image du plan), `rayon: [rx, ry]`, `symbole` (`?`), `texte` (étiquette au-dessus), `couleur`, `hauteur` |
| `accroche` | style **Filmé** : titre lisible dès la première image (`debut: -1`) : `haut` (grotesque serrée), `bas` (italique), `petit`, `y` (470) ; sert aussi de signature (`haut` « Géomètre Topo », `petit` le numéro) |
| `point` | style **Filmé** : étape en haut de l'image : `numero` (rond jaune : 1, 2, « ! »), `texte` court, `source` (l'article, en petit), `y` (352) |
| `legende` | texte posé comme sur un téléphone, une boîte blanche par ligne, noir en gras, sans effet ni bruitage. `texte` (`\n`), `y` (haut, 400 par défaut), `taille` (60), `fond: "nuit"` pour la signature ; `debut: -1` pour être lisible dès la première image |
| `logo` | `y`, `largeur` ; `fond` (couleur de la palette, par exemple `"fond"`) : cartouche derrière le logo, pour un décor clair (vue drone 3D) |
| `contact` | `y`, `lignes` optionnelles `[["vert", "WhatsApp …"], ["clair", "site"]]` |

### Bibliothèque
- **Icônes** : alerte, argent, balance, banque, borne, bulle, cadastre, cadenas, certificat, cloche, coche, coeur, croix,
  document, drapeau, envoyer, epingle, etoile, fleche, groupe, horloge, loupe, maison, oeil, partage, personne, plan, route,
  sablier, signature, stylo, tampon, telephone.
- **Espace insécable** : dans un titre, `bornes\u00a0?` garde le point d'interrogation avec son mot.
- **Rôles** : acheteur, acheteuse, vendeur, geometre (casque, gilet), notaire (costume, cravate), conservateur, famille.
- **Gestes** : repos, salut, pointe, tete (mains sur la tête), telephone, document, tablette, argent, menton, hausse, bras_croises.
- **Émotions** : neutre, content, inquiet, surpris, presse.

## Sons
Les bruitages sont posés automatiquement d'après les éléments : pop (titres, étiquettes), tampon, papier (document),
ding (coche), erreur (croix), message (chat), alerte, frappe et clic (commentaire, bouton), tracé, glissé (barres),
grave (emprise), whoosh à chaque changement de scène. La musique est générée (nappe, arpège, basse, percussions légères)
et s'efface sous la voix (ducking). Mixage final : −16 LUFS, crête −1,5 dBTP.
`"mixage": "audio/mixage.mp3"` à la racine : bande-son complète déjà mixée sur l'image (voix comprise), reportée telle quelle ;
modèle : `projets/014-un-piege-ne-se-voit-pas/bande_son.py`.
`"muet": true` sur un élément, ou sur un mouvement de caméra d'un plan, coupe ses bruitages : à mettre quand des pops
tombent sur un mot important de la voix (vidéo 007 : les bornes du tracé et le vol de caméra masquaient « au cadastre »).
Contrôle : transcrire la bande son de la vidéo finale (Whisper large-v3) et la comparer au script.

## Vérifier sans encoder
```bash
python3 moteur/apercu.py projets/<p> --couverture          # une image par scène + couverture
python3 moteur/apercu.py projets/<p> --scene 12 --pas 0.5  # le déroulé d'une scène
python3 moteur/apercu.py projets/<p> --temps 0,0.6,1.2     # instants précis (s)
```
