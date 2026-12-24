#!/usr/bin/env python3
"""Prépare les vidéos et photos de terrain d'un projet (vidéo 004) : découpe, recadrage, stabilisation, étalonnage.

    python3 moteur/medias.py preparer projets/<p> --sources DOSSIER [--plan NOM] [--force]
    python3 moteur/medias.py planche  projets/<p> [--pas 0.25]     # contrôle : toutes les images des plans préparés

Lit projets/<p>/medias/recette.json et écrit projets/<p>/medias/<nom>.mp4 (vertical 1080 x 1920, 30 i/s, sans son)
ou <nom>.jpg pour une photo. Ces fichiers sont versionnés : ils ne doivent montrer ni visage ni nom de client
(le recadrage les écarte ; vérifier avec « planche » avant de versionner). Les fichiers bruts restent hors du dépôt.

recette.json :
{
  "etalonnage": "eq=contrast=1.06:saturation=1.12",       // filtre ffmpeg appliqué à tous les plans (éviter unsharp : fichiers 2 fois plus lourds)
  "plans": {
    "route":   {"source": "20261206_103704_1.mp4", "debut": 0.0, "fin": 3.2, "stabiliser": true},
    "fouille": {"source": "20261206_104556_1.mp4", "debut": 3.4, "fin": 6.0, "recadrage": [0, 700, 686, 1220]},
    "photo":   {"source": "b4b59ac7-image.jpg", "recadrage": [894, 1565, 1381, 2467]}
  }
}
- `source` : fin du nom du fichier dans --sources (les envois portent un préfixe aléatoire).
- `recadrage` : [x, y, largeur, hauteur] en pixels de l'image redressée (vidéo verticale, photo selon son orientation).
  Le cadre est ramené au format 9:16 (centré) puis mis à 1080 x 1920.
- `stabiliser` : stabilisation en deux passes (vidstab), utile pour les plans tenus à la main.
- `vitesse` : 0,5 = ralenti (images interpolées par mélange), 2 = accéléré. `inverse` : le plan passe à l'envers.
"""
import sys, os, json, argparse, subprocess, tempfile, shutil

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
W, H = 1080, 1920


def trouver(sources, nom):
    for f in sorted(os.listdir(sources)):
        if f == nom or f.endswith(nom): return os.path.join(sources, f)
    sys.exit(f"source introuvable : {nom} (dans {sources})")


def cadre_916(r, lw, lh):
    """Ramène [x, y, l, h] au format 9:16 (en rognant le côté en trop, centré) et le garde dans l'image."""
    x, y, l, h = r
    if l / h > W / H: nl = h * W / H; x += (l - nl) / 2; l = nl
    else: nh = l * H / W; y += (h - nh) / 2; h = nh
    x = max(0, min(x, lw - l)); y = max(0, min(y, lh - h))
    return [int(round(v)) for v in (x, y, l, h)]


def taille_redressee(chemin):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height:stream_side_data=rotation", "-of", "json", chemin])
    s = json.loads(out)["streams"][0]; w, h = s["width"], s["height"]
    rot = next((abs(int(d.get("rotation", 0))) for d in s.get("side_data_list", []) if "rotation" in d), 0)
    return (h, w) if rot in (90, 270) else (w, h)


