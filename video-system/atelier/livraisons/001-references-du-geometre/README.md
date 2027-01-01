# Livraison 001 — La fiche du géomètre, sans visage

## État au 1er janvier 2027

**Non validée. Aucune image finale n'est présente dans ce dossier.** Le manifeste reste une liste vide : aucun visuel n'a atteint le seuil de fidélité et de conformité.

## Référence maîtresse

- Fichier original retrouvé dans la Bibliothèque ChatGPT : `Géomètre avec équipement GNSS sur terrain rural.png`.
- Identifiant exact : `file_000000004300920ebfce593e098711e6`.
- Format : PNG, 1213 × 1296 px, 3 368 521 octets.
- Cette source contient un visage identifiable et reste hors du dépôt public.
- L'identifiant a été retrouvé, mais l'injection explicite de cette référence dans les générations ImageGen de ce cycle n'est pas vérifiable. Elle n'est donc pas déclarée comme référence effectivement utilisée.

## Fichiers réellement présents dans le dossier distant

- `README.md` — présent, UTF-8.
- `REPONSE.md` — présent, UTF-8.
- `manifeste.json` — présent, JSON, liste vide `[]`.
- Aucun JPEG final.
- Aucune image PNG de travail n'est committée.

## Essais du 1er janvier

Trois générations exploratoires ont été effectuées pour le lot 001. Elles sont toutes rejetées et restent locales, non livrées :

| Fichier local de travail | Dimensions | Poids | Motif |
|---|---:|---:|---|
| `a_crisp_realistic_close_up_outdoor_field_scene_s.png` | 1024 × 1536 | 3 037 606 octets | Cadrage/échelle non démontrés conformes ; PNG au-dessus de 2 Mo ; référence maître non vérifiable. |
| `outdoor_daytime_scene_in_a_rural_field_setting_wit.png` | 1024 × 1536 | 3 285 212 octets | Visage du géomètre visible : rejet immédiat. |
| `outdoor_daytime_scene_bright_and_sharp_showing_a.png` | 1024 × 1536 | 3 241 499 octets | Visage du géomètre visible : rejet immédiat. |

Aucune note de fidélité n'est attribuée : la comparaison directe avec la référence maîtresse injectée dans ImageGen ne peut pas être établie. Les images rejetées ne sont pas des livrables et ne doivent pas être utilisées comme références.

## Contrôles et barème

- Aucun visage du géomètre ne doit apparaître dans le dépôt public.
- La scène 1 doit montrer uniquement le pied et le bas de la jambe droite, avec la chaussure de sécurité gris foncé et une petite borne brute de 15–20 cm, à hauteur de chaussure.
- La borne doit être un tronc de pyramide en béton brut, non peint, avec un ergot de fer rouillé d'environ 1 cm.
- Le cadrage, la caméra, le lieu, la lumière et les positions décrites dans le JSON doivent être respectés.
- Seuil bloquant : fidélité globale ≥ 19/20 ; toute scène non comparable à la référence maîtresse reste non validée.
- Maximum : trois essais par image et par soirée. Les trois générations exploratoires de ce cycle sont terminées ; ne pas poursuivre ces essais ce soir.

## Références secondaires attendues

- `video-system/marque/personnages/homme-casquette/dos-debout.jpg`
- `video-system/marque/personnages/homme-casquette/de-dos-borne.jpg`
- `video-system/marque/personnages/homme-casquette/de-dos-gros-plan.jpg`
- `video-system/marque/personnages/homme-casquette/mains-borne.jpg`
- `video-system/marque/borne/borne-terre-rouge.jpg`
- `video-system/marque/borne/borne.png`

Leur présence distante ne prouve pas qu'elles ont été chargées dans ImageGen. Les identifiants de référence réellement utilisés sont donc : aucun.

## Intégration attendue d'Opus

1. Ne pas intégrer les trois images rejetées.
2. Reprendre la scène 1 lors d'un prochain cycle, après confirmation de l'injection effective de la photo maîtresse et des références visuelles disponibles.
3. Générer les scènes restantes une par une, sans visage, avec le cadrage exact de la demande.
4. Contrôler chaque JPEG (dimensions, poids, cadrage, objets, borne et artefacts), puis comparer directement aux références réellement injectées.
5. N'intégrer que les images notées au moins 19/20. La validation finale reste du ressort du studio.

