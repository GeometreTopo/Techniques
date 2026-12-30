# Banque d'images : le Google Drive et les albums du propriétaire

Relié par Composio, vérifié le 24 décembre 2026 à sa demande (« Connecte-toi à mon Drive pour que tu aies davantage de vidéos à utiliser »).
**À relire à chaque cycle** (`docs/CYCLE-QUOTIDIEN.md`, étape 2) : les fichiers ajoutés depuis la date ci-dessous sont des images fraîches, à employer en premier.

Dernière lecture du Drive : **30 décembre 2026** (aucun nouveau dossier), 3 vidéos et 86 photos, rien de nouveau depuis le 24. Deux **albums Google Photos** reçus le 28 décembre : 56 fichiers, inventaire plus bas.

**À quel film appartient chaque rush, et ce qui reste libre : `references/rushes.json`** (30 décembre 2026, un rush pour une seule vidéo ; vérifié par `moteur/test_rushes.py`). Les mentions « employé (0xx) » plus bas datent d'avant : c'est ce fichier qui compte.

## Lire et télécharger
1. `COMPOSIO_MULTI_EXECUTE_TOOL`, `GOOGLEDRIVE_FIND_FILE` : `q` = `name = 'Geometre topo' and mimeType = 'application/vnd.google-apps.folder'`, puis `'<ID du dossier>' in parents and
   trashed = false` pour ses sous-dossiers (VIDEO1, VIDEO2, VIDEO3, photo drive 1, photo drive 2). `corpora: user`, `orderBy: createdTime desc`.
2. Trier sur vignettes : `fields: files(name,thumbnailLink)`, remplacer `=s220` par `=s900`, `curl` dans le scratchpad, une planche par 24 photos.
3. `GOOGLEDRIVE_DOWNLOAD_FILE` donne une adresse temporaire (1 h) : `curl` dans le scratchpad, puis `moteur/medias.py preparer` (recadrage 9:16, sans GPS).

