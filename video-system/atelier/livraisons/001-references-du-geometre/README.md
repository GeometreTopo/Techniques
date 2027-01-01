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
