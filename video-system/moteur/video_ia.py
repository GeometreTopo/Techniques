#!/usr/bin/env python3
"""Vidéo générée par un modèle libre, sur les serveurs gratuits de Hugging Face (docs/VIDEO-IA.md).

    python3 moteur/video_ia.py "Slow cinematic crane shot over the building site…" sortie.mp4 --image depart.jpg
    python3 moteur/video_ia.py "…" sortie.mp4 --image depart.jpg --modele ltx --duree 4 --graine 3

cosmos (défaut) : NVIDIA Cosmos 3 Super, la meilleure image parmi les modèles libres publiables, 480 × 832, muet.
ltx             : LTX-2.5, 832 × 1472 avec le son, avec ou sans image de départ.
wan             : Wan 2.2 14B, secours, 480 × 832, muet.
local           : Wan 2.2 5B Turbo (Apache 2.0) sur notre serveur, sans compte ni quota ni envoi : 480 × 832, muet, lent. Avec --image (conseillé) ou sans.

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


def local(prompt, sortie, image, duree, graine):
    """Wan 2.2 TI2V 5B Turbo par stable-diffusion.cpp (installé par installer-images-ia.sh ; modèles : docs/VIDEO-IA.md)."""
    import subprocess, tempfile
    from PIL import Image, ImageOps
    C = os.path.expanduser("~/.cache/geometre-topo/images-ia"); M = os.path.join(C, "modeles"); t = time.time()
    with tempfile.TemporaryDirectory() as d:
        cmd = [os.path.join(C, "sdcpp/build/bin/sd-cli"), "-M", "vid_gen", "--diffusion-model", os.path.join(M, "Wan2_2-TI2V-5B-Turbo-Q6_K.gguf"), "--vae", os.path.join(M, "wan2.2_vae.safetensors"),
               "--t5xxl", os.path.join(M, "umt5-xxl-encoder-Q5_K_M.gguf"), "-p", prompt, "--cfg-scale", "1", "--sampling-method", "euler", "--steps", "4", "--flow-shift", "5", "-W", "480", "-H", "832",
               "--video-frames", str(round(duree * 24 / 4) * 4 + 1), "--fps", "24", "-s", str(graine), "-t", str(os.cpu_count() or 4), "--diffusion-fa",
               "--vae-tiling", "--vae-tile-size", "256x256", "--vae-tile-overlap", "0.25", "-o", os.path.join(d, "v.avi")]
        if image:
            ImageOps.fit(Image.open(image).convert("RGB"), (480, 832), Image.LANCZOS).save(os.path.join(d, "i.png")); cmd += ["-i", os.path.join(d, "i.png")]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode or not os.path.exists(os.path.join(d, "v.avi")): sys.exit("échec de sd-cli :\n" + (r.stderr or r.stdout)[-1500:])
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(d, "v.avi"), "-an", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", sortie], check=True)
    print(f"{sortie} : local, {duree:.1f} s d'image en {time.time() - t:.0f} s de calcul")


def generer(prompt, sortie, image=None, modele="cosmos", duree=4.0, graine=1):
    if modele == "local": return local(prompt, sortie, image, duree, graine)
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
    a.add_argument("prompt"); a.add_argument("sortie"); a.add_argument("--image"); a.add_argument("--modele", choices=[*MODELES, "local"], default="cosmos")
    a.add_argument("--duree", type=float, default=4.0); a.add_argument("--graine", type=int, default=1)
    generer(**vars(a.parse_args()))
