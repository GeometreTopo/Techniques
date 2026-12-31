# Le studio : notre Higgsfield, notre ElevenLabs

Demande du propriétaire (28 décembre 2026) : « Tu vas analyser Higgsfield pour construire un système identique, fais des recherches et optimise le moteur de production vidéo ; de même tu vas analyser ElevenLabs et tu vas produire un
système qui fournit les meilleures voix. » Puis : « créer un programme de mardi à samedi à 3 h 30 pour 30 min de travail et dimanche 2 h de travail. Autonome. »

**Le but** : une image et un mot (« orbite », « avancée », « vertige ») donnent un plan de cinéma ; un texte et un nom de voix donnent une voix off sans défaut. Gratuit, chez nous, publiable par une entreprise.

## Une séance
Mardi à samedi : **30 minutes**. Dimanche : **2 heures**. L'heure de départ se lit avec `date`, et l'on s'arrête à la fin du temps, même au milieu d'une étape.
1. `git fetch`, fusion simple de `claude/video-production-system-izs0tn`. Lire cette page et le bas du carnet (`studio/CARNET.md`), rien d'autre sans besoin.
2. Prendre **la première étape non cochée**. Une seule en semaine. Trop longue ? La couper en deux ici, et faire la première moitié.
3. Construire le minimum qui marche, avec un essai qui se relance (`python3 studio/test_….py`). Regarder ou mesurer le résultat : une planche, une mesure de son, une réécoute par Whisper.
4. Cocher l'étape si, et seulement si, son « fini quand » est vrai. Écrire trois lignes dans `studio/CARNET.md` : fait, mesuré, à reprendre.
5. Commit, fusion, push. Le dimanche : envoyer au propriétaire le résultat de la semaine (une vidéo ou un son, trois lignes en français). En semaine : rien, sauf un blocage que lui seul peut lever.

**Économie** : ce chantier partage la limite d'usage hebdomadaire de Claude avec les vidéos du calendrier, qui passent d'abord. Peu de lectures, sorties courtes, une attente par calcul, aucun agent supplémentaire, aucune page Web relue deux fois.

**Limites** : tout dans `video-system/studio/` ; ne toucher à `moteur/` que lorsqu'une étape le dit, avec les tests du moteur relancés. Ne rien publier, ne toucher ni au calendrier, ni à Buffer, ni aux jetons. Licences : Apache, MIT, BSD ou
équivalent, usage commercial permis pour le code **et** pour le modèle ; noter chaque licence lue dans `studio/LICENCES.md`. Aucune dépense. Aucune voix copiée sans l'accord de la personne, jamais une voix d'ElevenLabs. Images d'essai : nos décors et
personnages générés, ou ses images de terrain déjà versionnées, sans visage. Les règles de `CLAUDE.md` et de `AGENTS.md` s'appliquent.

## Ce qui existe déjà
**Tout se commande par `studio/studio.py`** (31 décembre 2026, à sa demande, avec la méthode CLI-Anything) : `etat`, `catalogue`, `consigne`, `image`, `juge`, `retouche`, `nettete`, `plan`, `animer`, `voix`, `bruit`, `film`, `controle`, `refaire`. Essai : `test_studio.py`. Ce que fait chaque service
imité : `SERVICES.md`. Un outil nouveau s'ajoute dans le tableau `OUTILS` de `studio.py`, avec sa licence et un point dans l'essai.
Plans : `moteur/reel.py` (zooms, arrêt sur image), `moteur/cinema.py` (ralenti fluide, grain, étalonnage), `moteur/detourage.py` (SAM 2.1), `docs/VIDEO-IA.md` (Wan 2.2 : 45 plans par jour ; Cosmos 3 : 2), Blender 5.2, agrandissement Real-ESRGAN.
Voix : `docs/VOIX-LIBRE.md` (VoxCPM2, Qwen3-TTS, Chatterbox, prises réécoutées par Whisper), catalogue `marque/voix-libre/catalogue.json`, bruitages Earshot, `moteur/controle_voix.py`.

