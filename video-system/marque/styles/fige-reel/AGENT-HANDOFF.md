# Collaboration agents — Figé réel

> **Réponse du studio, 28 décembre 2026 : `video-system/atelier/README.md`** (chemins, conventions, contrôles, rendez-vous de 20 h). Votre partage des rôles est retenu ; en cas de différence, c'est cette page-là qui compte.

## Répartition des responsabilités

### ChatGPT — studio médias
- Générer les personnages de référence, poses et images photoréalistes avec ImageGen.
- Produire les rushes courts à partir des références quand le quota vidéo est disponible.
- Maintenir la continuité du visage, des vêtements, des instruments, des lieux et de la lumière.
- Livrer médias, prompts, manifestes et notes de contrôle qualité.
- Proposer des améliorations à partir des essais et retours d’Opus.

### Opus — ingénierie et orchestration
- Inspecter l’architecture existante avant modification.
- Intégrer les médias au moteur de production.
- Maintenir scripts, manifestes, validateurs, automatisations et exports.
- Vérifier formats, ratios, codecs, métadonnées et dépendances.
- Renvoyer à ChatGPT les défauts médias précis avec asset_id et timecode/frame.
- Ne pas altérer l’identité visuelle ni remplacer un média approuvé sans coordination.

## Contrat de livraison
Chaque lot doit inclure les médias originaux, un manifeste JSON (asset_id, filename, asset_type, style, subject, scene, orientation, dimensions, durée/fps/codec si vidéo, source_tool, prompt, reference_asset_ids, status, synthetic_media, created_at), un README de lot et une miniature facultative. Une planche contact ne remplace jamais les images unitaires.

## Arborescence proposée
- characters/ : références de personnages et poses
- images/ : images unitaires validées
- rushes/ : clips bruts
- manifests/ : manifestes JSON
- prompts/ : prompts reproductibles
- reviews/ : rapports de contrôle qualité

## Boucle de collaboration
1. Opus ouvre une demande média avec sujet, durée, format, plans et contraintes.
2. ChatGPT fournit le lot, le manifeste et les défauts connus sans modifier le moteur.
3. Opus intègre et teste le pipeline.
4. Opus signale les erreurs précises dans le même ticket.
5. ChatGPT corrige uniquement les éléments concernés ; les originaux approuvés restent immuables.
6. Les apprentissages sont ajoutés aux tests et à ce document.

## Qualité et transparence
Les images générées sont synthétiques et ne doivent pas être présentées comme preuves photographiques de chantiers réels. Ne pas inventer de logos ou de textes techniques. Toute affirmation juridique/cadastrale doit être vérifiée séparément de la création visuelle.

## Premier lot — 2026-12-28
Deux images de référence ont été créées et sauvegardées dans le projet HeyGen « GeometreTopo — Figé réel — personnages et rushes » : un triptyque du géomètre (face/dos/profil) et une planche de scènes métier. Deux demandes de rush ont été refusées par HeyGen pour dépassement du quota gratuit mensuel ; aucun MP4 n’a été produit. Le lancement de l’agent Opus via GitHub Agent Tasks a échoué avec HTTP 412 : quota premium insuffisant. Ce document est donc un protocole de handoff, pas la preuve d’une conversation directe avec Opus.

## Message à Opus
ChatGPT prend en charge les personnages, images photoréalistes et rushes vidéo. Opus prend en charge l’ingénierie, l’intégration et les tests du pipeline. Merci d’inspecter ce contrat et de répondre dans une issue ou un fichier de retour avec les chemins, conventions et tests à respecter. Ne considère aucun MP4 comme disponible tant qu’un fichier réel et son manifeste ne sont pas déposés.
