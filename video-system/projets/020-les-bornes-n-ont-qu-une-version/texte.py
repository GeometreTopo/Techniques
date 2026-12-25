"""020 · les textes, dans le style du Reel qu'il a envoyé le 25 décembre : une grotesque grasse très serrée (TeX Gyre Heros, dessin d'Helvetica) mariée à une italique à fort contraste (DM Serif Display) ;
la grotesque se pose d'un coup, les lettres de l'italique arrivent de la droite et se resserrent, un petit mot se glisse dessous ; puis les mots de la voix, un par un, au centre."""
import functools, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); W, H = 1080, 1920; HEROS, SERIF = "TeXGyreHeros-Bold.otf", "DMSerifDisplay-Italic.ttf"
sort = lambda u: 1 - (1 - min(1.0, max(0.0, u))) ** 4          # arrivée vive, fin douce


@functools.lru_cache(64)
def police(nom, taille): return ImageFont.truetype(os.path.join(R, "polices", nom), taille)


@functools.lru_cache(512)
def places(texte, nom, taille, serre):
    """abscisse de chaque lettre (crénage de la police, puis resserrement « serre » en cadratins) et largeur totale"""
    f = police(nom, taille); x, X = 0.0, []
    for a, b in zip(texte, texte[1:] + " "): X.append(x); x += f.getlength(a + b) - f.getlength(b) + serre * taille
    return X, x - serre * taille


def ecrire(m, texte, nom, taille, x, y, serre=-0.05, aligne="gauche", alpha=1.0, arrivee=None):
    """Écrit dans le masque « m » (y : ligne de base). « arrivee » : temps depuis le début de l'entrée ; les lettres viennent de la droite, l'une après l'autre, avec leur flou de mouvement."""
    X, l = places(texte, nom, taille, serre); x -= {"gauche": 0, "centre": l / 2, "droite": l}[aligne]; f = police(nom, taille)
    if arrivee is None or arrivee > 0.75: L = Image.new("L", m.size); d = ImageDraw.Draw(L); [d.text((x + a, y), c, font=f, fill=255, anchor="ls") for c, a in zip(texte, X)]; o = np.asarray(L, np.float32)
    else:
        o = np.zeros((m.size[1], m.size[0]), np.float32)
        for s in np.linspace(0, 0.030, 6):                                    # obturateur
            L = Image.new("L", m.size); d = ImageDraw.Draw(L)
            for i, (c, a) in enumerate(zip(texte, X)): u = sort((arrivee - s - 0.022 * i) / 0.42); d.text((x + a + (1 - u) * (150 + 0.45 * a), y), c, font=f, fill=round(255 * min(1, max(0, (arrivee - s - 0.022 * i) / 0.16))), anchor="ls")
            o += np.asarray(L, np.float32) / 6
    m.paste(Image.fromarray(np.maximum(np.asarray(m, np.float32), o * alpha).astype(np.uint8)))


def poser(im, m, halo=0.55, rayon=20):
    """Texte blanc sur l'image, avec le halo sombre et doux du Reel."""
    a = np.asarray(m, np.float32)[..., None] / 255; h = np.asarray(m.filter(ImageFilter.GaussianBlur(rayon)), np.float32)[..., None] / 255; h = np.minimum(1, h * 1.7) * halo; o = im.astype(np.float32) * (1 - h) + np.float32([8, 16, 10]) * h; return np.clip(o * (1 - a) + 255 * a + 0.5, 0, 255).astype(np.uint8)


def titre(im, t, fin=3.25):
    """« Terrain pas clair ? » : lisible dès la première image, posé en une demi-seconde ; il s'efface à la fin du premier plan."""
    s = min(1.0, max(0.0, (fin - t) / 0.22)); t += 0.20
    if s <= 0: return im
    m = Image.new("L", (W, H)); k = min(1, t / 0.12); ecrire(m, "Terrain", HEROS, 172, 78, 402 - 14 * (1 - sort(t / 0.3)), -0.062, alpha=s * k); ecrire(m, "pas clair ?", SERIF, 236, 86, 574, -0.035, alpha=s, arrivee=t - 0.10)
    u = sort((t - 0.62) / 0.25); ecrire(m, "appelez le géomètre", HEROS, 62, 1000, 662 + 18 * (1 - u), -0.055, "droite", alpha=s * u) if u > 0 else None
    return poser(im, m, 0.62 * s, 26)


def mot(im, texte, y=1188, taille=84):
    m = Image.new("L", (W, H)); ecrire(m, texte, HEROS, taille, W / 2, y, -0.06, "centre"); return poser(im, m, 0.60, 18)


if __name__ == "__main__":                                                     # essai : python3 texte.py SORTIE.png image=t:mot@y …
    import sys, cv2
    L = []
    for a in sys.argv[2:]:
        f, _, q = a.partition("="); t, _, q = q.partition(":"); q, _, y = q.partition("@"); x = cv2.resize(cv2.imread(f)[..., ::-1], (W, H), interpolation=cv2.INTER_CUBIC); x = titre(x, float(t)) if t else x; x = mot(x, q, int(y or 1188)) if q else x; L.append(cv2.resize(x, (540, 960), interpolation=cv2.INTER_AREA))
    cv2.imwrite(sys.argv[1], np.hstack(L)[..., ::-1])
