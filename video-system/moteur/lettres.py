"""Lettres géantes : tracés de la police Mona Sans (largeur variable, graisse 900) et de l'italique Playfair Display.

Une lettre est un tracé skia dont la hauteur de capitale vaut 1 (ligne de base en y = 0, haut des capitales en y = −1).
Un `Mot` place ses lettres « serrées sans se toucher », à la manière des titres américains : l'écart entre deux lettres
se mesure entre leurs contours, pas entre leurs chasses. Les mêmes tracés servent aux textes à plat (geant.py) et aux
lettres posées sur le terrain (maillage)."""
import math, os
from functools import lru_cache
import numpy as np
import skia

POLICES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "polices")
FICHIERS = {"sans": "MonaSans.ttf", "serif": "PlayfairDisplay-Italic.ttf"}
WDTH_MIN, WDTH_MAX = 75.0, 125.0


def _face(nom, wdth, wght):
    tf = skia.Typeface.MakeFromFile(os.path.join(POLICES, FICHIERS[nom]))
    axes = {"wght": wght, **({"wdth": wdth} if nom == "sans" else {})}
    VP = skia.FontArguments.VariationPosition
    co = VP.Coordinates([VP.Coordinate(int.from_bytes(k.encode(), "big"), float(v)) for k, v in axes.items()])
    return tf.makeClone(skia.FontArguments().setVariationDesignPosition(VP(co)))


@lru_cache(None)
def face(nom="sans", wdth=75.0, wght=900):
    """Police à la largeur (75 à 125, « sans » seulement) et à la graisse demandées."""
    return _face(nom, wdth, wght)


@lru_cache(None)
def police_geante(taille, nom="serif", wdth=100.0, wght=800):
    """Police skia pour écrire une ligne en italique ; pour « sans », passer par `mot` (lettres vides, voir `lettre`)."""
    f = skia.Font(face(nom, wdth, wght), taille)
    f.setEdging(skia.Font.Edging.kAntiAlias); f.setSubpixel(True); f.setHinting(skia.FontHinting.kNone)
    return f


@lru_cache(None)
def _capitale(nom, wdth, wght):
    f = skia.Font(face(nom, wdth, wght), 1000)
    return -f.getPath(f.getTypeface().unicharToGlyph(ord("H"))).getBounds().top()


@lru_cache(None)
def lettre(ch, wdth=75.0, wght=900, nom="sans"):
    """(tracé, chasse) d'une lettre, en hauteurs de capitale."""
    h = _capitale(nom, wdth, wght)
    for tf in (face(nom, wdth, wght), _face(nom, wdth, wght)):     # FreeType rend vides le M et le e de Mona Sans s'ils ne sont
        f = skia.Font(tf, 1000); g = tf.unicharToGlyph(ord(ch)); p = f.getPath(g)      # pas chargés tôt : police neuve (é, è : capitales seulement)
        if p is not None: break
    else: raise ValueError(f"lettre sans tracé : {ch!r} ({nom})")
    p = skia.Path(p); p.transform(skia.Matrix.Scale(1 / h, 1 / h))
    return skia.Simplify(p), f.getWidths([g])[0] / h


LIGNES = 160                    # lignes de mesure entre la ligne de base et le haut des capitales


@lru_cache(None)
def _profils(ch, wdth, wght, nom):
    """Bord gauche et bord droit de la lettre sur chaque ligne (±inf où elle est vide), épaissis de ±4 lignes."""
    p, _ = lettre(ch, wdth, wght, nom); b = p.getBounds()
    ex = LIGNES; w = int((b.right() - min(0, b.left())) * ex) + 8; x0 = min(0, b.left())
    s = skia.Surface(max(w, 2), LIGNES); c = s.getCanvas(); c.translate(-x0 * ex + 2, LIGNES); c.scale(ex, ex)
    c.drawPath(p, skia.Paint(AntiAlias=False, Color=skia.ColorBLACK))
    a = s.makeImageSnapshot().toarray()[..., 3] > 127
    g = np.where(a.any(1), a.argmax(1), np.inf); d = np.where(a.any(1), a.shape[1] - a[:, ::-1].argmax(1), -np.inf)
    g, d = (g - 2) / ex + x0, (d - 2) / ex + x0
    pad = 4; G = np.pad(g, pad, constant_values=np.inf); D = np.pad(d, pad, constant_values=-np.inf)
    return (np.min([G[i:i + LIGNES] for i in range(2 * pad + 1)], 0), np.max([D[i:i + LIGNES] for i in range(2 * pad + 1)], 0))


