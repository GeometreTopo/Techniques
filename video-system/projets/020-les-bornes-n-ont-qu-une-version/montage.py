"""020 · montage : images de Blender (720 × 1280, 24 i/s) -> film 1080 × 1920 : flou de mouvement par flux optique, étalonnage, grain, trait de la parcelle, logo, numéro, bande-son.

  python3 montage.py [--images DOSSIER] [--sortie FICHIER] [--maquette] [--image T] [--plan N] [--couverture]
« --maquette » : images d'une maquette (une sur deux, petite taille), sans finition. « --image T » : une seule image, à T secondes. « --plan N » : un seul plan, sans grain (Google Flow, comparatif). « --matiere DOSSIER » : les images photographiques de matiere.py, à la place de celles de Blender quand elles existent."""
import argparse, functools, json, math, os, subprocess, sys
import cv2
import numpy as np

P = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(P, "..", ".."); sys.path.insert(0, os.path.join(R, "moteur"))
W, H, IPS = 1080, 1920, 24; DUREES = (3.4, 2.7, 3.1, 2.8, 2.4, 2.8, 1.6, 2.6, 5.8); N = [round(d * IPS) for d in DUREES]; DEBUTS = [sum(N[:i]) / IPS for i in range(len(N) + 1)]          # les mêmes durées que blender/film.py
FIN = 30          # le dernier plan ralentit et dure 30 images de plus : le temps de lire le numéro
SUPERFICIE = 936; Y_MOTS = {7: 1470, 8: 1500}          # hauteur des mots, plan par plan, pour ne rien cacher du geste
doux = lambda u: (lambda v: v * v * (3 - 2 * v))(min(1.0, max(0.0, u))); DIS = None


def flux(a, b):
    global DIS
    if DIS is None: DIS = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    return DIS.calc(cv2.cvtColor(a, cv2.COLOR_RGB2GRAY), cv2.cvtColor(b, cv2.COLOR_RGB2GRAY), None)


def etendre(F, k=13):
    """Le mouvement d'un objet déborde un peu sur le fond immobile, pour que son bord soit flou lui aussi."""
    m = np.hypot(F[..., 0], F[..., 1]) ** 2 + 1e-3; return np.dstack([cv2.blur(F[..., i] * m, (k, k)) / cv2.blur(m, (k, k)) for i in (0, 1)]).astype(np.float32)


def flou_mouvement(av, im, ap, obturateur=0.5, n=4):
    """Obturateur à 180° : moyenne de l'image déplacée le long du flux, vers l'image d'avant et vers celle d'après."""
    h, w = im.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); s = im.astype(np.float32); t = 1.0
    for v in (av, ap):
        if v is None: continue
        F = etendre(flux(im, v))
        if np.abs(F).max() < 0.6: continue
        for i in range(1, n + 1): k = obturateur / 2 * i / n; s += cv2.remap(im, x + F[..., 0] * k, y + F[..., 1] * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32); t += 1
    return np.clip(s / t + 0.5, 0, 255).astype(np.uint8)


def etalonner(im):
    """Réglé sur ses images, mesures à l'appui : verdure deux fois moins vive et ombres débouchées, jean un peu moins saturé et ramené au bleu de ses photos, gilet fluorescent, lumières chaudes."""
    f = im.astype(np.float32); g, vert = f[..., 0] / (f[..., 1] + 1), f[..., 2] / (f[..., 1] + 1)
    gilet = np.clip((g - 0.80) / 0.06, 0, 1) * np.clip((1.04 - g) / 0.04, 0, 1) * np.clip((0.74 - vert) / 0.10, 0, 1) * np.clip((f[..., 1] - 70) / 40, 0, 1); gilet = cv2.GaussianBlur(gilet, (0, 0), 0.8)          # rouge ≈ vert, peu de bleu : le gilet, pas les feuilles
    h = cv2.cvtColor(im, cv2.COLOR_RGB2HSV).astype(np.float32); v = np.clip(1.35 * (1 - np.abs(h[..., 0] - 52) / 24), 0, 1) * (1 - gilet); b = np.clip(1 - np.abs(h[..., 0] - 107) / 16, 0, 1)          # v : verdure, b : jean
    h[..., 0] += 2.0 * b - 4.5 * v; h[..., 1] *= (1 - 0.32 * v) * (1 - 0.08 * b); h[..., 2] = 255 * (h[..., 2] / 255) ** (1 - 0.14 * v); f = cv2.cvtColor(np.clip(h, 0, [179, 255, 255]).astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32) / 255
    f = f ** 0.80; f = f + 0.10 * (f - 0.5) * (1 - np.abs(2 * f - 1)) * 2; l = f.mean(2, keepdims=True); f *= 1 + (np.float32([1.03, 1.0, 0.965]) - 1) * np.clip(l * 1.5 - 0.25, 0, 1)
    k = gilet[..., None]; f = f * (1 - k) + f * np.float32([0.97, 1.03, 0.50]) * k; return np.clip(f * 255 + 0.5, 0, 255).astype(np.uint8)


