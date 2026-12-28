# Sujets hors calendrier : l'actualité et la réserve

**Le programme de chaque jour est dans `calendrier/calendrier.json`** (25 décembre 2026 au 31 mars 2027 ; `python3 moteur/planning.py jour`). Ici : ce qui peut prendre la place d'un jour, et les idées en attente.
**« À vérifier » se lit à la source avant d'écrire une ligne de script.** Un sujet sort de la liste quand sa vidéo est programmée.

**Dates limites** : la 017 (fêtes) et la 018 (vendeur pressé) doivent être en ligne sur les trois comptes avant le 31 décembre 2026 ; à contrôler les nuits du 25 et du 28.

## Actualité et idées
0. **Payez par virement : vos droits d'enregistrement baissent en 2027** (loi de finances 2027, article 543 du Code général des impôts). Si **tout** le prix est payé par virement
   ou par un autre moyen électronique : 6 % au lieu de 10 % (immeuble urbain bâti), 3 % au lieu de 5 % (terrain urbain nu, immeuble rural bâti), 1,5 % au lieu de 2 % (terrain rural nu).
   Sinon, les anciens taux restent (exposé des motifs, § 272). Notre calcul, à signaler comme exemple : un terrain urbain nu de 10 millions, 300 000 FCFA au lieu de 500 000.
   Sources lues : projet de loi de finances 2027, version finale (dgb.cm, déc. 2026) et exposé des motifs (plateformeparlementaire.cm). Voté le 9 décembre 2026.
   **Promulguée : loi n° 2026/006 du 24 décembre 2026** (prc.cm, lu le 28 décembre). Le fichier de la Présidence n'a que la première et la dernière page : 91 articles, comme le projet, mais une phrase de la dernière page a changé. Le texte
   voté de l'article 543 n'est donc **pas encore lu**. À chaque cycle, chercher le texte complet : `curl -s "https://www.dgb.cm/wp-json/wp/v2/media?search=finances%202027&per_page=10&_fields=date,source_url"`, prc.cm (actes, lois), impots.cm
   (circulaire LF 2027). **Dès qu'il est en ligne : relire l'article 543 et les faits `F1` à `F5`, puis sortir la vidéo au premier jour libre.** Suite naturelle de la 018. Style : Illustrepolice.
1. *(Le droit de bornage à 2 500 F l'are : vérifié dans la loi promulguée n° 2025/012, article 33, page 64 ; au calendrier le 19 janvier.)*
2. *(Japoma, « 700 titres annulés » : **retiré le 25 décembre**. Une lettre du ministère du 17 novembre 2026 rétablit les titres en cause, d'après la presse et la page Le Notaire. Ne rien en dire sans le communiqué officiel.)*
3. **Les « certificats d'abandon de droits coutumiers »** ne sont plus admis pour immatriculer (lettre-circulaire du 20 février 2026, point 2 ; fait `A5`). Style : Dossier.
4. **Taxe foncière des grands terrains** : 0,1 % jusqu'à 500 millions, 0,2 % jusqu'à un milliard, 0,3 % au-delà (loi de finances 2026, article C 53 ; faits `F3` et `F3B`). *Relire la loi de finances 2027 dès sa promulgation.* Style : Classique.
5. **La borne dans le maïs**, avec ses images du 24 décembre (`marque/borne/borne-terre-rouge.jpg`, `marque/personnages/homme-casquette/`) : on la cherche, on la trouve, on la mesure. Proche du 20 janvier (« Il a déplacé la borne d'un mètre ») : attendre avril.
6. **« Suivez le dossier » (plan-séquence)** : la caméra ne quitte jamais le dossier, du bureau du chef au cadastre, au notaire, à la conservation, jusqu'à la borne. Procédé relevé sur une page qu'il a envoyée
   (`references/liens-24-decembre.md`). Style : Maquette ou Blender. *À vérifier : l'ordre des étapes (vidéo 007).*
7. **Un papier contre une borne (« Métaphore »)** : une idée, un objet réel. Le vent emporte le papier de vente ; la borne ne bouge pas. Aucun texte, une phrase à la fin. 15 à 20 s. Style : Blender, avec la borne et la terre de la 020.
8. **1 230 titres fonciers retirés dans l'Océan** entre 2025 et 2026, sur environ 29 000 hectares (le360 Afrique, 7 décembre 2026 : `afrique.le360.ma/societe/cameroun-le-gouvernement-assainit-le-foncier-…`).
   *À vérifier : l'arrêté ou le communiqué du MINDCAF, pas la presse ; après Japoma (n° 2), rien sans le texte officiel.* Suite possible de la 009 (« titre retiré »). Style : Dossier.
9. **Combien de temps, combien d'argent pour un titre foncier ?** AllAfrica (juillet 2026) parle de 24 étapes, d'environ deux ans et de coûts qui peuvent atteindre 15 % de la valeur du terrain. *À vérifier : la source du chiffre ; ne jamais
   promettre un délai (« en moyenne »).* C'est la question que les gens posent le plus après « combien ça coûte ». Style : Pas à pas.

## Réserve : vidéos faites, à programmer si un cycle échoue
- 016 « Montrez-nous vos limites » (25 s) : redire le texte avec la voix E, recaler (`bande_son.py caler`), refaire le rendu.
- 014 avec la voix E (`014-un-piege-ne-se-voit-pas-voix-e`) : seulement si la version grand-père n'est pas parue.