## Semaine 1 : la caméra (comme les mouvements de Higgsfield)
- [x] 1. **Analyse de Higgsfield**, sur ses pages officielles : ses fonctions, une ligne chacune, en face ce que nous avons et ce qui manque. *Fini quand* `studio/ANALYSE.md` tient en 60 lignes et classe les manques par utilité pour nos vidéos.
- [x] 2. **Le relief d'une image** : Depth Anything V2 Small (vérifier sa licence) sur processeur. *Fini quand* une photo 1080 × 1920 donne sa carte de profondeur en moins d'une minute.
- [x] 3. **Premier mouvement, « avancée »** : `studio/plan.py image.jpg avancee --duree 3 -o plan.mp4`, déplacement en relief, 1080 × 1920, 30 i/s. *Fini quand* aucun trou ni bord déchiré ne se voit sur la planche.
- [x] 4. **Dix mouvements** dans `studio/mouvements.json` : recul, gauche, droite, montée, descente, orbite, plongée rapide, vertige, main tenue, regard qui se pose (sans flou : « Faut pas flouter », 30 décembre). *Fini quand* chacun passe le même contrôle que l'avancée.
- [ ] 5. **Les trous** derrière les objets : remplissage propre (LaMa ou équivalent libre), réglé pour ne rien inventer sur un visage, un appareil ou une borne.
- [ ] 6. *(dimanche)* **Le film des mouvements** (à lui montrer avant tout emploi sur ses images : « soit tu utilises les rush tel quel soit tu ne les utilise pas », 30 décembre ; **six lui sont montrés le 31 décembre**, sa réponse décide) : dix mouvements, leur nom à l'écran, sur ses images de terrain ; et leur emploi dans un storyboard (`"mouvement": "orbite"` dans les `plans` de `moteur/reel.py`). *Fini quand* une vidéo du calendrier peut
  s'en servir par un mot.

## Semaine 2 : la voix (comme ElevenLabs)
- [x] 7. **Analyse d'ElevenLabs**, même méthode, à la suite de `studio/ANALYSE.md`.
- [ ] 8. **Le banc d'essai** : dix phrases de notre métier dites par chaque voix du catalogue ; mots justes (Whisper large-v3), débit, niveau, souffle, blancs. *Fini quand* `studio/voix-mesures.json` classe les voix, et qu'on peut relancer le banc sur une nouvelle.
- [ ] 9. **Le dictionnaire de prononciation** : Géomètre Topo, MINDCAF, FCFA, m², nombres, articles de loi, villes. *Fini quand* les dix phrases difficiles passent sans une faute sur les deux voix les plus employées (E et F).
- [ ] 10. **Le jeu** : pauses, mots appuyés, ton d'une phrase, écrits dans le script et traduits pour chaque moteur.
- [ ] 11. **La meilleure de trois prises**, choisie par les mesures, puis le mastering : souffle, sifflantes, niveau à −16 LUFS, crête à −1,5 dB. Y joindre le nettoyage du vent et du bruit de ses rushes parlés.
- [ ] 12. *(dimanche)* **L'écoute à l'aveugle** : le même texte par nos cinq meilleures voix, sans leur nom, envoyé au propriétaire. Sa préférée devient la voix par défaut.

## Semaine 3 : les plans générés
La chaîne complète et ses preuves : `ANALYSE.md`, « Notre système : six ateliers en ligne ». Les deux premières étapes servent à toutes les suivantes.
- [ ] 13 a. **La consigne enrichie** : `studio/consigne.py` prend une phrase et une fiche (sujet, action, décor, caméra, lumière, matières), y ajoute nos règles (`atelier/FIDELITE.md` : tenue, matériel, borne ; aucun texte) et rend la consigne en anglais. *Fini quand* la
  même scène, même graine, gagne au moins 3 points sur 20 par rapport à la phrase seule, sur trois scènes. *Le 31 décembre* : outil écrit ; le juge, à l'aveugle, donne 7 à la phrase seule et 15 à la consigne complète : **une scène sur trois**.
