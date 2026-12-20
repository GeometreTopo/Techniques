# Publication sur Facebook et Instagram

Comptes visés (`marque/marque.json`, section `"reseaux"`) : la **Page Facebook « Géomètre Topo »** et le compte Instagram
**@geometre_topo_**. Avant chaque envoi, `moteur/publier.py` vérifie que le jeton ouvre bien ces deux comptes. Sinon, il n'envoie rien.

## Règles
- Publier **seulement à la demande du propriétaire** (« publie la 005 », « publie la 003 demain à 18 h »).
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
```

Options :
- `--reseaux facebook` ou `--reseaux instagram` : publier sur un seul réseau.
- `--video` : choisir une autre vidéo source. Par défaut, c'est la pleine qualité, `sortie/<p>/video.mp4`.
- `--encore` : republier une vidéo déjà publiée. Sans cette option, le script refuse les doublons.

`--quand` programme Facebook. Instagram n'a pas de programmation dans l'API, et l'envoi direct du fichier nous est refusé
(voir « Limites de Meta »). **Pour chaque vidéo à programmer sur Instagram**, après le rendu final :
```bash
python3 moteur/publier.py projets/<p> --copie-instagram   # puis git add projets/<p>/instagram.mp4 (et couverture.jpg), commit et push
```
La copie (42 Mo au plus, sans liste d'édition) est publique dans le dépôt : Instagram va la chercher à son adresse GitHub
(`video_url`). Le propriétaire l'a accepté le 15 décembre 2026, en sachant qu'elle reste dans l'historique du dépôt.
Pour chaque date, un rappel (send_later) réveille la session avant l'heure : 50 min avant pour 7 h, 1 h 45 avant pour 18 h
(15:15Z). Les tâches qui démarrent entre 14:00Z et 17:00Z peuvent être retardées : la marge absorbe ce retard, et le
script attend 2 h au plus. Claude lance alors, en arrière-plan avec un délai de 2 h :
```bash
bash installer.sh && python3 moteur/publier.py projets/<p> --reseaux instagram --quand "2026-12-19 07:00"
```
Le script prend la copie versionnée (ni rendu ni envoi direct), attend l'heure, vérifie que le Reel n'est pas déjà sur le
compte, publie et note le lien. Si le rappel part après l'heure, Instagram publie tout de suite. Claude contrôle la première
image de la copie pendant l'attente, puis versionne `publications.json`.
**Contrôle de rattrapage** : un second rappel réveille la session 15 min après chaque heure de publication. Il vérifie le
Reel sur le compte (`instagram_doublon`) et le Facebook programmé (`published` du `video_id`). Il publie aussitôt sur
Instagram ce qui manque, ou envoie les fichiers au propriétaire. Il ne republie jamais Facebook : il prévient seulement le
propriétaire.
Ne pas archiver la session tant que des rappels sont en attente.

**Rappels en attente au 20 décembre 2026** : ils sont tous liés à la session du 20 décembre
(`session_01D2zg5WF6mzrd6qgjo3PRVp`), qui reste ouverte. Le propriétaire continue ailleurs dans un nouveau chat, qui ne
les recrée pas. On peut les voir avec `list_triggers`. Les heures sont celles du Cameroun.

| Vidéo | Publication | Rappel Instagram | Contrôle | Facebook (programmé chez Meta) |
|---|---|---|---|---|
| 005 | lundi 21 déc. 2026, 18 h | trig_01AYwmLFfPZgGFwVVaQd98F4 | trig_01VTeQFRoSJcGhKxQKDRZjd7 | vidéo 1465659029062087 |
| 003 | mercredi 23 déc., 18 h | trig_01GPu35NN1rRD9YTZ8AzPMyu | trig_01HEyxYixUhrSWjB7UgsqY6A | vidéo 2373729996720879 |
| 007 | samedi 26 déc., 7 h | trig_01DohEsVRb8TDNjN9HahP3qx | trig_014ZoZJWwDdD4uG4DgdQGXE6 | vidéo 1012976784753882 |
| 008 | lundi 28 déc., 18 h | trig_011Ew9qCr3pWRFBttg9TAy79 | trig_01C2SstV5xntBL3A1U5JhWwF | vidéo 1633621814726569 |
| 009 | mercredi 30 déc., 18 h | trig_01DKnzEe7VoUuG4A2jSK47jw | trig_01JWaRAAfAkR6zZ5887H8SAR | vidéo 1183099494298617 |
| 010 | samedi 2 janv. 2027, 7 h | trig_012xYnoCdXAdLt5KC9664BtP | trig_01Haoa9M7mFMN1ec3v4MgPwH | vidéo 1928381197998287 |
| 011 | lundi 4 janv., 18 h | trig_01MWDzZ388ixDK9ZtP5zxcP4 | trig_01VWboyNHXkQ3yQQq8KTQd9T | vidéo 1058250210630799 |
| 012 | mercredi 6 janv., 18 h | trig_011wSJofHyyYE13ZyU1iiPvC | trig_013nGpMxoxHvkkdDPFMC5YEe | Reel 4752940128326551 |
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
- **Étiquette IA.** Le réglage `"etiquette_ia"` de `marque.json` coche l'option « contenu généré par IA » des Reels
  Facebook. Le propriétaire décide.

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

## TikTok (@Geometre_Topo_, depuis le 20 décembre 2026)
Demande du propriétaire : publier aussi sur TikTok **toutes les vidéos**, même s'il faut publier chaque jour, et en plus
**toutes les vidéos de la Page Facebook depuis juillet 2026** (25 vidéos, août à décembre).
- **Pas de publication automatique** : l'API de TikTok (Content Posting API, documentation lue le 20 décembre 2026) ne
  publie en public que pour les applications **auditées** par TikTok ; sans audit, les vidéos restent privées (SELF_ONLY) et
  le compte doit être privé. L'audit vise les applications « destinées à un large public », pas l'outil d'un seul compte.
  L'API n'a pas non plus d'heure programmée, et son jeton expire toutes les 2 h (clé de renouvellement qui change à chaque
  fois, que cet environnement ne peut pas garder en sécurité).
- **Fonctionnement retenu** : chaque jour à 13 h 47 (heure du Cameroun), un rappel de cette session
  (`trig_01MBBGvkB1MH89m1abQ3YcUw`, session `session_01D2zg5UGqPdSNusNJgF97au`) prépare la vidéo du jour et son texte
  (`python3 moteur/tiktok.py jour`) et les envoie au propriétaire, qui publie à 18 h (ou programme dans TikTok).
- **Calendrier** : `tiktok/calendrier.json`, une vidéo par jour à 18 h. Les vidéos déjà programmées sur Facebook et
  Instagram passent sur TikTok **le même jour** ; les autres jours reprennent les vidéos de la Page depuis juillet, d'abord
  les vidéos brutes de terrain de 12 à 25 s (les plus vues sur Facebook), puis les autres par durée. Du 21 décembre 2026 au
  20 janvier 2027 (31 jours). Laissée de côté : « Le rattachement en images » (1,7 s, sans doute une image fixe).
  Une nouvelle vidéo s'ajoute au calendrier au jour de sa publication Facebook (source `projet`).
- **Fichiers** : `sortie/tiktok/` (non versionné) : vidéo allégée (H.264, CRF 25, 2 Mb/s au plus) et texte (2 200
  caractères au plus). Les vidéos de la Page sont reprises en qualité d'origine (1080 × 1920) avec yt-dlp, pas par le
  champ `source` de l'API (360p ou 720p seulement). Texte : `publication.txt` du projet, ou le texte Facebook d'origine.
