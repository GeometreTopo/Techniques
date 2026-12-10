#!/usr/bin/env python3
"""Crée un nouveau projet vidéo numéroté, prêt à remplir.

    python3 moteur/nouveau.py "Titre foncier : les 3 pièges"            -> projets/003-titre-foncier-les-3-pieges/
    python3 moteur/nouveau.py "Titre foncier : les 3 pièges" --slug titre-foncier

Le dossier contient :
  storyboard.json   squelette v2 (ville isométrique, accroche, personnage, document, appel à l'action, couverture)
  script-voix.txt   régénéré ensuite par « voix.py script » à partir des sous-titres
  publication.txt   gabarit du texte de publication (contact repris de marque/marque.json)
  audio/            les MP3 de la voix (versionnés) et les horodatages mot à mot

Les chemins et identifiants n'ont ni accent ni espace ; le texte affiché garde tous ses accents.
"""
import sys, os, re, json, argparse, unicodedata

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
PROJETS = os.path.join(RACINE, "projets")


def slug(texte, longueur=48):
    s = unicodedata.normalize("NFKD", texte).encode("ascii", "ignore").decode("ascii").lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    if len(s) > longueur: s = s[:longueur].rsplit("-", 1)[0]
    return s or "video"


def prochain_numero():
    nums = [int(m.group(1)) for d in os.listdir(PROJETS) if (m := re.match(r"(\d{3})-", d))] if os.path.isdir(PROJETS) else []
    return max(nums, default=0) + 1


def squelette(titre, contact):
    wa = contact.get("whatsapp", "")
    return {
        "titre": titre,
        "graine": 7,
        "monde": {"style": "iso", "miniature": True, "terrains_nus": [[2, 3, 2]]},
        "progression": {"etapes": 3},
        "intentions": {
            "signature": "À ÉCRIRE : l'effet signature (un seul), avec son numéro dans le catalogue des 10 000 effets.",
            "soutien": ["À ÉCRIRE : 2 ou 3 effets de soutien (numéros)"],
            "idees": ["À ÉCRIRE : 2 ou 3 idées de mise en scène (numéros du catalogue des 1000 idées)"],
        },
        "ecart": 0.35,
        "couverture_en_ouverture": 0.6,     # la miniature en première image, puis fondu vers la scène 1
        "voix": {"fournisseur": "ElevenLabs", "voix": "Rose", "voice_id": "J98ihvzfUhntVxCl0jCF", "modele": "eleven_v4",
                 "fichier": "audio/voix-complete.mp3"},
        "scenes": [
            {   # 1. Accroche : le plan se relève en 3D et la caméra plonge sur la parcelle
                "sous_titre": "À ÉCRIRE : la phrase d'accroche, avec un *mot clé* surligné.",
                "pause": 0.6,
                "camera": {"parcelle": [2, 3, 2], "zoom": 0.95, "ecran": [-160, -190],
                           "depart": {"vue": "ensemble", "iso": 0, "zoom": 0.33, "ecran": [0, -154]}, "voyage": 2.4},
                "elements": [
                    {"type": "surbrillance", "parcelle": [2, 3, 2], "couleur": "rouge", "debut": 1.6},
                    {"type": "panneau", "parcelle": [2, 3, 2], "texte": "TERRAIN\nÀ VENDRE", "debut": 1.8},
                    {"type": "titre", "texte": "TITRE *COURT*", "y": 420, "taille": 76, "surligne": True, "debut": 1.2},
                ],
            },
            {   # 2. Le problème raconté par des personnages (flou de profondeur sur la ville)
                "sous_titre": "À ÉCRIRE : le problème, raconté simplement.",
                "pause": 0.3, "etape": 0,
                "camera": {"parcelle": [2, 3, 2], "zoom": 1.45}, "flou": 7, "voile": 0.15,
                "elements": [
                    {"type": "titre", "texte": "LE *PROBLÈME*", "y": 420, "taille": 66, "surligne": True, "debut": 0.1},
                    {"type": "personne", "role": "vendeur", "x": 290, "y": 1290, "taille": 600, "emotion": "content",
                     "geste": "pointe", "debut": 0.15, "bulle": "À ÉCRIRE", "bulle_debut": 0.8},
                    {"type": "personne", "role": "acheteur", "x": 800, "y": 1290, "taille": 600, "emotion": "neutre",
                     "geste": "argent", "debut": 0.35, "emotion_apres": {"debut": 1.6, "emotion": "inquiet"}},
                ],
            },
            {   # 3. La solution : le document sort de l'administration qui le délivre
                "sous_titre": "À ÉCRIRE : la vérification à faire, et qui la délivre.",
                "pause": 0.3, "etape": 1,
                "camera": {"lieu": "conservation", "zoom": 1.2},
                "elements": [
                    {"type": "document", "numero": 1, "titre": "TITRE FONCIER", "depuis": "conservation", "x": 660, "y": 1010,
                     "echelle": 0.6, "debut": 0.3},
                    {"type": "personne", "role": "conservateur", "x": 225, "y": 1290, "taille": 470, "geste": "pointe",
                     "emotion": "content", "nom": "Conservateur foncier", "debut": 0.2},
                ],
            },
            {   # 4. Appel à l'action : dézoom sur la ville, logo et bouton WhatsApp
                "sous_titre": "Avant de payer, contactez *Géomètre Topo* sur WhatsApp.",
                "camera": {"vue": "ensemble", "zoom": 0.36, "ecran": [0, -150]}, "voile": 0.4, "flou": 3, "voyage": 1.4,
                "elements": [
                    {"type": "logo", "y": 430, "largeur": 520, "debut": 0.1},
                    {"type": "bouton", "texte": f"WhatsApp  {wa}", "icone": "telephone", "style": "vert", "y": 1200,
                     "taille": 44, "debut": "@contactez", "clic": "@WhatsApp"},
                    {"type": "etiquette", "texte": contact.get("site", ""), "style": "clair", "x": 540, "y": 1320,
                     "taille": 40, "debut": "@Topo"},
                ],
            },
        ],
        "couverture": {
            "camera": {"parcelle": [2, 3, 2], "zoom": 1.1, "ecran": [-60, 60]},
            "elements": [
                {"type": "surbrillance", "parcelle": [2, 3, 2], "couleur": "rouge"},
                {"type": "titre", "texte": "TITRE\n*COURT*", "y": 520, "taille": 104, "surligne": True},
                {"type": "personne", "role": "acheteur", "x": 850, "y": 1420, "taille": 560, "emotion": "inquiet", "geste": "tete"},
                {"type": "etiquette", "texte": f"WhatsApp {wa}", "x": 540, "y": 1600, "style": "vert", "taille": 46},
            ],
        },
    }


