# Cahier des charges permanent — fidélité des images « Figé réel »

**Projet :** GeometreTopo / Techniques  
**Branche de référence :** `claude/video-production-system-izs0tn`  
**Usage :** document de règles à relire obligatoirement avant chaque session de génération, de correction, d'évaluation ou de livraison d'images.

Ce document consolide les remarques formulées par le propriétaire lors des séances de production, notamment les corrections du 28 au 31 décembre 2026 et la référence positive fournie le 1er janvier 2027. Il complète `AGENTS.md`, `FIDELITE.md`, `PROGRAMME.md` et le JSON de chaque demande. En cas de différence, respecter le brief de scène et la correction la plus récente explicitement validée par le propriétaire ; ne jamais transformer une remarque locale en règle universelle sans vérifier son contexte.

## 1. Principe directeur

Une image doit être une photographie crédible, pas une illustration, un rendu 3D lisse ou une interprétation libre. La fidélité prime sur l'esthétique. Une image belle mais techniquement ou géométriquement inexacte est rejetée.

Évaluer séparément :
- la ressemblance et la continuité du personnage ;
- la fidélité des objets et équipements ;
- les proportions et dimensions relatives ;
- le cadrage, la perspective et les positions ;
- l'environnement et la lumière ;
- le photoréalisme et les textures ;
- la conformité technique du fichier.

Ne pas confondre ressemblance globale, fidélité élément par élément et conformité de livraison.

## 2. Références et continuité du personnage

- La photo maîtresse originale du géomètre est une référence privée d'identité et de continuité. Ne jamais la pousser dans le dépôt public.
- La référence 19/20 transmise par le propriétaire le 1er janvier 2027 est une référence positive de continuité visuelle. Elle montre un homme portant une casquette bleue, un polo bleu marine, un gilet haute visibilité jaune fluorescent à bandes réfléchissantes, un jean bleu et des chaussures de terrain beige/marron, avec un récepteur GNSS Hi-Target sur canne et un contrôleur.
- Utiliser la tenue de cette référence lorsque le brief demande cette tenue. Ne pas remplacer une tenue explicitement différente prescrite par une scène.
- Maintenir la même identité, morphologie, corpulence et apparence d'une image à l'autre lorsque le personnage est visible. Éviter le visage artificiellement lisse, plastique, retouché ou générique.
- Préserver le rendu naturel de la peau, des mains, des bras, des jambes et des vêtements.
- La référence contenant le visage reste privée. Si le brief impose une image sans visage, aucun visage, menton, tête ou reflet révélant le visage ne doit apparaître.
- Une image de référence présente dans GitHub ou la Bibliothèque ne prouve pas qu'elle a été injectée dans le générateur. Consigner les références réellement fournies à ImageGen. Si l'injection n'est pas vérifiable, indiquer « non vérifiable » et bloquer la validation de fidélité.

## 3. Borne cadastrale — règles spécifiques

La borne est un élément prioritaire qui doit être comparé à la chaussure visible, et non évalué isolément.

- Il s'agit d'une petite borne cadastrale en béton, en forme de tronc de pyramide, et non d'un gros plot, d'un poteau ou d'un bloc massif.
- Sa hauteur doit être approximativement celle de la chaussure du géomètre. Elle ne doit jamais monter jusqu'au genou. Toute borne manifestement surdimensionnée est rejetée.
- Respecter les proportions exactes de la référence et du brief : hauteur, largeur à la base et au sommet, inclinaison et profondeur d'implantation.
- Le béton doit présenter une texture réaliste, avec des irrégularités crédibles.
- **Peinture du sommet :** ne pas appliquer une interdiction générale de peinture. Le propriétaire a d'abord demandé qu'une peinture soit retirée d'un essai, puis a explicitement demandé de la rétablir. La référence 19/20 fournie le 1er janvier 2027 montre un sommet rouge. Pour cette configuration, conserver le sommet rouge. Dans toute autre scène, suivre le brief et la référence de scène la plus récente.
- **Ergot métallique :** conserver le minuscule téton/bout de fer qui dépasse au sommet lorsqu'il est demandé ou présent dans la référence. Le propriétaire a signalé explicitement son omission. Il doit être discret, très court et fin, jamais une grosse tige.
- Une pièce métallique ou un ressort qui avait été généré trop long/gros devait être réduit à environ un quart de cette version excessive. Retenir la proportion discrète, pas la pièce surdimensionnée.
- Contrôler systématiquement : forme, hauteur relative à la chaussure, largeur, béton, couleur/peinture du sommet, petit ergot, implantation dans le sol et cohérence d'échelle.

