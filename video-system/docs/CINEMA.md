# Cinéma : images réelles et mots dans l'image (vidéo 015)

Demande du propriétaire (23 décembre 2026) : « fais des recherches pour les meilleures vidéos cinéma et mets en application »,
avec deux références : *The Triangle of Editing* (John Bucog, 30 s) et *How does animation work?* (Tyler Pacana, 2 min).

## Les règles retenues
| Règle | D'où elle vient | Chez nous |
|---|---|---|
| **Son, rythme, mouvement** : chaque coup d'image tombe sur un son | John Bucog | `bande_son.py` calé à l'image près (96 à la noire, 24 i/s : 15 images par temps) |
| **Le contraste fait le rythme** : plans très courts, puis un plan lent | John Bucog | six gestes de 5 images, puis le trépied pendant 1,2 s ; silence net après « Arrêtez tout » |
| **Le mot vit dans le décor** : derrière la personne, sur un mur, au sol | John Bucog ; titres de cinéma de 2026 brodés ou bâtis dans le décor (Creative Bloq) ; *Juno*, *Panic Room* | `cinema.py` : `devant`, `peindre`, `suivi` |
| **Une seule idée visuelle par phrase**, qui joue le sens du mot | génériques de Saul Bass, *Catch Me If You Can* | PIÈGE s'effondre, VENDU est peint trois fois, la borne glisse |
| **Le même sujet change de matière** : dessin, aplat, 3D, réel | Tyler Pacana | croquis → plan bleu → aplats → chantier réel sur « votre projet » |
| **Lumière chaude, faible profondeur de champ, grain** | étalonnage cinéma | filtre `SOLEIL`, `profondeur()`, `finition()` ; toujours lumineux |

## La boîte à outils
Une fois par session : `bash video-system/installer-cinema.sh` (OpenCV, torchvision, Blender 5.2 officiel).
- `moteur/detourage.py` (SAM 2.1, Apache 2.0, local) : masque d'une personne, d'une canne, d'un trépied à partir de quelques
  points. Compter 6 à 15 s par image sur 4 cœurs : ne détourer que les images utiles, en tâche de fond.
- `moteur/cinema.py` : `Plan` (ralenti fluide par flux optique), `suivi`, `devant`, `peindre`, `cadrer`, `finition`.
- `moteur/orchestre.py` : instruments, bruitages et mélange final, communs aux bandes-son 014 et 015.
- **Blender 5.2 officiel** (dans `~/blender`, il n'est pas gardé d'une session à l'autre) : sols et mots en relief,
  Cycles sur processeur, 30 s à 2 min par image. Modèle : `projets/015-…/blender/`.
- Monter le film dans un script (`film.py voir 3.8 7.4` pour des images fixes, `film.py rendre` pour le film).

## Pièges déjà rencontrés
- Un zoom appliqué après les textes les coupe : zoomer l'image d'abord, poser les mots de premier plan ensuite.
- Un mot derrière quelqu'un doit rester lisible : garder le haut des lettres ou les trois quarts du mot visibles.
- Prolonger une photo par son reflet double les objets proches du bord (une chaussure en miroir) : ne refléter que du sol, flouté.
- Les mots de Whisper sont mal datés après un silence : mesurer les vrais débuts sur le niveau sonore.
- Visages : aucun ; nuque, mains, bottes, appareil seulement.

## Kling AI, Fish Audio, Blender en ligne (vérifié le 23 décembre 2026)
| Service | Accès | Gratuit | Pour publier |
|---|---|---|---|
| **Fish Audio** (voix) **et Kling** (vidéo, Kling 2.6 à 4.0) | un seul connecteur officiel : `https://api.fish.audio/mcp` | 8 000 crédits par mois (environ 7 min de voix), **usage personnel seulement, pas de vidéo** | Plus : 15 $ par mois (11 $ à l'année), 250 000 crédits, usage commercial ; un plan Kling coûte 5 000 à 19 000 crédits |
| **Kling AI** en direct | API payante ; aucun connecteur officiel trouvé | ses conditions (4.6) interdisent l'usage commercial sans accord écrit | voir Fish Audio |
| **Blender en ligne** (Higgsfield « 3D Jutsu », Blender 5.2) | connecteur `https://mcp.higgsfield.ai/mcp` | l'offre gratuite donne 0 crédit par connecteur | à partir de 19 $ par mois |

Rien n'est connecté : il faut le compte du propriétaire. Sa règle reste « si c'est payant laissez tomber ». Blender tourne déjà
sur notre serveur, gratuitement. Le connecteur Blender officiel de Claude demande Claude Desktop et Blender sur le même ordinateur.
Sources : docs.fish.audio/overview/mcp, fish.audio/plan, fish.audio/terms, klingai.com (conditions d'utilisation),
higgsfield.ai/pricing.md, claude.com/connectors/blender.
