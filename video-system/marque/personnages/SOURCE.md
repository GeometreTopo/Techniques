# Personnages et décor du style « figé »

| Dossier | Poses |
|---|---|
| `geometre` | l'avatar du géomètre : bras-croises, montre, marche, dos, borne, plan, stop, pouce (`geometre/SOURCE.md`) |
| `grand-pere` | assis, montre, pense, marche |
| `petite-fille` | demande, photo, note, marche (valise) |
| `grand-mere` | sait (le doigt levé), chemise (dossier rouge), pense, joie (bras ouverts) |
| `voisine` | salue, signe |
| `chef` | chef du village : salue, signe |
| `vendeur` | le vendeur pressé : montre, demande, fuit |
| `notaire` | accueille, acte (tampon levé) |
| `freres` | trois frères et un acheteur (035) : poignee (l'aîné et l'acheteur), aine, cadet, benjamin ; figés de surprise : aine-choc, cadet-choc, benjamin-choc, acheteur-choc |
| `soeur` | leur sœur (035) : arrive (deux valises), fachee, demande, plan |
| `papa` | cadre (son portrait) |
| `decor` | manguier, arbre-abattu, rocher, maison ; a-vendre (texte posé par nous), reveil, billets, etude (office du notaire), nuage, loupe |

En images réalistes, à part : `homme-gnss` (l'avatar au casque jaune, 019) et `homme-casquette` (vues de dos), chacun avec son `SOURCE.md`.

Créés le 24 décembre 2026 pour la 017, dans le même dessin que l'avatar : Canva (compte du propriétaire, relié par Composio), `generate-image`,
format `LANDSCAPE_3_2`, avec l'avatar en référence (`imageReferences` : média `MAHemVFMaZI`). Visages inventés. Planches : médias `MAHemo6b0JQ` (famille) et
`MAHemv9FhnI` (village). Préparation : page Canva exportée en PNG (1536 × 1024), agrandie ×4 (`illustrations.py agrandir`, 80 à 130 s), réduite à 68 %,
une rangée par personnage, puis `fige.py decouper … --rangees 1`.

**Nouveau personnage** (notaire, vendeur, acheteur, huissier…) : même appel, même référence, et la consigne ci-dessous en changeant la description et les poses.

> Character sheet in exactly the same illustration style as the reference image (same clean modern flat 2D vector drawing, thin soft outlines, light cel
> shading, bright colours, same proportions): two different characters, each repeated in 4 full-body poses, arranged in two rows of four, clearly separated
> from each other with wide empty space around each figure, on a plain flat uniform light grey background with no shadows on the ground. First row, the same
> character four times: (âge, vêtements colorés, accessoire). Poses: 1) … 2) … 3) … 4) … Second row, the same character four times: … No text, no letters,
> no numbers, no logo.

**Pour la 018** (24 décembre 2026) : le notaire et les objets viennent encore de Canva (même appel, l'avatar et la famille en référence : médias `MAHemVFMaZI`, `MAHemo6b0JQ` ; planche : média `MAHepkEqoQ0`).
Le quota gratuit de Canva a ensuite refusé la planche du vendeur : il est dessiné ici par Qwen-Image (Apache 2.0, sans quota) :
`python3 -I moteur/images_ia.py generer "<description et poses>" planche.jpg --style fige --largeur 1216 --hauteur 768 --graine N`, 10 à 14 min sur processeur, puis agrandissement et découpe comme les autres.

Éviter les vêtements blancs ou gris clair : ils se confondent avec le fond à la découpe.

**Pour la 022** (26 décembre 2026) : la grand-mère vient de Canva (`GENERATE_IMAGE`, la famille en référence ; planche : média `MAHey_xBc6Q`), visage inventé, agrandie et découpée comme les autres.
Quand le quota de Canva refuse `CREATE_DESIGN`, l'image s'exporte quand même : la poser dans une page de travail à nous déjà ouverte (`READ_DESIGN` avec `open_transaction`, `EDIT_DESIGN` avec `update_fill`, valider,
puis `EXPORT_DESIGN` en PNG). Qwen-Image avait mis 33 min pour une planche dont les poses ne se ressemblaient pas : Canva d'abord.

**Pour la 035** (29 décembre 2026) : Canva n'a plus de crédit gratuit. Les frères, la sœur, l'acheteur et le portrait viennent de **Z-Image-Turbo** (Tongyi, Apache 2.0) par le connecteur Hugging Face
(`gr3_z_image_turbo_generate`, 20 à 30 s par planche, gratuit, sans charger notre machine) : 1872x1248, graine 7, 9 pas. Même graine et mêmes vêtements décrits mot pour mot : les visages restent les mêmes d'une planche à l'autre.
Dessin sans trait noir, un peu plus plat que Canva : ne pas mêler les deux dans une même scène de près. Consigne : « clean modern flat 2D vector cartoon illustration, light cel shading, bright solid colours, friendly proportions […]
full-body […] wide empty space between them, on a plain uniform light grey background, no shadows on the ground. No text, no letters, no numbers, no logo. ». Visages inventés. Avant la découpe (`--rangees 1 --contour 18`, avec le python de Lemo-Opuscar, qui a scipy) :
réchauffer les blancs purs (papier, chaussures : 255, 248, 224), sinon la découpe les prend pour le fond ; deux personnages qui se touchent se séparent à la main. **Premier choix désormais pour un nouveau personnage.**
La pose « plan-sourire » de la sœur est la pose « plan » dont seuls les sourcils et la bouche sont redessinés (la planche lui donnait un air inquiet) : une retouche de dix lignes avec PIL, sans refaire d'image.
