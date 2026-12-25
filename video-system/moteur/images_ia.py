"""Images générées pour illustrer les détails des scènes (argent, bureau, terrain, documents…) : Qwen-Image, Apache 2.0.

Installation (une fois par session, environ 13,5 Go, hors du dépôt) : bash moteur/installer-images-ia.sh

    python3 -I moteur/images_ia.py generer "PROMPT" sortie.jpg [--graine 1] [--style plat|illustration|photo|fige] [--carre]
    python3 -I moteur/images_ia.py lot projets/<p>          # toutes les images de projets/<p>/images-ia.json
    python3 -I moteur/images_ia.py planche projets/<p>      # planche de contrôle des images du projet
    python3 -I moteur/images_ia.py retoucher IMAGE sortie.jpg "CONSIGNE"      # passe photographique sur une image de synthèse, 27 min (docs/IMAGES-IA.md)

`images-ia.json` : {"style": "plat", "images": [{"nom": "argent", "prompt": "…", "graine": 1}, …]}.
Chaque image sort en JPEG 1080 × 1920 (9:16) sans métadonnées dans `projets/<p>/medias/ia-<nom>.jpg`, prête pour un plan
(`fond: video`, élément image) ou un détail de scène. Une image déjà faite n'est pas refaite (`--refaire` pour forcer).

Génération sur processeur : petit format (576 × 1024 par défaut), 4 étapes grâce à Qwen-Image-Lightning, puis
agrandissement Lanczos avec accentuation légère. Les prompts s'écrivent de préférence en anglais (mieux compris) ;
le style commun (clair, lumineux, Cameroun, sans texte) est ajouté automatiquement. Règles : aucune personne
reconnaissable ni réelle, aucun logo ni marque, aucun texte dans l'image (les textes se posent avec le moteur).
"""
import argparse, json, os, shutil, subprocess, sys, tempfile, time

CACHE = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"), "geometre-topo", "images-ia")
SD = os.path.join(CACHE, "sdcpp", "build", "bin", "sd-cli")
M = os.path.join(CACHE, "modeles")
LORA = "Qwen-Image-Lightning-4steps-V2.0-bf16"; MODELE = "Qwen_Image-Q3_K_S.gguf"
LORA_R = "Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16"; MODELE_R = "qwen-image-edit-2511-Q3_K_S.gguf"; VUE = "Qwen2.5-VL-7B-Instruct.mmproj-Q8_0.gguf"          # retouche
STYLES = {
    # Style par défaut, demandé par le propriétaire le 20 décembre 2026 : très plat, très pâle, simpliste, comme ses planches.
    "plat": ("Very simple minimalist flat vector illustration, very flat 2D shapes with no gradients, no texture, no shading, "
             "very faded washed-out pastel colors, low saturation, soft beige, pale orange, pale blue and pale green palette, "
             "plain light background with lots of empty space, few details, clean editorial style, set in Cameroon, "
             "no text, no letters, no logo, no watermark."),
    "photo": ("Bright, clean, realistic photograph, natural daylight, set in Cameroon, Central Africa, sharp focus, "
              "soft colors, uncluttered composition, no text, no letters, no logo, no watermark."),
    "illustration": ("Clean modern flat illustration for motion design, bright and airy palette with white, green and "
                     "orange accents, soft shadows, set in Cameroon, no text, no letters, no logo, no watermark."),
    # Personnages et objets du style Figé, à découper ensuite avec fige.py (secours quand Canva refuse).
    "fige": ("Character sheet in one single row, all figures the same size, full body from head to shoes, wide empty gaps "
             "between the figures. Clean modern flat 2D vector drawing, thin soft dark outlines, light cel shading, bright "
             "colors, plain flat uniform light grey background, no ground, no shadows, no scenery, no text, no letters, no logo."),
}


def verifier(retouche=False):
    noms = (MODELE_R, LORA_R + ".safetensors", VUE) if retouche else (MODELE, LORA + ".safetensors")
    manque = [p for p in (SD, *(os.path.join(M, n) for n in noms)) if not os.path.exists(p)]
    if manque:
        sys.exit(f"Qwen-Image n'est pas installé : bash moteur/installer-images-ia.sh{' --retouche' if retouche else ''}\n  manque : " + ", ".join(manque))


