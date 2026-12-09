# Schéma du storyboard (storyboard.json)

Tous les chemins sont relatifs au dossier du storyboard.

```json
{
  "logo": "logo.png",
  "palette": {"bg": "#0D1B4B", "bg2": "#122a6b", "accent": "#F2B705"},
  "pre": 0.5, "gap": 0.55, "tail": 3.0,
  "scenes": [ { ... } ],
  "cover": {"kicker": "ATTENTION !", "title": "NE PAYEZ PAS !", "image": "cover.png", "stamp": "RETIRÉ"}
}
```

## Champs d'une scène
| Champ | Rôle |
|---|---|
| `type` | `text` (mots-clés en cascade), `image` (illustration plein cadre + titre), `stat` (chiffre clé animé), `cta` (logo + appel à l'action) |
| `audio` | MP3/WAV de la scène ; la durée de la scène en découle. Absent : `duration` en secondes |
| `caption` | phrase parlée, affichée en sous-titre mot par mot (fenêtre de 6 mots) |
| `lines` | (text) lignes du titre ; la première en accent. `anim`: `rise` ou `pop`; `size` |
| `image`, `title`, `kenburns` | (image) fichier, titre court, `["in"|"out"|"pan", 0.08]` ; `frame: true` pour un cadre d'interface |
| `value`, `unit`, `label` | (stat) nombre, unité, légende |
| `contact`, `title` | (cta) ligne de contact, phrase finale |
| `bg` | `grid`, `contours`, `gradient` |
| `transition` | sortie vers la scène suivante : `fade`, `push`, `wipe` |
| `caption_y` | position verticale des sous-titres (1640 par défaut) |

Dernière scène : `cta` avec le logo, jamais le nom écrit en texte. Voir `assets/sample/storyboard.json` pour un exemple complet qui tourne.
