# Publication sur Facebook, Instagram et TikTok

Comptes visés (`marque/marque.json`, section `"reseaux"`) : la **Page Facebook « Géomètre Topo »** et le compte Instagram
**@geometre_topo_**. Avant chaque envoi, `moteur/publier.py` vérifie que le jeton ouvre bien ces deux comptes. Sinon, il n'envoie rien.

## Règles
- On publie à la demande du propriétaire, et **chaque jour par le cycle autonome** qu'il a demandé le 24 décembre 2026 (`docs/CYCLE-QUOTIDIEN.md`), après le contrôle qualité.
- La première fois, faire un essai invisible (`--essai`) : un brouillon sur Facebook, et une vidéo envoyée sur Instagram mais pas publiée.
- Tout envoi est noté dans `projets/<p>/publications.json` (identifiants et liens publics), qui se versionne.
- Le jeton ne passe jamais dans la conversation ni dans le dépôt.

## Mise en place (une seule fois, par le propriétaire, gratuite)
1. Passer @geometre_topo_ en compte professionnel (Entreprise), puis le relier à la Page Géomètre Topo :
   sur la Page, Paramètres → Comptes liés → Instagram.
2. Ouvrir un compte développeur sur developers.facebook.com, avec le compte qui administre la Page.
   Créer l'app « Geometre Topo Publication » (developers.facebook.com/apps/creation : Autre, puis Entreprise).
   Pas d'examen Meta : le propriétaire administre l'app, la Page et le compte.
3. Obtenir le jeton de Page :
   - dans l'Explorateur de l'API Graph, demander un token utilisateur avec ces autorisations : `pages_show_list`,
     `pages_read_engagement`, `pages_manage_posts`, `instagram_basic`, `instagram_content_publish`, `business_management`,
     `ads_read` (exigée quand la Page est gérée dans un portefeuille Business), et pour les statistiques (vues, temps de
     visionnage, abonnés) `read_insights` et `instagram_manage_insights` (ajoutées le 19 décembre 2026) ;
   - dans la fenêtre de Meta, cocher la Page Géomètre Topo et, si Meta le propose, @geometre_topo_. Le 19 décembre, Meta
     n'a proposé que la Page : l'accès à Instagram passe alors par elle. Contrôle dans le Débogueur, partie « Granular
     Scopes » : les lignes `instagram_*` doivent porter le numéro du compte Instagram (17841431673531775) ;
   - dans le Débogueur de token d'accès, cliquer sur « Extend Access Token », puis coller le jeton prolongé dans le champ
     du jeton de l'Explorateur ;
   - lancer `me/accounts?fields=name,access_token,instagram_business_account` ;
   - garder l'`access_token` de la Page « Géomètre Topo » (il commence par EAA, sans guillemet ni espace). La liste
     contient d'autres Pages, dont « Géomètre Topographe » : ne pas les confondre. Le jeton du profil personnel ne
     convient pas : `publier.py` le refuse (« le jeton ouvre … pas la Page ») et il expire au bout de 60 jours environ.
     Le Débogueur doit indiquer Type « Page » et « Expire : Jamais ».
4. Passer l'app **en ligne** (Live). En mode Développement, Meta ne montre les publications qu'aux personnes qui ont un rôle
   dans l'app. Dans Paramètres de l'app → Général :
   - URL de la politique de confidentialité : `https://geometre-topo.vercel.app/confidentialite` ;
   - suppression des données : « URL des instructions », même lien ; catégorie : Entreprises et pages ;
   - cliquer sur « Enregistrer les modifications » **avant** de basculer « Mode de l'application » sur Live.
     Sinon Meta répond « URL de Politique de confidentialité non valide ».
