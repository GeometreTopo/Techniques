# Les services fermés : comment ils travaillent, et ce que nous en imitons (31 décembre 2026)
Demande du propriétaire : « Installe CLI-Anything et utiliser le pour les accès compliqué comme Google lab flow, veo, nano banana, Astra, Elevenlabs, Higgsfield, Muse, étudie leur mode de fonctionnement et immite ».
Lu ce jour, sur leurs pages officielles : dépôts `higgsfield-ai/cli` et `skills`, `ai.google.dev` (Nano Banana, Omni Flash, Veo), aide de Google Flow, `dev.meta.ai` (guide Muse Video 2), `developer.topazlabs.com` (Astra 2), `elevenlabs.io/docs`. Rien n'y a été essayé.

**Ce que CLI-Anything ouvre, et ce qu'il n'ouvre pas.** Il fabrique une commande à partir d'un logiciel dont on a le **code source**. Son mode d'emploi le dit lui-même : les services web fermés n'y sont pas encore. Son catalogue ne contient, pour cette liste, que Veo 3.1 par une clé Google
facturée (retiré de l'API le 22 octobre) et la commande officielle d'ElevenLabs. Il n'ouvre donc aucune de ces portes : derrière, il faut un compte, une clé ou un paiement. Nous avons pris **sa méthode**, et l'avons appliquée à nos propres outils : `studio.py`.
Jamais de robot sur la session Google du propriétaire (risque pour son compte), jamais de client non officiel.

## Le tableau
| Service | Comment on le commande | Ce qu'il fait sans le dire | Notre accès | Chez nous |
|---|---|---|---|---|
| **Higgsfield** | `generate create MODÈLE --prompt … --start-image … --wait --json` ; catalogues de modèles, de styles et de voix ; devis, puis un numéro à relever ; historique | complète la consigne avant l'envoi (photos de produits) ; l'agent choisit le modèle | payant (0 crédit en gratuit) | mêmes gestes : `catalogue`, `plan`, `travaux`, `refaire` |
| **Google Flow** | à la main : un projet, des images de référence, des plans, puis le Scenebuilder (ordre, début et fin de chaque plan) ; chaque version est gardée | un agent rédige les consignes et lance les essais | gratuit, à la main : 50 crédits par jour ; ni API ni connecteur | `film` assemble ; `consigne --pour flow` prépare le texte à coller |
| **Nano Banana** | du texte et jusqu'à 14 images ; on retouche en repartant du résultat précédent ; masque, calques, agrandissement en 2K à 8K | réfléchit et essaie jusqu'à deux compositions avant de rendre l'image | gratuit, à la main dans Flow : 20 images par jour ; API payante | `image`, `juge`, `retouche`, `nettete` ; `consigne --pour nano-banana` |
| **Veo, Omni Flash** | image de départ, image de fin, références ; prolonger de 3 à 10 s ; « un seul plan continu » se demande en toutes lettres | crée le son avec l'image ; coupe en plusieurs plans si on ne dit rien | Veo Lite et Omni dans Flow, à la main ; API payante | `plan` : la caméra bouge ; `animer` : le vent, les étoffes et les gens aussi (Cosmos 3, deux plans par jour) |
| **Muse** | envoi, numéro, relevé ; `@Image1` dit à quoi sert chaque image ; « the previous video » pour prolonger | tire une vidéo différente à chaque envoi | API officielle payante depuis le 16 décembre ; application à la main | `animer` ; `consigne --pour muse` ; `@geometre`, `@borne`… dans nos consignes |
| **Astra 2** | un filtre et trois réglages : `creativity` de 0 (fidèle) à 1, `sharp`, une phrase au choix ; devis avant calcul | invente du détail dès que `creativity` dépasse 0 | payant (29 $ par mois) | `nettete --creation 0…1` |
| **ElevenLabs** | un texte et une voix ; balises de jeu ; dictionnaire d'alias ; bruitage : une phrase, une durée, une boucle | écrit les nombres et les dates en toutes lettres ; peut rendre l'instant de chaque lettre | gratuit, mais non commercial | `voix` (avec l'instant des mots), `bruit` ; le dictionnaire : étape 9 |

## Les huit gestes qu'ils ont tous, et les nôtres
1. **Un catalogue que l'on interroge** : `studio.py etat`, `catalogue mouvements|voix|elements|bruits`.
2. **La consigne complétée** : décor, caméra, lumière ajoutés s'ils manquent, et la commande le dit. L'action d'abord, puis la fiche de chaque élément, toujours la même.
3. **Les éléments nommés** (« ingrédients » de Flow, `@Image1` de Muse, Soul ID de Higgsfield) : `@geometre`, `@borne`, `@canne`, `@recepteur`, `@carnet`, `@terre`, `@quartier` (`elements.json`).
4. **Le temps annoncé, puis un numéro** : `--fond` rend la main, `attendre 0004` relève le résultat. Les gros modèles passent l'un après l'autre.
5. **Tout résultat resservi** : `0004` remplace un fichier partout ; `refaire 0004 graine=8` ; l'historique dit d'où vient chaque image, avec quel outil et quelle licence.
6. **Retoucher au lieu de redessiner** : `retouche` reprend une zone d'un autre essai en deux secondes, là où une image en demande 26 minutes.
7. **Agrandir l'image avant de l'animer** : `plan` le fait seul si elle est trop petite ; la vidéo ne scintille pas.
8. **Se relire avant de rendre** : `juge` (Gemini, gratuit, par la clé Google du propriétaire) vérifie chaque exigence de la consigne et dit la correction à faire ; sur un plan animé, il dit ce qui dérive. `controle` mesure taille, coupes, noir, image figée et son.
   Higgsfield vend une prédiction de succès ; nous lisons les vraies vues (`moteur/statistiques.py`).

## Le juge, mis à l'épreuve (31 décembre)
Les quatre essais du 30 décembre lui ont été donnés un par un, sans note, avec la même consigne complète. Il les classe comme nous et retrouve les défauts connus :

| Essai | Notre note du 30 | Le juge | Ce qu'il a vu |
|---|---|---|---|
| une phrase courte | 5 | 7 | aucune des 7 exigences tenue : casque, chemise longue, énorme bloc de béton |
| la consigne complète | 14 | 15 | des lettres sur le récepteur, la borne plus haute que les chaussures |
| une reprise ratée | refusée | 12 | un second récepteur posé sur la tête |
| la dernière, retouchée | 17 | 20 | rien : il reste plus indulgent que nous, l'œil décide |

Donc, pour un juge qui ne sait rien de nos attentes, **la consigne complète gagne 8 points sur la phrase courte**, même graine. Sur les deux plans animés de Cosmos 3 : 20 et 19 ; sur un plan truqué exprès (deux images bout à bout, un second récepteur apparaît) : 12, et il nomme l'image. Il s'est aussi trompé une fois, en voyant une main déformée qui ne l'était pas : sa consigne a été précisée, l'œil décide toujours.
Google garde ce qu'on lui envoie en gratuit : images créées ou déjà publiques seulement.

## Deux images qui prennent vie (Cosmos 3, 31 décembre)
**Cosmos 3 Super** (NVIDIA, 64 milliards de paramètres, licence OpenMDW 1.1 : usage commercial, aucune restriction sur les vidéos produites), par le connecteur gratuit de Hugging Face. Deux plans de 3,9 s, le quota du jour, chacun depuis une image de Ming-Image (`essais/13-cosmos3.jpg`) :
- **le géomètre** (`essais/13b-geometre.jpg`) : le vent soulève le gilet, la poussière passe, les nuages glissent ; la canne reste droite, sa pointe sur la borne ;
- **le grand-père et sa petite-fille** (`essais/13b-grand-pere.jpg`) : il hoche la tête, elle sourit ; visages, mains et pagne tiennent jusqu'au bout. L'image est sortie du premier coup de la consigne écrite par `consigne.py` : 20 sur 20 au juge, sans retouche, en 24 min. Seul écart à l'œil : elle paraît plus jeune que les 25 ans demandés.

Le propriétaire a refusé Wan 2.2 et Klein le 30 décembre ; depuis, un autre modèle lui est d'abord montré : ces deux plans lui sont envoyés. **Aucun film avant son accord.**
Le calcul se fait chez Hugging Face, sur le compte gratuit du propriétaire : `animer` dépose l'image et écrit l'appel, Claude le fait par le connecteur, `recevoir` agrandit et lisse. N'y envoyer que des images créées, jamais une photo où l'on reconnaît quelqu'un.

## Ce que nous n'imitons pas encore
- **Calques et gomme** (séparer une image, effacer un objet) : étape 5. **Dictionnaire de prononciation, ton écrit dans le texte** : étapes 9 et 10. **Doublage** : étape 20.
- **La beauté d'une image de Nano Banana 3** : 1214 points contre 1094 pour notre modèle libre (`ANALYSE.md`).
