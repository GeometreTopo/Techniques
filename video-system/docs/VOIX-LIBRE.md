# Voix libre : Chatterbox (gratuite, locale)

La voix de marque reste **ElevenLabs « Rose »** (`CLAUDE.md`). Chatterbox sert de **secours gratuit** dans trois cas :
- les crédits ElevenLabs sont épuisés ;
- on veut une maquette sonore avant de dépenser des crédits ;
- le propriétaire enregistre sa propre voix pour en faire la voix maison.

Il ne remplace Rose que sur décision du propriétaire, après écoute.

| | |
|---|---|
| Modèle | Chatterbox Multilingual (Resemble AI), licence MIT, 23 langues dont le français |
| Coût | Aucun : il tourne sur le processeur du conteneur, sans compte ni clé |
| Vitesse | Une prise demande environ 6 fois sa durée. Avec le contrôle et les reprises, la voix de la vidéo 003 (8 phrases, 28 s) a demandé 3 min 40 avec la voix féminine, 7 min avec la voix intégrée |
| Qualité | Voix naturelle, intonation moins fine que Rose. Le modèle ajoute parfois des mots après une phrase : ils sont coupés automatiquement |
| Accent | Il suit la voix de référence. Voix féminine française (défaut) : 77 mots sur 80 retrouvés sur la 003, dont deux écarts d'orthographe seulement (« pantes », « réelle »), et « Géomètre » entendu « Geometry », à écouter. Voix intégrée : 75 sur 80, accent étranger (« pente » entendu « ponte ») |
| Filigrane | Chaque fichier porte le filigrane inaudible « Perth » de Resemble AI, qui marque l'audio comme généré. Ne pas le retirer |

## Installer (à chaque nouvelle session)
Le conteneur est effacé entre deux sessions : il faut relancer l'installation, ce qui est sans risque.
```bash
bash video-system/installer-voix-libre.sh   # environnement séparé video-system/.venv-voix/ (environ 1 Go, hors dépôt)
```
Au premier usage, les modèles se téléchargent depuis Hugging Face : environ 3 Go pour Chatterbox et la transcription
Whisper « small », soit 3 min environ.

## Produire la voix d'un projet
```bash
cd video-system
.venv-voix/bin/python moteur/voix_libre.py projets/<p>                  # toutes les scènes, voix féminine française
.venv-voix/bin/python moteur/voix_libre.py projets/<p> --scenes 1,2     # essai sur deux phrases
.venv-voix/bin/python moteur/voix_libre.py projets/<p> --reference marque/voix-libre/autre-voix.wav   # autre voix
```
La sortie va dans `projets/<p>/audio-libre/` (non versionné) : `voix-complete.wav` et `voix-complete.mots.json`, et
chaque phrase retenue à part dans `scenes/` (`sceneNN.wav`, `sceneNN.json`).

Pour chaque phrase, le script :
1. nettoie le texte. Il retire en particulier l'espace que la typographie française met avant `? ! : ;`, qui fait divaguer
   le modèle ;
2. génère la phrase avec une graine fixe : même texte, même voix ;
3. la réécoute avec une transcription locale (faster-whisper) et compte les mots retrouvés. Les mots se comparent par
   leur son : « sécurisée » vaut « sécurisé », « morsellement » vaut « morcellement » ;
4. coupe au premier silence ce que le modèle a ajouté après la phrase. Un dernier mot mal écrit par la transcription
   (« sécurité » pour « sécurisé ») reste dans la phrase : il n'est pas pris pour un surplus ;
5. refait la phrase avec une autre graine si un mot manque ou si un surplus est entendu, dans la limite de 3 prises.

À la fin, le script affiche un bilan, par exemple « 77/80 mots retrouvés ». Une phrase sous 90 % est signalée
« à réécouter », avec ce que la transcription a entendu.

**Contrôle indépendant** : la transcription « small » du script se trompe parfois (« Tupo » pour « Topo »). Après le
rendu, `.venv-voix/bin/python moteur/controle_voix.py projets/<p>` transcrit la bande son de la vidéo finale avec Whisper
« large-v3 » et liste les mots du script non entendus, scène par scène (voir le skill, étape 7).

