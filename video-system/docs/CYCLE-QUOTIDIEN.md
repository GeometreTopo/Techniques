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
3. **Ne jamais basculer un brouillon marqué « attente » dans `tiktok/calendrier.json`** (il attend l'accord du propriétaire ; aucun depuis le 25 décembre).
   **Garée chez Meta** : la 019 (`1155288013794641`, remplacée par la 020), au 20 janvier 2027. La supprimer s'il le demande ; sinon la repousser de 25 jours avant cette date (Meta refuse plus de 30 jours).
   TikTok : dès qu'une place se libère (10 publications programmées au plus), basculer le brouillon le plus proche : `edit_post`, `saveToDraft: false`,
   `mode: customScheduled`, même date, `metadata.tiktok.isBrandOrganic: true`.
4. `python3 moteur/statistiques.py --jours 14`, et `TIKTOK_LIST_VIDEOS` (Composio) : vues, durée regardée, part des gens encore là à 3 s et à 10 s, partages, commentaires.
   Écrire **une leçon** dans le compte rendu : pourquoi cela a marché, ou non, et ce qu'on change. Ne pas recopier une vidéo qui a marché.
5. `moteur/veille-h3.sh` : l'alerte que le propriétaire a demandée sur la licence de MiniMax H3. S'il répond « ALERTE », le lui dire en premier dans le message du jour (`docs/VIDEO-IA.md`).

6. **La voix de Manon** (il a dit le 25 décembre « Manon pour le 29 ») : `get_credit_balance` (Fish Audio). Dès que l'offre n'est plus `free`, le son enregistré **après** ce moment se publie, même
   une fois l'offre arrêtée : redire la 020 avec Manon et la remplacer sur les trois réseaux avant le 29 décembre à 18 h (`projets/020-…/NOTES.md`), puis enregistrer d'avance les textes du calendrier.

## 2. Chercher (15 à 30 min)
Le sujet du jour est déjà au calendrier : on cherche ce qui a **changé** et ce qui **monte**.
Dans l'ordre, avec la recherche de Claude (gratuite), jamais les recherches payantes de Composio :
- **Textes** : prc.cm (lois, décrets, ordonnances), dgb.cm et minfi.gov.cm (lois de finances et exposés des motifs), MINDCAF, FAOLEX, Journal officiel OHADA, coursupreme.cm.
- **Actualité** : Cameroon Tribune, allAfrica (Cameroun), Investir au Cameroun, EcoMatin, Journal du Cameroun, camer.be, 237online. La presse donne l'idée, **le texte officiel donne la preuve**.
- **Terrain** : ses dernières vidéos et photos, **à commencer par son Google Drive** (`references/banque-images.md` : lire le dossier, employer d'abord les fichiers nouveaux, mettre
  l'inventaire à jour), les commentaires reçus, les questions qui reviennent. Les images de terrain sont ce que le public regarde le plus.
- **Publications semblables** : YouTube (`uvx yt-dlp --flat-playlist … "ytsearch10:…"`, qui refuse parfois), TikTok et Facebook par la recherche du Web : ce qui est déjà dit, ce qui manque.

- **Pages de confrères** (Le Notaire, Wilev Surveys) : quelles questions reviennent (`references/liens-24-decembre.md`) ; jamais leur texte ni leurs images.

Tout sujet intéressant va dans `journal/sujets.md`, avec sa source et ce qui reste à vérifier.

## 3. Suivre le calendrier de trois mois (10 min)
Demande du propriétaire, 25 décembre 2026 : « tout ce qui sera planifié doit être méticuleusement vérifié », « aujourd'hui, on a fait ceci, demain, on fait un autre genre ». Le calendrier va du 25 décembre 2026 au 31 mars 2027 :
`calendrier/calendrier.json` (un jour par ligne), `calendrier/faits.json` (ce qu'on a le droit de dire, avec la citation), `calendrier/textes/` (les textes officiels, à chercher avec `grep`).
1. `python3 moteur/planning.py` : le contrôle doit dire « Calendrier bon ». Puis `planning.py jour` : la fiche de la première vidéo prévue et pas encore programmée. Prendre les jours dans l'ordre et garder 5 à 7 jours d'avance.
2. **Relire chaque fait de la fiche** dans son texte, et chercher si une loi l'a changé depuis le 25 décembre. Un fait douteux : on retire la phrase, ou la vidéo. Un fait nouveau entre d'abord dans `faits.json`, avec son texte dans `textes/`.
3. **Vidéos filmées** (`"film"`) : « je t'enverrai souvent des vidéos filmées à partir de caméras ou pas » (25 décembre). Ses vidéos arrivent dans la conversation ou dans son Drive, quand il veut : les regarder, choisir le jour du
   calendrier qui leur va le mieux et l'avancer s'il le faut, sans le lui demander. Rien deux jours avant une sortie : employer `"repli"`, sans le relancer plus d'une fois.
4. **Style GTA** (20 janvier, 6 et 22 février, 13 mars ; en partie les 31 janvier, 28 février et 21 mars) : commencer trois nuits avant, à côté des vidéos courtes. Décor, homme, récepteur et borne de la 020 sont prêts (`projets/020-…/NOTES.md`).
5. **L'actualité passe devant** : loi promulguée, affaire publique, question qui monte. Échanger les dates dans `calendrier.json`, puis relancer le contrôle ; un jour qui porte un `"fort"` (fête, journée mondiale) ne bouge pas. En attente : la loi de
   finances 2027 (`journal/sujets.md`, sujet 0) ; dès qu'elle est promulguée, relire aussi `F1` à `F5`.
6. Lire `journal/conseils-facebook.md` et la leçon de la veille : elles changent la manière de faire, pas le message. Deux vidéos d'un même style très mal regardées : essayer un autre style au jour suivant, et le noter.
7. Le 15 mars au plus tard : préparer le trimestre suivant de la même façon (questions vues chez les autres, faits vérifiés, styles alternés).
Affaires en justice et personnes nommées : rester sur le fait public et la leçon utile, sans accuser personne.

## 4. Produire (1 h à 1 h 30)
Skill `video-motion-geometre-topo`. En plus :
- **20 à 35 s.** Mesuré sur la Page : les vidéos de 15 à 30 s sont les plus vues, et la moitié du public part entre 4 et 9 s. **L'essentiel se montre dans les 8 premières secondes.**
- Titre lisible dès la première image, sans couverture en ouverture.
- Voix **E** (`voxcpm-femme`) pour expliquer, voix **F** (`voxcpm-femme-percutante`) pour frapper (GTA, Bande-annonce, Illustrepolice) : gratuites et publiables. **VoxCPM2 tourne seul** (10,8 Go de mémoire). Les voix Fish et ElevenLabs restent interdites de publication tant que leur offre est gratuite.
- Un nouveau personnage ou décor se garde dans `marque/personnages/` : il servira encore.

## 5. Contrôler (15 min) : un seul « non » et la vidéo n'est pas programmée
- [ ] Chaque affirmation de droit, de prix ou de délai a son texte officiel, relu cette nuit ; la référence affichée est exacte ; `planning.py` dit « Calendrier bon ».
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
  Une fois tout programmé, `noter.py` avec les identifiants de Buffer remplit `publications.json`, `tiktok/calendrier.json`, la ligne de `journal/historique.md` et le jour du calendrier.
- **Étiquette « contenu IA » sur chaque vidéo** (décision du propriétaire, 24 décembre) : Facebook la reçoit par défaut ; dans Buffer, toujours `isAiGenerated: true` pour Instagram et TikTok.
  Seule exception : une vidéo de terrain brute, sans voix ni image créée par IA (`docs/PUBLICATION.md`, « Étiquette IA »). Images réalistes générées (comme la 019) : le dire aussi à l'écran et dans le texte.
- Pas de copie `instagram.mp4` dans le dépôt : à une vidéo par jour, il deviendrait trop lourd. Buffer garde la vidéo ; le storyboard et la voix permettent de la refaire.
- **Vérifier** : relire la publication chez Meta (`GET <id>?fields=scheduled_publish_time,published`) et dans Buffer (`get_post`, `status: scheduled`, `error: null`) avant d'écrire « programmée ».

## 7. Rendre compte (5 min)
1. `journal/AAAA-MM-JJ.md` : 1. sujet retenu · 2. recherches · 3. sources · 4. vidéo · 5. plateformes · 6. date et heure · 7. **statut réel** · 8. difficultés · leçon des statistiques.
2. `journal/historique.md` (ligne écrite par `noter.py`) et `journal/sujets.md` à jour. Dépôt public : aucun chiffre confidentiel, aucun nom.
3. **Sa page du calendrier** : `python3 moteur/planning.py page`, puis mettre à jour l'artefact « Calendrier des vidéos » (`list_artifacts`, puis `publish_files` avec son `slug` et sa `base_version`, fichier `sortie/calendrier/calendrier.html`
   servi sous `index.html`). Il est privé : lui seul le voit. Un commentaire qu'il y laisse arrive dans cette session.
4. **Le site** (dépôt privé `GeometreTopo/site-geometre-topo`, à relier par `add_repo` ; lire son `CLAUDE.md`) : **rien que du réel** (sa correction du 25 décembre) : seule une vidéo qu'il a filmée entre dans
   `src/data/videos.ts` (boucle faite par `scripts/plans-reels.sh`, lien Facebook, la plus ancienne sort) ; jamais un film dessiné, en Blender ou par IA. Ses nouvelles photos de terrain vont dans `photos/originals/`, visages floutés, sans position GPS.
   Un fait nouveau du calendrier qui répond à une vraie question devient une question du site. S'il y a eu un changement : `npm test`, `npm run build`, commit, `npm run publier`, `npm run indexnow`. Vérifier que le bipeur est vert :
   `gh api repos/GeometreTopo/site-geometre-topo/actions/runs?per_page=3 --jq '.workflow_runs[].conclusion'`.
5. Commit, push, puis envoyer la vidéo et la couverture au propriétaire (SendUserFile) avec un message court. **Ne lui demander aucune autorisation ordinaire.**

## 8. Si quelque chose bloque
| Blocage | Réaction |
|---|---|
| Limite d'usage de Claude atteinte | Le cycle s'arrête là et reprend au suivant. L'avance du calendrier (viser 7 jours) évite les jours vides |
| Voix trop longue ou modèle absent | `pere-age` (Chatterbox), puis la réserve |
| Canva refuse | Le 26 décembre, le dessin passait et seule la création de page était refusée : poser l'image dans notre page de travail puis l'exporter (`marque/personnages/SOURCE.md`, « Pour la 022 »). Si le dessin lui-même est refusé : les personnages déjà faits, ou Qwen-Image, `--style fige` (10 à 35 min par planche, poses parfois différentes) |
| Calcul Blender long (Maquette, GTA) | Le lancer d'abord, image par image, puis travailler à côté : il reprend où il s'est arrêté (`projets/022-…/NOTES.md`) |
| Buffer ou Meta refuse | Envoyer au propriétaire la vidéo, la couverture et le texte, avec l'heure à laquelle publier à la main ; le dire clairement |
| Jeton Meta mort (code 190), compte Buffer déconnecté | Le signaler tout de suite : lui seul peut le refaire |

Jamais deux publications le même jour sur le même compte, jamais de dépense, jamais d'annonce d'un travail non fait.
