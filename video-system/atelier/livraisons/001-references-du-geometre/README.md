# Livraison 001 — La fiche du géomètre, sans visage

## État au 30 décembre 2026

**Non validée : aucune image finale n'est livrée.** Les six scènes restent à produire et à contrôler. Aucun JPEG n'est présent dans ce dossier.

## Fichiers réellement présents dans ce dossier

- `README.md` — présent, texte UTF-8.
- `REPONSE.md` — présent, texte UTF-8.
- `manifeste.json` — présent, liste vide : aucune image admise.

Aucun fichier image n'est présent : dimensions, poids et format d'image finale non applicables.

## Référence maîtresse

- Fichier original retrouvé dans la Bibliothèque ChatGPT : `Géomètre avec équipement GNSS sur terrain rural.png`.
- Identifiant exact du fichier : `file_000000004300920ebfce593e098711e6`.
- Format et dimensions : PNG, 1213 × 1296.
- Taille : 3 368 521 octets.
- La photo a été ouverte et inspectée visuellement. Elle n'est pas copiée dans le dépôt public, car son visage est visible.
- Limite : son injection explicite dans chaque génération ImageGen n'a pas pu être attestée. Aucun essai n'est donc présenté comme ayant une fidélité garantie à la référence maîtresse.

## Références secondaires repérées dans le dépôt

- `video-system/marque/personnages/homme-casquette/dos-debout.jpg`
- `video-system/marque/personnages/homme-casquette/de-dos-borne.jpg`
- `video-system/marque/personnages/homme-casquette/de-dos-gros-plan.jpg`
- `video-system/marque/personnages/homme-casquette/mains-borne.jpg`
- `video-system/marque/borne/borne-terre-rouge.jpg`
- `video-system/marque/borne/borne.png`

Ces références ont été repérées via Composio, mais n'ont pas pu être chargées comme références visuelles dans ImageGen pendant ce cycle. Leur simple présence dans GitHub ne prouve pas leur utilisation par ImageGen.

## Essai de scène 1 — rejet

- Scène : `1-borne-et-chaussure`.
- Essai local non livré : PNG, 1024 × 1536, 2 988 479 octets.
- Note de contrôle provisoire : **17/20**, refusée.
- Fidélité faciale : non évaluable sur cette vue.
- Silhouette/tenue visibles (jambe, jean, chaussure) : cohérence partielle.
- Équipement GNSS/canne/carnet : absent, non applicable.
- Borne/échelle : borne proche de la hauteur de la chaussure, mais ergot trop long par rapport au centimètre demandé.
- Réalisme photographique : satisfaisant.
- Conformité de scène : **non** — la chaussure descend dans la zone basse réservée aux sous-titres ; le cadrage exact demandé n'est pas respecté.

Deux autres générations de contrôle ont montré le visage du géomètre. Elles sont refusées sans calcul conformément à FIDELITE.md. Elles ne sont pas dans ce dossier ni dans le dépôt public.

## Contrôles effectués

- AGENTS.md, video-system/atelier/README.md, FIDELITE.md et PROGRAMME.md relus sur la branche cible.
- JSON exact de la demande 001 relu.
- Confidentialité : aucune image montrant le visage n'a été committée.
- Seuil bloquant : aucun essai sous 19/20 n'est accepté.
- Aucun JPEG final n'a été poussé.

## Intégration attendue d'Opus

Opus doit attendre les images conformes, puis contrôler chaque cadrage, la borne (15–20 cm, hauteur de chaussure), le petit ergot, la tenue, le matériel et l'absence de visage. Sa propre note est requise avant de passer la demande à « reçue ». La présence de ce dossier ne prouve pas qu'Opus l'a consulté.
