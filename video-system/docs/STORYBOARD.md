# Format du storyboard (`projets/<nom>/storyboard.json`), version 2

Exemple complet et commenté par l'usage : `projets/002-achat-terrain-5-elements/storyboard.json`.
Squelette prêt à remplir : `python3 moteur/nouveau.py "Titre de la vidéo"`.

```json
{
  "titre": "Achat de terrain : les 5 éléments",
  "graine": 7,                                   // tirage de la ville (même graine = même ville)
  "monde": {"style": "iso", "miniature": true, "terrains_nus": [[2, 3, 2]]},
  "progression": {"etapes": 5},                  // barre d'étapes 1..5 en haut de l'écran (optionnel)
  "intentions": {"signature": "…", "soutien": ["…"], "idees": ["…"]},   // numéros des catalogues retenus
  "ecart": 0.35,                                 // silence entre deux scènes quand la voix est découpée
  "voix": {"fournisseur": "ElevenLabs", "voice_id": "J98ihvzfUhntVxCl0jCF", "modele": "eleven_v4", "fichier": "audio/voix-complete.mp3"},
  "tempo": 96,                                   // musique générée (si pas de "musique": "fichier.mp3")
  "bruitages": true,                             // bruitages synchronisés (défaut : oui)
  "scenes": [ { … } ],
  "couverture": { "camera": { … }, "elements": [ … ] }
}
```

## Le monde (`"monde"`)
| Clé | Rôle |
|---|---|
| `style` | `iso` : la ville isométrique des administrations (2,5D, bâtiments, palmiers, taxis) ; `plan` : plan cadastral à plat (v1) |
| `miniature` | `true` : flou en haut et en bas de l'image (effet maquette, tilt-shift) |
| `terrains_nus` | parcelles `[bx, by, k]` laissées en latérite (terrain à vendre, sans maison) |
| `lieux` | réglages des bâtiments, par exemple `{"notaire": {"bloc": [4, 2]}}` |
| `minicarte` | mini-carte en haut à gauche (par défaut : seulement en style `plan`) |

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
| `fond` | `monde` (défaut), `image`, `courbes`, `grille`, `degrade` |
| `transition` | `auto`, `fondu`, `pousse`, `volet`, `flash`, `coupe` (entre deux scènes « monde », la caméra fait la transition) |
| `duree` | sans voix : durée (s) ; sinon donnée par la voix |
| `sans_habillage` | masque logo et barre de progression |
| `elements` | liste d'éléments (ci-dessous) |

Flou, voile et teinte glissent en 0,6 s depuis la valeur de la scène précédente (mise au point, pas de coupe).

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