La présence de ce dossier sur la branche ne prouve pas qu'Opus l'a consulté.


## Mise à jour — 1er janvier 2027, 22 h (Cameroun)

La photo maîtresse a été récupérée depuis la Bibliothèque ChatGPT avec succès dans l'environnement de travail et son contenu visuel a été vérifié. Elle montre bien le géomètre de face avec son équipement ; elle reste donc strictement privée et ne doit jamais être ajoutée au dépôt public. Cette récupération confirme que le fichier source est disponible pour le prochain cycle ImageGen. Elle ne prouve pas encore que la photo a été injectée comme référence dans ImageGen. Aucun nouvel essai d'image n'est lancé ce soir : les trois générations exploratoires déjà documentées pour le cycle du 1er janvier sont terminées, conformément à la limite de trois essais par image et par soir et à la consigne de ne pas poursuivre ces essais ce soir.


## Cycle de rattrapage — 1er janvier 2027, après réception de la nouvelle référence 19/20

La nouvelle image envoyée par le propriétaire est reconnue comme référence visuelle maîtresse de travail. Elle montre le géomètre de face : elle reste privée et ne doit pas être ajoutée au dépôt public. L'injection de cette pièce jointe comme référence ImageGen n'est pas techniquement attestée par les retours de génération.

### Image 1 — `1-borne-et-chaussure`

Trois essais effectués (limite du soir atteinte). Aucun n'est admissible.

- `outdoor_close_up_scene_in_a_grassy_red_dirt_field.png` — 1448 × 1086, 3 814 617 octets. Meilleur essai, estimé à **14/20** : cadrage au ras du sol et présence de la chaussure et de la borne, mais chaussure beige au lieu de cuir gris foncé, borne visiblement trop haute par rapport à la chaussure, décor sans maïs et référence maîtresse non vérifiable dans l'injection. Rejet.
- `a_bright_outdoor_professional_surveyor_scene_in_a.png` — 1448 × 1086, 3 146 161 octets. Rejet : visage visible et scène sans rapport avec le cadrage demandé.
- `a_crisp_bright_daytime_outdoor_surveyor_scene_in.png` — 1448 × 1086, 3 220 868 octets. Rejet : visage visible et scène sans rapport avec le cadrage demandé.

### Image 2 — `2-mesure`

Trois essais effectués (limite du soir atteinte). Les trois montrent le visage du géomètre, ce qui entraîne un rejet immédiat. Ils montrent aussi une borne peinte en rouge, interdite par la fiche de fidélité, et un décor différent du champ de maïs demandé. Fichiers : `a_bright_outdoor_field_survey_scene_a_clear_real.png`, `a_bright_sharp_realistic_outdoor_field_surveying.png`, `outdoor_daytime_field_surveying_scene_a_realistic.png`. Aucun score n'est calculé en raison du rejet immédiat pour visage visible.

### Image 3 — `3-accroupi`

Un premier essai exploratoire a été produit : `a_clear_realistic_outdoor_fieldwork_scene_bright.png`. Rejet immédiat : visage visible, borne peinte en rouge et cadrage non conforme (la demande impose un cadre coupé à la base du cou, sans tête ni menton). Aucun score n'est calculé. Un seul essai a été consommé pour cette image.

### État de livraison

- `manifeste.json` reste `[]` : aucune image n'atteint le seuil de 19/20 ni les contrôles de scène.
- Aucun PNG rejeté, aucune photo maîtresse et aucune image montrant le visage du géomètre n'ont été poussés.
- Les fichiers générés restent dans l'environnement de cette conversation ; ils ne sont pas des livrables du dépôt.
- La génération a été interrompue après les limites d'essais atteintes pour les images 1 et 2. Les images 3 à 6 restent à produire.
- Blocage à corriger avant reprise : imposer la vue arrière ou le cadrage sans tête dès le premier jet, utiliser la tenue noire/gris clair définie dans `FIDELITE.md`, une borne en béton brut non peinte de 15–20 cm et le champ de maïs, et vérifier explicitement l'usage de la photo maîtresse.
