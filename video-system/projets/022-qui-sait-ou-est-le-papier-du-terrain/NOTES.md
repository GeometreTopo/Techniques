# 022 · la maison de poupée (style Maquette + Figé, Blender)

Une seule prise de 32 s : le toit s'ouvre comme un couvercle, on cherche de pièce en pièce, le papier sort de la boîte de biscuits, le vent l'emporte au tribunal, la famille le range, le toit se referme sur quatre bornes.

| Fichier | Rôle |
|---|---|
| `blender/maison.py` | le décor : maison meublée, tribunal, bornes, haie ; `Papier` = un personnage « figé » debout sur son socle |
| `blender/film.py` | la mise en scène : caméra (`voyage`), lumière du soir puis du matin, objets, personnages ; tout se cale sur les mots (`W(scène, "mot")`) |
| `blender/couverture.py` | l'image de la couverture |
| `papier.py` | le duplicatum et l'ordonnance, avec « Exemple » écrit dessus |
| `bande_son.py` | `chrono` (instants des mots, lus par Blender), puis `mix` |

**Ordre** : voix → `voix.py aligner` → `bande_son.py chrono` → `blender/film.py` → `medias/maquette.mp4` → `bande_son.py mix` → `rendu.py`. Si une pause change dans le storyboard, tout se refait depuis `chrono`.

**Ce qui marche**
- Les jouets bougent 12 fois par seconde, la caméra 24 : on croit à une animation image par image, sans saccade.
- Un personnage change de place pendant qu'un objet le cache, puis il « saute » dans l'image.
- Focale 40 à 46 mm et ouverture de 0,3 à 0,45 : le flou donne l'échelle d'un jouet. Viser à la distance des visages, sinon ils sont flous.
- Laisser 30 % de ciel en haut : le titre s'y pose sans rien cacher. La carte de loi (`loi`, `y` = son bord haut) à 1300, sous les visages.

**Calcul** (4 cœurs, sans carte graphique) : 720 × 1280, 6 échantillons, débruitage `RGB_ALBEDO` et qualité `FAST`, préfiltre `ACCURATE` : 6 s par image. Avec le préfiltre `FAST`, les traits tremblent. Deux calculs à la fois ne vont
pas plus vite. Une image déjà faite n'est pas refaite : on peut arrêter et reprendre.