def generer(prompt, sortie, graine=1, style="plat", carre=False, largeur=576, hauteur=1024, etapes=4, image=None):
    """« image » : retouche cette image (Qwen-Image-Edit) au lieu d'en créer une ; le style commun n'est alors pas ajouté."""
    verifier(bool(image))
    from PIL import Image, ImageFilter
    if carre:
        largeur = hauteur = 768
    texte = f"{prompt.strip()} <lora:{LORA_R}:1>" if image else f"{prompt.strip()} {STYLES[style]} <lora:{LORA}:1>"
    with tempfile.TemporaryDirectory() as tmp:
        brut = os.path.join(tmp, "brut.png")
        cmd = [SD, "--diffusion-model", os.path.join(M, MODELE_R if image else MODELE),
               "--vae", os.path.join(M, "Qwen_Image-VAE.safetensors"),
               "--llm", os.path.join(M, "Qwen2.5-VL-7B-Instruct.Q3_K_S.gguf"),
               "--lora-model-dir", M, "-p", texte, "--cfg-scale", "1", "--sampling-method", "euler",
               "--flow-shift", "3", "--steps", str(etapes), "-W", str(largeur), "-H", str(hauteur),
               "-s", str(graine), "-t", str(os.cpu_count() or 4), "-o", brut,
               "--vae-tiling", "--vae-tile-size", "512x512", "--vae-tile-overlap", "0.25"]   # par tuiles : décodé en bloc, il a été tué faute de mémoire
        if image: cmd += ["-r", os.path.abspath(image), "--llm_vision", os.path.join(M, VUE), "--model-args", "qwen_image_zero_cond_t=true", "--mmap"]
        t0 = time.time()
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode or not os.path.exists(brut):
            sys.exit("échec de sd-cli :\n" + (r.stderr or r.stdout)[-2000:])
        im = Image.open(brut).convert("RGB")
    k = 1080 / min(largeur, hauteur)
    cible = (round(largeur * k), round(hauteur * k))
    im = im.resize(cible, Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    os.makedirs(os.path.dirname(os.path.abspath(sortie)), exist_ok=True)
    im.save(sortie, "JPEG", quality=92, optimize=True)  # nouvelle image : aucune métadonnée
    print(f"{sortie}  ({time.time() - t0:.0f} s)", flush=True)


def lot(projet, refaire=False):
    conf = json.load(open(os.path.join(projet, "images-ia.json"), encoding="utf-8"))
    for it in conf["images"]:
        out = os.path.join(projet, "medias", f"ia-{it['nom']}.jpg")
        if os.path.exists(out) and not refaire:
            print("déjà fait :", out); continue
        generer(it["prompt"], out, it.get("graine", 1), it.get("style", conf.get("style", "plat")), it.get("carre", False))


def planche(projet):
    from PIL import Image
    conf = json.load(open(os.path.join(projet, "images-ia.json"), encoding="utf-8"))
    ims = [Image.open(p).convert("RGB") for p in
           (os.path.join(projet, "medias", f"ia-{i['nom']}.jpg") for i in conf["images"]) if os.path.exists(p)]
    if not ims:
        sys.exit("aucune image")
    w, h = 270, 480
    pl = Image.new("RGB", (w * len(ims) + 10 * (len(ims) + 1), h + 20), "white")
    for k, im in enumerate(ims):
        im.thumbnail((w, h)); pl.paste(im, (10 + k * (w + 10), 10))
    out = os.path.join(projet, "medias", "ia-planche.jpg"); pl.save(out, quality=88); print(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    g = sp.add_parser("generer"); g.add_argument("prompt"); g.add_argument("sortie")
    g.add_argument("--graine", type=int, default=1); g.add_argument("--style", choices=STYLES, default="plat")
    g.add_argument("--carre", action="store_true"); g.add_argument("--largeur", type=int, default=576)
    g.add_argument("--hauteur", type=int, default=1024); g.add_argument("--etapes", type=int, default=4)
    l = sp.add_parser("lot"); l.add_argument("projet"); l.add_argument("--refaire", action="store_true")
    p = sp.add_parser("planche"); p.add_argument("projet")
    r = sp.add_parser("retoucher"); r.add_argument("image"); r.add_argument("sortie"); r.add_argument("prompt"); r.add_argument("--graine", type=int, default=1)
    a = ap.parse_args()
    if a.cmd == "generer":
        generer(a.prompt, a.sortie, a.graine, a.style, a.carre, a.largeur, a.hauteur, a.etapes)
    elif a.cmd == "lot":
        lot(a.projet, a.refaire)
    elif a.cmd == "retoucher":
        generer(a.prompt, a.sortie, a.graine, image=a.image)
    else:
        planche(a.projet)


if __name__ == "__main__":
    main()
