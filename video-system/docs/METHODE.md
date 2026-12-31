# Méthode éditoriale (reprend le skill « video-motion-geometre-topo »)

## Identité
- Marque : **Géomètre Topo**. « Nous », vouvoiement, ton rassurant et factuel. Éviter « conforme ».
- Jamais de client, montant ou cas inventé ; montants en FCFA ; pas de délai ferme dépendant d'une administration
  (« en moyenne »).
- Contact : WhatsApp +237 697 813 446 · geometre-topo.vercel.app · geometretopogeometre@gmail.com
- Logo officiel : `marque/logo-geometre-topo.pdf` (badge et version transparente dérivés).
  Le fichier du logo porte « Géometre » (sans accent grave) : à corriger un jour dans le graphisme, on ne le
  modifie pas ici.

## Règle des accents
- **Textes affichés et voix** : orthographe complète, « Géomètre Topo », avec tous les accents.
- **Noms de fichiers, dossiers, chemins, identifiants** : sans accents ni espaces
  (`geometre-topo`, `projets/002-titre-foncier/`, `audio/scene01.mp3`).

## Script
- Une idée par phrase, 8 à 18 mots ; 25–45 s pour un post, jusqu'à 2 min 40 pour un sujet pédagogique.
- Accroche (question ou danger concret) → 3 à 5 phrases d'explication → conseil → appel
  « Contactez Géomètre Topo sur WhatsApp. »
- Nombres en chiffres. Une scène = une phrase = un MP3.

## Ouvrir avec le sourire (sa demande du 29 décembre 2026)
« Comment intégrer des blagues dans certaines vidéos, pas toutes, dans les premières phrases, rien de péjoratif […] rien qui peut attaquer la sensibilité des gens. »
- **Lesquelles** : une vidéo sur quatre environ, jamais deux de suite. Champ `blague` de `calendrier.json` ; `planning.py` refuse deux plaisanteries qui se suivent. **Jamais quand le sujet fait mal** : décès, héritage, dispute de famille,
  escroquerie, prison, expulsion, inondation, droits des femmes.
- **De quoi on rit** : d'une situation que tout le monde a vécue, d'un objet, d'un animal, ou **de nous** (la boue, les bottes, « c'est juste là »). **Jamais d'une personne ni d'un groupe** : ni ethnie, région, pays, langue ou accent, religion,
  homme ou femme, âge, corps, santé, argent, métier, chef, administration, client.
- **La forme** : deux phrases courtes, cinq secondes. La première est normale, un temps, puis la chute. **La chute est déjà le sujet** : si l'on peut l'enlever sans rien perdre, elle ne sert à rien. Ensuite on parle sérieusement tout de suite, sans « plus sérieusement ».
- **L'image et le son** : la chute se voit (la chèvre, le champ vide) ; une seconde sans musique et un petit bruit (grillons, moustique) : `pause` et `bruits` de la scène (`moteur/musique_terrain.py`, modèle : projets 031 et 034). Ni rires enregistrés, ni grimace.
- **Jamais** dans une citation de loi, ni sur le numéro de téléphone, ni dans une réponse à un commentaire.
- **L'épreuve** : la lire en pensant à la personne la plus touchée par le sujet. Elle sourit, on la garde. Un doute, on l'enlève.
- **Mesurer** : fin janvier, comparer la part du public encore là à 3 s et à 10 s, avec et sans plaisanterie, et garder ce qui marche.
- **Réserve** : « D'après votre téléphone, votre lit est chez le voisin. » (le GPS du téléphone) ; « Quand deux motos se croisent dans votre rue, il y en a une qui rentre le ventre. » (la rue de 7 mètres) ;
  « Vous avez mesuré les quatre côtés. Pendant ce temps, le terrain a penché. » (la diagonale).

## Mise en scène (v2)
- 1 effet signature + 2–3 effets de soutien + 2–3 idées de mise en scène, notés dans `"intentions"` du storyboard.
  Le choix se fait dans `references/selection-geometre-topo.md` (correspondance catalogues → éléments du moteur),
  puis dans les catalogues complets « 1000 idées de mise en scène » et « 10 000 effets » (`references/`).
- Un seul espace continu : la ville des administrations (ou le plan cadastral). La caméra voyage de lieu en lieu au
  lieu de couper ; les interfaces et les personnages passent devant un décor flouté.
- **On dit « borne », on voit une borne** (30 décembre 2026) : « lorsque qu'on parle de borne ou de borner, il faut une image de borne bien visible, celà ne veut pas dire maintenant que c'est la même images pour toute les vidéo ». Dans tous les styles, à la seconde où le mot est dit (borne, borner, bornage),
  et une borne différente d'un film à l'autre. Contrôle : `python3 moteur/apercu.py projets/<p> --mot borne`. Seule exception : la phrase dit qu'il n'y en a pas.
- **Aucune parcelle dessinée sur une vraie image** (31 décembre 2026) : « Je n'aime pas le fait que tu dessine la parcelle le contour de la parcelle comme tu le fais […] modifiez cela partout » (un polygone jaune rempli, posé sur ses photos). La parcelle se dessine sur une **feuille de plan** (`document` avec `"plan"`), en traits fins de borne à borne.
  Les mondes dessinés gardent leur limite : « Pour les vidéo style figé pas besoin de changer le dessin des contours de parcelle, compte tenu que tout ça ce sont des dessins ».
- Pas deux mises en page identiques de suite ; rien dans les 250 premiers pixels ni sous y 1400 (sous-titres).
- Faire mieux que les exemples (`references/exemples/`) : garder personnages, cartes, mots surlignés, CTA en boutons ;
  éviter l'effet diaporama, les styles disparates et les sous-titres coupés.

## Contrôle avant livraison
`moteur/apercu.py` avant la voix (planche sans encodage), puis après le rendu : `planche-controle.jpg` (texte coupé,
chevauchements, logo net), `rapport.json` (voix présente, horodatage « reel »), niveau sonore (−16 LUFS, crête
≤ −1,5 dBTP). Livrer : vidéo, couverture, texte de publication.