5. Enregistrer le jeton comme secret réseau de l'environnement, dans le formulaire sécurisé que Claude ouvre. Un formulaire
   par hôte, avec le même jeton et le préfixe Bearer :
   - `graph.facebook.com` : comptes et publications ;
   - `rupload.facebook.com` : envoi des fichiers. La doc Meta montre « OAuth », mais « Bearer » fonctionne
     (essai réussi le 10 décembre 2026) ;
   - `graph-video.facebook.com` : vidéos de plus de 90 s sur Facebook.

   Le propriétaire a choisi son environnement par défaut. Le secret sert donc à toutes ses sessions.
   Le 19 décembre 2026, le jeton refait (statistiques) a été enregistré sur `graph.facebook.com` seulement :
   `rupload.facebook.com` et `graph-video.facebook.com` gardent le jeton du 10 décembre, toujours valable.
   Contrôle : `curl -s https://graph.facebook.com/v27.0/me?fields=name` doit répondre « Géomètre Topo ».
   L'erreur `190 Bad signature` signale un jeton abîmé au copier-coller : rouvrir le formulaire et le recoller.

   À défaut, utiliser la variable d'environnement `META_PAGE_TOKEN` : le script pose alors lui-même l'en-tête.

Le jeton devient invalide si le mot de passe Facebook change ou si l'app est retirée. Il faut alors refaire les étapes 3 et 5.

## Commandes
```bash
python3 moteur/publier.py projets/<p> --verifier        # jeton, comptes, vidéo, texte : rien n'est envoyé
python3 moteur/publier.py projets/<p> --preparer        # sortie/<p>/publication-meta.mp4, hors ligne
python3 moteur/publier.py projets/<p> --essai           # brouillon Facebook + Instagram envoyé sans publication (24 h)
python3 moteur/publier.py projets/<p>                   # publie sur les deux
python3 moteur/publier.py projets/<p> --quand "2026-12-11 18:00"   # heure du Cameroun
python3 moteur/publier.py projets/<p> --conteneur <id>  # publie sur Instagram une vidéo déjà envoyée
python3 moteur/publier.py projets/<p> --url <adresse>   # Instagram va chercher la vidéo à cette adresse publique
python3 moteur/publier.py projets/<p> --copie-instagram # projets/<p>/instagram.mp4 (≤ 42 Mo), à versionner et pousser
python3 moteur/publier.py --rattrapage                  # Instagram : tout ce qui est paru sur Facebook et manque ici
python3 moteur/test_publications.py                     # contrôle hors ligne du rattrapage et du calendrier TikTok
```

Options :
- `--reseaux facebook` ou `--reseaux instagram` : publier sur un seul réseau.
- `--video` : choisir une autre vidéo source. Par défaut, c'est la pleine qualité, `sortie/<p>/video.mp4`.
- `--encore` : republier une vidéo déjà publiée. Sans cette option, le script refuse les doublons.

`--quand` programme Facebook chez Meta. **Instagram et TikTok se programment dans Buffer** : ils ne dépendent plus d'une
session, ni de la limite d'usage de Claude qui a fait manquer l'Instagram de la 005 le 21 décembre 2026.

## Programmer une nouvelle vidéo (même jour sur les trois plateformes)
1. **Facebook** : `python3 moteur/publier.py projets/<p> --reseaux facebook --quand "AAAA-MM-JJ HH:MM"`. La commande prépare
   aussi `sortie/<p>/publication-meta.mp4`, qui sert pour Buffer.
2. **Vidéo vers Buffer** (outils `mcp__Buffer__…`, connecteur de claude.ai) : `get_account` (organisation), `list_channels`
   (identifiants des comptes), puis `upload_asset` avec `file` (nom et taille exacte). Le conteneur envoie le fichier :
   `curl --fail-with-body -X PUT --data-binary @fichier "<adresse rendue>"` (100 Mo au plus, dans les 30 min). H.264
   seulement : TikTok ne prend pas l'AV1. Le même identifiant de vidéo sert aux deux réseaux.
3. **Instagram** : `create_post`, `schedulingType: automatic`, `mode: customScheduled`, `dueAt` en `+01:00`, texte de
   `publication.txt` tel quel, `metadata.instagram` : `type: reel`, `shouldShareToFeed: true`.