class Mot:
    """Un mot (ou une ligne) : lettres = [(caractère, tracé, x, largeur)], larg = largeur totale, en hauteurs de capitale."""

    def __init__(self, texte, wdth=75.0, serre=0.045, nom="sans", wght=900):
        self.texte, self.wdth = texte, wdth
        x, prec, self.lettres = 0.0, None, []
        for ch in texte:
            if ch in " \u00a0":
                x += 0.24 * (0.7 + 0.3 * wdth / 75.0); prec = None; continue
            p, _ = lettre(ch, wdth, wght, nom); b = p.getBounds()
            if prec is not None:
                xp, pp, cp = prec; dg = _profils(cp, wdth, wght, nom)[1]; g = _profils(ch, wdth, wght, nom)[0]
                e = dg - g; e = e[np.isfinite(e)]
                nid = 0.32 * min(pp.getBounds().width(), b.width())          # imbrication limitée (LT, TA, AV)
                x = max(xp + (e.max() if len(e) else pp.getBounds().right() - b.left()),
                        xp + pp.getBounds().right() - b.left() - nid) + serre
            else:
                x -= b.left()
            self.lettres.append((ch, p, x, b.width())); prec = (x, p, ch)
            fin = x + b.right()
            x = fin
        self.larg = fin if self.lettres else 0.0


@lru_cache(None)
def mot(texte, wdth=75.0, serre=0.045, nom="sans", wght=900):
    return Mot(texte, wdth, serre, nom, wght)


@lru_cache(None)
def ajuste(texte, largeur, hauteur=None, serre=0.045, etire_max=1.0):
    """(Mot, hauteur de capitale) : le mot occupe exactement `largeur`. Avec `hauteur`, la largeur de la police varie de
    75 à 125 pour s'approcher de cette hauteur ; sinon, le mot est le plus haut possible (police étroite)."""
    if hauteur is None:
        m = mot(texte, WDTH_MIN, serre); return m, largeur / m.larg
    a, b = WDTH_MIN, WDTH_MAX
    if mot(texte, a, serre).larg * hauteur >= largeur: m = mot(texte, a, serre); return m, largeur / m.larg
    if mot(texte, b, serre).larg * hauteur <= largeur: m = mot(texte, b, serre); return m, largeur / m.larg
    for _ in range(9):
        w = (a + b) / 2
        if mot(texte, round(w, 1), serre).larg * hauteur < largeur: a = w
        else: b = w
    m = mot(texte, round(a, 1), serre); return m, largeur / m.larg


def points(p, pas=8):
    """Contours d'un tracé, courbes découpées en `pas` segments : liste de tableaux (n, 2)."""
    res, cur = [], []
    for v, pts in skia.Path.Iter(p, False):
        P = [(q.x(), q.y()) for q in pts]
        if v == skia.Path.kMove_Verb:
            if len(cur) > 2: res.append(np.array(cur))
            cur = [P[0]]
        elif v == skia.Path.kLine_Verb: cur.append(P[1])
        elif v in (skia.Path.kQuad_Verb, skia.Path.kConic_Verb, skia.Path.kCubic_Verb):
            for i in range(1, pas + 1):
                t = i / pas; u = 1 - t
                if len(P) == 3: cur.append(tuple(u * u * P[0][k] + 2 * u * t * P[1][k] + t * t * P[2][k] for k in (0, 1)))
                else: cur.append(tuple(u ** 3 * P[0][k] + 3 * u * u * t * P[1][k] + 3 * u * t * t * P[2][k] + t ** 3 * P[3][k] for k in (0, 1)))
        elif v == skia.Path.kClose_Verb:
            if len(cur) > 2: res.append(np.array(cur))
            cur = []
    if len(cur) > 2: res.append(np.array(cur))
    return [c if np.hypot(*(c[0] - c[-1])) > 1e-6 else c[:-1] for c in res]


