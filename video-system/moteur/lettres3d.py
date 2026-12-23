"""Lettres géantes debout sur un terrain nu (style drone3d, "site": {"lettres": true}).

Un mot en relief se dresse sur la parcelle ; son ombre peut dire un autre mot ("ombre") : c'est alors ce second mot, invisible,
qui arrête le soleil. Un livre géant s'ouvre et des lettres en sortent. Le tout est décrit par la scène :
  "lettres": [{"mot": "TERRAIN", "ombre": "PIÈGE", "pos": [0, -13], "hauteur": 9, "etire": 1.35, "couleur": "#FFFFFF",
               "leve": {"debut": 0.2, "duree": 0.7}, "tombe": {...}, "fin": 9}],
  "soleil":  {"azimut": 252, "hauteur": 32, "vers": {"hauteur": 86, "debut": "@voir", "duree": 1.6}},
  "releve":  {"debut": "@voir", "duree": 1.4}       le contour de l'ombre se trace en jaune sur le sol, une borne à chaque angle
  "livre":   {"debut": 0.3, "duree": 1.2, ...}      le livre foncier s'ouvre
Les instants (« @mot ») sont résolus par geant.py, qui passe ici un état déjà calculé."""
import math
import numpy as np
import skia

import lettres as L
from site3d import Site3D, pinceau, clamp, lisse, rebond, trace
from maillage import (VIDE, EMISSIF, MAT, lin, nuance, joindre, place, boite, cylindre, quads, tris, rot, sphere)

BLANC, OCRE = "#FFFFFF", "#D9A066"