4. **TikTok** : même appel, avec **5 hashtags au plus** (« Maximum 5 hashtags ») et `metadata.tiktok` :
   `isBrandOrganic: true` (mention « Contenu promotionnel »). TikTok l'exige pour toute vidéo qui fait la promotion de sa
   propre entreprise ; sans elle, il peut retirer ou restreindre la vidéo. Elle ne réduit pas la diffusion (support.tiktok.com,
   « Promoting a brand, product, or service », lu le 22 décembre 2026).
5. **Couverture** : `thumbnailOffset` de la vidéo, en ms. Choisir sur une planche l'image où le titre se lit : Buffer
   n'accepte pas d'image à part (`cover_url` n'existe que par l'API Meta).
6. Noter dans `projets/<p>/publications.json` (`"etat": "PROGRAMME_BUFFER"`, identifiant, heure), commit, push.

- **Offre gratuite de Buffer** (lue le 21 décembre 2026) : 3 comptes reliés et **10 publications programmées par compte**, sans
  limite de durée. Au-delà, `saveToDraft: true` garde tout (vidéo, texte, date) ; on bascule quand une place se libère :
  `edit_post` avec `saveToDraft: false`, `mode: customScheduled` et la même date.
- **Facebook au-delà de 30 jours** : Meta refuse, Buffer accepte (canal de la Page, `metadata.facebook.type: reel`). Employé pour les 024 et 027 (1er et 8 février). `publications.json` : `"reseau": "facebook"`, `"buffer"`, sans `video_id` ;
  le rattrapage Instagram ne s'occupe que des vidéos publiées par Meta. `upload_asset` veut la taille **exacte** du fichier, à l'octet près.
