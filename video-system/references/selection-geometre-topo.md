# Sélection Géomètre Topo dans les deux catalogues

Ce fichier présélectionne, dans les catalogues du propriétaire, les idées et effets qui conviennent à Géomètre Topo.
Pour chacun, il donne l'élément du moteur qui le réalise (format dans `docs/STORYBOARD.md`).
- `1000-idees-mise-en-scene.md` : 25 familles, idées numérotées de 1 à 1000.
- `10000-effets-motion-design.md` : 14 catégories, effets numérotés de 1 à 10000. Chaque ligne combine un effet de base et une variante.

Règle du catalogue : **1 effet signature récurrent + 2 ou 3 effets de soutien**, et 2 ou 3 idées de mise en scène par vidéo.
La cohérence compte plus que la quantité.

## Idées de mise en scène (catalogue 1000 idées)

| N° | Idée | Réalisation dans le moteur |
|---|---|---|
| 1 | La ville des administrations : un seul espace, chaque démarche est un bâtiment | `"monde": {"style": "iso"}` + `"camera": {"lieu": "conservation"}` |
| 2 | Plan 2D qui se relève en 3D | caméra `"iso": 0` puis `"iso": 1` (la ville se relève, les bâtiments poussent) |
| 3 | Le fil rouge qui relie les lieux | élément `fil` (de la parcelle au tribunal, par exemple) |
| 9 | Cadastre vivant : la parcelle de l'histoire pulse | `surbrillance`, `trace` (bornes B1 à B4) |
| 18 | Ville isométrique à micro-animations | voitures qui circulent, voyants des bâtiments (automatique en style iso) |
| 35 | Plan avec punaises | élément `epingle` |
| 897 / 898 | Barre de progression et format « 5 erreurs » | `"progression"` (storyboard) + `"etape"` (scène) |
| 887 | Chat qui raconte | élément `chat` |
| 911 | Pop-up d'alerte | élément `alerte` |
| 901 / 918 | Clavier qui tape | élément `commentaire` |
| 986 | Appel à l'action en bouton animé | élément `bouton` (avec curseur et clic) |
| 962 / 963 | Question choc, chiffre qui s'impose | `texte`, `chiffre` |
| 923–961 | Personnages | élément `personne` (acheteur, vendeur, géomètre, notaire ; émotions) |
| 984 | Tampon final | élément `tampon` |
| 982 / 1000 | Dézoom de fin, ultime plan sur la carte | caméra `"vue": "ensemble"` en dernière scène, `epingle` cochées |
| 991 | Écran de fin avec checklist | élément `checklist` |
| 28 | Carte en relief topographique | fond `courbes` |

Déjà utilisés par le propriétaire dans ses vidéos, donc à ne pas refaire tels quels : mur d'enquête avec fils rouges (765),
certificat tamponné « RETIRÉ », carte topographique en relief puis enquête.

À garder pour de prochains sujets :
- 12 Globe puis rue (diaspora) ;
- 23 Quartier sous la loupe ;
- 31 Calques de transparent : cadastre, réseaux, projet routier ;
- 364–404 Frises : historique d'un titre ;
- 405–444 Maisons : construction ;
- 765–803 Enquête : litiges, faux propriétaire ;
- 964 Scène d'ouverture à l'envers.

## Effets (catalogue 10 000 effets)

**Effets signature** (en choisir un par vidéo) :
- 5321 Ligne qui se dessine / 5281 Trim path : le tracé de la parcelle avec les bornes (`trace`)
- 2084 Drone shot / 2134 Pull-back reveal : la caméra qui voyage dans la ville (`camera`, `voyage`)

**Effets de soutien** :

| N° | Effet | Moteur |
|---|---|---|
| 1169 | Surlignage | `"surligne": true` sur `titre` ; `*mot*` dans les sous-titres |
| 8195 / 8203 | Sous-titres mot par mot, emphase de mot clé | automatique (karaoké + mot actif) |
| 1079 / 5811 | Pop, overshoot | `"anim": "pop"` |
| 1269 | Compteur de chiffres | `chiffre` |
| 1619 | Effet tampon (avec secousse) | `tampon` |
| 1029 / 7960 | Machine à écrire, frappe clavier | `commentaire` |
| 5651 | Icône animée (tracé puis remplissage) | `icone` |
| 5681 / 5691 | Coche et croix animées | `liste`, `checklist` |
| 5341 | Barre de progression | `progression` |
| 7792 / 7808 | Callout, cercle de mise en évidence | `etiquette` avec `parcelle`, `badge` |
| 7944 / 7952 | Curseur de souris, clic animé | `bouton` avec `"clic"` |
| 7968 | Fenêtre d'interface qui s'ouvre | `alerte`, `chat` |
| 7992 | Graphique en barres | `barres` |
| 8040 / 8032 | Pin de carte, itinéraire tracé | `epingle`, `fil` |
| 2004 | Focus pull (le décor passe au flou) | `"flou"` sur la scène |
| 2254 | Tilt-shift miniature | `"monde": {"miniature": true}` |
| 2534 | Respiration de caméra | automatique (poussée lente) |
| 1 / 73 / 205 | Fondu enchaîné, push, flash blanc | `"transition"` |
| 8283 / 8291 | Whoosh visuel, impact | bruitages automatiques |

À éviter, car cela nuit à la crédibilité d'un expert foncier : glitch, datamosh, RGB split, transitions cube ou cœur, looks
néon ou VHS, confettis hors de la scène finale, plus de 3 effets différents dans une même scène.