def etirer(p, y, dy):
    """Lettre allongée : tout ce qui est sous la ligne `y` (en hauteurs de capitale, négatif vers le haut) descend de `dy`.
    La coupe passe dans les fûts verticaux : seuls ils s'allongent, comme des pieux de fondation."""
    q = skia.Path()
    for c in points(p, 10):
        c = c.copy(); c[c[:, 1] > y, 1] += dy
        q.addPoly([skia.Point(float(a), float(b)) for a, b in c], True)
    q.setFillType(p.getFillType()); return q


def trapezes(contours):
    """Surface d'un tracé (contours fermés, trous compris, règle pair-impair) en trapèzes : tableau (n, 4, 2)."""
    A = np.concatenate([c for c in contours]); B = np.concatenate([np.roll(c, -1, 0) for c in contours])
    A = np.round(A, 5); B = np.round(B, 5); h = A[:, 1] != B[:, 1]; A, B = A[h], B[h]
    ys = np.unique(np.concatenate([A[:, 1], B[:, 1]])); T = []
    for y0, y1 in zip(ys[:-1], ys[1:]):
        if y1 - y0 < 1e-5: continue
        ym = (y0 + y1) / 2; k = (np.minimum(A[:, 1], B[:, 1]) < ym) & (np.maximum(A[:, 1], B[:, 1]) > ym)
        a, b = A[k], B[k]; f = lambda y: a[:, 0] + (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / (b[:, 1] - a[:, 1])
        o = np.argsort(f(ym)); x0, x1 = f(y0)[o], f(y1)[o]
        for i in range(0, len(o) - 1, 2):
            T.append(((x0[i], y0), (x0[i + 1], y0), (x1[i + 1], y1), (x1[i], y1)))
    return np.array(T, np.float32).reshape(-1, 4, 2)


def maillage(m, hauteur, prof, face_col, flanc_col, mat=0.0, etire=1.0, lettres=None):
    """Mot debout en 3D : largeur sur x (centré), épaisseur sur y (de 0, la face avant, à `prof`), hauteur sur z depuis 0.
    `etire` allonge les lettres en hauteur. `lettres` : indices à garder (toutes par défaut)."""
    from maillage import quads, joindre
    parts = []
    for i, (_, p, x, _) in enumerate(m.lettres):
        if lettres is not None and i not in lettres: continue
        C = points(p); T = trapezes(C)
        ech = lambda P, y: np.stack([(P[..., 0] + x - m.larg / 2) * hauteur, np.full(P.shape[:-1], y), -P[..., 1] * hauteur * etire], -1)
        parts.append(quads(ech(T, 0.0), face_col, mat)); parts.append(quads(ech(T, 0.02), face_col, mat))   # doublure : pas de jour entre trapèzes
        parts.append(quads(ech(T, prof), flanc_col, mat))
        for c in C:
            n = np.roll(c, -1, 0); a, b, d, e = ech(c, 0.0), ech(n, 0.0), ech(n, prof), ech(c, prof)
            parts.append(quads(np.stack([a, b, d, e], 1), flanc_col, mat))
    return joindre(*parts)


if __name__ == "__main__":           # contrôle : l'aire des trapèzes vaut celle de la lettre dessinée, trous compris
    for w in (75, 100, 125):
        for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZÉÈÀÂÊÎÔÛÇŒ0123456789?!.,'’+-%&abcdefghijklmnopqrstuvwxyz": lettre(ch, w)      # aucune lettre vide
    for ch in "abcdefghijklmnopqrstuvwxyzéèàâêîôûçœ«»?!.,’:": lettre(ch, nom="serif", wght=800)
    for ch in "TAROÈGM":
        p, _ = lettre(ch); T = trapezes(points(p, 16))
        s = skia.Surface(500, 500); c = s.getCanvas(); c.translate(20, 450); c.scale(300, 300); c.drawPath(p, skia.Paint(AntiAlias=True))
        a = s.makeImageSnapshot().toarray()[..., 3].sum() / 255 / 300 ** 2
        t = float(sum((abs(q[1][0] - q[0][0]) + abs(q[2][0] - q[3][0])) / 2 * (q[2][1] - q[0][1]) for q in T))
        assert abs(a - t) < 0.004, (ch, a, t)
    m, h = ajuste("TERRAIN", 980); assert abs(m.larg * h - 980) < 0.5
    print("lettres.py : trapèzes et ajustement corrects")