## Éléments : champs communs
- `debut` : secondes depuis le début de la scène, ou `"@mot"` / `"@mot+0.3"` (au moment où le mot est dit). `fin` : idem.
- `anim` : `pop`, `monte`, `gauche`, `fondu` (et `droite` pour un personnage).
- Position : `x`, `y` (écran 1080 × 1920), ou `lieu` / `parcelle` + `decalage: [dx, dy]` (l'élément suit la caméra).
- **Zone sûre** : contenu entre y 250 et 1400 ; les sous-titres occupent y 1400–1530 ; pieds des personnages vers y 1290.

## Éléments du monde (posés au sol, suivent la caméra)
| type | champs |
|---|---|
| `surbrillance` | `parcelle`, `couleur` : hachures pulsées |
| `trace` | `parcelle`, `duree`, `bornes`, `noms_bornes` : contour tracé, bornes B1…B4 qui tombent |
| `cloture` | `parcelle`, `cote` (0–3), `decalage` : clôture rouge qui empiète |
| `emprise` | `parcelle`, `angle`, `longueur`, `largeur` : bande hachurée rouge (projet routier) |
| `fil` | `de`, `a` (lieu ou parcelle), `couleur`, `courbure`, `duree` : fil rouge en pointillés avec flèche |
| `panneau` | `parcelle`, `texte` (`"TERRAIN\nÀ VENDRE"`) : panneau planté qui pousse du sol |

## Éléments à l'écran
| type | champs |
|---|---|
| `titre` | `texte` (`\n`, `*accent*`), `style` (`sombre`, `clair`, `rouge`, `accent`, `vert`), `taille`, `largeur`, `surligne` (coup de surligneur sur les mots clés), `delai_surligne` |
| `etiquette` | `texte`, `style`, `taille`, `pointe` |
| `tampon` | `texte`, `couleur`, `angle`, `taille` |
| `document` | `titre`, `numero`, `icone`, `couleur`, `sceau`, `echelle`, `angle`, `depuis` (la fiche sort du bâtiment ou de la parcelle), `signature` (une signature se trace) |
| `liste` | `items: [{"texte", "icone", "couleur", "debut"}]` (`icone` : `ok`, `non` ou une icône de la bibliothèque), `barre` (texte rayé), `y`, `taille` |
| `checklist` | `titre`, `items: [{"texte", "icone"}]`, `depart`, `pas` : coches en cascade |
| `personne` | `role`, `emotion`, `geste`, `taille`, `miroir`, `nom` (sous les pieds), `bulle` + `bulle_debut`, `geste_debut`, `emotion_apres: {"debut", "emotion"}`, `anim` |
| `chat` | `titre`, `statut`, `messages: [{"texte", "de": "eux"/"moi", "debut", "alerte"}]`, `y`, `hauteur` : bulles qui arrivent sur les mots, indicateur de frappe |
| `alerte` | `titre`, `texte`, `icone`, `couleur`, `bouton`, `clic` : fenêtre d'alerte qui secoue |
| `commentaire` | `texte` (`ACHAT`), `frappe` (début de la saisie), `pas` (s par lettre), `envoi` (clic sur Envoyer), `invite` |
| `bouton` | `texte`, `icone`, `style`, `taille`, `pulse`, `clic` (curseur et clic sur un mot), `apres` (libellé après le clic) |
| `notification` | `titre`, `texte`, `icone`, `couleur`, `y` : glisse depuis le haut |
| `barres` | `titre`, `items: [{"label", "valeur", "style", "marque", "debut"}]` : comparaison sans chiffres inventés (longueurs relatives) |
| `epingle` | `lieu`/`parcelle`, `decalage`, `numero` ou `icone`, `texte`, `coche` (instant où elle devient verte et cochée), `taille` |
| `icone` | `nom`, `taille`, `couleur`, `fond`, `anneau`, `legende`, `pulse`, `duree_trace` : icône qui se dessine |
| `chiffre` | `valeur`, `suffixe`, `unite`, `legende`, `y` (uniquement des chiffres fournis par le texte) |
| `badge` | `symbole` (`?`, `!`, `≠`), `couleur`, `rayon` |
| `texte` | `lignes` (cascade), `taille`, `y` |
| `image` | `fichier`, `rect: [x, y, l, h]`, `cadre`, `kenburns` |
| `logo` | `y`, `largeur` |
| `contact` | `y`, `lignes` optionnelles `[["vert", "WhatsApp …"], ["clair", "site"]]` |

### Bibliothèque
- **Icônes** : alerte, argent, balance, banque, borne, bulle, cadastre, cadenas, certificat, cloche, coche, coeur, croix,
  document, drapeau, envoyer, epingle, etoile, fleche, groupe, horloge, loupe, maison, partage, personne, plan, route,
  sablier, signature, stylo, tampon, telephone.
- **Rôles** : acheteur, acheteuse, vendeur, geometre (casque, gilet), notaire (costume, cravate), conservateur, famille.
- **Gestes** : repos, salut, pointe, tete (mains sur la tête), telephone, document, tablette, argent, menton, hausse, bras_croises.
- **Émotions** : neutre, content, inquiet, surpris, presse.

## Sons
Les bruitages sont posés automatiquement d'après les éléments : pop (titres, étiquettes), tampon, papier (document),
ding (coche), erreur (croix), message (chat), alerte, frappe et clic (commentaire, bouton), tracé, glissé (barres),
grave (emprise), whoosh à chaque changement de scène. La musique est générée (nappe, arpège, basse, percussions légères)
et s'efface sous la voix (ducking). Mixage final : −16 LUFS, crête −1,5 dBTP.

## Vérifier sans encoder
```bash
python3 moteur/apercu.py projets/<p> --couverture          # une image par scène + couverture
python3 moteur/apercu.py projets/<p> --scene 12 --pas 0.5  # le déroulé d'une scène
python3 moteur/apercu.py projets/<p> --temps 0,0.6,1.2     # instants précis (s)
```
