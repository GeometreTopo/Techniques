"""Outils communs du moteur : courbes d'animation, couleurs, texte riche (*accent*), boîtes, images."""
import os, re, math, subprocess, unicodedata
import skia
from dessins import police
from monde import chemin

# ------------------------------------------------------------------ utilitaires
def clamp(x): return max(0.0, min(1.0, x))
def ease_out(t): t = clamp(t); return 1 - (1 - t) ** 3
def ease_in_out(t): t = clamp(t); return t * t * (3 - 2 * t)
def overshoot(t, s=2.2): t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1
def lerp(a, b, k): return a + (b - a) * k

def couleur(h, a=255):
    h = h.lstrip("#"); return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(a))

def normalise(mot):
    m = unicodedata.normalize("NFD", mot.lower())
    m = "".join(ch for ch in m if unicodedata.category(ch) != "Mn")
    return re.sub(r"[^a-z0-9']", "", m.replace("’", "'"))

def duree_audio(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", p]).decode().strip())

# ------------------------------------------------------------------ texte riche (*accent*)
def segments(texte):
    """'LE *FAUX* POUVOIR' -> [('LE', False), ('FAUX', True), ('POUVOIR', False)] ; \\n = saut de ligne."""
    out, accent = [], False
    for ligne_i, ligne in enumerate(texte.split("\n")):
        if ligne_i: out.append(("\n", False))
        for mot in (m for m in ligne.split(" ") if m.strip()):      # espace insécable (« bornes\u00a0? ») : mots soudés
            a0 = mot.startswith("*"); a1 = "*" in (mot[1:] if a0 else mot)
            if a0: accent = True
            out.append((mot.replace("*", ""), accent))
            if a1: accent = False
    return out

def mise_en_lignes(segs, f, maxw):
    lignes, cur, larg = [], [], 0
    esp = f.measureText(" ")
    for mot, acc in segs:
        if mot == "\n":
            lignes.append(cur); cur, larg = [], 0; continue
        w = f.measureText(mot)
        if cur and larg + esp + w > maxw:
            lignes.append(cur); cur, larg = [], 0
        cur.append((mot, acc, w)); larg += (esp if len(cur) > 1 else 0) + w
    if cur: lignes.append(cur)
    return lignes

def dessine_texte(c, texte, x, y, taille, coul, coul_acc, graisse="ExtraBold", maxw=940, alpha=1.0,
                  ombre=True, interligne=1.15, alphas=None):
    """Texte centré sur x, première ligne de base en y. Renvoie (largeur max, hauteur)."""
    f = police(taille, graisse); segs = segments(texte)
    lignes = mise_en_lignes(segs, f, maxw); esp = f.measureText(" ")
    lmax = 0; i_mot = 0
    for li, ligne in enumerate(lignes):
        lw = sum(w for _, _, w in ligne) + esp * (len(ligne) - 1); lmax = max(lmax, lw)
        px = x - lw / 2; py = y + li * taille * interligne
        for mot, acc, w in ligne:
            a = alpha * (alphas[i_mot] if alphas and i_mot < len(alphas) else 1.0); i_mot += 1
            if ombre:
                c.drawString(mot, px + 2, py + 4, f, skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, int(110 * a))))
            p = skia.Paint(AntiAlias=True, Color=coul_acc if acc else coul); p.setAlphaf(a)
            c.drawString(mot, px, py, f, p); px += w + esp
    return lmax, len(lignes) * taille * interligne

def mesure_texte(texte, taille, graisse="ExtraBold", maxw=940, interligne=1.15):
    f = police(taille, graisse); lignes = mise_en_lignes(segments(texte), f, maxw); esp = f.measureText(" ")
    lmax = max((sum(w for _, _, w in l) + esp * (len(l) - 1)) for l in lignes) if lignes else 0
    return lmax, len(lignes) * taille * interligne, len(lignes)

# ------------------------------------------------------------------ images
_img = {}
def image(p):
    if p not in _img:
        im = skia.Image.open(p)
        if im is None: raise FileNotFoundError(p)
        _img[p] = im
    return _img[p]

def dessine_image(c, p, rect, k=0.5, kb="in", amp=0.08, rayon=0, alpha=1.0):
    im = image(p); iw, ih = im.width(), im.height(); rx, ry, rw, rh = rect
    s = max(rw / iw, rh / ih)
    z = 1 + (amp * k if kb == "in" else amp * (1 - k) if kb == "out" else amp)
    dw, dh = iw * s * z, ih * s * z
    px = rx + (rw - dw) / 2 + ((k - .5) * amp * rw if kb == "pan" else 0)
    py = ry + (rh - dh) / 2
    c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(rx, ry, rw, rh), rayon, rayon), True)
    pt = skia.Paint(AntiAlias=True); pt.setAlphaf(alpha)
    c.drawImageRect(im, skia.Rect.MakeXYWH(px, py, dw, dh), skia.SamplingOptions(skia.FilterMode.kLinear), pt)
    c.restore()

def boite(c, rect, coul, rayon=30, ombre=True, contour=None):
    x, y, w, h = rect
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), rayon, rayon)
    if ombre:
        c.drawRRect(rr.makeOffset(0, 8) if hasattr(rr, "makeOffset") else
                    skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y + 8, w, h), rayon, rayon),
                    skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 70),
                               MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 10)))
    c.drawRRect(rr, skia.Paint(AntiAlias=True, Color=coul))
    if contour:
        c.drawRRect(rr, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4, Color=contour))

def hachures(c, poly, coul, alpha, z):
    """Remplissage cadastral : voile clair + hachures diagonales dans la couleur donnée."""
    c.save(); c.clipPath(chemin(poly), skia.ClipOp.kIntersect, True)
    v = skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255)); v.setAlphaf(0.10 * alpha); c.drawPath(chemin(poly), v)
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]; pas = 34 / max(z, .2) * 1.2
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=pas * 0.28, Color=coul); p.setAlphaf(alpha)
    x = min(xs) - (max(ys) - min(ys))
    while x < max(xs):
        c.drawLine(x, max(ys), x + (max(ys) - min(ys)), min(ys), p); x += pas
    c.restore()
