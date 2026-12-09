"""Décor 3D de la vue drone : quartier ensoleillé à flanc de colline et chantier de construction (vidéo 003 v3).

Unités : mètres, x vers l'est (le long de la rue), y vers le haut de la pente, z vers le haut.
La parcelle du chantier est x ∈ [−16, 16], y ∈ [−20, 20], rue goudronnée devant (y ≈ −25).
Terrain : h_nat (colline + rues + terrasses des maisons voisines) ; h_fin = h_nat + plateforme terrassée
(déblai à l'arrière, remblai à l'avant) et rampe d'accès depuis la rue.

Couches animées (0..1, même mécanique que le chantier 2,5D) :
  terrassement  le terrain naturel devient la plateforme (remblai à l'avant, déblai à l'arrière)
  tas           engins de terrassement au travail (pelle, camion-benne, compacteur)
  fil           hologramme du futur bâtiment
  plan_sol      plan du bâtiment dessiné en lumière sur la plateforme
  pente         flèches de pente sur le terrain naturel
  rampe         chevrons sur la rampe d'accès
  scan          relevé du drone : balayage et courbes de niveau
  station       équipe topographique : station totale, opérateur, porte-prisme
  implantation  piquets posés un à un, chaises d'implantation, cordeaux, marquage au sol
  batiment      le bâtiment s'élève (fondations, poteaux, murs, dalles, finitions)
  amenagement   le chantier se replie : pelouse, arbres, allée pavée, mur et portail"""
import math
import numpy as np
import skia

from maillage import (MAT, EMISSIF, VITRE, FEUILLE, METAL, HOLO, VIDE, lin, nuance, tris, quads, joindre, place, rot,
                      boite, boite_c, poutre, cylindre, cylindre_entre, sphere, toit_4pans, toit_2pans, tas, teinte)


def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lisse(x): x = clamp(x); return x * x * (3 - 2 * x)
def sortie_douce(x): x = clamp(x); return 1 - (1 - x) ** 3
def rebond(x):
    x = clamp(x); c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


# ------------------------------------------------------------------ terrain
def h_colline(x, y):
    return (8.2 * np.tanh(y / 40.0) + 0.35 * np.sin(x / 17.0 + 0.6) * np.cos(y / 23.0 - 0.4)
            + 0.15 * np.sin(x / 7.3 + y / 11.1))


def dist_rect(x, y, r):
    dx = np.maximum(np.maximum(r[0] - x, x - r[2]), 0.0); dy = np.maximum(np.maximum(r[1] - y, y - r[3]), 0.0)
    return np.hypot(dx, dy)


def plateau(h, x, y, rects, H, s_deblai=1.0, s_remblai=0.67):
    d = np.min([dist_rect(x, y, r) for r in rects], axis=0)
    return np.clip(h, H - d * s_remblai, H + d * s_deblai)