## 4. Équipements topographiques

- Reproduire fidèlement le récepteur GNSS Hi-Target lorsque le brief ou la référence le demande : forme, volume, couleurs, capot, base et détails visibles.
- Respecter la canne : longueur, diamètre, verticalité, segments, fixations et position.
- Préserver le contrôleur, son support, sa pince, ses attaches et la façon dont il est tenu.
- Ne pas inventer, supprimer, fusionner ou déformer les accessoires et éléments techniques.
- Garder des proportions plausibles entre récepteur, canne, contrôleur, mains et corps.
- Les inscriptions et logos doivent rester plausibles ; ne pas accepter de texte fantaisiste ou de marque déformée comme preuve de fidélité.
- Vérifier les équipements comme des objets techniques réels, pas comme de simples accessoires décoratifs.

## 5. Cadrage, corps et point de vue

Le cadrage du JSON de demande est impératif :
- respecter l'angle (face, dos, profil, plongée, contre-plongée, gros plan) ;
- respecter la distance et la focale apparente ;
- respecter la coupe exacte du corps (pied/jambe seulement, mains, corps de dos, coupe à la base du cou, etc.) ;
- respecter l'orientation et les positions relatives des éléments ;
- respecter la place laissée à chaque objet et les proportions dans le cadre ;
- ne pas ajouter une tête, un menton ou un visage si le cadrage les exclut ;
- ne pas élargir la scène ou changer de point de vue pour rendre la composition plus jolie.

Pour une scène qui demande uniquement le pied et le bas de la jambe, ne montrer que ces parties. Pour une scène accroupie dont le haut est coupé à la base du cou, ne montrer ni tête ni menton.

## 6. Décor et photoréalisme

- Reproduire le lieu et le décor spécifiés dans le brief : champ, culture, végétation, terre rouge, chantier, constructions ou autres éléments.
- Ne pas remplacer un champ de maïs ou un environnement précisément décrit par un champ générique, une prairie ou un décor urbain.
- Lorsque le brief situe la scène au Cameroun, viser une apparence locale crédible sans clichés ni détails inventés.
- Lumière, ombres, profondeur, textures du sol, végétation, béton, tissus et peau doivent être cohérents.
- Éviter l'aspect trop lisse, artificiel, plastique, peint ou manifestement généré.
- Ne pas ajouter d'éléments non demandés qui détournent l'attention ou modifient la scène.

## 7. Historique des corrections explicites

Ces retours sont des règles à conserver dans leur contexte :
- Les premières images ont été jugées autour de 12/20 : ce niveau est insuffisant.
- La borne doit arriver à la hauteur de la chaussure et ne jamais être haute comme le genou.
- L'image 003 a été évaluée à 18/20 ; le propriétaire a précisé que 18/20 ne suffit pas et que l'image doit être refaite.
- Sur cette image 003, le propriétaire a commenté l'absence ou la présence de peinture sur la borne et a ensuite demandé de rétablir la peinture.
- Le petit téton métallique au sommet de la borne avait été oublié ; le propriétaire l'a explicitement réclamé.
- Le ressort/élément métallique trop long ou trop gros devait être réduit à environ un quart de sa taille excessive.
- Le personnage ne doit pas avoir un aspect trop lisse ; le rendu doit rester photographique et naturel.
- La référence 19/20 du 1er janvier 2027 est la référence positive récente pour le personnage et son équipement, avec le sommet de borne rouge visible.

## 8. Barème et critères bloquants

- Seuil de validation : **19/20 minimum**. 18/20 est rejeté.
- Ne jamais gonfler, arrondir artificiellement ou relever une note pour atteindre le seuil.
- Attribuer des sous-notes distinctes et justifiées aux critères pertinents.
- Un critère bloquant non conforme entraîne le rejet, même si la moyenne arithmétique dépasse 19/20.
- Critères bloquants typiques : visage visible alors qu'il est interdit ; borne trop grande ou de mauvaise forme ; ergot obligatoire absent ou disproportionné ; tenue erronée ; équipement manquant/déformé ; cadrage non respecté ; décor spécifique remplacé ; référence maîtresse non utilisée ou utilisation non vérifiable.
- Toute caractéristique non vérifiable doit rester « non vérifiable » et ne peut pas être comptée conforme.