**Deux Drive sont reliés à Composio depuis le 28 décembre 2026** : chaque appel demande maintenant `account` (l'erreur en donne la liste). Le dossier « Geometre topo » est dans l'ancien compte ; celui de l'entreprise n'en a pas encore.

**Limites** : ne lire que le dossier de l'entreprise. « Doc perso » ne s'ouvre pas. Les cours en vidéo qu'on lui a partagés (photo, image de marque) ne lui appartiennent pas : jamais
dans nos films. Aucun identifiant de fichier, aucune adresse et aucun nom de client dans ce dépôt, qui est public. Les originaux n'y entrent pas.

## Vidéos (1920 × 1080, 2,5 à 2,9 s, aucun visage)
| Fichier | Ce qu'on voit | Emploi |
|---|---|---|
| `20260718_120101` | récepteur GNSS posé dans la brousse, la caméra monte vers les feuillages | 018, scène « faites vérifier le terrain » (passée à l'envers) |
| `20260731_071342` | deux paires de bottes au bord d'une route, un repère au sol | départ de mission, équipe |
| `20260731_162825` | parcelle en friche, fleurs rouges, vieille clôture au fond | « ce terrain est-il libre ? », occupation, limite cachée |

VIDEO1 est vide : le propriétaire a peut-être commencé un envoi qui n'a pas abouti.

## Photos utilisables (4032 × 3024 ou 4032 × 2268)
| Série | Ce qu'on voit | Emploi |
|---|---|---|
| `20260718_114137` | piste de latérite, une personne marche de dos | **la plus belle** : arrivée, village, voyage |
| `20260719_125744`, `20260717_182821`, `20260719_1103xx` | route rouge, cour, palmiers et abri, grand ciel | lieux, silence, fin de film |
| `20260311_103059` | opérateur au loin, station totale sur la piste | levé ; **agrandi, le visage se reconnaît** : le flouter (`flouter` dans la recette) ; employée (029, 030, 033, 034) |
| `20260311_115649`, `115700`, `115718` | station totale jaune et blanche | **recadrer sur l'appareil** : le visage se voit |
| `20260703_125729`, `130014` | toit-terrasse, canne à prisme, sable, planches | chantier, implantation, élévation (125733 : recadrer, une personne assise) |
| `20260313_1109xx`, `112832` | mur de parpaings et terrain en pente | « un mur n'est pas une limite » ; 110943 employée (037) |
| `20260313_112828` | branche et grandes feuilles devant la pente | « sous les arbres » ; employée (037) |
| `20260313_110813` à `110818`, `110908` | terre rouge remuée devant une maison | terrassement, doute sur l'occupation |
| `20260313_111017`, `111029` | fouille et poteau en béton | construction, « avant de couler » |
| `20260329_181536` | **vraie borne** au pied d'un poteau de clôture, barbelé, ciment frais, sa chaussure | 033 |
| `257-20260411121859` | **vraie borne**, son fer au milieu, derrière une planche (720 pixels ; la position GPS écrite en haut disparaît au recadrage, à partir de y 240) | 033 |
| `20260329_181510` | bloc de béton de près devant la brousse, flou | éviter |
| `20260117_120111`, `20260428_1401xx`, `20260501_144529`, `20260329_1815xx` | canne dans les herbes, brousse, bananiers | terrain difficile, limite introuvable |

## Albums reçus le 28 décembre 2026 (téléphone, 1920 × 1080 et 1080 × 1920)
Adresses et identifiants hors de ce dépôt : elles sont dans la conversation. Pour retélécharger, ouvrir l'album, puis lire l'adresse de chaque fichier. « Employé » : à ne pas reprendre en premier.

**Premier album (septembre à novembre, 22 fichiers)**
| N° | Ce qu'on voit | Emploi |
|---|---|---|
| 01, 04, 05 | mur et borne à tête rouge puis la parcelle ; parcelle et collines ; piquet, ruban et borne près des bananiers | employés (024) |
| 02 (33 s), 03 en double | marche le long de la limite jusqu'à la borne | employés (023, 025) |
| 08, 12, 22 | piste rouge (0 à 4 s) ; collines ; grand chantier | employés (028) |
| 09 | pierre blanche à côté d'une chaussure | employé (025) |
| 11, 13 | canne posée sur la borne (0 à 0,3 s) ; canne et flaque | **libres** (la 13 surtout) |
| 20, 21 | grand chantier de bâtiment | éviter : gilet d'une autre entreprise, camion à son nom, voiture |
| 06, 07, 10, 14 à 19 | capture d'écran WhatsApp ; un autre homme qui vend un terrain (prix, papiers) ; visage ; plans avec des noms ; écran de carnet | **jamais** |

**Second album (mi-septembre, 34 fichiers)**
| N° | Ce qu'on voit | Emploi |
|---|---|---|
| 02 | borne seule sur sa motte, à plus d'un pas du mur | **le meilleur plan** ; employé (026, 025) |
| 13 | photo, canne sur la borne | employée (026) |
| 18 | puits, maison, récepteur à la fenêtre | employé (027) |
| 19 | voiture, récepteur, borne au sol : **tout le film 037 tient dans ce plan** | employé recadré (028, 037) : **la plaque se lit**, garder la gauche (de 2,3 à 3,45 s) |
| 21 (28 s) | récepteur devant les bananiers ; son sans parole | employé (028), et son des six films |
| 05 | parcelle verte, puis la piste (1,5 à 3,3 s) | employé (032, 034) |
| 22 à 25 | borne près d'une flaque ; canne et carnet | 24 employée (031, 034), 22 et 23 (037 : même cadrage, la borne puis la pointe), la 25 est **libre** |
| 26, 27 | borne et carnet de terrain | employées (029, 032, 033) |
| 29, 30, 31 | borne que l'on plante à la houe | 30 et 31 employées (029, 030, 032, 034) ; elles reviennent le 30 janvier (« Planter une borne »), la 29 est **libre** |
| 03 (19 s) | filmé couché, ombres | difficile |
| 28, 32 | déjà publiées (24 septembre et 12 octobre) | **jamais une seconde fois** |
| 12, 34 | homme penché, sa canne au sol ; homme au prisme | recadrés sans visage : employés (029, 033 ; 030, 032) |
| 10, 11, 33 | les mêmes, visage visible | recadrer sur l'appareil, sinon jamais |
| 04, 16, 20 | doubles | — |

Déjà publiés, parmi ses envois plus anciens : `20261023_132504`, `20261110_155209`, `20261110_155220`. Encore libres : `20261023_135652` (mur et trépied, 15 s), `20260731_162825` (parcelle, fleurs rouges).

## À ne jamais montrer
- Dossiers techniques, plans et calques (`20260305_143432`, `20260329_1753xx`, `20260329_1941xx`, `20260423_*`, `20260708_102212`) : noms, coordonnées, cachets.
- Écrans d'ordinateur ou de carnet (`20260321_*`, `20260330_*`, `20260718_120342`) : noms de rues, coordonnées.
- `257-20260411121859` : la bande du haut, où la position GPS est écrite (le bas sert à la 033). `20260313_111349`, `111350` : visage.