def couloir(h, x, y, a, b, larg, Hfun, s=1.0):
    """Bande de largeur larg de a à b ; hauteur imposée Hfun(t) le long de l'axe, talus de pente s."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L2 = float(d @ d)
    t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / L2, 0, 1)
    px, py = a[0] + t * d[0], a[1] + t * d[1]
    dd = np.maximum(np.hypot(x - px, y - py) - larg / 2, 0.0)
    H = Hfun(t, px, py)
    return np.clip(h, H - dd * s, H + dd * s)


def axe_grille(c=46.0, pas=0.36, loin=460.0, n_ext=34):
    inner = np.arange(-c, c + 1e-6, pas)
    ext = c + (loin - c) * (np.linspace(0, 1, n_ext + 1)[1:] ** 1.7)
    return np.concatenate([-ext[::-1], inner, ext])


# ------------------------------------------------------------------ couleurs
ROUGE_LATERITE = "#B9582A"
PALETTE_MURS = ["#F3EBDD", "#F6E7B8", "#EFD9C2", "#DDE9F2", "#F2F2EE", "#E9F0DC", "#F6DCCF", "#FBF6EC"]
PALETTE_TOITS = ["#A9B2BA", "#9DA7AF", "#3F6FA8", "#B4452F", "#8A5A3C", "#2F7D5B", "#C7CED3", "#7F8A93"]
JAUNE_ENGIN = "#F2B705"


def skc(hexa, a=1.0):
    h = hexa.lstrip("#"); return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(255 * clamp(a)))


def pinceau(hexa, a=1.0, trait=None, flou=None, tirets=None, rond=True):
    p = skia.Paint(AntiAlias=True, Color=skc(hexa, a))
    if trait is not None:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(trait)
        if rond: p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if flou: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, flou))
    if tirets: p.setPathEffect(skia.DashPathEffect.Make(tirets, 0))
    return p


def trace(pts, ferme=False):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    if ferme: p.close()
    return p


class Site3D:
    """Quartier + chantier : terrain, textures de sol, maillages fixes et maillages de l'instant."""

    def __init__(self, cfg=None, graine=7):
        cfg = cfg or {}
        self.rng = np.random.default_rng(graine); self.graine = graine
        self.parcelle = (-16.0, -20.0, 16.0, 20.0)
        self.hp = 0.4                                                     # niveau de la plateforme
        self.plateformes = [(-12.0, -11.5, 11.0, 6.5), (11.0, -2.5, 14.5, 4.0)]
        self.rue_y = -25.0; self.rue_l = 7.0
        self.rampe = ((12.75, -21.4), (12.75, -1.0), 3.4)                 # axe et largeur
        self.bat = (-6.5, -6.5, 5.5, 3.5)                                 # emprise du bâtiment
        self.station_xy = (9.1, -4.4)
        self.t_camion, self.t_pelle, self.t_compacteur = 6.0, 7.6, 9.0   # départs des engins (s, temps de la vidéo)
        self._rues()
        self._parcelles()
        self._grille()
        self._ancres()

    # ---------- urbanisme
    def _rues(self):
        """Rues : la rue goudronnée devant le chantier, des rues en latérite ailleurs."""
        R = [dict(axe="x", c=self.rue_y, l=self.rue_l, goudron=True, de=-470, a=470)]
        for c in (-40.0, 44.0, -118.0, 124.0, -198.0, 204.0):
            R.append(dict(axe="y", c=c, l=6.0, goudron=False, de=-470, a=470))
        for c in (52.0, -80.5, 126.0, -152.0, 200.0, -226.0):
            R.append(dict(axe="x", c=c, l=6.0, goudron=False, de=-470, a=470))
        self.rues = R

    def _parcelles(self):
        rng = self.rng
        xs = sorted([r["c"] for r in self.rues if r["axe"] == "y"])
        ys = sorted([r["c"] for r in self.rues if r["axe"] == "x"])
        bx = [-260.0] + xs + [260.0]; by = [-260.0] + ys + [260.0]
        P = []
        for i in range(len(bx) - 1):
            for j in range(len(by) - 1):
                x0, x1 = bx[i] + 3.2, bx[i + 1] - 3.2; y0, y1 = by[j] + 3.6, by[j + 1] - 3.6
                if x1 - x0 < 12 or y1 - y0 < 12: continue
                ym = (y0 + y1) / 2 if y1 - y0 > 46 else None
                rangs = [(y0, ym), (ym, y1)] if ym is not None else [(y0, y1)]
                for (ya, yb) in rangs:
                    x = x0
                    while x < x1 - 10:
                        w = float(rng.uniform(17, 25)); xb = min(x + w, x1)
                        if x1 - xb < 12: xb = x1
                        P.append((x, ya, xb, yb))
                        x = xb
        site = self.parcelle
        self.voisins = []
        for p in P:
            cx, cy = (p[0] + p[2]) / 2, (p[1] + p[3]) / 2
            if math.hypot(cx, cy) > 235: continue
            if p[0] < site[2] and p[2] > site[0] and p[1] < site[3] + 2 and p[3] > site[1]:
                continue
            self.voisins.append(p)
        # la rangée du chantier : voisins immédiats explicites (mêmes limites que la parcelle)
        self.voisins = [p for p in self.voisins if not (p[0] >= -37.5 and p[2] <= 41.5 and p[1] >= -22 and p[3] <= 49)]
        self.voisins += [(-36.8, -21.4, -16.0, 20.0), (16.0, -21.4, 40.8, 20.0), (-36.8, 20.0, -12.0, 48.4),
                         (-12.0, 20.0, 14.0, 48.4), (14.0, 20.0, 40.8, 48.4)]
        self.maisons = []
        for p in self.voisins:
            x0, y0, x1, y1 = p; w, d = x1 - x0, y1 - y0
            face_rue = -1 if self._rue_proche(p) == "bas" else 1
            if w < 14 or d < 17: continue
            lx = float(rng.uniform(8.5, max(8.6, min(14.0, w - 5)))); ly = float(rng.uniform(7.5, max(7.6, min(11.5, d - 8))))
            cx = float(rng.uniform(x0 + 2.5 + lx / 2, x1 - 2.5 - lx / 2))
            cy = (y0 + 4.5 + ly / 2) if face_rue < 0 else (y1 - 4.5 - ly / 2)
            cy += float(rng.uniform(-1.5, 1.5))
            et = 2 if rng.random() < 0.28 else 1
            toit = "terrasse" if (et == 2 and rng.random() < 0.5) else ("2pans" if rng.random() < 0.3 else "4pans")
            self.maisons.append(dict(p=p, c=(cx, cy), l=(lx, ly), et=et, toit=toit,
                                     mur=PALETTE_MURS[rng.integers(len(PALETTE_MURS))],
                                     tc=PALETTE_TOITS[rng.integers(len(PALETTE_TOITS))],
                                     cl=PALETTE_MURS[rng.integers(len(PALETTE_MURS))], face=face_rue))

    def _rue_proche(self, p):
        cy = (p[1] + p[3]) / 2
        ys = [r["c"] for r in self.rues if r["axe"] == "x"]
        below = max([y for y in ys if y < cy], default=-999); above = min([y for y in ys if y > cy], default=999)
        return "bas" if cy - below <= above - cy else "haut"

    # ---------- terrain
    def h_nat(self, x, y):
        x = np.asarray(x, float); y = np.asarray(y, float); h = h_colline(x, y)
        for r in self.rues:
            if r["axe"] == "x":
                c = r["c"]; h = couloir(h, x, y, (r["de"], c), (r["a"], c), r["l"] + 2.4,
                                         lambda t, px, py, c=c: h_colline(px, np.full_like(px, c)), 0.9)
            else:
                c = r["c"]; h = couloir(h, x, y, (c, r["de"]), (c, r["a"]), r["l"] + 2.4,
                                         lambda t, px, py, c=c: h_colline(np.full_like(px, c), py), 0.9)
        for m in self.maisons:
            (cx, cy), (lx, ly) = m["c"], m["l"]
            if np.ndim(x) and not (np.abs(x - cx) < lx + 14).any(): continue
            H = float(h_colline(cx, cy))
            h = plateau(h, x, y, [(cx - lx / 2 - 2.0, cy - ly / 2 - 2.0, cx + lx / 2 + 2.0, cy + ly / 2 + 2.0)], H, 1.1, 1.1)
        return h

    def h_fin(self, x, y, hn=None):
        x = np.asarray(x, float); y = np.asarray(y, float)
        h = self.h_nat(x, y) if hn is None else hn
        h = plateau(h, x, y, self.plateformes, self.hp, 1.0, 0.67)
        (ax, ay), (bx_, by_), l = self.rampe
        h0 = float(self.h_nat(ax, self.rue_y + 0.0))
        h = couloir(h, x, y, (ax, ay), (bx_, by_), l, lambda t, px, py: h0 + (self.hp - h0) * t, 1.0)
        return h

    def h(self, x, y, k):
        hn = self.h_nat(x, y); return hn + (self.h_fin(x, y, hn) - hn) * k

    def _grille(self):
        xs = axe_grille(); ys = axe_grille()
        X, Y = np.meshgrid(xs, ys)
        HN = self.h_nat(X, Y); HF = self.h_fin(X, Y, HN)

        def normales(Hh):
            gy, gx = np.gradient(Hh, ys, xs)
            n = np.stack([-gx, -gy, np.ones_like(Hh)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)
        NN, NF = normales(HN), normales(HF)
        ny, nx = X.shape
        I, J = np.meshgrid(np.arange(nx - 1), np.arange(ny - 1))
        a = (J * nx + I).ravel(); b = a + 1; c = a + nx; d = c + 1
        self.grille = dict(xy=np.stack([X.ravel(), Y.ravel()], 1), hn=HN.ravel(), hf=HF.ravel(),
                           nn=NN.reshape(-1, 3), nf=NF.reshape(-1, 3), idx=np.stack([a, b, d, a, d, c], 1).ravel())
        self._xs, self._ys, self._HN, self._HF = xs, ys, HN, HF

    def hauteur(self, x, y, k=1.0):
        """Hauteur du sol (interpolée sur la grille) pour poser les objets."""
        xs, ys = self._xs, self._ys
        i = int(np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2)); j = int(np.clip(np.searchsorted(ys, y) - 1, 0, len(ys) - 2))
        tx = (x - xs[i]) / (xs[i + 1] - xs[i]); ty = (y - ys[j]) / (ys[j + 1] - ys[j])
        def bil(Hh):
            return ((1 - tx) * (1 - ty) * Hh[j, i] + tx * (1 - ty) * Hh[j, i + 1]
                    + (1 - tx) * ty * Hh[j + 1, i] + tx * ty * Hh[j + 1, i + 1])
        hn = bil(self._HN); return float(hn + (bil(self._HF) - hn) * k)

    def _ancres(self):
        b = self.bat; bx, by = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        self.ancres = {
            "centre": (bx, by, self.hp), "plateforme": (bx, by, self.hp),
            "remblai": (-3.0, -13.0, self.hauteur(-3.0, -13.0, 1.0)),
            "talus": (-3.0, -12.2, self.hauteur(-3.0, -12.2, 1.0)),
            "deblai": (bx, 6.8, self.hauteur(bx, 6.8, 1.0) + 0.2),
            "rampe": (12.75, -11.5, self.hauteur(12.75, -11.5, 1.0)),
            "pente": (-13.0, 14.0, self.hauteur(-13.0, 14.0, 0.0)),
            "station": (self.station_xy[0], self.station_xy[1], self.hp + 1.5),
            "batiment": (bx, by, self.hp + 4.0), "toit": (bx, by, self.hp + 7.4),
            "fondations": (bx, by, self.hp), "implantation": (b[2], b[1], self.hp),
            "rue": (0.0, self.rue_y, float(self.h_nat(0.0, self.rue_y))),
            "materiaux": (-12.0, -17.0, self.hauteur(-12.0, -17.0, 1.0)),
            "base_vie": (9.3, 3.3, self.hp + 1.3),
            "plan": (bx, by, self.hp), "pentes": (-2.0, 15.0, self.hauteur(-2.0, 15.0, 0.0)),
        }

    def ancre(self, nom):
        if isinstance(nom, (list, tuple)):
            x, y = nom[0], nom[1]; z = nom[2] if len(nom) > 2 else self.hauteur(x, y, 1.0)
            return (float(x), float(y), float(z))
        return self.ancres[nom]

    # ---------- textures du sol (peintes avec skia en coordonnées monde)
    def peindre_sol(self, c, rect, fin=False):
        """Herbe, cours, rues, ombres de contact. rect = (x0, y0, x1, y1) : zone utile (pour limiter le travail)."""
        rng = np.random.default_rng(self.graine + 11)
        x0, y0, x1, y1 = rect
        c.drawColor(skc("#6A9B37"))
        n = 2600 if fin else 1700
        for _ in range(n):
            x, y = rng.uniform(-260, 260), rng.uniform(-260, 260)
            r = rng.uniform(1.5, 11)
            if x + r < x0 or x - r > x1 or y + r < y0 or y - r > y1: continue
            col = ["#5B8E2F", "#7FAE42", "#8FB04A", "#6B9638", "#A4A653", "#4F822B", "#B5884D"][rng.integers(7)]
            c.drawCircle(x, y, r, pinceau(col, rng.uniform(0.25, 0.55), flou=r * 0.5))
        for p in self.voisins:
            if p[2] < x0 or p[0] > x1 or p[3] < y0 or p[1] > y1: continue
            px0, py0, px1, py1 = p
            c.drawRect(skia.Rect.MakeLTRB(px0 + 0.4, py0 + 0.4, px1 - 0.4, py1 - 0.4), pinceau("#B27A4E", 0.55))
            for _ in range(5):
                gx, gy = rng.uniform(px0 + 2, px1 - 2), rng.uniform(py0 + 2, py1 - 2)
                c.drawCircle(gx, gy, rng.uniform(1.5, 4.5), pinceau("#5E9233", 0.7, flou=0.8))
        for m in self.maisons:
            (cx, cy), (lx, ly) = m["c"], m["l"]
            if cx + lx < x0 or cx - lx > x1 or cy + ly < y0 or cy - ly > y1: continue
            c.drawRect(skia.Rect.MakeXYWH(cx - lx / 2 - 1.6, cy - ly / 2 - 1.6, lx + 3.2, ly + 3.2), pinceau("#CFC6B6", 0.95))
            c.drawRect(skia.Rect.MakeXYWH(cx - lx / 2 - 0.6, cy - ly / 2 - 0.6, lx + 1.2, ly + 1.2), pinceau("#2A2418", 0.35, flou=0.9))
            fy = cy - ly / 2 - 1.6 if m["face"] < 0 else cy + ly / 2 + 1.6
            ry = m["p"][1] if m["face"] < 0 else m["p"][3]
            c.drawRect(skia.Rect.MakeLTRB(cx - 1.6, min(fy, ry), cx + 1.6, max(fy, ry)), pinceau("#C4BBAA", 0.9))
        for r in self.rues:
            l = r["l"]
            if r["axe"] == "x":
                rr = skia.Rect.MakeLTRB(r["de"], r["c"] - l / 2 - 1.4, r["a"], r["c"] + l / 2 + 1.4)
            else:
                rr = skia.Rect.MakeLTRB(r["c"] - l / 2 - 1.4, r["de"], r["c"] + l / 2 + 1.4, r["a"])
            c.drawRect(rr, pinceau("#B5622F", 1.0))
            if r["goudron"]:
                c.drawRect(skia.Rect.MakeLTRB(r["de"], r["c"] - l / 2, r["a"], r["c"] + l / 2), pinceau("#4E5258"))
                for o in (-l / 2 + 0.25, l / 2 - 0.25):
                    c.drawLine(r["de"], r["c"] + o, r["a"], r["c"] + o, pinceau("#D9D4C3", 0.8, trait=0.14, rond=False))
                c.drawLine(r["de"], r["c"], r["a"], r["c"], pinceau("#F2E7A0", 0.9, trait=0.14, tirets=[3.0, 4.0], rond=False))
                for _ in range(60):
                    xx = rng.uniform(r["de"], r["a"])
                    if x0 - 5 < xx < x1 + 5:
                        c.drawCircle(xx, r["c"] + rng.uniform(-l / 2, l / 2), rng.uniform(0.3, 1.2), pinceau("#3F4248", 0.35, flou=0.3))
            else:
                if r["axe"] == "x":
                    c.drawRect(skia.Rect.MakeLTRB(r["de"], r["c"] - l / 2, r["a"], r["c"] + l / 2), pinceau("#BE6A35"))
                    for o in (-1.3, 1.3):
                        c.drawLine(r["de"], r["c"] + o, r["a"], r["c"] + o, pinceau("#9E4E25", 0.45, trait=0.6, flou=0.2))
                else:
                    c.drawRect(skia.Rect.MakeLTRB(r["c"] - l / 2, r["de"], r["c"] + l / 2, r["a"]), pinceau("#BE6A35"))
                    for o in (-1.3, 1.3):
                        c.drawLine(r["c"] + o, r["de"], r["c"] + o, r["a"], pinceau("#9E4E25", 0.45, trait=0.6, flou=0.2))
        for (x, y, r) in self.arbres_sol:
            if x0 - 8 < x < x1 + 8 and y0 - 8 < y < y1 + 8:
                c.drawCircle(x + 0.6, y + 0.8, r * 0.9, pinceau("#1F2A12", 0.28, flou=r * 0.35))
        # parcelle du chantier, avant les travaux : herbe et broussailles
        X0, Y0, X1, Y1 = self.parcelle
        for _ in range(140 if fin else 60):
            x, y = rng.uniform(X0 + 1, X1 - 1), rng.uniform(Y0 + 1, Y1 - 1)
            c.drawCircle(x, y, rng.uniform(0.6, 2.2), pinceau(["#4F7F27", "#86A845", "#9C8A4A"][rng.integers(3)],
                                                             rng.uniform(0.35, 0.7), flou=0.4))

    def texture_sol(self, rect, px):
        x0, y0, x1, y1 = rect; w = int(round((x1 - x0) / px)); h = int(round((y1 - y0) / px))
        s = skia.Surface(w, h); c = s.getCanvas(); c.scale(1 / px, 1 / px); c.translate(-x0, -y0)
        self.peindre_sol(c, rect, fin=px < 0.1)
        return s.makeImageSnapshot()

    # ---------- maillages fixes : maisons, murs, arbres, poteaux, voitures garées
    def maillage_fixe(self):
        rng = np.random.default_rng(self.graine + 5); parts = []
        self.arbres_sol = []
        for m in self.maisons:
            parts.append(self._maison(m, rng))
            parts.append(self._cloture_voisin(m, rng))
        # arbres : dans les cours, le long des rues, et en lisière
        for p in self.voisins:
            n = rng.integers(1, 4)
            for _ in range(n):
                x, y = rng.uniform(p[0] + 1.5, p[2] - 1.5), rng.uniform(p[1] + 1.5, p[3] - 1.5)
                if any(abs(x - m["c"][0]) < m["l"][0] / 2 + 2 and abs(y - m["c"][1]) < m["l"][1] / 2 + 2
                       for m in self.maisons if m["p"] is p):
                    continue
                parts.append(self._arbre(x, y, rng))
        for r in self.rues:
            if r["axe"] != "x" or abs(r["c"]) > 130: continue
            for x in np.arange(-150, 150, 11.0):
                if rng.random() < 0.45: continue
                y = r["c"] + (r["l"] / 2 + 2.1) * (1 if rng.random() < 0.5 else -1)
                if -18 < x < 18 and y > r["c"]: continue
                parts.append(self._palmier(x + rng.uniform(-2, 2), y, rng))
        for x in np.arange(-140, 140, 28.0):
            y = self.rue_y - self.rue_l / 2 - 1.0
            parts.append(self._poteau(x + 3.0, y))
        for i in range(7):
            x = float(rng.uniform(-120, 120))
            if -22 < x < 22: continue
            y = self.rue_y + (self.rue_l / 2 - 1.2) * (1 if rng.random() < 0.5 else -1)
            parts.append(self._voiture(x, y, 0.0 if rng.random() < 0.5 else math.pi, rng))
        # arbre conservé sur le chantier (manguier, coin arrière gauche)
        parts.append(self._manguier(-13.3, 16.6, rng, 1.15))
        return joindre(*parts)

    def _z(self, x, y, k=0.0): return self.hauteur(x, y, k)

    def _maison(self, m, rng):
        (cx, cy), (lx, ly) = m["c"], m["l"]; d = math.hypot(cx, cy)
        H0 = float(h_colline(cx, cy)); zb = H0 - 1.4; e = m["et"]; hm = 3.1 * e
        mur = lin(m["mur"]); parts = [boite(cx - lx / 2, cy - ly / 2, zb, cx + lx / 2, cy + ly / 2, H0 + hm, mur)]
        parts.append(boite(cx - lx / 2 - 0.06, cy - ly / 2 - 0.06, zb, cx + lx / 2 + 0.06, cy + ly / 2 + 0.06, H0 + 0.35,
                           nuance(mur, 0.72)))
        if m["toit"] == "terrasse":
            parts.append(boite(cx - lx / 2 - 0.1, cy - ly / 2 - 0.1, H0 + hm, cx + lx / 2 + 0.1, cy + ly / 2 + 0.1,
                               H0 + hm + 0.55, nuance(mur, 0.96), dessus="#BDB6AA"))
            if rng.random() < 0.7:
                parts.append(place(cylindre(0.55, 0, 1.2, "#1C1D20", 9), cx + lx / 4, cy, H0 + hm + 0.55))
        elif m["toit"] == "2pans":
            parts.append(toit_2pans(cx - lx / 2, cy - ly / 2, cx + lx / 2, cy + ly / 2, H0 + hm, 1.5, m["tc"], mur))
        else:
            parts.append(toit_4pans(cx - lx / 2, cy - ly / 2, cx + lx / 2, cy + ly / 2, H0 + hm, 1.7, m["tc"]))
        if d < 95:
            fy = cy - ly / 2 if m["face"] < 0 else cy + ly / 2; s = -1 if m["face"] < 0 else 1
            for et in range(e):
                z = H0 + 0.9 + et * 3.1
                for k in range(max(2, int(lx / 3.2))):
                    x = cx - lx / 2 + (k + 0.5) * lx / max(2, int(lx / 3.2))
                    if et == 0 and abs(x - cx) < 0.9:
                        parts.append(boite(x - 0.5, fy + s * 0.01, H0 + 0.35, x + 0.5, fy + s * 0.07, H0 + 2.4, "#5A3A26"))
                        continue
                    parts.append(boite(x - 0.62, fy + s * 0.01, z, x + 0.62, fy + s * 0.08, z + 1.25, "#F7F5F0"))
                    parts.append(boite(x - 0.5, fy + s * 0.04, z + 0.1, x + 0.5, fy + s * 0.11, z + 1.15, "#2D4660", VITRE))
                for sx in (-1, 1):
                    xw = cx + sx * lx / 2
                    for k in range(max(1, int(ly / 4.0))):
                        y = cy - ly / 2 + (k + 0.5) * ly / max(1, int(ly / 4.0))
                        parts.append(boite(xw + sx * 0.01, y - 0.5, z + 0.1, xw + sx * 0.08, y + 0.5, z + 1.15, "#2D4660", VITRE))
        return joindre(*parts)

    def _cloture_voisin(self, m, rng):
        """Mur de clôture et portail des voisins."""
        x0, y0, x1, y1 = m["p"]; (cx, cy) = m["c"]
        if math.hypot(cx, cy) > 90: return VIDE
        col = lin(m["cl"]); parts = []
        ry = y0 + 0.15 if m["face"] < 0 else y1 - 0.15
        pts = [(x0 + 0.15, y0 + 0.15), (x1 - 0.15, y0 + 0.15), (x1 - 0.15, y1 - 0.15), (x0 + 0.15, y1 - 0.15)]
        cotes = [i for i in range(4) if rng.random() < 0.45]
        for i in range(4):
            a, b = pts[i], pts[(i + 1) % 4]
            sur_rue = abs(a[1] - ry) < 0.01 and abs(b[1] - ry) < 0.01
            if not sur_rue and i not in cotes: continue
            L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(L / 3.0))
            for k in range(n):
                t0, t1 = k / n, (k + 1) / n
                if (abs(a[1] - ry) < 0.01 and abs(b[1] - ry) < 0.01):
                    xm = a[0] + (b[0] - a[0]) * (t0 + t1) / 2
                    if abs(xm - cx) < 1.8:
                        za = self._z(xm, ry)
                        parts.append(boite(xm - 1.6, ry - 0.05, za, xm + 1.6, ry + 0.05, za + 1.6, "#2C3E57", METAL))
                        continue
                xa, ya = a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0
                xb, yb = a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1
                za = min(self._z(xa, ya), self._z(xb, yb)) - 0.4; zt = max(self._z(xa, ya), self._z(xb, yb)) + 1.5
                parts.append(boite(min(xa, xb) - 0.1, min(ya, yb) - 0.1, za, max(xa, xb) + 0.1, max(ya, yb) + 0.1, zt,
                                   col, dessus=nuance(col, 0.9)))
        return joindre(*parts)

    def _arbre(self, x, y, rng):
        z = self._z(x, y); r = rng.random()
        if r < 0.45: return self._manguier(x, y, rng, rng.uniform(0.7, 1.05))
        if r < 0.75: return self._palmier(x, y, rng)
        return self._bananier(x, y, rng)

    def _manguier(self, x, y, rng, s=1.0):
        z = self._z(x, y); self.arbres_sol.append((x, y, 3.6 * s))
        parts = [cylindre(0.28 * s, 0, 2.6 * s, "#5C4330", 7)]
        for _ in range(4):
            dx, dy, dz = rng.uniform(-1.4, 1.4) * s, rng.uniform(-1.4, 1.4) * s, rng.uniform(3.6, 4.8) * s
            parts.append(place(sphere(rng.uniform(1.8, 2.5) * s, ["#2F6B23", "#3A7A28", "#2B5F20"][rng.integers(3)],
                                      1, FEUILLE, 0.82, 0.10, rng, 0.08), dx, dy, dz))
        return place(joindre(*parts), x, y, z)

    def _palmier(self, x, y, rng, z=None, sol=True):
        z = self._z(x, y) if z is None else z; h = rng.uniform(6.5, 9.5); pen = rng.uniform(-0.6, 0.6); pen2 = rng.uniform(-0.6, 0.6)
        if sol: self.arbres_sol.append((x, y, 2.4))
        parts = []; prev = (0.0, 0.0, 0.0)
        for i in range(1, 6):
            t = i / 5; q = (pen * t * t, pen2 * t * t, h * t)
            parts.append(cylindre_entre(prev, q, 0.2 - 0.05 * t, "#7A6650", 6)); prev = q
        top = np.array(prev)
        for k in range(9):
            a = k / 9 * 2 * math.pi + rng.uniform(-0.2, 0.2); L = rng.uniform(2.6, 3.4)
            d = np.array([math.cos(a), math.sin(a), 0.0])
            mid = top + d * L * 0.55 + np.array([0, 0, 0.35]); bout = top + d * L + np.array([0, 0, -1.0])
            n = np.array([-d[1], d[0], 0.0]) * 0.42
            col = ["#3E8A2B", "#4C9A33", "#3A7F27"][rng.integers(3)]
            parts.append(tris([(top, mid + n, mid - n), (mid + n, bout, mid - n)], col, FEUILLE))
        return place(joindre(*parts), x, y, z)

    def _bananier(self, x, y, rng):
        z = self._z(x, y); parts = [cylindre(0.16, 0, 1.9, "#7F9B45", 6)]
        for k in range(6):
            a = k / 6 * 2 * math.pi + rng.uniform(-0.3, 0.3); L = rng.uniform(1.6, 2.2)
            d = np.array([math.cos(a), math.sin(a), 0.0]); top = np.array([0, 0, 1.9])
            mid = top + d * L * 0.5 + np.array([0, 0, 0.5]); bout = top + d * L + np.array([0, 0, -0.2])
            n = np.array([-d[1], d[0], 0.0]) * 0.36
            parts.append(tris([(top, mid + n, mid - n), (mid + n, bout, mid - n)], "#6DAF3C", FEUILLE))
        return place(joindre(*parts), x, y, z)

    def _poteau(self, x, y):
        z = self._z(x, y)
        return joindre(place(cylindre(0.13, 0, 8.0, "#6E5A44", 6), x, y, z),
                       boite(x - 0.9, y - 0.06, z + 7.4, x + 0.9, y + 0.06, z + 7.55, "#4B3D2E"))

    def _voiture(self, x, y, ang, rng, col=None):
        z = self._z(x, y)
        col = col or ["#F5C800", "#F5C800", "#EDEFF2", "#9AA3AC", "#B23A30", "#2E5C9A"][rng.integers(6)]
        return place(self._voiture_locale(col), x, y, z, ang)

    def _voiture_locale(self, col):
        c = lin(col)
        parts = [boite(-2.15, -0.85, 0.30, 2.15, 0.85, 0.95, c),
                 boite(-1.2, -0.78, 0.95, 1.0, 0.78, 1.42, "#25313F", VITRE),
                 boite(-1.1, -0.72, 1.42, 0.9, 0.72, 1.48, c)]
        for wx in (-1.35, 1.35):
            for wy in (-0.86, 0.86):
                parts.append(place(rot(cylindre(0.32, -0.1, 0.1, "#1E1F22", 8), "x", math.pi / 2), wx, wy, 0.32))
        return joindre(*parts)

    # ---------- engins et personnages (repère local, posés à chaque image)
    def personne(self, gilet="#FF7A1A", casque="#F7F7F2", pas_=0.0, bras=0.0, peau="#6B4429"):
        a = math.sin(pas_) * 0.45
        jambe = boite(-0.08, -0.08, 0, 0.08, 0.08, 0.86, "#2B3445")
        parts = [rot(place(jambe, 0, -0.11, 0), "y", a, (0, 0, 0.86)), rot(place(jambe, 0, 0.11, 0), "y", -a, (0, 0, 0.86)),
                 boite(-0.13, -0.24, 0.84, 0.13, 0.24, 1.46, gilet),
                 boite(-0.135, -0.245, 1.12, 0.135, 0.245, 1.17, "#E8E8E0", EMISSIF)]
        br = boite(-0.06, -0.06, -0.62, 0.06, 0.06, 0, "#3D4A5C")
        parts += [rot(place(br, 0, -0.31, 1.44), "y", -a * 0.8 + bras, (0, -0.31, 1.44)),
                  rot(place(br, 0, 0.31, 1.44), "y", a * 0.8, (0, 0.31, 1.44)),
                  place(sphere(0.12, peau, 0), 0, 0, 1.58),
                  place(sphere(0.145, casque, 0, MAT, 0.62), 0, 0, 1.66)]
        return joindre(*parts)

    def pelle(self, rot_tourelle=0.0, fleche=0.0, bras=0.0, godet=0.0):
        J = JAUNE_ENGIN; parts = []
        for sy in (-1.05, 1.05):
            parts.append(boite(-2.1, sy - 0.32, 0.0, 2.1, sy + 0.32, 0.78, "#2A2B2E"))
            parts.append(boite(-1.8, sy - 0.33, 0.18, 1.8, sy + 0.33, 0.6, "#4A4C50"))
        tour = [boite(-1.7, -1.2, 0.85, 1.3, 1.2, 1.85, J, METAL),
                boite(-1.85, -1.15, 0.9, -1.1, 1.15, 1.95, "#3B3B3B"),
                boite(0.15, 0.25, 1.85, 1.25, 1.15, 3.1, J, METAL),
                boite(0.12, 0.22, 2.05, 1.28, 1.18, 3.0, "#22303C", VITRE),
                boite(0.1, 0.2, 3.0, 1.3, 1.2, 3.12, "#2B2B2B")]
        # flèche (bras principal), balancier, godet : articulés
        p0 = np.array([1.2, -0.25, 1.75])
        a1 = math.radians(38 + fleche); L1 = 4.4
        p1 = p0 + np.array([math.cos(a1) * L1, 0, math.sin(a1) * L1])
        a2 = a1 - math.radians(118 + bras); L2 = 3.0
        p2 = p1 + np.array([math.cos(a2) * L2, 0, math.sin(a2) * L2])
        a3 = a2 - math.radians(40 + godet)
        p3 = p2 + np.array([math.cos(a3) * 1.0, 0, math.sin(a3) * 1.0])
        tour += [poutre(p0, p1, 0.42, J, METAL), poutre(p1, p2, 0.32, J, METAL),
                 poutre(p2, p3, 0.55, "#3A3A3A"), poutre(p0 + [0, 0, 0.2], (p0 + p1) / 2 + [0, 0, 0.35], 0.14, "#9A9A9A")]
        parts.append(rot(joindre(*tour), "z", rot_tourelle, (0, 0, 0)))
        self._pelle_godet = (p3, rot_tourelle)
        return joindre(*parts)

    def camion(self, benne=0.0, charge=True, cab="#E8E6E1"):
        parts = [boite(-3.9, -0.9, 0.55, 3.2, 0.9, 0.95, "#2B2D31")]
        parts += [boite(2.0, -1.2, 0.9, 3.6, 1.2, 3.0, cab, METAL), boite(2.75, -1.12, 2.0, 3.65, 1.12, 2.85, "#22303C", VITRE),
                  boite(3.55, -1.0, 0.95, 3.75, 1.0, 1.5, "#3B3E44")]
        for wx in (-3.0, -1.7, 2.6):
            for wy in (-1.0, 1.0):
                parts.append(place(rot(cylindre(0.52, -0.22, 0.22, "#1B1C1F", 10), "x", math.pi / 2), wx, wy, 0.52))
        b = [boite(-3.95, -1.25, 1.0, 1.7, 1.25, 1.12, "#C9A227", METAL)]
        for (x0, y0, x1, y1) in ((-3.95, -1.25, 1.7, -1.13), (-3.95, 1.13, 1.7, 1.25), (1.58, -1.25, 1.7, 1.25),
                                 (-3.95, -1.25, -3.83, 1.25)):
            b.append(boite(x0, y0, 1.0, x1, y1, 2.25, "#D8AE26", METAL))
        if charge:
            V = tas(1.25, 0.75, "#A8552A", np.random.default_rng(4), 12, allonge=1.9)
            b.append(place(V, -1.1, 0.0, 2.05))
        parts.append(rot(joindre(*b), "y", -benne, (-3.95, 0, 1.0)))
        return joindre(*parts)

    def compacteur(self):
        J = JAUNE_ENGIN
        parts = [place(rot(cylindre(0.75, -1.05, 1.05, "#D7A400", 14, METAL), "x", math.pi / 2), 1.6, 0, 0.75),
                 boite(1.0, -1.15, 0.9, 2.25, 1.15, 1.25, J, METAL),
                 boite(-1.9, -0.95, 0.55, 0.9, 0.95, 1.6, J, METAL),
                 boite(-1.4, -0.7, 1.6, -0.2, 0.7, 1.7, "#2D2D2D")]
        for wy in (-0.85, 0.85):
            parts.append(place(rot(cylindre(0.62, -0.25, 0.25, "#1B1C1F", 10), "x", math.pi / 2), -1.1, wy, 0.62))
        for (x, y) in ((-1.45, -0.7), (-1.45, 0.7), (-0.15, -0.7), (-0.15, 0.7)):
            parts.append(boite(x - 0.05, y - 0.05, 1.6, x + 0.05, y + 0.05, 2.75, "#2D2D2D"))
        parts.append(boite(-1.55, -0.8, 2.75, -0.05, 0.8, 2.85, J, METAL))
        return joindre(*parts)

    def betonniere(self):
        parts = [boite(-0.6, -0.5, 0.35, 0.6, 0.5, 0.45, "#4A4C50"),
                 place(rot(cylindre(0.12, -0.55, 0.55, "#1B1C1F", 8), "x", math.pi / 2), -0.5, 0, 0.22)]
        d = joindre(cylindre(0.48, 0, 0.6, "#F26A1B", 12, METAL), place(cylindre(0.48, 0, 0.45, "#F26A1B", 12, METAL, r1=0.22), 0, 0, 0.6))
        parts.append(place(rot(d, "y", 0.75), 0.1, 0, 0.75))
        return joindre(*parts)

    def station(self):
        parts = []
        for k in range(3):
            a = k / 3 * 2 * math.pi
            parts.append(cylindre_entre((0, 0, 1.45), (0.55 * math.cos(a), 0.55 * math.sin(a), 0), 0.03, "#E3A21A", 5))
        parts += [cylindre(0.1, 1.42, 1.5, "#2E2E2E", 8), boite(-0.12, -0.11, 1.5, 0.12, 0.11, 1.78, "#F2C200", METAL),
                  boite(-0.04, -0.15, 1.58, 0.06, 0.15, 1.7, "#1C1C1E"),
                  place(rot(cylindre(0.05, 0, 0.36, "#202022", 8), "y", math.pi / 2), -0.18, 0, 1.69)]
        return joindre(*parts)

    def jalon(self):
        parts = []
        for i in range(5):
            parts.append(cylindre(0.025, 0.4 * i, 0.4 * i + 0.4, "#E53935" if i % 2 == 0 else "#F5F5F5", 6))
        parts += [place(sphere(0.09, "#9CA3AA", 0, METAL), 0, 0, 2.05), boite(-0.03, -0.08, 1.95, 0.03, 0.08, 2.12, "#F2C200")]
        return joindre(*parts)

    # ---------- chantier : installation, engins, équipe, implantation, bâtiment, aménagement
    def installation(self, s=1.0, kt=1.0):
        """Palissade, portails, base vie, citerne, matériaux, barrière en tête de remblai (s : 1 présent, 0 replié)."""
        if s <= 0.01: return VIDE
        rng = np.random.default_rng(31); parts = []
        y = -20.35; za = lambda x: self._z(x, y)
        x = -16.0
        while x < 16.0 - 0.01:
            xb = min(x + 2.0, 16.0)
            if 10.8 < (x + xb) / 2 < 14.8: x = xb; continue
            z0 = min(za(x), za(xb)) - 0.3; z1 = max(za(x), za(xb)) + 2.1
            col = "#DCE3EA" if int((x + 16) / 2) % 2 == 0 else "#CFD8E1"
            parts.append(boite(x, y - 0.04, z0, xb, y + 0.04, z1, col, METAL))
            parts.append(boite(x, y - 0.06, z1 - 0.32, xb, y + 0.06, z1 - 0.12, "#1F4E9A", METAL))
            x = xb
        for gx, ang in ((10.85, -1.1), (14.75, 1.1 + math.pi)):
            parts.append(place(boite(0, -0.04, 0, 1.9, 0.04, 1.9, "#1F4E9A", METAL), gx, y, za(gx) + 0.1, ang))
        # base vie (conteneur) à l'arrière droite de la plateforme, citerne à l'arrière gauche
        bv = [boite(-1.25, -3.0, 0.25, 1.25, 3.0, 2.85, "#F4F6F8", METAL, dessus="#E2E6EA"),
              boite(-1.26, -3.01, 1.55, 1.26, 3.01, 1.85, "#1F4E9A", METAL),
              boite(-1.3, -0.5, 0.35, -1.25, 0.5, 2.25, "#1F4E9A"),
              boite(-1.3, -2.4, 1.3, -1.25, -1.2, 2.2, "#2D4660", VITRE), boite(-1.3, 1.2, 1.3, -1.25, 2.4, 2.2, "#2D4660", VITRE)]
        for (bx, by) in ((-1.0, -2.7), (1.0, -2.7), (-1.0, 2.7), (1.0, 2.7)):
            bv.append(boite(bx - 0.2, by - 0.2, -0.3, bx + 0.2, by + 0.2, 0.25, "#9E9A92"))
        kb = rebond(clamp((kt - 0.82) / 0.18))
        if kb > 0.01:
            parts.append(place(joindre(*bv), 9.3, 3.3, self.hp, 0.0, np.array([1, 1, kb])))
            parts.append(place(joindre(cylindre(0.62, 0.0, 1.5, "#1B1C20", 10), cylindre(0.62, 1.5, 1.6, "#2A2B30", 10)),
                               -10.9, 5.4, self.hp, 0.0, np.array([1, 1, kb])))
            wc = joindre(boite(-0.6, -0.6, 0.0, 0.6, 0.6, 2.2, "#2F7FD8", METAL, dessus="#E8EDF2"),
                         boite(-0.61, -0.35, 0.3, -0.6, 0.35, 1.9, "#2667B5", METAL))
            parts.append(place(wc, 6.9, 5.3, self.hp, 0.0, np.array([1, 1, kb])))
        for (cx, cy) in ((10.5, -19.4), (15.0, -19.4), (10.6, -16.5), (14.9, -16.5), (10.7, -13.6), (14.8, -13.6)):
            cz = self.hauteur(cx, cy, kt)
            parts.append(place(joindre(boite(-0.2, -0.2, 0.0, 0.2, 0.2, 0.04, "#E8501C"),
                                       cylindre(0.15, 0.04, 0.55, "#FF5A1F", 8, r1=0.03),
                                       cylindre(0.115, 0.22, 0.34, "#F7F7F2", 8, r1=0.085, haut=False)), cx, cy, cz))
        # zone de stockage, entre la rue et le pied du remblai
        mats = []
        def sol(x, y): return self.hauteur(x, y, 1.0)
        mats.append(place(tas(2.0, 1.5, "#E2C17E", rng, 14), -12.6, -17.4, sol(-12.6, -17.4) - 0.1))
        mats.append(place(tas(1.6, 1.15, "#9A9C9A", rng, 12), -8.7, -18.0, sol(-8.7, -18.0) - 0.1))
        for i in range(3):
            for j in range(2):
                px, py = -5.4 + i * 1.35, -16.9 - j * 1.25; z = sol(px, py)
                mats.append(boite(px - 0.6, py - 0.5, z - 0.25, px + 0.6, py + 0.5, z + 0.12, "#A47B4E"))
                mats.append(boite(px - 0.58, py - 0.48, z + 0.12, px + 0.58, py + 0.48, z + 0.92, "#A9A9A6", dessus="#B8B8B4"))
        for k in range(6):
            py = -17.9 + k * 0.12; z = sol(2.0, py)
            mats.append(boite(-0.5, py - 0.04, z + 0.05 + 0.04 * (k % 2), 4.5, py + 0.04, z + 0.13 + 0.04 * (k % 2), "#8B4A2B", METAL))
        zc = sol(6.6, -18.0)
        mats.append(boite(5.8, -18.6, zc - 0.25, 7.4, -17.4, zc + 0.15, "#A47B4E"))
        mats.append(boite(5.85, -18.55, zc + 0.15, 7.35, -17.45, zc + 0.75, "#D9D6CF", dessus="#E8C54A"))
        mats.append(place(self.betonniere(), -10.4, -16.0, sol(-10.4, -16.0), 0.6))
        parts.append(joindre(*mats))
        # barrière de sécurité en tête de remblai
        yb = -11.2; bar = []
        if kb <= 0.01: kb = 0.0
        for i, x in enumerate(np.arange(-11.6, 10.4, 1.1)):
            z = self.hp
            bar.append(boite(x - 0.04, yb - 0.04, z, x + 0.04, yb + 0.04, z + 1.0, "#E9E9E4"))
            bar.append(boite(x, yb - 0.03, z + 0.78, x + 1.1, yb + 0.03, z + 0.92, "#E53935" if i % 2 else "#F7F7F2"))
        if kb > 0: parts.append(place(joindre(*bar), 0, 0, self.hp * (1 - kb), 0.0, np.array([1, 1, kb])))
        V = joindre(*parts)
        if s < 0.999:
            V = V.copy(); c = np.array([0.0, 0.0, self.hp]); V[:, :3] = c + (V[:, :3] - c) * np.array([1, 1, s])
        return V

    @staticmethod
    def _chemin(pts, n_iter=3):
        P = np.asarray(pts, float)
        for _ in range(n_iter):
            Q = [P[0]]
            for a, b in zip(P[:-1], P[1:]): Q += [0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b]
            Q.append(P[-1]); P = np.array(Q)
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        return P, d

    def _suivre(self, ch, s):
        P, d = ch; s = clamp(s, 0, d[-1] - 1e-6); i = int(np.searchsorted(d, s) - 1); i = max(0, min(i, len(P) - 2))
        t = (s - d[i]) / max(d[i + 1] - d[i], 1e-9); x, y = P[i] + (P[i + 1] - P[i]) * t
        v = P[i + 1] - P[i]; return float(x), float(y), math.atan2(v[1], v[0])

    def _poser(self, V, x, y, ang, k, L=2.0):
        z = self.hauteur(x, y, k)
        dz = self.hauteur(x + L * math.cos(ang), y + L * math.sin(ang), k) - self.hauteur(x - L * math.cos(ang), y - L * math.sin(ang), k)
        return place(rot(V, "y", -math.atan2(dz, 2 * L), (0, 0, 0)), x, y, z, ang)

    def engins(self, S, T):
        """Pelle au déblai, camion-benne qui vide au remblai, compacteur sur le remblai ; la pelle et le camion
        repartent par la rampe une fois la plateforme finie."""
        k_terr = S["terrassement"]; act = S["tas"]; dep = 1 - lisse(S["batiment"] * 6)
        if dep <= 0.01: return VIDE
        if not hasattr(self, "_ch_camion"):
            self._ch_camion = self._chemin([(6.5, -8.8), (7.0, -2.8), (9.6, -1.4), (12.75, -3.6), (12.75, -21.0), (16.5, -23.3), (90, -23.3)])
            self._ch_pelle = self._chemin([(-9.6, 3.6), (-8.0, 0.0), (-2.0, -1.4), (9.6, -1.4), (12.75, -3.8), (12.75, -21.0),
                                           (9.0, -23.3), (-90, -23.3)])
        parts = []
        # pelle : creuse le déblai à l'arrière gauche, puis s'en va
        u = clamp((T - self.t_pelle) / 7.0)
        if u < 1:
            w = act * (0.35 + 0.65 * (1 - abs(2 * k_terr - 1))) * (1 - clamp(u * 8)); cyc = T * 1.35
            P = self.pelle(rot_tourelle=math.radians(32 * math.sin(cyc) * w),
                           fleche=-14 * w * (0.5 + 0.5 * math.sin(cyc + 1.2)) + 18 * clamp(u * 8),
                           bras=10 * w * math.sin(cyc + 0.4) + 25 * clamp(u * 8), godet=25 * w * math.sin(cyc + 2.0))
            if u <= 0: parts.append(self._poser(P, -9.6, 3.6, math.pi / 2, k_terr))
            else:
                x, y, a = self._suivre(self._ch_pelle, lisse(u) * self._ch_pelle[1][-1]); parts.append(self._poser(P, x, y, a, k_terr))
        # camion : benne levée pendant le terrassement, puis il descend la rampe
        u = clamp((T - self.t_camion) / 5.2)
        if u < 1:
            if u <= 0:
                x, y, a = 6.5, -8.8, math.pi / 2
                benne = math.radians(48) * lisse(clamp((k_terr - 0.2) / 0.5)) * (1 - lisse(clamp((T - self.t_camion + 0.8) / 0.8)))
                V = self.camion(benne=benne, charge=k_terr < 0.55)
            else:
                x, y, a = self._suivre(self._ch_camion, sortie_douce(u) * self._ch_camion[1][-1] * 0.999)
                V = self.camion(benne=0.0, charge=False)
            parts.append(self._poser(V, x, y, a, k_terr, 2.5))
        # compacteur : va-et-vient sur le remblai pendant le terrassement, puis se gare à gauche
        v = clamp(k_terr * 1.2) * act
        if v > 0.05 and T < self.t_compacteur:
            xr = -2.0 + 8.5 * math.sin(T * 0.5); yr = -9.6; ang = 0.0 if math.cos(T * 0.5) >= 0 else math.pi
        else:
            xr, yr, ang = -10.9, -10.0, math.pi / 2
        parts.append(self._poser(self.compacteur(), xr, yr, ang, k_terr))
        V = joindre(*parts)
        if dep < 0.999:
            V = V.copy(); V[:, 2] = self.hp + (V[:, 2] - self.hp) * dep
        return V

    def ouvriers(self, S, T):
        if S["amenagement"] > 0.5: return VIDE
        parts = []
        k = S["terrassement"]
        groupe = [((-10.0, -15.3), 0.4, "#FFB300"), ((-4.1, -15.6), 2.0, "#FF7A1A"), ((2.2, -16.4), 1.1, "#FF7A1A")]
        for (x, y), a, g in groupe:
            parts.append(place(self.personne(g, pas_=math.sin(T * 2 + a) * 0.3, bras=0.4 * math.sin(T * 3 + a)), x, y,
                               self.hauteur(x, y, k), a))
        u = (T * 0.9) % 24.0; xw = -6.0 + (u if u < 12 else 24 - u); yw = 5.7
        parts.append(place(self.personne("#FFB300", pas_=T * 6.0), xw, yw, self.hauteur(xw, yw, k), 0.0 if u < 12 else math.pi))
        if S["implantation"] > 0.85 and S["batiment"] < 0.05:
            b = self.bat
            for (x, y, a) in ((b[0] - 2.3, b[1] - 0.5, 0.3), (b[2] + 2.3, b[3] + 0.5, 3.4)):
                parts.append(place(self.personne("#FF7A1A", bras=0.8), x, y, self.hp, a))
        return joindre(*parts)

    def equipe(self, S, T):
        k = S["station"]
        if k <= 0.01 or S["batiment"] > 0.1: return VIDE, None
        s = rebond(k) if k < 1 else 1.0
        sx, sy = self.station_xy; z = self.hp
        b = self.bat; vise = math.atan2((b[1] + b[3]) / 2 - sy, (b[0] + b[2]) / 2 - sx)
        parts = [place(self.station(), sx, sy, z, vise, s)]
        parts.append(place(self.personne("#FF6A00", "#FFFFFF", bras=0.9), sx - 0.75 * math.cos(vise), sy - 0.75 * math.sin(vise),
                           z, vise, s))
        px, py = self.cible_prisme(S)
        parts.append(place(self.jalon(), px, py, self.hp, 0.0, s))
        parts.append(place(self.personne("#FFB300", "#F7F7F2", bras=-0.5), px + 0.42, py + 0.25, self.hp,
                           math.atan2(sy - py, sx - px), s))
        return joindre(*parts), (px, py)

    def points_piquets(self):
        b = self.bat; xs = [b[0], (b[0] + b[2]) / 2, b[2]]; ys = [b[1], (b[1] + b[3]) / 2, b[3]]
        coins = [(xs[0], ys[0]), (xs[2], ys[0]), (xs[2], ys[2]), (xs[0], ys[2])]
        autres = [(xs[1], ys[0]), (xs[2], ys[1]), (xs[1], ys[2]), (xs[0], ys[1]), (xs[1], ys[1])]
        return coins + autres

    K_PIQUETS = [0.06 + 0.085 * i for i in range(9)]

    def cible_prisme(self, S):
        pts = self.points_piquets(); k = S["implantation"]
        i = 0
        for j, kp in enumerate(self.K_PIQUETS):
            if k >= kp - 0.06: i = j
        x, y = pts[min(i, len(pts) - 1)]
        return (x + 0.35, y - 0.35)

    def implantation(self, S, T):
        k = S["implantation"]; fin = 1 - lisse(S["batiment"] * 12)
        if k <= 0.01 or fin <= 0.01: return VIDE
        parts = []; z = self.hp
        for (x, y), kp in zip(self.points_piquets(), self.K_PIQUETS):
            kk = clamp((k - kp) / 0.07)
            if kk <= 0: continue
            s = rebond(kk) * fin
            st = joindre(boite(-0.05, -0.05, -0.1, 0.05, 0.05, 0.55, "#C9A06A"), boite(-0.06, -0.06, 0.4, 0.06, 0.06, 0.62, "#FF4D1A"))
            parts.append(place(st, x, y, z, 0.3, np.array([1, 1, s])))
        kc = clamp((k - 0.80) / 0.12)
        if kc > 0:
            b = self.bat; o = 1.5
            for (cx, cy, sx, sy) in ((b[0], b[1], -1, -1), (b[2], b[1], 1, -1), (b[2], b[3], 1, 1), (b[0], b[3], -1, 1)):
                s = rebond(clamp(kc * 1.6)) * fin
                ch = []
                X0, Y0 = cx + sx * o, cy + sy * o
                for (px, py) in ((X0, Y0), (X0 - sx * 1.6, Y0), (X0, Y0 - sy * 1.6)):
                    ch.append(boite(px - 0.05, py - 0.05, -0.1, px + 0.05, py + 0.05, 0.95, "#B98A55"))
                ch.append(boite(min(X0, X0 - sx * 1.6) - 0.05, Y0 - 0.02, 0.72, max(X0, X0 - sx * 1.6) + 0.05, Y0 + 0.02, 0.9, "#E3C189"))
                ch.append(boite(X0 - 0.02, min(Y0, Y0 - sy * 1.6) - 0.05, 0.72, X0 + 0.02, max(Y0, Y0 - sy * 1.6) + 0.05, 0.9, "#E3C189"))
                parts.append(place(joindre(*ch), 0, 0, z, 0.0, np.array([1, 1, s])))
        kd = clamp((k - 0.9) / 0.1)
        if kd > 0:
            b = self.bat; o = 1.5; zc = z + 0.86
            lignes = [((b[0] - o + 0.2, b[1], zc), (b[2] + o - 0.2, b[1], zc)), ((b[0] - o + 0.2, b[3], zc), (b[2] + o - 0.2, b[3], zc)),
                      ((b[0], b[1] - o + 0.2, zc), (b[0], b[3] + o - 0.2, zc)), ((b[2], b[1] - o + 0.2, zc), (b[2], b[3] + o - 0.2, zc))]
            for a, c in lignes:
                a = np.array(a); c = np.array(c); e = a + (c - a) * lisse(kd) * fin
                parts.append(poutre(a, e, 0.035, "#FFE14D", EMISSIF))
        return joindre(*parts)

    def batiment(self, S, T):
        k = S["batiment"]
        if k <= 0.001: return VIDE
        b = self.bat; x0, y0, x1, y1 = b; z = self.hp; parts = []
        def ph(a, c): return lisse(clamp((k - a) / (c - a)))
        k0 = ph(0.0, 0.12)
        parts.append(boite(x0 - 0.2, y0 - 0.2, z - 0.25, x1 + 0.2, y1 + 0.2, z - 0.25 + 0.7 * k0, "#B8B2A7", dessus="#C9C4BA"))
        zp = z + 0.45
        fini = ph(0.86, 0.98)
        mur = lin("#9F9D98") * (1 - fini) + lin("#F4F0E8") * fini
        cols = [(x, y) for x in (x0, (x0 + x1) / 2, x1) for y in (y0, (y0 + y1) / 2, y1)]
        for et in range(2):
            ze = zp + et * 3.3
            kpo = ph(0.12 + et * 0.38, 0.22 + et * 0.38); kmu = ph(0.17 + et * 0.38, 0.40 + et * 0.38)
            for (x, y) in cols:
                if kpo > 0: parts.append(boite(x - 0.18, y - 0.18, ze, x + 0.18, y + 0.18, ze + 3.0 * kpo, "#CFCBC3"))
            if kmu > 0:
                h = 3.0 * kmu; e = 0.12
                for (ax, ay, bx, by) in ((x0, y0, x1, y0 + e), (x0, y1 - e, x1, y1), (x0, y0, x0 + e, y1), (x1 - e, y0, x1, y1)):
                    parts.append(boite(ax, ay, ze, bx, by, ze + h, mur))
            kd = ph(0.40 + et * 0.38, 0.48 + et * 0.38)
            if kd > 0:
                deb = 0.6 if et == 0 else 0.25
                parts.append(boite(x0 - 0.25, y0 - deb * kd, ze + 3.0, x1 + 0.25, y1 + 0.25, ze + 3.0 + 0.3 * kd, "#E9E6DF",
                                   dessus="#D6D2CA"))
        kt = ph(0.80, 0.90)
        if kt > 0:
            zt = zp + 6.6
            for (ax, ay, bx, by) in ((x0 - 0.25, y0 - 0.25, x1 + 0.25, y0), (x0 - 0.25, y1, x1 + 0.25, y1 + 0.25),
                                     (x0 - 0.25, y0, x0, y1), (x1, y0, x1 + 0.25, y1)):
                parts.append(boite(ax, ay, zt, bx, by, zt + 0.7 * kt, mur))
            if kt > 0.5:
                parts.append(boite(x0 - 0.26, y0 - 0.26, zt + 0.32, x1 + 0.26, y0 - 0.2, zt + 0.5, "#F5C400", METAL))
        if fini > 0:
            s = rebond(fini); fy = y0 - 0.02
            for et in range(2):
                ze = zp + et * 3.3
                for i, xw in enumerate(np.linspace(x0 + 1.6, x1 - 1.6, 4)):
                    if et == 0 and i == 1:
                        parts.append(boite(xw - 0.55, fy - 0.08 * s, ze, xw + 0.55, fy, ze + 2.3 * s, "#5A3A26"))
                        continue
                    parts.append(boite(xw - 0.75, fy - 0.08 * s, ze + 0.9, xw + 0.75, fy, ze + 0.9 + 1.5 * s, "#F7F7F4"))
                    parts.append(boite(xw - 0.63, fy - 0.12 * s, ze + 1.0, xw + 0.63, fy - 0.04, ze + 1.0 + 1.3 * s, "#2C4A66", VITRE))
                for xw in (x0, x1):
                    sgn = -1 if xw == x0 else 1
                    for yw in np.linspace(y0 + 2.2, y1 - 2.2, 2):
                        parts.append(boite(xw + sgn * 0.0, yw - 0.6, ze + 1.0, xw + sgn * 0.1 * s, yw + 0.6, ze + 1.0 + 1.3 * s, "#2C4A66", VITRE))
                for xw in np.linspace(x0 + 2.0, x1 - 2.0, 3):
                    parts.append(boite(xw - 0.6, y1, ze + 1.0, xw + 0.6, y1 + 0.1 * s, ze + 1.0 + 1.3 * s, "#2C4A66", VITRE))
            # garde-corps du balcon, citerne et panneaux solaires sur le toit
            zb = zp + 3.3
            parts.append(boite(x0 - 0.2, y0 - 0.62, zb + 0.3, x1 + 0.2, y0 - 0.56, zb + 0.3 + 1.0 * s, "#3B4450", METAL))
            zt = zp + 6.9
            parts.append(place(joindre(cylindre(0.6, 0, 1.3, "#1C1D20", 10)), x1 - 1.6, y1 - 1.6, zt, 0, np.array([s, s, s])))
            for i in range(3):
                px = x0 + 1.5 + i * 1.3
                parts.append(rot(boite(px, y1 - 3.2, zt + 0.3, px + 1.15, y1 - 1.4, zt + 0.36, "#24345A", VITRE), "x", 0.0))
            # rampe d'accès à la porte (rampe vers la porte)
            xd = np.linspace(x0 + 1.6, x1 - 1.6, 4)[1]
            parts.append(boite(xd - 0.9, y0 - 3.6 * s, z - 0.05, xd + 0.9, y0 - 0.2, z + 0.12, "#CFC9BF"))
            parts.append(boite(xd - 1.1, y0 - 1.4, z, xd + 1.1, y0 - 0.2, zp, "#CFC9BF"))
        return joindre(*parts)

    def amenagement(self, S, T):
        k = S["amenagement"]
        if k <= 0.01: return VIDE
        rng = np.random.default_rng(77); parts = []
        def pop(i): return rebond(clamp(k * 1.4 - i * 0.05))
        for i, (x, y) in enumerate(((-10.9, -9.9), (9.6, -10.0), (-10.9, 5.2), (9.6, 5.4))):
            s = pop(i)
            if s > 0: parts.append(place(self._palmier_local(rng, i), x, y, self.hp, 0, s))
        for i, x in enumerate(np.arange(-10.5, 9.0, 1.6)):
            s = pop(4 + i * 0.2)
            if s > 0: parts.append(place(sphere(0.6, "#3F8A2E", 1, FEUILLE, 0.75, 0.1, rng), x, -10.9, self.hp + 0.35, 0, s))
        y = -20.35; x = -16.0
        while x < 16.0 - 0.01:
            xb = min(x + 2.0, 16.0)
            if 10.8 < (x + xb) / 2 < 14.8: x = xb; continue
            za, zb = self._z(x, y), self._z(xb, y); s = lisse(clamp(k * 1.3))
            parts.append(boite(x, y - 0.12, min(za, zb) - 0.3, xb, y + 0.12, max(za, zb) + 1.8 * s, "#F3EEE3", dessus="#D6CFC2"))
            x = xb
        s = pop(6)
        if s > 0:
            parts.append(place(self._voiture_locale("#EDEFF2"), 9.0, -5.2, self.hp, math.pi / 2, s))
        return joindre(*parts)

    def _palmier_local(self, rng, i):
        if not hasattr(self, "_palmiers_loc"): self._palmiers_loc = {}
        if i not in self._palmiers_loc:
            self._palmiers_loc[i] = self._palmier(0.0, 0.0, np.random.default_rng(90 + i), z=0.0, sol=False)
        return self._palmiers_loc[i]

    def hologramme(self, S, T):
        """Volume du futur bâtiment (fil) : faces translucides et arêtes lumineuses, qui montent avec un balayage."""
        k = S["fil"]
        if k <= 0.01: return VIDE
        b = self.bat; z = self.hp + 0.05; Hb = 7.3 * lisse(clamp(k * 1.2))
        x0, y0, x1, y1 = b; c = lin("#6FE3FF")
        faces = boite(x0, y0, z, x1, y1, z + Hb, c * 0.9, HOLO)
        dalle = boite(x0, y0 - 0.6, z + 3.4, x1, y1, z + 3.7, c * 0.9, HOLO) if Hb > 3.7 else VIDE
        aretes = []
        for (ax, ay) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
            aretes.append(poutre((ax, ay, z), (ax, ay, z + Hb), 0.07, "#DFFBFF", EMISSIF))
        for zz in (z, z + Hb) + ((z + 3.55,) if Hb > 3.7 else ()):
            pts = [(x0, y0, zz), (x1, y0, zz), (x1, y1, zz), (x0, y1, zz)]
            for i in range(4): aretes.append(poutre(pts[i], pts[(i + 1) % 4], 0.07, "#DFFBFF", EMISSIF))
        return joindre(faces, dalle, *aretes)

    def taxis(self, T):
        parts = []
        for i, (x0, v, voie) in enumerate(((-60.0, 8.5, -1), (35.0, 9.5, 1), (-140.0, 7.8, 1), (110.0, 8.8, -1))):
            x = ((x0 + v * T * voie + 160) % 320) - 160
            y = self.rue_y + 1.75 * (-voie)
            parts.append(place(self._voiture_locale("#F5C800"), x, y, self._z(x, y), 0.0 if voie > 0 else math.pi))
        return joindre(*parts)

    def dynamiques(self, S, T):
        eq, prisme = self.equipe(S, T); self.prisme = prisme
        return joindre(self.installation(1 - lisse(clamp(S["amenagement"] * 1.5)), S["terrassement"]), self.engins(S, T),
                       self.ouvriers(S, T), eq, self.implantation(S, T), self.batiment(S, T), self.amenagement(S, T),
                       self.taxis(T))

    # ---------- décalques : sol du chantier (couleur) et réalité augmentée (émissif)
    SITE_RECT = (-24.0, -26.0, 24.0, 22.0)

    def decal_site(self, S, fond):
        """Couleur du sol du chantier : latérite terrassée, rampe en gravier, marquages, pelouse finale."""
        x0, y0, x1, y1 = self.SITE_RECT; px = 0.025; w = int((x1 - x0) / px)
        s = skia.Surface(w, w); c = s.getCanvas(); c.clear(skia.Color(0, 0, 0, 0))
        c.scale(1 / px, 1 / px); c.translate(-x0, -y0)
        kt = S["terrassement"]; ka = S["amenagement"]
        # sol de l'installation de chantier (piste, stockage) : présent dès le début
        c.drawRoundRect(skia.Rect.MakeLTRB(-15.4, -19.9, 9.0, -15.2), 1.2, 1.2, pinceau("#B97B4B", 0.9, flou=0.35))
        rng0 = np.random.default_rng(5)
        for _ in range(1800):
            gx, gy = rng0.uniform(-15.2, 8.8), rng0.uniform(-19.8, -15.3)
            c.drawCircle(gx, gy, rng0.uniform(0.02, 0.07), pinceau(["#9F9585", "#D2C3AE", "#A35A30"][rng0.integers(3)], 0.6))
        # emprise terrassée : plateforme, talus, rampe
        if kt > 0:
            a = lisse(clamp(kt * 1.6))
            for (rx0, ry0, rx1, ry1) in self.plateformes:
                c.drawRoundRect(skia.Rect.MakeLTRB(rx0 - 3.2, ry0 - 3.4, rx1 + 1.4, ry1 + 1.6), 2.0, 2.0, pinceau("#C06A36", a, flou=0.6))
                c.drawRect(skia.Rect.MakeLTRB(rx0, ry0, rx1, ry1), pinceau("#CC7A45", a))
            (ax, ay), (bx, by), l = self.rampe
            c.drawRect(skia.Rect.MakeLTRB(ax - l / 2 - 0.8, ay - 0.4, ax + l / 2 + 0.8, by), pinceau("#C06A36", a, flou=0.4))
            c.drawRect(skia.Rect.MakeLTRB(ax - l / 2, ay, ax + l / 2, by), pinceau("#BFB2A0", a))
            rng = np.random.default_rng(12)
            for _ in range(2600):
                gx, gy = rng.uniform(ax - l / 2, ax + l / 2), rng.uniform(ay, by)
                c.drawCircle(gx, gy, rng.uniform(0.015, 0.05), pinceau(["#8F8579", "#D8CEC0", "#A89C8C"][rng.integers(3)], 0.7 * a))
            for o in (-0.75, 0.75):                                     # traces de roues dans le gravier
                c.drawLine(ax + o, ay, ax + o, by, pinceau("#8E8172", 0.35 * a, trait=0.32, flou=0.12))
            # traces d'engins et passes du compacteur
            for yy in np.arange(-11.0, -7.4, 1.05):
                c.drawLine(-11.5, yy, 10.5, yy, pinceau("#B86533", 0.35 * a, trait=0.9, flou=0.15))
            for (pts, la) in ((((6.5, -8.8), (7.0, -2.8), (9.6, -1.4), (12.75, -3.6)), 0.5), (((-9.6, 3.6), (-8.0, 0.0), (-2.0, -1.4), (9.6, -1.4)), 0.6)):
                p = skia.Path(); p.moveTo(*pts[0])
                for q in pts[1:]: p.lineTo(*q)
                for o in (-0.9, 0.9):
                    c.save(); c.translate(o * 0.7, o * 0.3); c.drawPath(p, pinceau("#9C5128", 0.4 * a, trait=0.45, flou=0.1)); c.restore()
            for _ in range(1600):
                gx, gy = rng.uniform(-11.8, 10.8), rng.uniform(-11.4, 6.4)
                c.drawCircle(gx, gy, rng.uniform(0.02, 0.07), pinceau(["#A8582C", "#E09A6A", "#8E4824"][rng.integers(3)], 0.55 * a))
            for _ in range(14):
                x0_, y0_ = rng.uniform(-11, 9), rng.uniform(-10.5, 5.5); ang = rng.uniform(0, math.pi); L = rng.uniform(4, 9)
                p = skia.Path(); p.moveTo(x0_, y0_)
                p.quadTo(x0_ + math.cos(ang) * L * 0.5 + rng.uniform(-1, 1), y0_ + math.sin(ang) * L * 0.5 + rng.uniform(-1, 1),
                         x0_ + math.cos(ang) * L, y0_ + math.sin(ang) * L)
                for o in (-0.85, 0.85):
                    c.save(); c.translate(-math.sin(ang) * o, math.cos(ang) * o)
                    c.drawPath(p, pinceau("#A0532A", 0.28 * a, trait=0.38, flou=0.06)); c.restore()
        # marquage au sol de l'implantation et des fondations
        ki = S["implantation"]; kb = S["batiment"]
        if ki > 0.05 and kb < 0.2:
            al = clamp((ki - 0.05) / 0.2) * (1 - clamp(kb * 5))
            b = self.bat
            c.drawRect(skia.Rect.MakeLTRB(*b), pinceau("#FFFFFF", 0.85 * al, trait=0.09, rond=False))
            for x in (b[0], (b[0] + b[2]) / 2, b[2]):
                for y in (b[1], (b[1] + b[3]) / 2, b[3]):
                    c.drawRect(skia.Rect.MakeXYWH(x - 0.6, y - 0.6, 1.2, 1.2), pinceau("#FFFFFF", 0.8 * al, trait=0.07, rond=False))
                    c.drawLine(x - 0.3, y, x + 0.3, y, pinceau("#FF5A1F", al, trait=0.08))
                    c.drawLine(x, y - 0.3, x, y + 0.3, pinceau("#FF5A1F", al, trait=0.08))
        # aménagement final : pelouse, allée pavée, massifs
        if ka > 0:
            a = lisse(clamp(ka * 1.3)); b = self.bat
            c.drawRect(skia.Rect.MakeLTRB(-12.0, -11.5, 11.0, 6.5), pinceau("#5FA83A", a))
            for _ in range(90):
                rng2 = np.random.default_rng(_)
                gx, gy = rng2.uniform(-12, 11), rng2.uniform(-11.5, 6.5)
                c.drawCircle(gx, gy, rng2.uniform(0.3, 1.0), pinceau("#7BBE4C", 0.4 * a, flou=0.2))
            (ax, ay), (bx, by), l = self.rampe
            c.drawRect(skia.Rect.MakeLTRB(ax - l / 2, ay, ax + l / 2, by), pinceau("#CBC4B8", a))
            c.drawRect(skia.Rect.MakeLTRB(7.4, -8.6, 14.5, -2.5), pinceau("#CBC4B8", a))
            for yy in np.arange(ay, by, 0.6):
                c.drawLine(ax - l / 2, yy, ax + l / 2, yy, pinceau("#A79E90", 0.5 * a, trait=0.03))
            xd = np.linspace(b[0] + 1.6, b[2] - 1.6, 4)[1]
            c.drawRect(skia.Rect.MakeLTRB(xd - 0.9, -11.5, xd + 0.9, b[1] - 3.6), pinceau("#CBC4B8", a))
            c.drawRect(skia.Rect.MakeLTRB(b[0] - 0.8, b[1] - 0.8, b[2] + 0.8, b[3] + 0.8), pinceau("#B8B0A2", a))
            for (fx, fy) in ((-9.6, -9.0), (-9.8, 2.0), (8.6, 1.5)):
                c.drawCircle(fx, fy, 1.2, pinceau("#3E7A2A", a))
                c.drawCircle(fx + 0.4, fy + 0.2, 0.35, pinceau("#E8536B", a)); c.drawCircle(fx - 0.4, fy - 0.3, 0.3, pinceau("#F5C400", a))
        img = s.makeImageSnapshot()
        out = skia.Surface(w, w); co = out.getCanvas(); co.drawImage(fond, 0, 0); co.drawImage(img, 0, 0)
        return out.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType)

    def decal_ar(self, S, T, A=None):
        """Lumière augmentée sur le sol : plan du bâtiment, flèches de pente, chevrons de rampe, emprise.
        A : opacité de chaque couche (fondu de sortie)."""
        A = A or {}
        x0, y0, x1, y1 = self.SITE_RECT; px = 0.05; w = int((x1 - x0) / px)
        s = skia.Surface(w, w); c = s.getCanvas(); c.clear(skia.Color(0, 0, 0, 0))
        c.scale(1 / px, 1 / px); c.translate(-x0, -y0)
        b = self.bat; cyan = "#4FE3FF"; jaune = "#FFD21F"
        kp = S["plan_sol"]; ap = A.get("plan_sol", 1.0)
        if kp > 0 and ap > 0.01:
            x0_, y0_, x1_, y1_ = b
            seg = [((x0_, y0_), (x1_, y0_)), ((x1_, y0_), (x1_, y1_)), ((x1_, y1_), (x0_, y1_)), ((x0_, y1_), (x0_, y0_)),
                   ((x0_ + 5.0, y0_), (x0_ + 5.0, y1_)), ((x0_, y0_ + 4.5), (x0_ + 5.0, y0_ + 4.5)),
                   ((x0_ + 5.0, y0_ + 6.0), (x1_, y0_ + 6.0)), ((x0_ + 8.5, y0_ + 6.0), (x0_ + 8.5, y1_)),
                   ((x0_ + 1.0, y0_ - 2.0), (x1_ - 1.0, y0_ - 2.0))]
            L = [math.dist(a, q) for a, q in seg]; tot = sum(L); acc = 0
            for (a, q), l in zip(seg, L):
                f = clamp((kp * tot - acc) / l); acc += l
                if f <= 0: break
                e = (a[0] + (q[0] - a[0]) * f, a[1] + (q[1] - a[1]) * f)
                c.drawLine(*a, *e, pinceau(cyan, 0.15 * ap, trait=0.26, flou=0.14)); c.drawLine(*a, *e, pinceau("#BDF6FF", 0.9 * ap, trait=0.07))
            ka = clamp((kp - 0.55) / 0.3)
            if ka > 0:
                for x in (b[0], (b[0] + b[2]) / 2, b[2]):
                    c.drawLine(x, b[1] - 2.6, x, b[1] - 2.6 + (b[3] - b[1] + 5.2) * ka, pinceau(cyan, 0.75 * ap, trait=0.05, tirets=[0.8, 0.4]))
                for y in (b[1], (b[1] + b[3]) / 2, b[3]):
                    c.drawLine(b[0] - 2.6, y, b[0] - 2.6 + (b[2] - b[0] + 5.2) * ka, y, pinceau(cyan, 0.75 * ap, trait=0.05, tirets=[0.8, 0.4]))
        kpe = S["pente"]; ape = A.get("pente", 1.0)
        if kpe > 0 and ape > 0.01:
            for i, (fx, fy) in enumerate(((-6.0, 17.6), (2.5, 17.6), (-13.9, 17.0), (10.5, 17.4), (-14.0, 3.0))):
                k = clamp(kpe * 1.6 - i * 0.12)
                if k <= 0: continue
                L = 5.0 * sortie_douce(k); tip = (fx, fy - L)
                c.drawLine(fx, fy, *tip, pinceau(jaune, 0.35 * ape, trait=0.42, flou=0.22)); c.drawLine(fx, fy, *tip, pinceau("#FFF6C8", ape, trait=0.13))
                c.drawPath(trace([(tip[0] - 0.55, tip[1] + 0.8), tip, (tip[0] + 0.55, tip[1] + 0.8)]), pinceau("#FFF6C8", ape, trait=0.15))
        kr = S["rampe"]; ar = A.get("rampe", 1.0)
        if kr > 0 and ar > 0.01:
            (ax, ay), (bx, by), l = self.rampe
            n = 9
            for i in range(n):
                k = clamp(kr * 1.5 - i / n * 0.5)
                if k <= 0: continue
                yy = ay + 1.2 + i * (by - ay - 2.4) / (n - 1)
                c.drawPath(trace([(ax - l / 2 + 0.5, yy - 0.7), (ax, yy + 0.2), (ax + l / 2 - 0.5, yy - 0.7)]),
                           pinceau(jaune, 0.85 * k * ar, trait=0.2))
            c.drawRect(skia.Rect.MakeLTRB(ax - l / 2, ay, ax + l / 2, by), pinceau(jaune, 0.6 * clamp(kr * 2) * ar, trait=0.1))
        ki = S["implantation"]; kb = S["batiment"]
        if ki > 0.05 and kb < 0.1:
            a = clamp((ki - 0.05) / 0.2) * (1 - clamp(kb * 10)) * 0.8 * A.get("implantation", 1.0)
            c.drawRect(skia.Rect.MakeLTRB(*b), pinceau(jaune, 0.22 * a, trait=0.24, flou=0.16))
            c.drawRect(skia.Rect.MakeLTRB(*b), pinceau("#FFF3B0", 0.8 * a, trait=0.05))
        return s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType)
