# Cycle quotidien : une vidéo originale par jour, sans validation

Mandat du propriétaire, 24 décembre 2026 (sa consigne n° 13, « Autonomie opérationnelle ») :
- « Tu n'as pas besoin de me demander de valider chaque idée, chaque sujet, chaque scénario ou chaque vidéo avant d'avancer. »
- « Ton objectif est de produire et programmer **exactement une nouvelle vidéo par jour**. » « Ne sacrifie jamais la qualité pour respecter artificiellement une quantité. »
- « Ton cycle de travail quotidien commence à **03h00, heure du Cameroun**. » « Y compris lorsque je ne suis pas connecté. »
- « Ne suspends pas une publication simplement parce que je n'ai pas répondu à une proposition. »
- « Une information juridique non vérifiée ne doit jamais être présentée comme une vérité légale établie. »
- « Si une difficulté technique empêche la production ou la programmation, ne prétends pas que le travail a été effectué. »

Les sections 1 à 12 de sa consigne ne nous sont pas parvenues : s'il les envoie, compléter ce protocole. Restent valables sans exception les règles de `CLAUDE.md` :
marque, rien d'inventé, licences des voix, pas de dépense, visage du propriétaire, clients, GPS, jetons. `delete_post` seulement à sa demande.

Une seule tâche planifiée lance le cycle, chaque nuit à 2 h 58 (`CRON_TZ=Africa/Douala`), dans la session du studio.

## 1. Contrôler la veille (10 min)
1. `git fetch` puis fusion simple ; `bash installer.sh`, `installer-voix-libre.sh`, `installer-voix-studio.sh`, `installer-plugins.sh` (rien à faire si le conteneur est le même).
2. Buffer, `list_posts` (`scheduled`, `draft`, `error`) : traiter toute erreur ; `python3 moteur/publier.py --rattrapage` (Reels Instagram manqués) ; noter les liens des vidéos
   parues dans `projets/<p>/publications.json`.