def preparer(projet, sources, seul=None, force=False):
    rec = json.load(open(os.path.join(projet, "medias", "recette.json"), encoding="utf-8"))
    eta = rec.get("etalonnage", "eq=contrast=1.05:saturation=1.10")
    for nom, p in rec["plans"].items():
        if seul and nom != seul: continue
        src = trouver(sources, p["source"]); photo = src.lower().endswith((".jpg", ".jpeg", ".png")) or "instant" in p
        dest = os.path.join(projet, "medias", nom + (".jpg" if photo else ".mp4"))
        if os.path.exists(dest) and not force: print(f"{nom} : déjà prêt"); continue
        if photo:
            from PIL import Image, ImageOps
            if "instant" in p:                  # image fixe tirée d'une vidéo (redressée par ffmpeg)
                brut = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", f"{p['instant']:.3f}", "-i", src, "-frames:v", "1",
                                                "-f", "image2pipe", "-vcodec", "png", "-"])
                import io; im = Image.open(io.BytesIO(brut)).convert("RGB")
            else:
                im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
            x, y, l, h = cadre_916(p.get("recadrage", [0, 0, im.width, im.height]), im.width, im.height)
            im = im.crop((x, y, x + l, y + h)).resize((W, H), Image.LANCZOS)
            from PIL import ImageEnhance           # même étalonnage léger que les vidéos
            im = ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.05)).enhance(1.10)
            im.save(dest, quality=90)          # sans EXIF : la position GPS du téléphone ne passe pas dans le dérivé
            print(f"{nom} : photo {l}x{h} en ({x}, {y}) -> {W}x{H}"); continue
        lw, lh = taille_redressee(src)
        x, y, l, h = cadre_916(p.get("recadrage", [0, 0, lw, lh]), lw, lh)
        d0, d1 = p.get("debut", 0.0), p.get("fin")
        coupe = ["-ss", f"{d0:.3f}"] + (["-t", f"{d1 - d0:.3f}"] if d1 else [])
        filtres = []
        tmp = tempfile.mkdtemp(prefix="medias-", dir=os.path.join(RACINE, "sortie") if os.path.isdir(os.path.join(RACINE, "sortie")) else None)
        try:
            if p.get("stabiliser"):
                trf = os.path.join(tmp, "t.trf")
                subprocess.check_call(["ffmpeg", "-v", "error", "-y"] + coupe + ["-i", src, "-vf",
                                       f"vidstabdetect=shakiness=7:accuracy=15:result={trf}", "-f", "null", "-"])
                filtres.append(f"vidstabtransform=input={trf}:smoothing={p.get('lissage', 18)}:optzoom=1:interpol=bicubic")
            filtres.append(f"crop={l}:{h}:{x}:{y}")
            filtres.append(f"scale={W}:{H}:flags=lanczos")
            if p.get("inverse"): filtres.append("reverse")
            v = p.get("vitesse", 1.0)
            if v != 1.0:
                filtres.append(f"setpts=PTS/{v}")
                if v < 1: filtres.append("minterpolate=fps=30:mi_mode=blend")
            filtres += [eta, "fps=30", "format=yuv420p"]
            subprocess.check_call(["ffmpeg", "-v", "error", "-y"] + coupe + ["-i", src, "-an", "-map_metadata", "-1", "-vf", ",".join(filtres),
                                   "-c:v", "libx264", "-preset", "slow", "-crf", str(rec.get("crf", 22)), "-g", "15",
                                   "-movflags", "+faststart", dest])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", dest]))
        print(f"{nom} : {dur:.2f} s, cadre {l}x{h} en ({x}, {y}), {os.path.getsize(dest) / 1e6:.1f} Mo")


def planche(projet, pas=0.25):
    """Toutes les images des plans préparés (une toutes les `pas` s) en planches : contrôle visage / nom avant versionnage."""
    rec = json.load(open(os.path.join(projet, "medias", "recette.json"), encoding="utf-8"))
    sortie = os.path.join(RACINE, "sortie", os.path.basename(os.path.abspath(projet).rstrip("/")) + "-medias"); os.makedirs(sortie, exist_ok=True)
    for nom in rec["plans"]:
        f = next((os.path.join(projet, "medias", nom + e) for e in (".mp4", ".jpg") if os.path.exists(os.path.join(projet, "medias", nom + e))), None)
        if not f: continue
        dest = os.path.join(sortie, nom + ".jpg")
        vf = (f"fps={1 / pas},scale=180:320," if f.endswith(".mp4") else "scale=180:320,") + "tile=10x4:padding=3:color=white"
        subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", f, "-vf", vf, "-frames:v", "1", dest])
        print(dest)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("action", choices=["preparer", "planche"]); ap.add_argument("projet")
    ap.add_argument("--sources"); ap.add_argument("--plan"); ap.add_argument("--force", action="store_true")
    ap.add_argument("--pas", type=float, default=0.25)
    a = ap.parse_args()
    if a.action == "preparer":
        if not a.sources: sys.exit("--sources DOSSIER requis (fichiers bruts envoyés par le propriétaire)")
        preparer(a.projet, a.sources, a.plan, a.force)
    else:
        planche(a.projet, a.pas)
