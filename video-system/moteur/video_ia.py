#!/usr/bin/env python3
"""Vidéo générée par un modèle libre, sur les serveurs gratuits de Hugging Face (docs/VIDEO-IA.md).

    python3 moteur/video_ia.py "Slow cinematic crane shot over the building site…" sortie.mp4 --image depart.jpg
    python3 moteur/video_ia.py "…" sortie.mp4 --image depart.jpg --modele ltx --duree 4 --graine 3

cosmos (défaut) : NVIDIA Cosmos 3 Super, la meilleure image parmi les modèles libres publiables, 480 × 832, muet.
ltx             : LTX-2.5, 832 × 1472 avec le son, avec ou sans image de départ.
wan             : Wan 2.2 14B, secours, 480 × 832, muet.

L'image part chez Hugging Face : jamais de visage, de nom de client ni de plan identifiable.
Le jeton du compte (gratuit) est ajouté par le proxy, en-tête X-HF-Authorization ; hors du cloud, variable HF_TOKEN."""
import argparse, json, os, sys, time, requests

NEG = "text, watermark, logo, distorted objects, jitter, flicker, low quality"
MODELES = {   # hôte, commande, durée maximale (s), arguments (« image » est remplacé par le fichier envoyé)
    "cosmos": ("hugging-apps-cosmos3-super-image2video-4step", "generate", 7.8,
               lambda p, image, d, g: [image, p, "480×832  (9:16)", round(d * 24 / 4) * 4 + 1, NEG, g, False]),
    "ltx": ("lightricks-ltx-2-5", "run", 10, lambda p, image, d, g: [p, image, 1472, 832, d, g, "conv", False, False, False]),
    "wan": ("upsampler-wan-2-2-14b-image-to-video", "generate_video", 5, lambda p, image, d, g: [image, p, 6, NEG, d, 1, 1, g, False, None]),
}


def lien(x):
    """Première adresse de fichier dans la réponse."""
    for v in (x.values() if isinstance(x, dict) else x if isinstance(x, list) else ()):
        u = v if isinstance(v, str) and v.startswith("http") else lien(v)
        if u: return u


def generer(prompt, sortie, image=None, modele="cosmos", duree=4.0, graine=1):
    hote, commande, maxi, arguments = MODELES[modele]
    if not image and modele != "ltx": sys.exit(f"{modele} anime une image : ajouter --image (ou --modele ltx)")
    s = requests.Session(); base = f"https://{hote}.hf.space/gradio_api"; t = time.time(); fichier = None
    if os.environ.get("HF_TOKEN"): s.headers["X-HF-Authorization"] = "Bearer " + os.environ["HF_TOKEN"]
    if image:
        with open(image, "rb") as f: r = s.post(base + "/upload", files={"files": (os.path.basename(image), f)}, timeout=60)
        r.raise_for_status(); fichier = {"path": r.json()[0], "meta": {"_type": "gradio.FileData"}}
    r = s.post(f"{base}/call/{commande}", json={"data": arguments(prompt, fichier, min(duree, maxi), graine)}, timeout=60); r.raise_for_status()
    with s.get(f"{base}/call/{commande}/{r.json()['event_id']}", stream=True, timeout=600) as flux:
        nom = None
        for ligne in flux.iter_lines(decode_unicode=True):
            if ligne.startswith("event:"): nom = ligne[6:].strip()
            elif ligne.startswith("data:") and nom in ("complete", "error"):
                d = json.loads(ligne[5:]); break
        else: sys.exit("Le serveur a coupé la connexion : relancer")
    if nom == "error":
        m = (d or {}).get("error") or "ZeroGPU"               # certains serveurs taisent la raison : c'est presque toujours le quota
        sys.exit("Quota gratuit du jour épuisé, ou jeton Hugging Face absent : docs/VIDEO-IA.md" if "ZeroGPU" in m else m)
    r = s.get(lien(d), timeout=120); r.raise_for_status()
    with open(sortie, "wb") as f: f.write(r.content)
    print(f"{sortie} : {modele}, {len(r.content) / 1e6:.1f} Mo en {time.time() - t:.0f} s")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("prompt"); a.add_argument("sortie"); a.add_argument("--image"); a.add_argument("--modele", choices=MODELES, default="cosmos")
    a.add_argument("--duree", type=float, default=4.0); a.add_argument("--graine", type=int, default=1)
    generer(**vars(a.parse_args()))
