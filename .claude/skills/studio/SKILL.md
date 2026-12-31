---
name: studio
description: Le studio de Géomètre Topo en une seule commande, à la manière de Higgsfield, Google Flow, Nano Banana, Veo, Muse, Topaz Astra et ElevenLabs, mais avec des outils libres, chez nous et sans abonnement. À utiliser dès qu'il faut mettre une photo en mouvement (avancée, orbite, vertige…), faire vivre une image (vent, étoffes, gestes), créer, retoucher ou agrandir une image, dire un texte avec une voix du catalogue, fabriquer un bruitage, assembler des scènes en un film, contrôler une vidéo finie, ou quand le propriétaire cite l'un de ces services ou demande « le studio ».
---

# Le studio : `python3 video-system/studio/studio.py`
Construit avec la méthode CLI-Anything : une commande par geste, `--json` partout, l'outil réel ou une erreur claire. Marche depuis n'importe quel dossier.

```bash
S="python3 video-system/studio/studio.py"
$S etat                                                    # ce qui est prêt ; sinon : bash video-system/studio/installer.sh --tout (images : installer-image.sh, à part)
$S catalogue mouvements                                    # aussi : voix, elements, bruits wind
$S plan photo.jpg orbite --duree 4 --centre 0.4 0.6        # une photo et un mot : la caméra se déplace, rien n'est inventé (1 min)
$S consigne "@geometre measures @borne on @terre" -o c.txt # la consigne complète, en anglais, avec les fiches de nos éléments
$S image c.txt --fond ; $S attendre 0002 --limite 500      # une image créée (26 min) ; « attendre » se relance tant qu'il rend le code 3
$S juge 0002                                               # un regard indépendant : note sur 20, fautes, correction ; aussi --contre 0003, ou un plan .mp4 (ce qui dérive)
$S retouche 0002 0003 --zone 0.5 0 1 0.3                   # une zone reprise d'un autre essai, au lieu de tout redessiner
$S nettete 0002                                            # 1080 × 1920 sans repeindre ; --creation 1 : matière ajoutée, images générées seulement
$S animer 0002 "A light wind moves the banana leaves"      # rend un appel : le faire avec l'outil indiqué, puis « $S recevoir 0005 ADRESSE --fond »
$S voix texte.txt --voix voxcpm-femme --fond               # une phrase par ligne ; rend aussi l'instant de chaque mot
$S bruit "footsteps on gravel" --duree 4                   # mots simples en anglais ; dit ce qu'il n'a pas compris
$S film scenes.json -o film.mp4 --fond                     # image + mouvement + voix + bruit + titre, par scène ; format : docstring de studio/film.py
$S controle film.mp4                                       # taille, coupes, noir, image figée, niveau du son
$S travaux ; $S refaire 0001 force=0.6 mouvement=recul     # l'historique, et repartir d'un résultat
```
- Un **numéro** (`0002`) remplace un fichier partout, même dans `scenes.json`. Codes : 0 fait, 1 échec avec sa raison, 2 commande mal écrite, 3 pas encore fini. Avec `--json`, une seule réponse sur la sortie, le journal à part.
- Les gros modèles (image, voix, film) passent l'un après l'autre : la mémoire n'en tient qu'un. Résultats dans `video-system/sortie/studio/`, hors dépôt, perdus avec le conteneur : copier ce qui sert dans le projet.

## Règles, avant tout emploi dans un film
- **Ses images** : jamais de flou, jamais de visage reconnaissable, un lieu pour un seul film. Un mouvement en relief sur l'une d'elles se montre au propriétaire avant tout emploi (30 décembre 2026).
- **Image créée ou animée** : jamais une vraie personne, jamais présentée comme un vrai chantier, étiquette « contenu IA ». Cosmos 3 (`animer`) : à faire accepter par lui d'abord ; Wan 2.2 et Klein restent refusés.
- **`nettete --creation`** au-dessus de 0 : jamais sur une photo de terrain, une borne, un plan ou un écran.
- **`juge`** envoie l'image à Google, qui la garde : images créées ou déjà publiques seulement. Il classe bien mais reste indulgent : l'œil décide.
- **Voix** d'une personne réelle : seulement s'il la demande. Voix d'ElevenLabs et de Fish en offre gratuite : jamais dans une vidéo publiée.
- Une vraie vidéo du calendrier se fait avec le skill `video-motion-geometre-topo` ; le studio lui fournit des plans, des images et des sons.

## Les services eux-mêmes
`$S services` dit comment chacun se commande et quel accès nous avons. Aucun n'est ouvert par programme sans payer. Pour un essai à la main dans Google Flow ou Muse, `$S consigne "…" --pour flow|nano-banana|muse` prépare le texte, les images à joindre et les
gestes à faire. Ne jamais piloter la session Google du propriétaire, ne jamais acheter de crédits.

## Changer quelque chose
Une étape de `video-system/studio/FEUILLE-DE-ROUTE.md` à la fois, puis `python3 video-system/studio/test_studio.py` (une demi-minute ; `--complet` : un vrai film en plus, deux minutes et demie).