## 9. Trois passes de contrôle obligatoires par génération

Pour chaque génération, faire au minimum trois passes distinctes et documentées :

**Passe A — composition et géométrie**
- Cadrage, point de vue, perspective, orientation, distance, échelle, positions relatives et arrière-plan.
- Comparaison avec le JSON et les références réellement injectées.

**Passe B — fidélité élément par élément**
- Examiner chaque objet et chaque attribut : forme, dimensions, proportions, couleurs, matières, textures, état de surface, détails minuscules, accessoires, tenue, équipement, mains, pieds et parties du corps visibles.
- Vérifier notamment la borne par rapport à la chaussure et l'ergot métallique.

**Passe C — défauts et conformité technique**
- Rechercher omissions, ajouts non demandés, artefacts, déformations, incohérences d'échelle, défauts anatomiques, netteté et cohérence lumineuse.
- Vérifier dimensions, format, poids et intégrité du fichier.

Construire une grille reprenant chaque exigence du JSON et de FIDELITE.md avec un statut : **conforme / partiellement conforme / non conforme / non vérifiable**, accompagné d'une justification précise.

Après chaque passe, noter les critères séparément et calculer une note justifiée. Après toute correction, refaire les trois passes complètes. La même version finale doit réussir **trois passes finales consécutives**, chacune à 19/20 minimum, avec tous les critères bloquants conformes.

Les passes de contrôle ne consomment pas de génération. Ne jamais dépasser trois générations par image et par soirée. Après trois échecs, arrêter cette image pour la soirée, consigner les écarts et reprendre lors d'un cycle ultérieur autorisé.

## 10. Livraison et GitHub

- Ne pousser que les images ayant réussi les trois passes finales et tous les contrôles techniques.
- Ne jamais pousser la photo maîtresse privée ou une image publique montrant un visage interdit.
- Le manifeste ne doit contenir que des livrables réellement présents dans le dépôt et validés.
- Documenter les références effectivement injectées, les sous-notes, les trois passes, les écarts corrigés et la décision finale dans README.md et REPONSE.md.
- Après commit, relire les fichiers distants et vérifier le SHA, les dimensions, le poids et l'intégrité des images.
- Si les octets d'une image ne sont pas accessibles ou transférables, documenter le blocage. Ne pas créer de faux fichier ou substitut texte à la place d'une image.
- Ne jamais déclarer une livraison effectuée sur la seule base d'une génération locale.

## 11. Checklist rapide avant validation

- [ ] Le brief et toutes ses exigences ont été relus.
- [ ] La référence maîtresse a été effectivement injectée et son usage est vérifiable.
- [ ] Les références secondaires annoncées ont effectivement été injectées.
- [ ] Le cadrage et les parties du corps visibles sont exacts.
- [ ] Aucun visage interdit n'est visible.
- [ ] Le personnage et la tenue correspondent aux références applicables.
- [ ] La borne est à hauteur de chaussure, jamais au genou.
- [ ] La forme de tronc de pyramide et la texture béton sont correctes.
- [ ] Le sommet rouge est conservé lorsqu'il est indiqué par la référence/brief.
- [ ] Le petit ergot métallique est présent et discret lorsqu'il est demandé.
- [ ] Les équipements topographiques sont complets, exacts et proportionnés.
- [ ] Le décor et les conditions de lumière correspondent au brief.
- [ ] Les trois passes distinctes sont documentées.
- [ ] La même version finale a réussi trois passes consécutives à 19/20 minimum.
- [ ] Tous les critères bloquants sont conformes.
- [ ] Le format, les dimensions, le poids et l'intégrité sont conformes.
- [ ] Le fichier distant et le manifeste ont été vérifiés après commit.

**Règle finale :** en cas de doute, de référence non vérifiable ou d'élément important incertain, ne pas livrer. Documenter précisément le blocage et demander une nouvelle référence ou un arbitrage plutôt que d'inventer.