- **Autorisations** (vérifié le 22 décembre 2026 dans le journal de la session) : les 45 demandes reçues par le propriétaire
  venaient de `create_post` (34) et `edit_post` (11), réglés sur « Always ask » dans son connecteur. Envois et lectures passent
  sans demande. Une règle `permissions.allow` dans `.claude/settings.json` n'y change rien (documentation de Claude Code,
  « Organization controls on connector tools »). Le réglage se fait une fois, par lui : https://claude.ai/customize/connectors/yours,
  Buffer, onglet **Permissions**, `create_post` et `edit_post` sur **Always allow**. Laisser `delete_post` tel quel (irréversible).
  **Fait par lui le 22 décembre 2026**, vérifié aussitôt : `edit_post` est passé en 0,5 s sans demande (`create_post` reste à
  vérifier à la prochaine nouvelle vidéo). Si une demande revient, le réglage a changé : l'appel attend alors son clic et bloque
  la session (14 h d'attente du 21 au 22 décembre).
- **Contrôle** : `list_posts` (statuts `scheduled`, `draft`, `error`). Pour TikTok, `TIKTOK_LIST_VIDEOS` (connecteur Composio)
  ne montre que les vidéos publiques.
- **Secours Instagram** : `publier.py --rattrapage` note le lien des Reels publiés par Buffer et publie par l'API Meta ceux qui
  sont en ligne sur Facebook et absents d'Instagram (rien si la vidéo a été annulée sur Facebook, anti-doublon intégré). Il lui
  faut la copie versionnée `projets/<p>/instagram.mp4` ou `video.mp4` : Instagram va la chercher à son adresse GitHub publique
  (accord du 15 décembre 2026). Pour une vidéo programmée par Buffer, cette copie n'est plus obligatoire.
- Le compte Buffer a été ouvert par le propriétaire le 21 décembre 2026. Ne pas noter son adresse e-mail dans ce dépôt public.
  Si un compte se déconnecte : https://publish.buffer.com/settings/channels.

**En cours jusqu'au 6 janvier 2027** (heures du Cameroun) : Facebook chez Meta, Instagram dans Buffer à la même heure.
TikTok continue jusqu'au 15 janvier, une vidéo par jour à 18 h (« Calendrier », plus bas).

| Vidéo | Publication | Facebook |
|---|---|---|
| 003 | mercredi 23 déc. 2026, 18 h | vidéo 2373729996720879 |
| 007 | samedi 26 déc., 7 h | vidéo 1012976784753882 |
| 008 | lundi 28 déc., 18 h | vidéo 1633621814726569 |
| 009 | mercredi 30 déc., 18 h | vidéo 1183099494298617 |
| 010 | samedi 2 janv. 2027, 7 h | vidéo 1928381197998287 |
| 011 | lundi 4 janv., 18 h | vidéo 1058250210630799 |
| 012 | mercredi 6 janv., 18 h | Reel 4752940128326551 |

**Une seule tâche planifiée** : `trig_01MBBGvkB1MH89m1abQ3YcUw` (session `session_01D2zg5UGqPdSNusNJgF97au`, à ne jamais archiver), chaque nuit à
2 h 58 depuis le 24 décembre : elle lance le cycle quotidien, qui commence par basculer les brouillons TikTok, traiter les erreurs de Buffer et lancer `--rattrapage`. Les 14 anciens rappels Instagram de la session du 20 décembre
(`session_01D2zg5WF6mzrd6qgjo3PRVp`) sont **désactivés** : ne pas les réactiver, ils feraient des doublons.
Ne pas reprendre pour Instagram la copie que rend Facebook (champ `source`) : elle est en 720p à 1,5 Mbit/s.

**Vidéo fournie par le propriétaire** (montée hors du moteur) : la placer dans `projets/<p>/video.mp4`, sans métadonnées,
avec `couverture.jpg` et `video.json` (`"couverture_en_ouverture"` : durée en secondes de la miniature au début). Le script
la copie dans `sortie/<p>/` si elle y manque. Pas besoin de `--rendre`. Exemples : `projets/006-on-fera-les-papiers-apres`,
`008` à `011`. Copie sans réencodage, qui garde l'image et le son d'origine et retire la vignette intégrée et les métadonnées :
```bash
ffmpeg -i fournie.mp4 -map 0:v:0 -map 0:a:0 -c copy -map_metadata -1 -movflags +faststart projets/<p>/video.mp4
```
Versionnée et poussée, elle sert de `video_url` à Instagram. Avant de programmer, comparer avec ce qui est déjà en ligne
(`{page}/videos`, `{ig}/media`) : la 011 avait déjà été publiée le 5 décembre 2026, sans sa miniature.

## Ce que fait le script
- **Vidéo envoyée.** C'est une copie `publication-meta.mp4` faite pour Meta : H.264 sans images B, GOP fermé de 2 s, AAC
  128 kbit/s 48 kHz stéréo, son et image regroupés par seconde, moov en tête, sans liste d'édition (Instagram les refuse)
  et sans vignette intégrée. Une copie plus ancienne, entrelacée image par image, est regroupée sans réencodage.
  Le script prévient si le storyboard a changé après le rendu : la vidéo n'est peut-être pas la dernière version.
- **Texte.** Il reprend `publication.txt` tel quel. Le script vérifie les limites d'Instagram : 2 200 caractères,
  30 hashtags, 20 mentions.
- **Miniature.** Facebook reçoit `couverture.jpg`. Instagram prend l'image à 0,3 s : c'est la couverture quand le
  storyboard a `couverture_en_ouverture`. Sans couverture en ouverture (vidéo qui commence en mouvement, comme la 012),
  `--copie-instagram` copie aussi `couverture.jpg` dans `projets/<p>/`, à versionner avec `instagram.mp4`. Instagram reçoit
  alors son adresse publique (`cover_url`) et la montre dans la grille du profil. Si Instagram refuse l'image, le nouvel
  essai s'en passe et prend la première image de la vidéo.
- **Doublon.** Juste avant de publier sur Instagram, le script lit les dernières publications du compte. Si l'une commence
  par le même texte (publiée à la main, par exemple), il ne publie pas et note `DEJA_SUR_LE_COMPTE` avec son lien.
- **Étiquette IA** (règles relues à la source le 24 décembre 2026 : help.instagram.com/761121959519495, support.tiktok.com « About AI-generated content »).
  - **Obligatoire** chez Meta et TikTok pour une image ou une vidéo réaliste **et pour un son réaliste** (« realistic-sounding audio ») créés par IA. Pas pour un dessin, une animation ou une retouche légère.
  - **Sans l'étiquette, Meta retire la vidéo des recommandations** (Reels et fil) ; à force, le profil entier peut en sortir. L'étiquette elle-même ne réduit pas la diffusion (TikTok l'écrit ; Instagram
    l'a dit à la presse le 2 décembre).
  - **Décision du propriétaire, 24 décembre 2026 : « Oui, mets l'étiquette IA partout ».** Toute vidéo avec une voix de synthèse ou des images générées la porte, sur les trois réseaux. Seules les vidéos
    brutes de terrain, sans voix ni image créée par IA, n'en ont pas (TikTok interdit d'étiqueter un contenu qui n'est pas de l'IA).
  - **Facebook** : posée par défaut par `publier.py` (`"etiquette_ia": true` ; `--sans-ia` pour une vidéo brute). Sur une publication déjà programmée ou parue : `POST /<id de la publication>` avec
    `is_ai_generated=true` ; Meta accepte et garde l'heure, mais ne permet pas de relire le réglage.
  - **Instagram et TikTok** : `isAiGenerated: true` dans Buffer, avant la parution. Ensuite, ni l'interface d'Instagram ni celle de TikTok ne permet de l'ajouter. Contrôle après parution sur Instagram :
    champ `is_ai_generated` de la publication.
  - Fait le 24 décembre : les 8 Reels Instagram et les 13 vidéos TikTok encore à venir, 8 Reels Facebook programmés et 9 déjà parus. Restent sans étiquette les 9 Reels Instagram et les TikTok déjà parus.

## Limites de Meta (documentation officielle, API v27.0)
- **Reels Facebook publiés par l'API :** 3 à 90 s, 30 par 24 h. Au-delà de 90 s, le script publie une vidéo classique de la Page.
  La programmation va de 10 min à 29 jours.
- **Reels Instagram :** 3 s à 15 min, 300 Mo au plus, 100 publications par 24 h. Une vidéo envoyée et non publiée expire après 24 h.
- **Envoi direct Instagram (resumable) :** Meta le réserve aux applications qui ont mis en place « Facebook Login for
  Business » (page Resumable uploads : « This is available only for apps that have implemented Facebook Login for
  Business »). Ce n'est pas le cas de notre application. Le 14 décembre 2026, 14 envois sans publication ont été refusés
  ou acceptés au hasard (`ProcessingFailedError: Request processing failed`, HTTP 400, non réessayable). Aucun seuil de
  taille, de durée, d'index ou d'entrelacement n'explique ces résultats. D'autres projets publics ont eu la même erreur
  depuis octobre 2026. L'envoi direct vers Facebook (Reels) n'est pas concerné.
- **Voie sûre pour Instagram : `video_url`.** Instagram va chercher la vidéo sur un serveur public (« We cURL the video
  using the passed-in URL, so it must be on a public server »). Essai du 14 décembre : la 006 prise dans le dépôt GitHub
  (`raw.githubusercontent.com`, adresse figée sur le commit) a été traitée en moins d'une minute. Le script prend cette
  voie tout seul avec la copie Instagram versionnée (`projets/<p>/instagram.mp4`), sinon avec la vidéo fournie et
  versionnée (`projets/<p>/video.mp4`), poussées telles quelles, ou avec `--url`. Sans copie versionnée, il tente l'envoi
  direct. Le 15 décembre, les copies des 002, 003, 004, 005 et 007 et la vidéo de la 006 ont toutes été traitées par
  Instagram (`FINISHED`) ; la 002 a été publiée ainsi. Les Releases GitHub ne sont pas permises dans les sessions
  Claude Code (HTTP 403) : elles ne servent pas d'hébergement.
- **Nouvel essai automatique :** un refus de traitement peut être passager (15 décembre : code 2207077, non documenté par
  Meta, sur la 011, puis `FINISHED` avec un nouveau conteneur). Avec `video_url`, le script crée un nouveau conteneur une
  fois avant d'abandonner.
- **Secours obligatoire :** si Instagram refuse la vidéo, le rappel envoie aussitôt au propriétaire (SendUserFile, proactif)
  la vidéo (`instagram.mp4` ou `video.mp4`), `couverture.jpg` s'il existe et `publication.txt`, avec l'heure à laquelle
  publier à la main. Aucune date ne doit passer
  sans publication ni fichiers envoyés (l'Instagram de la 002 a été manqué le 14 décembre).

Sources :
- [Reels Publishing API](https://developers.facebook.com/docs/video-api/guides/reels-publishing)
- [Instagram Content Publishing](https://developers.facebook.com/docs/instagram-platform/content-publishing)
- [IG User Media](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/media)
- [Resumable uploads](https://developers.facebook.com/docs/instagram-platform/content-publishing/resumable-uploads)

## TikTok (compte « Geometre_ Topo_ », @geometre_.topo_)
Demandes du propriétaire : publier aussi sur TikTok **toutes les vidéos**, et **toutes celles de la Page Facebook depuis juillet
2026** (20 décembre) ; que tout soit épuisé au même moment, pour que les nouvelles créations partent **le même jour sur les trois
plateformes** ; et que les vidéos soient postées « **sans me redemander ça à l'avenir** » (21 décembre) : ni brouillon à publier
à la main, ni texte à coller, ni accord vidéo par vidéo.
- **Buffer publie seul, en public** : première vidéo en ligne le 22 décembre 2026 à 11 h 50
  (https://www.tiktok.com/@geometre_.topo_/video/7722078639638072584).
- **Composio, abandonné pour publier** : son application TikTok n'est pas auditée, donc TikTok refuse la publication publique
  (« unaudited_client_can_only_post_to_private_accounts »), alors même que `creator_info` propose PUBLIC_TO_EVERYONE. Le
  connecteur Composio de claude.ai utilise la même application (même `open_id`). L'outil `moteur/tiktok.py`, qui envoyait des
  brouillons, a été retiré le 22 décembre (historique git).
- **Calendrier** `tiktok/calendrier.json` : 26 publications du 22 décembre 2026 au 15 janvier 2027. Depuis le 23 décembre, **une seule
  par jour, à 18 h**, à sa demande du 22 (« programmer de sorte que 01 parte chaque jour »). Nos vidéos passent **le même jour**
  que sur Facebook et Instagram, jusqu'au 6 janvier ; neuf anciennes vidéos de la Page suivent, du 7 au 15.
  **Nouvelle création** : elle prend son jour sur les trois plateformes. L'ancienne vidéo prévue ce jour-là sur TikTok passe au
  premier jour libre après la dernière (`edit_post`, `saveToDraft: true`, nouvelle date), et le calendrier est mis à jour.
  Champs : `video_buffer` (vidéo chez Buffer), `couverture_ms`, `buffer` (identifiant de la publication).
- **Vidéos de la Page** : reprises avec yt-dlp en 1080 × 1920 (AV1 ou VP9), converties en H.264 (CRF 18), au moins 720 px de
  large. Trois n'existent qu'en 360p sans connexion : « Précision aux millimètres », « Découvrez
  le bornage en action », « Mon Frère, on m'a frappé ». S'il envoie les originaux, remplacer la vidéo du brouillon.
- **Laissées de côté** : « Le rattachement en images » (1,7 s) ; trois extraits de **stories** (visibilité `SELF`, tirés de vidéos
  déjà au calendrier) ; « Les fondamentaux de la topographie », même vidéo que « Précision aux millimètres = zéro reprise ». L'API
  liste aussi les stories parmi les vidéos de la Page : ne prendre que `privacy` = `EVERYONE`.
- **Retirée à sa demande (22 décembre 2026)** : « Le métier est risqué » (altercation, homme armé d'une machette). Ne pas la
  remettre sur TikTok. Elle reste sur la Page Facebook.
- **Bio du profil** : aucune API ne permet de la modifier ; le propriétaire la colle lui-même (80 caractères au plus) :
  « Géomètre-topographe à Yaoundé / Bornage · Cadastre · BTP / WhatsApp +237 697 813 446 ».