def publication(titre, contact):
    return (f"{titre.upper()}\n\n"
            "À ÉCRIRE : 2 ou 3 phrases qui reprennent l'accroche et le problème (mêmes mots que la voix).\n\n"
            "À ÉCRIRE : la liste des points clés de la vidéo.\n\n"
            f"Besoin d'un accompagnement ? WhatsApp : {contact.get('whatsapp', '')} · {contact.get('site', '')}\n"
            f"{contact.get('email', '')}\n\n"
            "#Cameroun #TitreFoncier #Bornage #Geometre #Topo\n")


def main():
    ap = argparse.ArgumentParser(description="Crée projets/NNN-titre/ avec un storyboard v2 à remplir")
    ap.add_argument("titre"); ap.add_argument("--slug", help="nom court du dossier (sans accent ni espace)")
    a = ap.parse_args()
    marque = json.load(open(os.path.join(RACINE, "marque", "marque.json"), encoding="utf-8"))
    contact = marque.get("contact", {})
    nom = f"{prochain_numero():03d}-{slug(a.slug or a.titre)}"
    d = os.path.join(PROJETS, nom)
    if os.path.exists(d): sys.exit(f"existe déjà : {d}")
    os.makedirs(os.path.join(d, "audio"))
    open(os.path.join(d, "audio", ".gitkeep"), "w").close()
    sb = squelette(a.titre, contact)
    json.dump(sb, open(os.path.join(d, "storyboard.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    lignes = [f"Scène {i + 1} : {sc['sous_titre'].replace('*', '')}" for i, sc in enumerate(sb["scenes"])]
    open(os.path.join(d, "script-voix.txt"), "w", encoding="utf-8").write("\n".join(lignes) + "\n")
    open(os.path.join(d, "publication.txt"), "w", encoding="utf-8").write(publication(a.titre, contact))
    print(os.path.relpath(d, RACINE))


if __name__ == "__main__":
    main()