**Refaire une phrase** sans toucher aux autres : relancer dans le même dossier avec `--scenes`, par exemple
`--scenes 4,8`, et si besoin une autre `--graine`. Seules ces phrases sont générées ; les autres sont reprises de
`scenes/` (si leur texte n'a pas changé) et la voix complète est réassemblée.

**Brancher la voix dans la vidéo, seulement si le propriétaire a choisi cette voix.** `aligner` remplace
`audio/sceneNN.mp3`. Les MP3 ElevenLabs restent récupérables dans l'historique Git.
```bash
ffmpeg -i projets/<p>/audio-libre/voix-complete.wav -q:a 2 projets/<p>/audio/voix-complete.mp3
cp projets/<p>/audio-libre/voix-complete.mots.json projets/<p>/audio/
python3 moteur/voix.py aligner projets/<p> projets/<p>/audio/voix-complete.mp3 projets/<p>/audio/voix-complete.mots.json
```
Ensuite, noter dans le bloc `"voix"` du storyboard : `"fournisseur": "Chatterbox (local)"`, la référence et la graine.
Comme pour ElevenLabs, les MP3 retenus sont versionnés.

## Voix utilisée
Par défaut, le script prend une **voix féminine française** : `marque/voix-libre/reference-fr-f1.flac`, déclarée dans
`marque.json` (bloc `voix_libre` : référence, expressivité, cfg, graine). C'est la référence française de la démo officielle
de Resemble AI. Son origine et ses limites sont décrites dans `marque/voix-libre/SOURCE.md`.
- `--reference integree` donne la voix intégrée au modèle : hauteur moyenne 150 Hz, ni nettement féminine ni masculine,
  accent étranger.
- `--reference marque/voix-libre/reference-proprietaire.flac` donne **la voix du propriétaire** (vidéo 007, à sa demande),
  copiée de ses notes vocales, avec `--exageration 0.7 --cfg 0.5` pour une voix plus vive que ses notes (voir `SOURCE.md`).
- `--reference fichier` donne une autre voix (règles ci-dessous). Pour en changer durablement, remplacer la référence dans
  `marque.json`.

## Catalogue des voix (`marque/voix-libre/catalogue.json`)
Le propriétaire l'a demandé le 20 décembre 2026 : des modèles de voix que Chatterbox reprend tels quels.
```bash
.venv-voix/bin/python moteur/voix_libre.py --catalogue                            # modèles et voix déjà utilisées
.venv-voix/bin/python moteur/voix_libre.py projets/<p> --modele proprietaire-vif   # voix d'un projet avec un modèle
.venv-voix/bin/python moteur/voix_libre.py --extrait [--modele NOM]                # extraits d'écoute dans marque/voix-libre/extraits/
```
- Un modèle réunit une voix de référence et des réglages déjà essayés : expressivité, cfg et graine. Un réglage donné à la
  main, par exemple `--cfg 0.4`, passe avant celui du modèle.
- Modèles actuels :
  - `proprietaire-vif` : vidéo 007 ;
  - `proprietaire-pose` : essayé pour la 012, puis écarté par le propriétaire pour cette vidéo ;
  - `feminine-fr` : voix féminine par défaut ;
  - `pere-age` : homme âgé, voix de synthèse (vidéo 012).
  - moteur VoxCPM2, voix de synthèse : **E** `voxcpm-femme` (narratrice claire), **F** `voxcpm-femme-percutante` (pour frapper), et depuis le 31 décembre 2026 (« une autre voix féminine […] variez un peu les
    voix ») **H** `voxcpm-femme-chaude` (la quarantaine, basse et posée) ; une voix G, jeune et vive, essayée et supprimée à sa demande le même jour ;
  - `proprietaire-voxcpm` : sa voix dite par VoxCPM2. Elle avale « Géomètre » : écrire « Géomaître Topo » dans `texte_voix` (essayé en quatre graphies).
- Pour comparer des voix sur un même film sans toucher au montage : `--vers audio-libre/<lettre>`, une voix après l'autre (VoxCPM2 tourne seul).
- **Sa répartition** (31 décembre 2026) : Rose 45 %, H 30 %, grand-père (`pere-age`) 15 %, la sienne 5 %, F ou E 5 %. Chaque vidéo du calendrier porte sa voix (`voix`) ; `python3 moteur/planning.py` vérifie les parts
  et refuse la même voix deux fois de suite. Rose demande l'offre payante d'ElevenLabs (`docs/VOIX.md`).
- Chaque modèle a un extrait de 5 à 7 s, `extraits/<modele>.mp3`. On le fait écouter au propriétaire avant de choisir.
- Les voix ElevenLabs (Rose, Tony, Alain) sont listées pour mémoire. On ne les copie **jamais** : ce sont des personnes
  réelles qui ont prêté leur voix à ElevenLabs, pour un usage sur ElevenLabs seulement.

Ajouter un modèle (par exemple `pere-age`, une voix d'homme âgé) :
1. La personne enregistre 1 à 2 minutes de parole naturelle, au calme, sans musique, le téléphone à 20 cm de la bouche.
   Les notes vocales WhatsApp passent, mais la copie est moins nette.
2. Elle donne son accord par écrit (un message suffit), par exemple : « J'accepte que Géomètre Topo utilise une copie de ma
   voix, faite par ordinateur, dans ses vidéos publiées sur ses réseaux. » Le propriétaire garde ce message. Il n'entre
   pas dans le dépôt.
3. Préparer la référence : 10 à 30 s, silences retirés, sans nom de personne dans le nom du fichier
   (`marque/voix-libre/reference-<modele>.flac`). Décrire son origine dans `SOURCE.md`.
4. Compléter le modèle dans le catalogue (référence, réglages, accord), générer son extrait
   (`--extrait --modele <modele>`) et le faire écouter au propriétaire.

## Voix de synthèse (Parler-TTS)
Pour une voix qui n'appartient à personne (vidéo 012 : le propriétaire ne voulait ni sa voix ni l'offre payante
d'ElevenLabs), on la **décrit** au lieu de la copier :
1. `bash installer-voix-synthese.sh` (une fois par session : environnement `.venv-synthese/`, plus le modèle de 3,6 Go).
2. `.venv-synthese/bin/python moteur/voix_synthese.py <scratchpad>/cand --description "An elderly man with a low-pitched…"
   --graines 1,2` : Parler-TTS mini multilingual v1.1 (Apache 2.0, usage commercial permis) lit un texte français de 12 s
   avec une voix conforme à la description. Environ 80 s par prise. La description est en anglais et ne nomme personne.
3. Juger chaque prise : hauteur médiane (`librosa.pyin`), mots compris (Whisper large-v3). Garder 2 ou 3 prises, les
   couper et les normaliser (`ffmpeg … silenceremove…, loudnorm=I=-20 -ar 24000 -ac 1 ref.flac`), puis essayer Chatterbox
   avec chacune sur « Bonjour, nous sommes Géomètre Topo… » et « Contactez Géomètre Topo sur WhatsApp. ».
4. Garder celle qui dit « Géomètre Topo » du premier coup, la décrire dans `SOURCE.md` (modèle, description, graine,
   texte, empreinte) et l'ajouter au catalogue.

Résultat du 20 décembre 2026 : 6 prises, toutes graves (94 à 117 Hz), 91 à 97 % des mots compris ; la référence `pere-age`
(101 Hz) fait dire à Chatterbox « Géomètre Topo » sans faute, avec 100 % des mots.

## Changer de voix (voix maison)
Pour une voix enregistrée pour Géomètre Topo :
- la référence doit être **uniquement** la voix du propriétaire, celle d'une personne qui a donné son accord par écrit, ou
  une voix de synthèse qui n'appartient à personne (ci-dessus). Jamais « Rose », jamais la voix d'un autre service, d'une
  personnalité ou d'une vidéo trouvée en ligne ;
- 10 à 30 s de parole naturelle, une seule personne, au ton des vidéos (calme, rassurant) ;
- pièce calme, sans musique ni écho, téléphone à 20 cm de la bouche. Fichier WAV ou MP3, à téléverser sur la branche de
  travail dans `video-system/marque/voix-libre/` (GitHub : Add file › Upload files) ;
- garder la même référence et la même graine pour toutes les vidéos : une seule voix, toujours la même.

Réglages :
- `--exageration` va de 0,25 à 1 (défaut 0,5). Plus haut, la voix est plus expressive et plus rapide ;
- `--cfg` vaut 0,5 par défaut. À 0,3, le débit est plus posé. À 0 (réglage indiqué par Resemble AI contre l'accent), aucun gain mesuré
  avec la voix intégrée (30 mots sur 36 contre 31 sur 36).

## Open Higgsfield AI (évalué, non retenu)
- C'est une interface web open source qui appelle des modèles d'images et de vidéos hébergés, par l'API Muapi.ai. Elle demande
  une clé Muapi payante, et rien ne tourne en local. La CLI officielle (`higgsfield-ai/cli`) pilote le service en ligne
  Higgsfield : même constat.
- Nos vidéos sont dessinées par le moteur : vectorielles, aux couleurs de la marque, avec un texte exact. Des images ou des
  vidéos générées apporteraient des styles disparates et du texte déformé, c'est-à-dire le principal défaut des exemples à
  dépasser.
- À reconsidérer seulement pour un besoin précis (une photo réaliste de chantier, par exemple) et sur décision du propriétaire.
  La clé se saisit alors dans les secrets de l'environnement, jamais dans le chat ni dans le dépôt.

Sources : github.com/avabbbb/Open-Higgsfield-AI, mintlify.com/Anil-matcha/Open-Higgsfield-AI, github.com/higgsfield-ai/cli.

## VoiceStudio (essayé le 20 décembre 2026, à la demande du propriétaire)
- **Ce que c'est** : `debpalash/VoiceStudio`, un logiciel libre (AGPL-3.0, usage commercial de l'application permis). C'est une
  application de bureau, avec un serveur Python, qui regroupe une vingtaine de moteurs de voix. Chaque moteur garde la licence
  de ses poids.
- **Son moteur par défaut, OmniVoice, est exclu**. Sa fiche dit : « The pre-trained model is licensed under the CC-BY-NC due to
  constraints from its training data », donc usage non commercial seulement.
- **Moteurs retenus**, tous deux en français et sous licence Apache 2.0 :
  - Qwen3-TTS 1.7B, en version VoiceDesign (voix créée d'après une description) ou Base (copie d'une référence) ;
  - VoxCPM2, dont la fiche dit « free for commercial use ».
- **Utilisation** : on les appelle directement, sans l'application de bureau.
  - Installation : `bash installer-voix-studio.sh`. Elle crée l'environnement `.venv-studio/` (PyTorch 2.11 pour processeur,
    car VoxCPM 2.0.3 ne marche plus avec les versions suivantes). Il faut ajouter 4,5 Go pour le modèle Qwen et 5 Go pour
    VoxCPM2.
  - Génération : `.venv-studio/bin/python moteur/voix_studio.py DOSSIER --moteur qwen-design|qwen-clone|voxcpm-design|voxcpm-clone`.
- **Vitesse** sur 4 cœurs en bfloat16 : environ 5 s de calcul par seconde de voix pour Qwen3-TTS, et 4 s pour VoxCPM2.
  C'est plus rapide que Chatterbox.
- **Essai** : l'extrait du catalogue, contrôlé avec Whisper large-v3. « Géomètres » et « Géomètre » se prononcent de la même
  façon.

| Extrait envoyé | Moteur | Voix | Mots entendus | Hauteur |
|---|---|---|---|---|
| A | VoxCPM2, copie | `reference-pere-age.flac` (la voix de la 012) | 100 % | 96 Hz |
| B | Qwen3-TTS, description, graine 1 | homme âgé, très grave | 100 % | 82 Hz |
| C | Qwen3-TTS, description, graine 2 | homme âgé | 100 % | 110 Hz |
| D | Qwen3-TTS, description | femme d'une trentaine d'années, narratrice | 100 % | 280 Hz |
| E | VoxCPM2, description | même description que D | 100 % | 253 Hz |
| (écarté) | VoxCPM2, description | homme âgé : voix trop haute pour un homme âgé | 93 à 100 % | 136 à 157 Hz |
| repère | Chatterbox, copie | `pere-age` actuel | 100 % | 104 Hz |

- **Descriptions utilisées** (en anglais, sans nom de personne) :
  - homme : « An elderly man in his seventies with a deep, slightly husky voice speaks French calmly and slowly, with a warm,
    reassuring, fatherly tone. Clear, close-up studio recording. »
  - femme : « A woman in her thirties with a warm, clear voice speaks French at a natural pace, with a friendly, confident
    and reassuring tone, like a professional narrator. Clear, close-up studio recording. »
- **Une voix créée par description change à chaque génération.** Pour une vidéo, on procède donc comme avec Parler-TTS :
  1. créer la voix une fois ;
  2. garder la meilleure prise comme référence (`marque/voix-libre/reference-<nom>.flac`, avec `SOURCE.md`) ;
  3. faire dire chaque scène par copie de cette référence (`qwen-clone` ou `voxcpm-clone`).
- **Choix du propriétaire (20 décembre 2026)** : « Toutes ces voix sont intéressantes » ; sa préférée parmi les nouvelles est
  la **E** (`voxcpm-femme`). La 012 garde `pere-age`. Pour les prochaines vidéos, on essaie la voix E. Les cinq voix sont
  entrées au catalogue, avec leurs références (`SOURCE.md`).

- **Voix F, « percutante »** (`voxcpm-femme-percutante`, 25 décembre 2026) : pour les films qui doivent frapper (style GTA, Bande-annonce, Illustrepolice). Première vidéo : la 020. Des « ! » dans `texte_voix`
  relèvent la fin des phrases sans changer l'écran. **VoxCPM2 prend 10,8 Go de mémoire : le lancer seul**, jamais à côté d'un montage ou d'un encodage (deux arrêts le 25 décembre).

## Chatterbox et VoiceStudio : méthode de travail
Le propriétaire a demandé que Chatterbox travaille avec VoiceStudio. Les deux partagent donc **un seul circuit** :
1. **Créer une voix**, une seule fois, avec un moteur de VoiceStudio qui la décrit par un texte
   (`voix_studio.py --moteur voxcpm-design|qwen-design`), ou avec Parler-TTS.
2. **La ranger** : la meilleure prise devient la référence `marque/voix-libre/reference-<nom>.flac`, décrite dans
   `SOURCE.md`. On l'ajoute au catalogue avec son **moteur** (`chatterbox`, `voxcpm` ou `qwen`), le texte qu'elle dit
   (`texte_reference`), ses réglages et son extrait d'écoute.
3. **Dire une vidéo** : `.venv-voix/bin/python moteur/voix_libre.py projets/<p> --modele <nom>`, la même commande pour tous
   les moteurs.
   - Avec `voxcpm` ou `qwen`, `voix_libre.py` lance `voix_studio.py --serveur` dans `.venv-studio`. Le modèle n'est chargé
     qu'une fois.
   - Chaque phrase suit ensuite le contrôle de Chatterbox. Elle est réécoutée par Whisper « small », refaite avec une autre
     graine si un mot manque, et coupée après son dernier mot. Les phrases sont assemblées dans `voix-complete.wav`.
   - La voix assemblée est réécoutée d'un bloc par Whisper large-v3, plus juste. Ses mots vont dans
     `voix-complete.mots.json`.
   - On aligne ensuite avec `voix.py aligner`, comme d'habitude (commandes dans le skill, section 5).
4. **Changer de moteur** : `--moteur chatterbox` fait dire à Chatterbox une voix créée par VoiceStudio. Le modèle
   `voxcpm-femme-chatterbox` correspond à la voix E dite par Chatterbox. À l'inverse, `voxcpm-pere-age` fait dire la voix
   de Chatterbox par VoxCPM2.
5. **Contrôler et livrer** comme pour toute voix : `controle_voix.py` sur la vidéo finie (Whisper large-v3), puis
   l'écoute du propriétaire.

Avant la première vidéo d'une session, lancer `bash installer-voix-libre.sh` et `bash installer-voix-studio.sh`. Les modèles
se téléchargent au premier usage : environ 5 Go pour VoxCPM2 et 4,5 Go pour Qwen3-TTS Base.

**Essai du 20 décembre 2026, de bout en bout** : le script de la 012 (4 phrases, 48 mots) dit par la voix E avec VoxCPM2
en mode serveur, sur 4 cœurs, dans un dossier à part (la 012 programmée garde `pere-age`).
- **Temps de calcul** : chargement de VoxCPM2 en 56 à 65 s. Chaque phrase passe en une prise, en 27 à 50 s pour 2,6 à
  6,7 s de voix, contrôle compris. Cela fait environ 8 s de calcul par seconde de voix, et 3 min 20 pour les 4 phrases.
- **Résultat** : 18,9 s de voix en 48 kHz, hauteur médiane 211 Hz, niveau brut −21,7 LUFS (le rendu ramène le mélange
  à −16 LUFS).
- **Contrôle des prises** : Whisper « small » entend « l'autisme » pour « lotissement ». La phrase obtient 95 % des mots ;
  elle est gardée, car le seuil est de 90 %.
- **Réécoute finale** : la voix assemblée est réécoutée d'un bloc par Whisper large-v3 (`--ecoute-finale`, par défaut),
  qui entend 48 mots sur 48. Ses mots vont dans `voix-complete.mots.json`.
- **Reprise d'une phrase** : `--scenes 4` refait la phrase 4 et reprend les trois autres de `scenes/`. Il faut 2 min 18 en
  tout, réécoute comprise.
- **Alignement** : `voix.py aligner` retrouve 48 mots sur 48 et découpe 4 scènes (MP3 en 48 kHz).
- **Changement de moteur** : Chatterbox, avec la référence E (`voxcpm-femme-chatterbox`), dit l'extrait du catalogue en une
  prise, avec 100 % des mots, en 40 s.
- **Qwen3-TTS** (`--modele qwen-femme`, phrase 4) : chargement en 34 s, une prise avec 100 % des mots en 20 s.
- **Ressemblance avec la référence** (encodeur de locuteur de Chatterbox, cosinus) : 0,964 pour la voix E sur le script de
  la 012, et 0,876 pour la copie Qwen de la voix D (phrase de 2 s). Pour comparaison, les voix D et E, deux femmes
  différentes, ne se ressemblent qu'à 0,76.

**Film de 63 s avec la voix E (014, 24 décembre 2026)** : 14 phrases, 144 mots sur 144, une prise chacune en 13 min.
- **Ronflement** : VoxCPM2 laisse un bruit grave (50 à 80 Hz, −46 dB) et jusqu'à 0,5 s de vide avant la phrase.
  `voix_libre.py` les retire (`nettoyer`) : le fond passe de −29 à −49 dB sous la voix.
- **Débit** : la voix E enchaîne les phrases d'une même scène avec 0,2 à 0,4 s de pause. Pour un film, porter les pauses entre
  phrases à 0,45-0,75 s, sinon les titres n'ont pas le temps de se lire.
- **Mot après une pause** : Whisper compte la pause dans le mot qui suit (jusqu'à 0,7 s d'avance à l'écran). `voix.py aligner`
  recale ces mots sur la fin du silence mesuré (contrôle : `python3 moteur/test_voix.py`).
- « Un même… » en début de phrase s'est entendu « U même » avec la graine 1 : refait avec la graine 3 (`--scenes 3 --graine 3`).

Sources : github.com/debpalash/VoiceStudio (README, LICENSE-NOTICE.md, docs/licensing/model-inventory.md),
huggingface.co/k2-fsa/OmniVoice, huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign, huggingface.co/openbmb/VoxCPM2.

## Autres outils gratuits
Tout nouvel outil, connecteur ou projet GitHub s'évalue de la même façon :
- qualité en français ;
- coût réel (clé, crédits) ;
- licence ;
- droits sur la voix ou les images ;
- cohérence avec le style de la marque.

Le résultat s'ajoute ici.