class SiteLettres(Site3D):
    """Le quartier de Site3D, avec une parcelle nue et bornée à la place du chantier."""

    def __init__(self, cfg=None, graine=7):
        super().__init__(cfg, graine)
        self.etat = {}                                     # posé par geant.py à chaque image
        self._mots = {}

    def _parcelles(self):
        super()._parcelles()                               # premier plan dégagé : ni maison ni mur entre la caméra et les lettres
        devant = lambda p: p[1] < -28 and p[3] > -80 and p[0] < 34 and p[2] > -34
        self.voisins = [p for p in self.voisins if not devant(p)]
        self.maisons = [m for m in self.maisons if not devant(m["p"])]

    def _poteau(self, x, y): return VIDE if abs(x) < 30 else super()._poteau(x, y)

    def _palmier(self, x, y, rng, z=None, sol=True):
        V = super()._palmier(x, y, rng, z, sol)
        if z is None and abs(x) < 27 and -36 < y < -20:    # aucun palmier devant le mot
            self.arbres_sol.pop(); return VIDE
        return V

    # ---------- maillages des mots (gardés en mémoire)
    def mot3d(self, texte, hauteur, etire, face, flanc, prof, wdth=75.0):
        cle = (texte, hauteur, etire, face, flanc, prof, wdth)
        if cle not in self._mots:
            m = L.mot(texte, wdth, 0.05)
            self._mots[cle] = (L.maillage(m, hauteur, prof, face, flanc, MAT, etire), m.larg * hauteur)
        return self._mots[cle]

    def poser(self, V, x, y, k, haut, dz=0.0, ang=0.0, pli=False):
        """Le mot sort du sol (k de 0 à 1) : la partie enterrée est cachée par le terrain. `pli` : le mot, couché sur la page du
        livre, se relève autour de sa base, comme dans un livre animé."""
        if pli:
            a = math.pi / 2 * (1 - k); return place(rot(V, "x", -a if a > 1e-3 else 0.0), x, y, self.hauteur(x, y, 0.0) + 1.62, ang)
        z = min(self.hauteur(x + dx, y, 0.0) for dx in (-14.0, 0.0, 14.0)) - 0.25
        return place(V, x, y, z - (1 - k) * (haut + 0.6) + dz, ang)

    def lettres_instant(self):
        """(maillages visibles, maillages qui ne font que de l'ombre)."""
        vus, ombres = [], []
        for e in self.etat.get("lettres", []):
            k = e["k"]
            if k <= 0.001: continue
            H, et, prof = e.get("hauteur", 9.0), e.get("etire", 1.35), e.get("prof", 2.2)
            x, y = e.get("pos", (0.0, -13.0)); w = e.get("wdth", 75.0)
            V, _ = self.mot3d(e["mot"], H, et, e.get("couleur", BLANC), e.get("flanc", "#DCE3F2"), prof, w)
            vus.append(self.poser(V, x, y, k, H * et, e.get("dz", 0.0), math.radians(e.get("angle", 0.0)), e.get("pli", False)))
            if e.get("ombre"):
                O, lo = self.mot3d(e["ombre"], H, et, BLANC, BLANC, 0.12, w)
                O = O.copy(); O[:, 0] *= e.get("ombre_larg", 1.0)
                ombres.append(self.poser(O, x, y + prof + 0.25, k, H * et))
            else:
                ombres.append(vus[-1])
        return vus, ombres

    # ---------- objets de l'instant
    def bornes(self):
        """Les quatre bornes de la parcelle : prisme blanc, tête rouge."""
        if not hasattr(self, "_bornes"):
            x0, y0, x1, y1 = self.parcelle; P = []
            for x, y in ((x0 + 0.5, y0 + 0.6), (x1 - 0.5, y0 + 0.6), (x1 - 0.5, y1 - 0.6), (x0 + 0.5, y1 - 0.6)):
                z = self.hauteur(x, y, 0.0)
                P.append(place(joindre(boite(-0.32, -0.32, -0.6, 0.32, 0.32, 1.25, "#F5F3EC"),
                                       boite(-0.34, -0.34, 1.25, 0.34, 0.34, 1.75, "#E5484D", dessus="#EF6A6E")), x, y, z))
            self._bornes = joindre(*P)
        return self._bornes

    def passants(self, T):
        """Quelques personnes au pied des lettres : elles donnent l'échelle."""
        P = []
        for i, (x, y, v, g) in enumerate(((-9.5, -17.6, 0.5, "#2B5FD9"), (6.5, -18.2, -0.45, "#F2B705"), (12.6, -16.4, 0.0, "#E5484D"))):
            if self.etat.get("sans_passants"): break
            xx = x + v * ((T * 0.9) % 14.0)
            P.append(place(self.personne(g, "#33241A", pas_=T * 5.5 if v else 0.0), xx, y, self.hauteur(xx, y, 0.0), 0.0 if v >= 0 else math.pi))
        return joindre(*P)

    def maison(self):
        """La maison du projet, au fond de la parcelle : elle s'élève (k de 0 à 1) avec son jardin."""
        k = (self.etat.get("maison") or {}).get("k", 0.0)
        if k <= 0.001: return VIDE
        if not hasattr(self, "_villa"):
            rng = np.random.default_rng(3); c = (0.0, 7.5)
            V = self._maison(dict(p=(-16, -20, 16, 20), c=c, l=(15.0, 9.5), et=2, toit="4pans", mur="#F7D488", tc="#C8452F", cl="#FFFFFF", face=-1), rng)
            z = self.hauteur(*c, 0.0) - 1.4
            jardin = [place(self._palmier_local(rng, i), x, y, self.hauteur(x, y, 0.0)) for i, (x, y) in enumerate(((-12.2, 3.0), (12.2, 3.4)))]
            self._villa = (V, joindre(*jardin), z)
        V, J, z = self._villa; s = rebond(k); V, J = V.copy(), J.copy()
        V[:, 2] = z + (V[:, 2] - z) * s; J[:, 2] -= (1 - s) * 12
        return joindre(V, J)

    PENTE = 0.187                                          # pente moyenne de la parcelle (tangente)

    def livre(self):
        """Le livre foncier, posé à plat sur la pente : la couverture tourne (o de 0 à 1) autour de la reliure, à gauche des pages."""
        e = self.etat.get("livre")
        if not e: return VIDE
        o = e["o"]; l, h, ep = e.get("largeur", 11.5), e.get("longueur", 15.0), 1.0; cx, cy = e.get("pos", (0.0, -3.0))
        cuir, papier, tr, ligne = "#13286B", "#FFFDF4", "#E4D8BA", "#C9CFDD"
        lignes = lambda x0, x1, z: joindre(*[boite(x0, y, z, x1 if i % 4 else (x0 + x1) / 2, y + 0.16, z + 0.02, ligne) for i, y in enumerate(np.arange(-h / 2 + 1.4, h / 2 - 1.2, 0.95))])
        D = joindre(boite(0, -h / 2 - 0.3, 0, l + 0.35, h / 2 + 0.3, 0.3, cuir), boite(0, -h / 2, 0.3, l, h / 2, 0.3 + ep, tr, dessus=papier),
                    lignes(1.0, l - 1.0, 0.3 + ep))
        # la moitié gauche, dessinée ouverte (à plat), puis refermée de 180° (1 − o) autour de la reliure
        G = joindre(boite(-l - 0.35, -h / 2 - 0.3, 0, 0, h / 2 + 0.3, 0.3, cuir), boite(-l, -h / 2, 0.3, 0, h / 2, 0.3 + ep, tr, dessus=papier),
                    lignes(-l + 1.0, -1.0, 0.3 + ep))
        G = rot(G, "y", math.pi * (1 - o), (0, 0, 0.3 + ep + 0.02))
        x_reliure = -l / 2 * (1 - o)                       # fermé, le livre est centré ; ouvert, c'est sa reliure
        V = place(joindre(D, G), x_reliure, 0, 0)
        return place(rot(V, "x", math.atan(self.PENTE)), cx, cy, self.hauteur(cx, cy, 0.0) + 0.25)

    def dynamiques(self, S, T):
        return joindre(self.bornes(), self.passants(T), self.livre(), self.maison(), self.taxis(T))

    def hologramme(self, S, T): return VIDE

    # ---------- sol : terrain nu, limite de propriété ; relevé en lumière
    def decal_site(self, S, fond):
        x0, y0, x1, y1 = self.SITE_RECT; px = 0.025; w = int((x1 - x0) / px)
        s = skia.Surface(w, w); c = s.getCanvas(); c.drawImage(fond, 0, 0); c.scale(1 / px, 1 / px); c.translate(-x0, -y0)
        X0, Y0, X1, Y1 = self.parcelle; rng = np.random.default_rng(21)
        c.drawRect(skia.Rect.MakeLTRB(X0 + 0.5, Y0 + 0.6, X1 - 0.5, Y1 - 0.6), pinceau(OCRE, 1.0, flou=0.25))
        for _ in range(420):
            x, y = rng.uniform(X0 + 1, X1 - 1), rng.uniform(Y0 + 1, Y1 - 1)
            c.drawCircle(x, y, rng.uniform(0.4, 2.2), pinceau(["#E3B07A", "#CE9358", "#DDA96F"][rng.integers(3)], 0.35, flou=0.5))
        for _ in range(2600):
            x, y = rng.uniform(X0 + 0.6, X1 - 0.6), rng.uniform(Y0 + 0.7, Y1 - 0.7)
            c.drawCircle(x, y, rng.uniform(0.02, 0.08), pinceau(["#B97B45", "#F0C795", "#A86A3A"][rng.integers(3)], 0.6))
        c.drawRect(skia.Rect.MakeLTRB(X0 + 0.5, Y0 + 0.6, X1 - 0.5, Y1 - 0.6), pinceau("#FFFFFF", 0.95, trait=0.2, rond=False))
        return s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType)

    def contours_ombre(self, e):
        """Contours, au sol, de l'ombre d'un mot : chaque point descend le long du rayon de soleil jusqu'au terrain."""
        H, et, prof = e.get("hauteur", 9.0), e.get("etire", 1.35), e.get("prof", 2.2); x0, y0 = e.get("pos", (0.0, -13.0)); y0 += prof + 0.25
        m = L.mot(e["ombre"], e.get("wdth", 75.0), 0.05); zb = min(self.hauteur(x0 + dx, y0, 0.0) for dx in (-14.0, 0.0, 14.0)) - 0.25
        d = np.array(self.lumiere_instant()["sun_dir"]); R = []
        for _, p, lx, _ in m.lettres:
            for c in L.points(p, 6):
                Q = []
                for px, py in np.concatenate([c, c[:1]]):
                    x, z = x0 + (px + lx - m.larg / 2) * H * e.get("ombre_larg", 1.0), zb - py * H * et; gx, gy, sol = x, y0, zb
                    for _ in range(6):
                        t = max(0.0, (z - sol) / d[2]); gx, gy = x - d[0] * t, y0 - d[1] * t; sol = self.hauteur(gx, gy, 0.0)
                    Q.append((gx, gy))
                R.append(np.array(Q))
        return R

    def decal_ar(self, S, T, A=None):
        """Relevé : le contour de l'ombre se trace en jaune sur le sol."""
        x0, y0, x1, y1 = self.SITE_RECT; px = 0.04; w = int((x1 - x0) / px); s = skia.Surface(w, w); c = s.getCanvas(); c.clear(skia.Color(0, 0, 0, 0))
        r = self.etat.get("releve"); k = r["k"] if r else 0.0
        e = next((v for v in self.etat.get("lettres", []) if v.get("ombre")), None)
        if k > 0 and e:
            c.scale(1 / px, 1 / px); c.translate(-x0, -y0)
            for q in self.contours_ombre(e):
                l = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; n = max(2, int(np.searchsorted(l, l[-1] * lisse(k))) + 1)
                for ep, col, a, fl in ((0.62, "#FFC400", 0.35, 0.22), (0.24, "#FFE27A", 1.0, None)): c.drawPath(trace([tuple(v) for v in q[:n]]), pinceau(col, a, trait=ep, flou=fl))
        return s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType)

    def lumiere_instant(self):
        """Direction du soleil de l'instant (azimut et hauteur en degrés)."""
        s = self.etat.get("soleil")
        if not s: return {}
        az, el = math.radians(s["azimut"]), math.radians(s["hauteur"])
        return dict(sun_dir=(math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