3. **Ne jamais basculer un brouillon marqué « attente » dans `tiktok/calendrier.json`** (il attend l'accord du propriétaire ; au 24 décembre : celui du 29).
   TikTok : dès qu'une place se libère (10 publications programmées au plus), basculer le brouillon le plus proche : `edit_post`, `saveToDraft: false`,
   `mode: customScheduled`, même date, `metadata.tiktok.isBrandOrganic: true`.
4. `python3 moteur/statistiques.py --jours 14`, et `TIKTOK_LIST_VIDEOS` (Composio) : vues, durée regardée, part des gens encore là à 3 s et à 10 s, partages, commentaires.
   Écrire **une leçon** dans le compte rendu : pourquoi cela a marché, ou non, et ce qu'on change. Ne pas recopier une vidéo qui a marché.
5. `moteur/veille-h3.sh` : l'alerte que le propriétaire a demandée sur la licence de MiniMax H3. S'il répond « ALERTE », le lui dire en premier dans le message du jour (`docs/VIDEO-IA.md`).

## 2. Chercher (30 à 45 min)
Dans l'ordre, avec la recherche de Claude (gratuite), jamais les recherches payantes de Composio :
- **Textes** : prc.cm (lois, décrets, ordonnances), dgb.cm et minfi.gov.cm (lois de finances et exposés des motifs), MINDCAF, FAOLEX, Journal officiel OHADA, coursupreme.cm.
- **Actualité** : Cameroon Tribune, allAfrica (Cameroun), Investir au Cameroun, EcoMatin, Journal du Cameroun, camer.be, 237online. La presse donne l'idée, **le texte officiel donne la preuve**.
- **Terrain** : ses dernières vidéos et photos, **à commencer par son Google Drive** (`references/banque-images.md` : lire le dossier, employer d'abord les fichiers nouveaux, mettre
  l'inventaire à jour), les commentaires reçus, les questions qui reviennent. Les images de terrain sont ce que le public regarde le plus.
- **Publications semblables** : YouTube (`uvx yt-dlp --flat-playlist … "ytsearch10:…"`, qui refuse parfois), TikTok et Facebook par la recherche du Web : ce qui est déjà dit, ce qui manque.

Tout sujet intéressant va dans `journal/sujets.md`, avec sa source et ce qui reste à vérifier.

## 3. Choisir (5 min)
- Lire `journal/conseils-facebook.md` (les conseils de l'assistant Facebook, transmis par le propriétaire) : appliquer ceux qui sont retenus et noter le résultat.
- Lire `journal/historique.md` : jamais un message déjà donné. Un même thème peut revenir avec un autre angle après 30 jours.
- Préférer, dans l'ordre : ce qui touche les gens cette semaine (saison, loi nouvelle, affaire publique) ; ce qui est utile tout de suite ; ce qui émeut. Le sujet doit tenir en une phrase.
- **Style** : le mieux adapté dans `marque/styles/CATALOGUE.md`, jamais le même deux jours de suite.
- Affaires en justice et personnes nommées : rester sur le fait public et la leçon utile, sans accuser personne.

## 4. Produire (1 h à 1 h 30)
Skill `video-motion-geometre-topo`. En plus :
- **20 à 35 s.** Mesuré sur la Page : les vidéos de 15 à 30 s sont les plus vues, et la moitié du public part entre 4 et 9 s. **L'essentiel se montre dans les 8 premières secondes.**
- Titre lisible dès la première image, sans couverture en ouverture.
- Voix **E** (`voxcpm-femme`), gratuite et publiable. Les voix Fish et ElevenLabs restent interdites de publication tant que leur offre est gratuite.
- Un nouveau personnage ou décor se garde dans `marque/personnages/` : il servira encore.

## 5. Contrôler (15 min) : un seul « non » et la vidéo n'est pas programmée
- [ ] Chaque affirmation de droit, de prix ou de délai a son texte officiel, lu à la source ; la référence affichée est exacte.
- [ ] Aucun nom, visage réel, position ni document de client.
- [ ] Planche de contrôle regardée : rien de coupé ni superposé, pas deux scènes semblables de suite, logo net, marque « Géomètre Topo ».
- [ ] `controle_voix.py` : tous les mots entendus. Son entre −16 et −14 LUFS, crête à −1,5 dBTP au plus.
- [ ] Message différent de tous ceux de `journal/historique.md`.
- [ ] Texte du post : aperçu court, contact, phrase Orange Money, hashtags (5 au plus sur TikTok).

Une vidéo refusée se corrige. Si la correction n'aboutit pas dans la nuit, on programme une vidéo de la **réserve** (`journal/sujets.md`, « Réserve ») et on le dit.

## 6. Programmer (10 min)
- **Une vidéo par jour, le même jour sur les trois plateformes** : premier jour sans vidéo sur Facebook et Instagram. Un sujet d'actualité prend le jour le plus proche ; la vidéo qui
  s'y trouvait, si elle est de nous et intemporelle, recule d'autant.
- **Un sujet de saison a une date limite** (le propriétaire, 24 décembre : la vidéo des fêtes « doit absolument partir avant janvier 2027 ») : il passe devant les autres et sort
  avant la fin de la saison sur les trois comptes. Si un réseau échoue, la republier avant cette date. Date passée : abandonner le sujet.
- **Heure** : 18 h (les sorties du soir font le plus de vues), 7 h le samedi. À revoir chaque mois avec `statistiques.py`.
- Marche à suivre : `docs/PUBLICATION.md`, « Programmer une nouvelle vidéo ». Sur TikTok, la nouvelle vidéo prend la place de l'ancienne vidéo du jour, qui passe au premier jour
  libre après la dernière : `python3 moteur/noter.py projets/<p> "AAAA-MM-JJ HH:MM" --ancienne` donne la publication à déplacer et sa nouvelle date.
  Une fois tout programmé, `noter.py` avec les identifiants de Buffer remplit `publications.json`, `tiktok/calendrier.json` et la ligne de `journal/historique.md`.
- **Étiquette « contenu IA » sur chaque vidéo** (décision du propriétaire, 24 décembre) : Facebook la reçoit par défaut ; dans Buffer, toujours `isAiGenerated: true` pour Instagram et TikTok.
  Seule exception : une vidéo de terrain brute, sans voix ni image créée par IA (`docs/PUBLICATION.md`, « Étiquette IA »). Images réalistes générées (comme la 019) : le dire aussi à l'écran et dans le texte.
- Pas de copie `instagram.mp4` dans le dépôt : à une vidéo par jour, il deviendrait trop lourd. Buffer garde la vidéo ; le storyboard et la voix permettent de la refaire.
- **Vérifier** : relire la publication chez Meta (`GET <id>?fields=scheduled_publish_time,published`) et dans Buffer (`get_post`, `status: scheduled`, `error: null`) avant d'écrire « programmée ».

## 7. Rendre compte (5 min)
1. `journal/AAAA-MM-JJ.md` : 1. sujet retenu · 2. recherches · 3. sources · 4. vidéo · 5. plateformes · 6. date et heure · 7. **statut réel** · 8. difficultés · leçon des statistiques.
2. `journal/historique.md` (ligne écrite par `noter.py`) et `journal/sujets.md` à jour. Dépôt public : aucun chiffre confidentiel, aucun nom.
3. Commit, push, puis envoyer la vidéo et la couverture au propriétaire (SendUserFile) avec un message court. **Ne lui demander aucune autorisation ordinaire.**

## 8. Si quelque chose bloque
| Blocage | Réaction |
|---|---|
| Limite d'usage de Claude atteinte | Le cycle s'arrête là et reprend au suivant. L'avance du calendrier (viser 7 jours) évite les jours vides |
| Voix trop longue ou modèle absent | `pere-age` (Chatterbox), puis la réserve |
| Canva refuse (quota gratuit de dessins atteint le 24 décembre 2026) | Qwen-Image, `--style fige` (`docs/IMAGES-IA.md`, 10 à 14 min par planche, sans quota), les personnages déjà faits, ou un style sans personnage |
| Buffer ou Meta refuse | Envoyer au propriétaire la vidéo, la couverture et le texte, avec l'heure à laquelle publier à la main ; le dire clairement |
| Jeton Meta mort (code 190), compte Buffer déconnecté | Le signaler tout de suite : lui seul peut le refaire |

Jamais deux publications le même jour sur le même compte, jamais de dépense, jamais d'annonce d'un travail non fait.
