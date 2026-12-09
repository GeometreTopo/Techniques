# Format du storyboard (`projets/<nom>/storyboard.json`)

```json
{
  "titre": "Bornez avant de construire",
  "musique": "musique.mp3",              // optionnel : sinon nappe générée
  "couverture_en_ouverture": 0.3,         // optionnel : couverture affichée 0,3 s en première image
  "scenes": [ { ... }, { ... } ],
  "couverture": { "camera": {...}, "elements": [...] }
}
```

## Scène
| Champ | Rôle |
|---|---|
| `sous_titre` | phrase parlée ; `*mot*` = mot-clé en jaune (aussi `*plusieurs mots*`) |
| `texte_voix` | optionnel : texte envoyé à la synthèse s'il doit différer du sous-titre |
| `fond` | `monde` (défaut), `image`, `courbes`, `grille`, `degrade` ; `image` + `"image": "fichier.png"` |
| `camera` | (fond monde) `{"vue": "ensemble"}` ou `{"parcelle": [bx, by, k], "zoom": 1.6, "dx": 0, "dy": 0}` |
| `voyage` | durée du déplacement de caméra depuis la scène précédente (1,1 s) |
| `transition` | sortie vers la suivante : `auto`, `fondu`, `pousse`, `volet`, `flash`, `coupe` |
| `duree` | si pas de voix : durée en secondes (sinon estimée depuis le texte) |
| `voile` | 0..1 : assombrit le fond pour la lisibilité |
| `sans_habillage` | masque logo et mini-carte (scène finale) |
| `elements` | liste d'éléments (ci-dessous) |

La voix de la scène n est prise automatiquement dans `audio/sceneNN.mp3` (+ `audio/sceneNN.json` pour l'horodatage).

## Parcelles
`[bx, by, k]` : îlot colonne `bx` (0–6), ligne `by` (0–8), parcelle `k` (0–5 : 0 1 / 2 3 / 4 5).
Le monde est fixe : la même référence donne toujours la même parcelle.

## Éléments — champs communs
`debut` : secondes depuis le début de la scène, ou `"@mot"` / `"@mot+0.3"` (déclenché quand le mot est dit).
`fin` : idem, disparition. `anim` : `pop`, `monte`, `gauche`, `fondu`. Position : `x`, `y` (écran 1080×1920)
ou `parcelle` + `decalage: [dx, dy]` (suit la caméra).

| type | champs |
|---|---|
| `titre` | `texte` (`\n`, `*accent*`), `style` (`sombre`, `clair`, `rouge`, `accent`, `vert`), `taille`, `largeur` |
| `etiquette` | `texte`, `style`, `taille`, `pointe` (bulle avec flèche) |
| `tampon` | `texte`, `couleur` (`rouge`, `accent`…), `angle`, `taille` |
| `liste` | `items: [{"texte", "icone": "ok"/"non", "debut"}]`, `y`, `taille` |
| `chiffre` | `valeur`, `suffixe`, `unite`, `legende`, `y` |
| `badge` | `symbole` (`?`, `!`, `≠`), `couleur`, `rayon` |
| `texte` | `lignes` (cascade), `taille`, `y` |
| `image` | `fichier`, `rect: [x, y, l, h]`, `cadre`, `kenburns` (`in`, `out`, `pan`) |
| `logo` | `y`, `largeur` |
| `contact` | `y`, `lignes` optionnelles `[["vert", "WhatsApp …"], ["clair", "site"]]` |
| `trace` (monde) | `parcelle`, `duree`, `bornes`, `noms_bornes` — tracé + bornes B1…B4 |
| `surbrillance` (monde) | `parcelle`, `couleur` — hachures pulsées |
| `cloture` (monde) | `parcelle`, `cote` (0–3), `decalage` — clôture rouge qui empiète |

Exemple complet : `projets/001-bornage-demo/storyboard.json`.