- [x] 13 b. **L'image clé, chez nous** : Ming-Image 0.2 (licence MIT, premier des modèles ouverts) dans notre moteur stable-diffusion.cpp ; sans quota, fond transparent possible pour les personnages « Figé ». *Fini quand* `studio/image.py` rend une image verticale jugée à 16 sur
  20 ou plus sans retouche, et que sa durée est notée. *Le 30 décembre* : outil écrit et vérifié (`installer-image.sh`, `image.py`, `test_image.py`), 26 min par image ; 17 sur 20 atteint, mais avec une retouche du récepteur. *Le 31 décembre* : une scène à deux personnes réussie du premier coup (`essais/13b-grand-pere.jpg`), 20 sur 20 au juge, 24 min.
**En attente, décision du propriétaire du 30 décembre** : images de Wan 2.2 et de Klein « inacceptables », style « Figé réel » arrêté jusqu'à nouvel ordre. Les étapes 13, 14, 15 et 17 attendent un autre modèle : un seul plan, à lui montrer d'abord. Passer à la 13 a, à la 13 b
(images pour les autres styles, à lui montrer aussi) et à la 16. **Le 31 décembre** : deux plans de **Cosmos 3** (NVIDIA, `studio.py animer`, deux par jour) lui sont montrés. S'il l'accepte, reprendre la 13 avec lui ; d'ici là, ne rien en faire dans un film.
- [ ] 13. **Plans générés en série** *(en attente ; prévu avec Wan 2.2, refusé)* : une liste d'images et de mouvements, le quota du jour tenu dans un fichier, reprise le lendemain sans rien perdre.
- [ ] 14. **Le même personnage d'un plan à l'autre** : ressemblance mesurée entre l'image de départ et la dernière image ; un plan qui dérive est refusé. Avec **le juge** : une note sur 20 et une correction écrite à chaque essai, trois reprises au plus, la meilleure gardée. *Le 31 décembre* : `juge.py` note une image contre sa consigne et dit ce qui dérive dans un plan ; reste la boucle des reprises.
- [x] 15. **La finition** (31 décembre) : `nettete.py` agrandit sans repeindre (RealPLKSR, licence MIT : plus près du vrai que l'agrandissement simple, couleurs intactes), Real-ESRGAN pour les plans générés, puis `moteur/cinema.py` pour les 30 images par seconde. Un plan de 480 × 832 à 24 i/s
  tient à côté de nos plans 1080 × 1920 ; 14 min de calcul pour 4 s. Preuves : `essais/15-nettete.jpg`, `essais/13-cosmos3.jpg`. SeedVR2 3B refusé le 30 décembre (`essais/15-seedvr2.jpg`).
- [ ] 16. **Les effets de coupe** : cinq raccords (balayage, zoom à travers, éclat de lumière, masque d'objet, arrêt net), commandés par un mot.
- [ ] 17. **Essai en vraie grandeur** : une vidéo du calendrier en « Figé réel », images de GPT animées par le studio. Comparer sa durée regardée aux autres.
- [x] 18. **Un texte, un clip** (31 décembre) : `studio.py film scenes.json` : une image et un mouvement par phrase, la voix, les bruits, la musique, les mots à l'écran, le contrôle. Sept phrases, 20 s : une demi-heure la première fois, une minute et demie pour corriger une scène.

## Semaine 4 : le tout, simple à commander
- [ ] 19. **L'anglais** : deux voix, le même contrôle, pour la diaspora.
- [ ] 20. **Le doublage** : une de nos vidéos en français, redite en anglais, calée sur l'image.
- [ ] 21. **La musique et les bruitages** par une phrase (Earshot, `moteur/orchestre.py`). *Le 31 décembre* : les bruitages sont faits (`studio.py bruit`) ; reste la musique.
- [ ] 22. **Le catalogue** : les mouvements et les voix sur une page privée, à voir et à écouter d'un doigt ; il commande par un commentaire.
- [ ] 23. *(dimanche)* **Bilan** : ce que nous faisons aussi bien que Higgsfield et ElevenLabs, ce que nous ne savons pas faire, et la suite de cette feuille.