def lire(d, p, f, pas=1):
    f = min(f // pas * pas, (N[p - 1] - 1) // pas * pas); x = cv2.imread(f"{d}/p{p}_{f:04d}.png"); return None if x is None else x[..., ::-1].copy()


@functools.lru_cache(3)
def prete(d, matiere, p, f, pas=1):
    """L'image étalonnée : celle de matiere.py si elle existe, sinon celle de Blender."""
    x = cv2.imread(f"{matiere}/p{p}_{f:04d}.png") if matiere else None; return x[..., ::-1].copy() if x is not None else (lambda b: None if b is None else etalonner(b))(lire(d, p, f, pas))


def fin(im, t, coins, mot=None):
    """Vue du ciel : le trait relie les bornes dans l'ordre de la marche pendant que la superficie se compte, puis le logo et le numéro. « mot » : le mot de la voix, posé au-dessus de la superficie."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    Q = [np.float64([x * W, (1 - y) * H]) for x, y in coins]; K = 2; c = Image.new("RGBA", (W * K, H * K)); d = ImageDraw.Draw(c); J = (255, 208, 0); u = 4 * doux((t - 2.35) / 1.75) if t < 4.1 else 4.0
    for i in range(4):
        v = min(1.0, max(0.0, u - i)); a, b = Q[i], Q[(i + 1) % 4]
        if v > 0: q = a + (b - a) * v; d.line([*(a * K), *(q * K)], fill=(*J, 255), width=6 * K)
        r = (u - i) if i else (t - 2.2) / 0.3                              # chaque borne s'allume au passage du trait
        if r > 0: z = 11 + 16 * max(0, 1 - r * 1.6); d.ellipse([*(a * K - z * K), *(a * K + z * K)], fill=(255, 255, 255, 255), outline=(*J, 255), width=5 * K)
    c = c.resize((W, H), Image.LANCZOS); o = Image.fromarray(im).convert("RGBA"); l = Image.new("RGBA", (W, H)); l.putalpha(c.getchannel("A").filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * 0.55))); o.alpha_composite(l); o.alpha_composite(c); k = doux((t - 4.15) / 0.5); p = doux((t - 2.9) / 0.35)
    if p > 0 or mot:                                                          # la vraie superficie de la parcelle modélisée (decor.BORNES), au milieu du terrain
        import texte as T
        x, y = sum(Q) / 4; x = min(max(x, 370), W - 370); a = f"{round(SUPERFICIE * u / 4)}"; l1, l2 = T.places(a, T.HEROS, 230, -0.06)[1], T.places("m²", T.SERIF, 210, -0.03)[1]; x -= (l1 + 14 + l2) / 2; m = Image.new("L", (W, H))
        T.ecrire(m, mot, T.HEROS, 84, x + (l1 + 14 + l2) / 2, y - 150, -0.06, "centre") if mot else None
        T.ecrire(m, a, T.HEROS, 230, x, y + 60, -0.06, alpha=p) if p else None; T.ecrire(m, "m²", T.SERIF, 210, x + l1 + 14, y + 60, -0.03, alpha=p, arrivee=t - 2.95) if p else None; v = T.sort((t - 3.5) / 0.25); T.ecrire(m, "exemple", T.HEROS, 58, x + l1 + 14 + l2, y + 138 + 18 * (1 - v), -0.055, "droite", alpha=v) if v > 0 else None
        o = Image.fromarray(T.poser(np.asarray(o.convert("RGB")), m, 0.70 * (p if not mot else max(p, 0.8)), 30)).convert("RGBA")
    if k > 0:
        y = np.arange(H, dtype=np.float32); g = np.clip((y - 1130) / 260, 0, 1) * 0.62 * k; n = np.zeros((H, W, 4), np.uint8); n[..., 1] = 14; n[..., 3] = (g * 255).astype(np.uint8)[:, None]; o.alpha_composite(Image.fromarray(n)); e = Image.new("RGBA", (W, H)); m = ImageDraw.Draw(e)
        g = Image.open(os.path.join(R, "marque", "logo-transparent.png")).convert("RGBA"); g = g.crop(g.getbbox()); w = 420; g = g.resize((w, round(w * g.height / g.width)), Image.LANCZOS); dy = round(18 * (1 - k)); e.alpha_composite(g, ((W - w) // 2, 1455 - g.height + dy)); f = ImageFont.truetype(os.path.join(R, "polices", "TeXGyreHeros-Bold.otf"), 60); m.text((W / 2, 1514 + dy), "+237 697 813 446", font=f, fill="white", anchor="mm"); e.putalpha(e.getchannel("A").point(lambda v: int(v * k))); o.alpha_composite(e)
    return np.asarray(o.convert("RGB"))


def couverture(d, sortie, matiere=None, p=1, f=10):
    """Vignette (Facebook, grille Instagram) : la borne au premier plan, l'homme derrière ; le titre reste dans le recadrage 3:4 de la grille (y 240 à 1680)."""
    from PIL import Image, ImageDraw, ImageFont
    im = cv2.resize(prete(d, matiere, p, f), (W, H), interpolation=cv2.INTER_LANCZOS4); b = cv2.GaussianBlur(im, (0, 0), 1.4); im = cv2.addWeighted(im, 1.45, b, -0.45, 0)
    v = (np.clip((np.arange(H, dtype=np.float32) - 1090) / 330, 0, 1) * 0.72)[:, None, None]; o = Image.fromarray((im * (1 - v) + np.float32([10, 22, 14]) * v).astype(np.uint8)); m = ImageDraw.Draw(o)
    import texte as T
    m = Image.new("L", (W, H)); T.ecrire(m, "Terrain", T.HEROS, 180, 74, 1372, -0.062); T.ecrire(m, "pas clair ?", T.SERIF, 236, 84, 1546, -0.035); T.ecrire(m, "appelez le géomètre", T.HEROS, 66, 1004, 1640, -0.055, "droite"); o = Image.fromarray(T.poser(np.asarray(o), m, 0.5, 26))
    g = Image.open(os.path.join(R, "marque", "logo-transparent.png")).convert("RGBA"); g = g.crop(g.getbbox()); w = 300; g = g.resize((w, round(w * g.height / g.width)), Image.LANCZOS); o.paste(g, ((W - w) // 2, 1712), g); o.save(sortie, quality=93); print(sortie)


def plan9(k):
    """image d'origine du dernier plan pour la k-ième image montée : la montée du drone ralentit jusqu'à s'arrêter presque"""
    a = N[8] - 1 - 33; q = k - a; n = 33 + FIN; return k if q <= 0 else a + q - q * q * FIN / n ** 2


def film(d, sortie, maquette=False, seule=None, son=None, plan=None, matiere=None, mots=None, nu=None, tranche=(0, 1 << 30)):
    """« nu » : le film fini, sans aucun texte. Absent, il est écrit (6 min) ; présent, on ne pose que le trait et les mots (1 min) : pour changer de voix."""
    import cinema as C, texte as T
    pas = 2 if maquette else 1; coins = json.load(open(f"{d}/coins-p9.json")) if os.path.exists(f"{d}/coins-p9.json") else None; e = lu = None; fait = nu and os.path.exists(nu); coins = None if nu and not fait else coins; mots = json.load(open(mots, encoding="utf-8"))["mots"] if mots else []
    if fait: lu = subprocess.Popen(["ffmpeg", "-v", "error", "-i", nu, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    elif nu: sortie, son, mots = nu, None, []
    if seule is None: e = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(IPS), "-i", "-", *(["-i", son, "-c:a", "aac", "-b:a", "192k"] if son else []), "-c:v", "libx264", "-crf", "24" if maquette else "8" if nu and not fait else "16", "-preset", "fast" if maquette or nu and not fait else "slow", "-pix_fmt", "yuv444p" if nu and not fait else "yuv420p", "-movflags", "+faststart", "-shortest", sortie], stdin=subprocess.PIPE)
    n = 0
    for p, k in enumerate(N, 1):
        if plan and p != plan: continue
        for i in range(k + (FIN if p == 9 else 0)):
            t = n / IPS
            brut = lu.stdout.read(W * H * 3) if lu else None
            if seule is not None and abs(t - seule) > 0.5 / IPS or not tranche[0] <= n < tranche[1]: n += 1; continue
            g = plan9(i) if p == 9 else i; f = min(int(g), k - 1); w = g - f; im = np.frombuffer(brut, np.uint8).reshape(H, W, 3).copy() if lu else prete(d, matiere, p, f, pas)
            if im is None: sys.exit(f"image absente : plan {p}, image {f}")
            if lu: pass
            elif w > 0.02 and f < k - 1: im = cv2.addWeighted(im, 1 - w, prete(d, matiere, p, f + 1), w, 0)          # moins d'un demi-pixel d'écart entre les deux
            elif not maquette: im = flou_mouvement(prete(d, matiere, p, f - 1) if f else None, im, prete(d, matiere, p, f + 1) if f < k - 1 else None)
            im = im if lu else cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4 if not maquette else cv2.INTER_CUBIC)
            if not maquette and not lu: b = cv2.GaussianBlur(im, (0, 0), 1.4); im = cv2.addWeighted(im, 1.45, b, -0.45, 0); im = im if plan else C.finition(im, n, 0.16, 3.4, 0.22)
            if p == 9 and coins: a, b = (np.float64(coins[str(min(q, k - 1))]) for q in (f, f + 1)); im = fin(im, i / IPS, a + (b - a) * w, next((m for d1, d2, m in mots if d1 <= t < d2), None))
            if mots:
                im = T.titre(im, t) if p == 1 else im
                for a, b, m in mots: im = T.mot(im, m, Y_MOTS.get(p, 1188)) if a <= t < b and p != 9 else im
            if seule is not None: cv2.imwrite(sortie, im[..., ::-1]); print(sortie); return
            e.stdin.write(np.ascontiguousarray(im).tobytes()); n += 1
    e.stdin.close()
    if e.wait(): sys.exit("échec de ffmpeg")
    print(f"{sortie} : {n / IPS:.1f} s")


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--images", default=os.path.join(P, "rendu")); a.add_argument("--sortie", default=os.path.join(R, "sortie", "020-les-bornes-n-ont-qu-une-version", "video.mp4")); a.add_argument("--maquette", action="store_true"); a.add_argument("--image", type=float); a.add_argument("--son"); a.add_argument("--plan", type=int); a.add_argument("--couverture", action="store_true"); a.add_argument("--matiere"); a.add_argument("--nu", help="film sans texte, écrit s'il n'existe pas, réemployé sinon"); a.add_argument("--tranche", type=int, nargs=2, default=(0, 1 << 30), help="de telle image à telle autre : pour écrire « nu » en plusieurs morceaux à la fois"); a.add_argument("--mots", help="audio/calage.json : le titre et les mots de la voix, dans le style du Reel"); o = a.parse_args(); os.makedirs(os.path.dirname(os.path.abspath(o.sortie)), exist_ok=True)
    couverture(o.images, o.sortie, o.matiere) if o.couverture else film(o.images, o.sortie, o.maquette, o.image, o.son, o.plan, o.matiere, o.mots, o.nu, o.tranche)
