#!/usr/bin/env python3
"""Illustrations fournies par le propriétaire (images générées) -> médias nets et lumineux pour le fond "video".

    python3 moteur/illustrations.py grille planche.png sortie/ --noms quartier,parcelle,...   # découpe une planche en tuiles
    python3 moteur/illustrations.py raviver tuile.png tuile.png --voile 68 --saturation 1.2  # retire le voile blanc
    python3 moteur/illustrations.py quadriller image.jpg 0.2 0.3 0.7 0.42 0.01 grille.jpg    # copie quadrillée (coordonnées)
    <python du venv> moteur/illustrations.py agrandir entree.png sortie.png                   # ×4 (Real-ESRGAN anime 6B, CPU)
    <python du venv> moteur/illustrations.py preparer planche.png carte.png projets/<p> --noms a,b,...  # tout d'un coup
                                                    # (« - » à la place d'un nom : case de la planche ignorée)

Agrandissement : `bash moteur/installer-agrandissement.sh` crée un environnement à part (torch CPU, spandrel, modèle
Real-ESRGAN anime 6B, empreinte vérifiée) et affiche le python à utiliser. Sans lui, `--simple` agrandit en Lanczos (flou).
Les images sont réenregistrées sans aucune métadonnée. Lancer avec `python3 -I` si les images viennent d'un téléchargement.
"""
import argparse, glob, os, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

Image.MAX_IMAGE_PIXELS = None
ICI = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(os.environ.get("XDG_CACHE_HOME", os.path.expanduser("~/.cache")), "geometre-topo", "agrandir")
MODELE = os.path.join(CACHE, "RealESRGAN_x4plus_anime_6B.pth")


def bandes(profil, seuil):
    res, dans, d = [], False, 0
    for i, v in enumerate(profil):
        if v > seuil and not dans: d, dans = i, True
        elif v <= seuil and dans: res.append((d, i - 1)); dans = False
    if dans: res.append((d, len(profil) - 1))
    return res


def tuiles(chemin):
    """Repère les gouttières claires et uniformes d'une planche ; renvoie les boîtes des tuiles, ligne par ligne.
    Les colonnes sont cherchées ligne par ligne : une planche peut avoir 2 cases sur une ligne et 3 sur la suivante."""
    a = np.asarray(Image.open(chemin).convert("RGB")).astype(int); H, W, _ = a.shape
    clair = a.min(axis=2) > 238
    def coupes(prof, n):
        bs = [b for b in bandes(prof, 0.92) if 0 < b[0] and b[1] < n - 1]        # gouttières intérieures
        bords, x = [], 0
        for b0, b1 in bs: bords.append((x, b0 - 1)); x = b1 + 1
        bords.append((x, n - 1)); return bords
    res = []
    for (y0, y1) in coupes(clair.mean(axis=1), H):
        m = min(20, (y1 - y0) // 8)                                                 # sans les bords de la ligne
        for (x0, x1) in coupes(clair[y0 + m:y1 - m + 1].mean(axis=0), W):
            res.append((x0 + 2, y0 + 2, x1 - 1, y1 - 1))
    return res


def raviver(im, voile=68, saturation=1.2):
    """Retire en partie un voile blanc (niveau `voile` ramené à 0) et ravive les couleurs, sans assombrir les clairs."""
    a = np.asarray(im.convert("RGB")).astype(float); a = np.clip((a - voile) / (255 - voile) * 255, 0, 255)
    return ImageEnhance.Color(Image.fromarray((a + 0.5).astype(np.uint8))).enhance(saturation)


def agrandir(im, simple=False, tuile=192, marge=16):
    """×4. Real-ESRGAN anime 6B (traits nets, aplats propres) par tuiles recouvrantes, ou Lanczos si `simple`."""
    if simple: return im.resize((im.width * 4, im.height * 4), Image.LANCZOS)
    try:
        import torch
        from spandrel import ModelLoader            # charge le modèle avec un dépickleur restreint (pas de code exécuté)
    except ImportError:
        sys.exit("torch/spandrel absents : lancer « bash moteur/installer-agrandissement.sh » puis utiliser le python indiqué, "
                 "ou passer --simple")
    if not os.path.exists(MODELE): sys.exit(f"modèle absent : {MODELE} (installer-agrandissement.sh)")
    torch.set_num_threads(max(1, (os.cpu_count() or 2)))
    if not hasattr(agrandir, "_m"): agrandir._m = ModelLoader().load_from_file(MODELE).model.eval()
    m = agrandir._m; e = 4
    a = torch.from_numpy(np.asarray(im.convert("RGB")).astype(np.float32) / 255).permute(2, 0, 1)[None]
    _, _, h, w = a.shape; out = torch.zeros(1, 3, h * e, w * e)
    with torch.inference_mode():
        for y in range(0, h, tuile):
            for x in range(0, w, tuile):
                ya, xa = max(0, y - marge), max(0, x - marge); yb, xb = min(h, y + tuile + marge), min(w, x + tuile + marge)
                o = m(a[:, :, ya:yb, xa:xb]); cy0, cx0 = (y - ya) * e, (x - xa) * e
                hy, hx = (min(h, y + tuile) - y) * e, (min(w, x + tuile) - x) * e
                out[:, :, y * e:y * e + hy, x * e:x * e + hx] = o[:, :, cy0:cy0 + hy, cx0:cx0 + hx]
    return Image.fromarray((out[0].clamp(0, 1).permute(1, 2, 0).numpy() * 255 + 0.5).astype(np.uint8))


def quadriller(src, u0, v0, u1, v1, pas, out):
    """Copie quadrillée d'une zone (fractions de l'image) : lire les coordonnées des points (`point`, `contour`, zones)."""
    im = Image.open(src).convert("RGB"); W, H = im.size
    cr = im.crop((int(u0 * W), int(v0 * H), int(u1 * W), int(v1 * H))); cr = cr.resize((900, int(900 * cr.height / cr.width)), Image.LANCZOS)
    d = ImageDraw.Draw(cr); w, h = cr.size
    pol = glob.glob(os.path.join(ICI, "..", "polices", "Inter-Bold.*")); f = ImageFont.truetype(pol[0], 14) if pol else None
    for axe, (a0, a1) in enumerate(((u0, u1), (v0, v1))):
        for i in range(int(round((a1 - a0) / pas)) + 1):
            val = a0 + i * pas; p = (val - a0) / (a1 - a0) * (w if axe == 0 else h); fort = i % 5 == 0
            coul = ((255, 0, 0) if fort else (255, 170, 170)) if axe == 0 else ((0, 0, 255) if fort else (170, 170, 255))
            d.line([(p, 0), (p, h)] if axe == 0 else [(0, p), (w, p)], fill=coul, width=1)
            if fort: d.text((p + 2, 2) if axe == 0 else (2, p + 2), f"{val:.3f}".rstrip("0"), fill=coul, font=f)
    cr.save(out, quality=88)


def jpeg(im, chemin):
    im.convert("RGB").save(chemin, quality=90, optimize=True)     # nouvelle image : aucune métadonnée (GPS, logiciel) reprise
    print(f"  {chemin}  {im.width}×{im.height}  {os.path.getsize(chemin) // 1024} Ko", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    g = sp.add_parser("grille"); g.add_argument("planche"); g.add_argument("dossier"); g.add_argument("--noms")
    r = sp.add_parser("raviver"); r.add_argument("entree"); r.add_argument("sortie")
    for q in (r,):
        q.add_argument("--voile", type=float, default=68); q.add_argument("--saturation", type=float, default=1.2)
    a = sp.add_parser("agrandir"); a.add_argument("entree"); a.add_argument("sortie"); a.add_argument("--simple", action="store_true")
    q = sp.add_parser("quadriller"); q.add_argument("image"); q.add_argument("zone", nargs=5, type=float); q.add_argument("sortie")
    p = sp.add_parser("preparer"); p.add_argument("planche"); p.add_argument("carte"); p.add_argument("projet")
    p.add_argument("--noms", required=True); p.add_argument("--simple", action="store_true")
    p.add_argument("--voile", type=float, default=68); p.add_argument("--saturation", type=float, default=1.2)
    p.add_argument("--voile_carte", type=float, default=18); p.add_argument("--saturation_carte", type=float, default=1.06)
    x = ap.parse_args()
    if x.cmd == "grille":
        os.makedirs(x.dossier, exist_ok=True); bt = tuiles(x.planche); noms = x.noms.split(",") if x.noms else []
        im = Image.open(x.planche)
        for i, b in enumerate(bt):
            nom = f"{i + 1:02d}-{noms[i]}" if i < len(noms) else f"{i + 1:02d}"
            im.crop(b).convert("RGB").save(os.path.join(x.dossier, nom + ".png")); print(nom, b)
    elif x.cmd == "raviver": raviver(Image.open(x.entree), x.voile, x.saturation).save(x.sortie)
    elif x.cmd == "agrandir":
        t = time.time(); agrandir(Image.open(x.entree), x.simple).save(x.sortie); print(f"{x.sortie} en {time.time() - t:.0f} s")
    elif x.cmd == "quadriller": quadriller(x.image, *x.zone, x.sortie)
    elif x.cmd == "preparer":
        dst = os.path.join(x.projet, "medias"); os.makedirs(dst, exist_ok=True); noms = x.noms.split(",")
        bt = tuiles(x.planche); im = Image.open(x.planche)
        if len(bt) != len(noms): sys.exit(f"{len(bt)} tuiles trouvées pour {len(noms)} noms")
        gardees = [(b, nom) for b, nom in zip(bt, noms) if nom != "-"]              # « - » : case ignorée (mini-carte…)
        for i, (b, nom) in enumerate(gardees):
            jpeg(agrandir(raviver(im.crop(b), x.voile, x.saturation), x.simple), os.path.join(dst, f"{i + 1:02d}-{nom}.jpg"))
        if x.carte != "-":
            jpeg(agrandir(raviver(Image.open(x.carte), x.voile_carte, x.saturation_carte), x.simple), os.path.join(dst, "carte.jpg"))


if __name__ == "__main__":
    main()
