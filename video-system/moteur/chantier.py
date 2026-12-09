"""Chantier en pente : implantation d'un bâtiment dans la ville isométrique (vidéo 003).

Un îlot devient un terrain naturel en pente : latérite ombrée, courbes de niveau, coupe du sol en façade. Le storyboard
anime des « couches » de 0 à 1, conservées d'une scène à l'autre :
  relief        le terrain se soulève et prend sa pente (idée n°28 réinterprétée)
  fil           le futur bâtiment en fil de fer (idée n°432, maquette)
  tas           terrassements : tas de terre et pelleteuse (idée n°410, chantier en accéléré)
  plan_sol      le plan (axes A-B-C / 1-2-3, mur courbe, rampe) se dessine sur le sol (effets n°3124-3126, blueprint)
  station       station totale sur trépied et opérateur
  implantation  emprise tracée (effets n°5281/5321, tracé progressif), piquets posés un à un sous la visée laser,
                chaises d'implantation et cordeaux
  pente         flèche de pente qui descend le terrain
  batiment      fouille, plateforme, murs qui montent, fenêtres, toit et rampe (idée n°409, le plan devient bâtiment)
  scan          relevé topographique par drone : une ligne de balayage descend la pente et allume les courbes de niveau

Monde  : "monde": {"style": "iso", "chantier": {"bloc": [3, 5], "denivele": 130, "emprise": [u0, v0, u1, v1]}}
Scène  : "chantier": {"relief": 1, "implantation": {"a": 1, "debut": "@posons", "duree": 3}}
         (nombre = valeur visée ; "de" force la valeur de départ ; une couche qui baisse s'efface en fondu)
Caméra et accroches : "lieu": "chantier". Éléments écran : "plan" (plan de fondation), "profil" (pente réelle).
Repère du terrain : u de 0 (bord haut gauche, terrain haut) à 1 ; v de 0 (bord haut droit) à 1 (façade de coupe).
"""
import math, random
import skia
from monde import BLOC, ROUTE, _hex
from ville import _ombre, _boite_simple, _rect
from outils import clamp, ease_out, ease_in_out, overshoot, lerp, couleur, boite
from dessins import police

W, H = 1080, 1920
COUCHES = ("relief", "fil", "tas", "plan_sol", "station", "implantation", "pente", "batiment", "scan",
           "terrassement", "rampe", "amenagement")                           # les trois dernières : vue drone 3D
PROGRESSIVES = ("fil", "plan_sol", "implantation", "pente", "batiment", "scan", "rampe")   # progression linéaire
FONDUES = ("fil", "tas", "plan_sol", "station", "implantation", "pente", "scan", "rampe")  # en baisse : fondu, sans rembobiner
K_PIQUETS = [0.30 + 0.05 * i for i in range(9)]                              # instants (0..1) de pose des 9 piquets

LATERITE, BETON, MUR, BOIS = "#B8653C", "#AEB6C2", "#F4EEE2", "#C98B4E"
CYAN, JAUNE, ROUGE_LASER, NUIT = "#5AD8FF", "#F2B705", "#FF3B30", "#0D1B4B"


def peinture(col, alpha=1.0, trait=None, tirets=None, flou=None, rond=True):
    p = skia.Paint(AntiAlias=True, Color=_hex(col) if isinstance(col, str) else col)
    p.setAlphaf(p.getAlphaf() * clamp(alpha))
    if trait is not None:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(trait)
        if rond: p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if tirets: p.setPathEffect(skia.DashPathEffect.Make(tirets, 0))
    if flou: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, flou))
    return p


def chemin(pts, ferme=False):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    if ferme: p.close()
    return p


def densifier(pts, pas=0.02):
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(math.dist(a, b) / pas))
        out += [(lerp(a[0], b[0], i / n), lerp(a[1], b[1], i / n)) for i in range(1, n + 1)]
    return out


def partiel(pts, k):
    """Début d'une polyligne (fraction k de sa longueur) : tracé progressif."""
    if k >= 1: return pts
    if k <= 0 or len(pts) < 2: return pts[:1]
    L = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; reste = sum(L) * k; out = [pts[0]]
    for (a, b), l in zip(zip(pts, pts[1:]), L):
        if reste >= l: out.append(b); reste -= l
        else:
            f = reste / l if l else 0; out.append((lerp(a[0], b[0], f), lerp(a[1], b[1], f))); break
    return out


def enveloppe(pts):
    """Enveloppe convexe (chaîne monotone)."""
    pts = sorted(set(pts))
    if len(pts) < 3: return pts
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    bas, haut = [], []
    for p in pts:
        while len(bas) >= 2 and cr(bas[-2], bas[-1], p) <= 0: bas.pop()
        bas.append(p)
    for p in reversed(pts):
        while len(haut) >= 2 and cr(haut[-2], haut[-1], p) <= 0: haut.pop()
        haut.append(p)
    return bas[:-1] + haut[:-1]


def coche(c, x, y, s, col, ep):
    c.drawPath(chemin([(x - 0.36 * s, y), (x - 0.1 * s, y + 0.26 * s), (x + 0.38 * s, y - 0.3 * s)]), peinture(col, 1, trait=ep))


class Chantier:
    def __init__(self, cfg):
        self.bloc = tuple(cfg.get("bloc", (3, 5))); bx, by = self.bloc; marge = cfg.get("marge", 24)
        self.x0, self.y0 = bx * BLOC + ROUTE / 2 + marge, by * BLOC + ROUTE / 2 + marge
        self.L = BLOC - ROUTE - 2 * marge
        self.hmax = cfg.get("denivele", 130)
        self.emp = tuple(cfg.get("emprise", (0.30, 0.30, 0.72, 0.68)))
        self.hbat = cfg.get("hauteur_batiment", 92)
        self.st = tuple(cfg.get("station", (0.12, 0.90)))
        u0, v0, u1, v1 = self.emp; um, vm = (u0 + u1) / 2, (v0 + v1) / 2
        self.hp = self.hb(u0 + 0.45 * (u1 - u0), vm)            # niveau de la plateforme (déblai en haut, remblai en bas)
        self.porte = vm
        self.rampe = (u1, vm - 0.055, 0.97, vm + 0.055)
        self.centre = self.w(0.5, 0.5)
        self.tas = [(0.84, 0.13, 0.085, 34), (0.93, 0.29, 0.06, 26), (0.71, 0.09, 0.05, 20)]
        self.pelle = (0.60, 0.22)
        self.piquets = [(u0, v1), (u1, v1), (u1, v0), (u0, v0), (um, v1), (u1, vm), (um, v0), (u0, vm), (um, vm)]
        N = self.N = 18
        self.Hg = [[self.hb(i / N, j / N) for j in range(N + 1)] for i in range(N + 1)]
        self.ordre = sorted(((i, j) for i in range(N) for j in range(N)), key=lambda q: q[0] + q[1])
        rnd = random.Random(11)
        self.grains = [(rnd.uniform(0.02, 0.98), rnd.uniform(0.02, 0.98), rnd.uniform(1.2, 2.8), rnd.random() < 0.55)
                       for _ in range(170)]
        self.touffes = []
        while len(self.touffes) < 10:
            u, v = rnd.uniform(0.04, 0.96), rnd.uniform(0.04, 0.96)
            if self.libre(u, v): self.touffes.append((u, v, rnd.uniform(4, 7)))
        self.cailloux = [(rnd.uniform(0.02, 0.9), rnd.uniform(0.15, 0.95), rnd.uniform(1.2, 2.6)) for _ in range(40)]
        self.courbes = self._courbes()
        self.plan_groupes, self.bulles = self._plan()

    # ------------------------------------------------------------ géométrie
    def w(self, u, v): return self.x0 + u * self.L, self.y0 + v * self.L

    def hb(self, u, v):
        """Terrain naturel (relief plein) : coteau en S, haut vers u = 0, légèrement ondulé."""
        u = clamp(u)
        return max(0.0, self.hmax * (0.5 + 0.5 * math.cos(math.pi * u ** 0.9)) + 7 * math.sin(math.pi * u) * math.sin(1.7 + 4.2 * v))

    def pt(self, P, u, v, r, dh=0.0):
        x, y = self.w(u, v); return P.p(x, y, r * self.hb(u, v) + dh)

    def libre(self, u, v):
        u0, v0, u1, v1 = self.emp; ra = self.rampe
        if u0 - 0.1 < u < u1 + 0.1 and v0 - 0.1 < v < v1 + 0.1: return False
        if ra[0] - 0.03 < u < ra[2] + 0.03 and ra[1] - 0.05 < v < ra[3] + 0.05: return False
        if math.dist((u, v), self.st) < 0.1 or math.dist((u, v), self.pelle) < 0.09: return False
        if any(math.dist((u, v), (a, b)) < rr + 0.05 for a, b, rr, _ in self.tas): return False
        return not (abs(v - 0.84) < 0.05 and u > 0.2)

    def _courbes(self, n=8):
        res = []
        for k in range(1, n):
            niv = self.hmax * k / n; pts = []
            for j in range(41):
                v = j / 40
                if self.hb(0, v) < niv or self.hb(1, v) > niv: continue
                a, b = 0.0, 1.0
                for _ in range(24):
                    m = (a + b) / 2
                    if self.hb(m, v) > niv: a = m
                    else: b = m
                pts.append(((a + b) / 2, v))
            if len(pts) > 1: res.append((niv, k == n // 2, pts))
        return res

    def _plan(self):
        u0, v0, u1, v1 = self.emp; um, vm = (u0 + u1) / 2, (v0 + v1) / 2; e = 0.016; ra = self.rampe
        arc = [(u0 + e + 0.13 * math.cos(a), v1 - e - 0.13 * math.sin(a)) for a in (i / 24 * math.pi / 2 for i in range(25))]
        g1 = [densifier([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)]),
              densifier([(u0 + e, v0 + e), (u1 - e, v0 + e), (u1 - e, v1 - e), (u0 + e, v1 - e), (u0 + e, v0 + e)]),
              densifier([(um, v0 + e), (um, v1 - e)]), densifier([(u0 + e, vm), (um, vm)]), arc]
        cote = v1 + 0.07
        g2 = [densifier([(uu, v0 - 0.075), (uu, v1 + 0.025)]) for uu in (u0, um, u1)] + \
             [densifier([(u0 - 0.075, vv), (u1 + 0.025, vv)]) for vv in (v0, vm, v1)] + \
             [densifier([(u0, cote), (u1, cote)]), [(u0, cote - 0.018), (u0, cote + 0.018)], [(u1, cote - 0.018), (u1, cote + 0.018)]]
        g3 = [densifier([(ra[0], ra[1]), (ra[2], ra[1]), (ra[2], ra[3]), (ra[0], ra[3])])]
        for uc in (0.785, 0.85, 0.915):
            g3.append([(uc - 0.022, ra[1] + 0.025), (uc + 0.014, (ra[1] + ra[3]) / 2), (uc - 0.022, ra[3] - 0.025)])
        bulles = [(uu, v0 - 0.105, l) for uu, l in zip((u0, um, u1), "ABC")] + \
                 [(u0 - 0.105, vv, l) for vv, l in zip((v0, vm, v1), "123")]
        return [((0.0, 0.55), g1, 1.0), ((0.3, 0.8), g2, 0.7), ((0.5, 1.0), g3, 1.0)], bulles

    def visible(self, P, r):
        pts = [P.p(*self.w(u, v), 0) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        haut = (self.hmax * r + self.hbat + 80) * P.kh * P.z
        return max(xs) > -60 and min(xs) < W + 60 and max(ys) > -60 and min(ys) - haut < H + 60

    # ------------------------------------------------------------ dessin (appelé comme un « extra » de la ville)
    def dessine(self, c, P, S, A, T):
        r = S["relief"]
        if not self.visible(P, r): return
        self._terrain(c, P, r); self._coupe(c, P, r); self._details_sol(c, P, r)
        if r > 0.04: self._courbes_niveau(c, P, r)
        if S["scan"] > 0: self._scan(c, P, r, S["scan"], A["scan"])
        if S["plan_sol"] > 0: self._plan_sol(c, P, r, S["plan_sol"], A["plan_sol"])
        if S["implantation"] > 0: self._trace_emprise(c, P, r, S["implantation"], A["implantation"])
        if S["pente"] > 0: self._pente(c, P, r, S["pente"], A["pente"], T)
        objets = []
        def prof(u, v): return P.c * u + P.d * v           # profondeur à l'écran (arrière d'abord), quel que soit le lacet
        if S["tas"] > 0:
            for i, tas in enumerate(self.tas):
                objets.append((prof(tas[0], tas[1]), lambda tas=tas, i=i: self._tas_un(c, P, r, tas, S["tas"] - 0.12 * i, A["tas"])))
            objets.append((prof(*self.pelle), lambda: self._pelle(c, P, r, S["tas"], A["tas"], T)))
        if S["implantation"] > 0:
            k = S["implantation"]
            for (u, v), kp in zip(self.piquets, K_PIQUETS):
                if k > kp: objets.append((prof(u, v), lambda u=u, v=v, kp=kp: self._piquet(c, P, r, u, v, clamp((k - kp) / 0.12), A["implantation"])))
            u0, v0, u1, v1 = self.emp
            for i, (cu, cv) in enumerate(((u0, v1), (u1, v1), (u1, v0), (u0, v0))):
                kc = clamp((k - 0.72 - 0.03 * i) / 0.1)
                if kc > 0: objets.append((prof(cu + 0.05, cv + 0.05), lambda cu=cu, cv=cv, kc=kc: self._chaise(c, P, r, cu, cv, kc, A["implantation"])))
        if S["station"] > 0: objets.append((prof(*self.st), lambda: self._station(c, P, r, S["station"], A["station"])))
        if S["batiment"] > 0:
            u0, v0, u1, v1 = self.emp
            objets.append((prof((u0 + u1) / 2, (v0 + v1) / 2), lambda: self._batiment(c, P, r, S["batiment"])))
        objets.sort(key=lambda o: o[0])
        for _, f in objets: f()
        if S["implantation"] > 0.82: self._cordeaux(c, P, r, S["implantation"], A["implantation"])
        if S["implantation"] > 0 and S["station"] > 0.5: self._lasers(c, P, r, S["implantation"], A["implantation"] * A["station"])
        if S["fil"] > 0: self._fil(c, P, r, S["fil"], A["fil"])

    def _terrain(self, c, P, r):
        N, L = self.N, self.L
        pts = [[P.p(self.x0 + i / N * L, self.y0 + j / N * L, r * self.Hg[i][j]) for j in range(N + 1)] for i in range(N + 1)]
        bord = [pts[i][0] for i in range(N + 1)] + [pts[N][j] for j in range(1, N + 1)] + \
               [pts[i][N] for i in range(N - 1, -1, -1)] + [pts[0][j] for j in range(N - 1, 0, -1)]
        c.drawPath(chemin(bord, True), peinture(_ombre(LATERITE, 0.92)))
        lx, ly, lz = -0.5, 0.5, 1.0; nl = math.sqrt(lx * lx + ly * ly + lz * lz); d = L / N; h = self.Hg
        plein = skia.Paint(AntiAlias=True); trait = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.1)
        for i, j in sorted(self.ordre, key=lambda q: P.c * q[0] + P.d * q[1]):
            gx = 1.6 * r * ((h[i + 1][j] - h[i][j]) + (h[i + 1][j + 1] - h[i][j + 1])) / (2 * d)
            gy = 1.6 * r * ((h[i][j + 1] - h[i][j]) + (h[i + 1][j + 1] - h[i + 1][j])) / (2 * d)
            dot = (-gx * lx - gy * ly + lz) / (math.sqrt(gx * gx + gy * gy + 1) * nl)
            col = _ombre(LATERITE, 0.42 + 0.68 * dot); plein.setColor(col); trait.setColor(col)
            p = chemin([pts[i][j], pts[i + 1][j], pts[i + 1][j + 1], pts[i][j + 1]], True)
            c.drawPath(p, plein); c.drawPath(p, trait)

    def _coupe(self, c, P, r):
        """Façade de coupe (v = 1) : le profil du terrain se lit, avec ses couches de sol."""
        if r < 0.01: return
        us = [i / 48 for i in range(49)]
        haut = [self.pt(P, u, 1.0, r) for u in us]; bas = [P.p(*self.w(u, 1.0), 0) for u in us]
        face = chemin(bas + haut[::-1], True)
        c.drawPath(face, peinture(_ombre(LATERITE, 0.74)))
        c.save(); c.clipPath(face, skia.ClipOp.kIntersect, True)
        for f0, f1, col in ((0.0, 0.11, "#5E3420"), (0.40, 0.47, "#D39468"), (0.70, 0.74, "#8A4A2C")):
            a = [self.pt(P, u, 1.0, r * (1 - f0)) for u in us]; b = [self.pt(P, u, 1.0, r * (1 - f1)) for u in us]
            c.drawPath(chemin(a + b[::-1], True), peinture(col))
        for u, f, s in self.cailloux:
            X, Y = self.pt(P, u, 1.0, r * (1 - f)); c.drawCircle(X, Y, s * P.z, peinture("#E3B38A", 0.8))
        c.restore()
        c.drawPath(chemin(haut), peinture("#F6CFA6", 0.75, trait=max(1.0, 1.8 * P.z)))

    def _details_sol(self, c, P, r):
        z = P.z; fonce, clair = peinture("#783C1E", 0.35), peinture("#E8A070", 0.32)
        for u, v, s, f in self.grains:
            X, Y = self.pt(P, u, v, r); c.drawCircle(X, Y, s * z, fonce if f else clair)
        for u, v, s in self.touffes:
            X, Y = self.pt(P, u, v, r)
            for dx, dy, k in ((-0.8, 0, 0.9), (0.8, 0.1, 0.85), (0, -0.5, 1.0)):
                c.drawCircle(X + dx * s * z, Y + dy * s * z, s * z * k, peinture("#3E8E5E" if k < 1 else "#52A86F", 0.95))

    def _courbes_niveau(self, c, P, r):
        a = clamp((r - 0.04) / 0.3)
        for niv, maitresse, pts in self.courbes:
            q = [P.p(*self.w(u, v), r * niv) for u, v in pts]
            c.drawPath(chemin(q), peinture("#FFFFFF", a * (0.5 if maitresse else 0.28), trait=max(1.0, (2.4 if maitresse else 1.5) * P.z)))

    def _scan(self, c, P, r, k, a):
        """Relevé par drone : la ligne de balayage descend la pente (u de 0 à 1) ; derrière elle, les courbes de niveau
        s'allument en cyan, la courbe maîtresse plus fort."""
        us = min(1.08, k * 1.08); z = P.z
        for niv, maitresse, pts in self.courbes:
            um = sum(u for u, _ in pts) / len(pts)
            kk = clamp((us - um) / 0.08)
            if kk <= 0: continue
            q = [P.p(*self.w(u, v), r * niv) for u, v in pts]
            flash = 1 + 1.4 * clamp(1 - (us - um) / 0.25)
            c.drawPath(chemin(q), peinture(CYAN, a * kk * 0.35, trait=max(2.0, 7 * z), flou=4 * z))
            c.drawPath(chemin(q), peinture("#E6FAFF" if maitresse else CYAN, a * kk * (0.95 if maitresse else 0.75),
                                           trait=max(1.2, (2.6 if maitresse else 1.8) * z * flash)))
        if us < 1.0:
            vs = [j / 40 for j in range(41)]
            ligne = [self.pt(P, us, v, r, 2) for v in vs]
            bande = [self.pt(P, max(0.0, us - 0.07), v, r, 1) for v in vs]
            c.drawPath(chemin(bande + ligne[::-1], True), peinture(CYAN, a * 0.16))
            c.drawPath(chemin(ligne), peinture(CYAN, a * 0.55, trait=max(3.0, 10 * z), flou=6 * z))
            c.drawPath(chemin(ligne), peinture("#FFFFFF", a, trait=max(1.5, 3 * z)))

    def _plan_sol(self, c, P, r, k, a):
        z = P.z; lw = max(1.3, 3.0 * z)
        for gi, ((k0, k1), chemins, ep) in enumerate(self.plan_groupes):
            kk = clamp((k - k0) / (k1 - k0))
            if kk <= 0: continue
            for ch in chemins:
                part = partiel(ch, kk)
                if len(part) < 2: continue
                p = chemin([self.pt(P, u, v, r, 1.0) for u, v in part])
                c.drawPath(p, peinture(CYAN, 0.35 * a, trait=lw * ep * 3, flou=lw * 1.4))
                c.drawPath(p, peinture(CYAN, a, trait=lw * ep, tirets=[lw * 5, lw * 2, lw * 0.6, lw * 2] if gi == 1 else None))
        kb = clamp((k - 0.6) / 0.3)
        if kb > 0:
            f = police(max(10.0, 17 * z), "ExtraBold"); rb = max(7.0, 13 * z) * overshoot(kb)
            for u, v, l in self.bulles:
                X, Y = self.pt(P, u, v, r, 1.0)
                c.drawCircle(X, Y, rb, peinture(NUIT, 0.85 * a)); c.drawCircle(X, Y, rb, peinture(CYAN, a, trait=max(1.0, 2 * z)))
                c.drawString(l, X - f.measureText(l) / 2, Y + f.getSize() * 0.36, f, peinture("#FFFFFF", a * kb))

    def _trace_emprise(self, c, P, r, k, a):
        u0, v0, u1, v1 = self.emp; z = P.z; lw = max(1.5, 4.2 * z)
        kk = clamp(k / 0.3)
        q = [self.pt(P, u, v, r, 1.2) for u, v in partiel(densifier([(u0, v1), (u1, v1), (u1, v0), (u0, v0), (u0, v1)], 0.01), kk)]
        if len(q) > 1:
            p = chemin(q)
            c.drawPath(p, peinture(JAUNE, 0.45 * a, trait=lw * 3, flou=lw * 1.5))
            c.drawPath(p, peinture(NUIT, 0.6 * a, trait=lw * 1.7)); c.drawPath(p, peinture(JAUNE, a, trait=lw))
            if kk < 1: c.drawCircle(*q[-1], lw * 1.6, peinture("#FFFFFF", a))
        ka = clamp((k - 0.15) / 0.2)
        if ka > 0:
            um, vm = (u0 + u1) / 2, (v0 + v1) / 2
            for ax in ([(um, v0), (um, v1)], [(u0, vm), (u1, vm)]):
                q = [self.pt(P, u, v, r, 1.2) for u, v in partiel(densifier(ax, 0.01), ka)]
                if len(q) > 1: c.drawPath(chemin(q), peinture(JAUNE, 0.8 * a, trait=lw * 0.5, tirets=[lw * 2.4, lw * 1.6]))

    def _piquet(self, c, P, r, u, v, kp, a):
        x, y = self.w(u, v); h0 = r * self.hb(u, v); z = P.z; s = overshoot(kp)
        B = P.p(x, y, h0)
        if kp < 1:
            rx = (6 + 34 * kp) * z
            c.drawOval(skia.Rect.MakeXYWH(B[0] - rx, B[1] - rx * 0.58, 2 * rx, 2 * rx * 0.58), peinture("#FFFFFF", (1 - kp) * a, trait=max(1.0, 2.2 * z)))
        c.drawOval(skia.Rect.MakeXYWH(B[0] - 5 * z, B[1] - 2.6 * z, 10 * z, 5.2 * z), peinture("#000000", 0.35 * a))
        haut, milieu = P.p(x, y, h0 + 27 * s), P.p(x, y, h0 + 17 * s)
        c.drawLine(*B, *haut, peinture("#5A3A1E", a, trait=max(2.2, 6.0 * z)))
        c.drawLine(*B, *haut, peinture(BOIS, a, trait=max(1.6, 4.4 * z)))
        c.drawLine(*milieu, *haut, peinture("#FF5A1F", a, trait=max(1.8, 4.8 * z)))

    def _chaise(self, c, P, r, cu, cv, kc, a):
        """Chaise d'implantation en L, posée à l'extérieur de l'angle."""
        u0, v0, u1, v1 = self.emp; su = 1 if cu > (u0 + u1) / 2 else -1; sv = 1 if cv > (v0 + v1) / 2 else -1
        o, l = 0.06, 0.045; z = P.z; hp = 10 * ease_out(kc); coin = (cu + su * o, cv + sv * o)
        bois = peinture(BOIS, a, trait=max(1.4, 3.4 * z)); poteau = peinture("#8A5A30", a, trait=max(1.2, 2.6 * z))
        for (ua, va), (ub, vb) in ([(cu + su * o, cv - sv * l), coin], [(cu - su * l, cv + sv * o), coin]):
            for uu, vv in ((ua, va), (ub, vb)):
                c.drawLine(*self.pt(P, uu, vv, r), *self.pt(P, uu, vv, r, hp + 3), poteau)
            c.drawLine(*self.pt(P, ua, va, r, hp), *self.pt(P, ub, vb, r, hp), bois)

    def _cordeaux(self, c, P, r, k, a):
        kk = ease_in_out(clamp((k - 0.82) / 0.18))
        u0, v0, u1, v1 = self.emp; o = 0.06
        lignes = [((u0 - o, v1), (u1 + o, v1)), ((u1, v1 + o), (u1, v0 - o)), ((u1 + o, v0), (u0 - o, v0)), ((u0, v0 - o), (u0, v1 + o))]
        p = peinture("#FFFFFF", 0.9 * a, trait=max(1.0, 1.6 * P.z))
        for (ua, va), (ub, vb) in lignes:
            A_, B_ = self.pt(P, ua, va, r, 10), self.pt(P, ub, vb, r, 10)
            c.drawLine(*A_, lerp(A_[0], B_[0], kk), lerp(A_[1], B_[1], kk), p)

    def _lasers(self, c, P, r, k, a):
        su, sv = self.st; z = P.z; tete = self.pt(P, su, sv, r, 36)
        for (u, v), kp in zip(self.piquets, K_PIQUETS):
            d = (k - kp + 0.045) / 0.11
            if not 0 <= d <= 1: continue
            al = math.sin(math.pi * d) * a; cible = self.pt(P, u, v, r, 14)
            c.drawLine(*tete, *cible, peinture(ROUGE_LASER, 0.55 * al, trait=max(2.0, 7 * z), flou=3 * z))
            c.drawLine(*tete, *cible, peinture("#FFD0CC", al, trait=max(1.0, 1.8 * z)))
            c.drawCircle(*cible, max(2.0, 5 * z), peinture(ROUGE_LASER, al))

    def _station(self, c, P, r, k, a):
        """Station totale sur trépied et opérateur (gilet orange, casque blanc)."""
        su, sv = self.st; x, y = self.w(su, sv); h0 = r * self.hb(su, sv); z = P.z; s = overshoot(clamp(k / 0.6))
        if s <= 0.01: return
        X0, Y0 = P.p(x, y, h0)
        c.save(); c.translate(X0, Y0); c.scale(s, s); c.translate(-X0, -Y0)
        pt = skia.Paint(); pt.setAlphaf(clamp(a)); c.saveLayer(None, pt)
        c.drawOval(skia.Rect.MakeXYWH(X0 - 16 * z, Y0 - 6 * z, 32 * z, 12 * z), peinture("#000000", 0.3))
        tete = P.p(x, y, h0 + 30)
        for ang in (100, 220, 340):
            pied = P.p(x + 11 * math.cos(math.radians(ang)), y + 11 * math.sin(math.radians(ang)), h0)
            c.drawLine(*pied, *tete, peinture("#E0A93A", 1, trait=max(1.2, 2.6 * z)))
        _boite_simple(c, P, _rect(x, y, 9, 9), h0 + 30, h0 + 40, "#F2C200", "#FFD84D")
        c.drawCircle(*P.p(x + 4.5, y + 1.5, h0 + 36), max(1.2, 2.6 * z), peinture("#1C2333"))
        Xo, Yo = P.p(x - 13, y + 12, h0); hh = 40 * z
        c.drawOval(skia.Rect.MakeXYWH(Xo - 9 * z, Yo - 3.5 * z, 18 * z, 7 * z), peinture("#000000", 0.3))
        jambe = peinture("#22304F", 1, trait=max(1.4, 4.2 * z))
        c.drawLine(Xo - 2.6 * z, Yo, Xo - 1.4 * z, Yo - 0.46 * hh, jambe); c.drawLine(Xo + 2.6 * z, Yo, Xo + 1.4 * z, Yo - 0.46 * hh, jambe)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(Xo - 0.16 * hh, Yo - 0.84 * hh, 0.32 * hh, 0.42 * hh), 0.08 * hh, 0.08 * hh),
                    peinture("#FF7A1A"))
        c.drawLine(Xo - 0.16 * hh, Yo - 0.64 * hh, Xo + 0.16 * hh, Yo - 0.64 * hh, peinture("#E8F06A", 1, trait=max(1.0, 0.05 * hh), rond=False))
        c.drawLine(Xo + 0.12 * hh, Yo - 0.76 * hh, tete[0] - 2 * z, tete[1] - 4 * z, peinture("#FF7A1A", 1, trait=max(1.2, 0.07 * hh)))
        c.drawCircle(Xo, Yo - 0.93 * hh, 0.1 * hh, peinture("#8D5524"))
        casque = skia.Path(); casque.addArc(skia.Rect.MakeXYWH(Xo - 0.12 * hh, Yo - 1.06 * hh, 0.24 * hh, 0.2 * hh), 180, 180); casque.close()
        c.drawPath(casque, peinture("#FFFFFF"))
        c.restore(); c.restore()

    def _pelle(self, c, P, r, k, a, T):
        """Pelleteuse : chenilles, tourelle qui pivote, flèche et balancier qui creusent."""
        u, v = self.pelle; x, y = self.w(u, v); h0 = r * self.hb(u, v); z = P.z; s = overshoot(clamp(k / 0.6))
        if s <= 0.01: return
        X0, Y0 = P.p(x, y, h0)
        c.save(); c.translate(X0, Y0); c.scale(s, s); c.translate(-X0, -Y0)
        pt = skia.Paint(); pt.setAlphaf(clamp(a)); c.saveLayer(None, pt)
        ang = math.atan2(self.tas[0][1] - v, self.tas[0][0] - u)
        c.drawOval(skia.Rect.MakeXYWH(X0 - 40 * z, Y0 - 14 * z, 80 * z, 28 * z), peinture("#000000", 0.28))
        _boite_simple(c, P, _rect(x, y, 56, 40, math.degrees(ang)), h0, h0 + 9, "#2B2D33", "#3A3D45")
        ab = ang + 0.35 * math.sin(T * 1.7); ca, sa = math.cos(ab), math.sin(ab)
        def R(dx, dy): return (x + dx * ca - dy * sa, y + dx * sa + dy * ca)
        _boite_simple(c, P, _rect(*R(-4, 0), 40, 34, math.degrees(ab)), h0 + 9, h0 + 26, "#F2B705", "#FFC933")
        _boite_simple(c, P, _rect(*R(4, -9), 16, 14, math.degrees(ab)), h0 + 26, h0 + 42, "#9CC7EE", "#F2B705")
        al = 0.75 + 0.3 * math.sin(T * 3.4); be = -1.2 + 0.45 * math.sin(T * 3.4 + 0.9)
        b0 = R(16, 6); h_0 = h0 + 22
        b1 = (b0[0] + ca * 38 * math.cos(al), b0[1] + sa * 38 * math.cos(al)); h_1 = h_0 + 38 * math.sin(al)
        b2 = (b1[0] + ca * 32 * math.cos(be), b1[1] + sa * 32 * math.cos(be)); h_2 = h_1 + 32 * math.sin(be)
        S0, S1, S2 = P.p(*b0, h_0), P.p(*b1, h_1), P.p(*b2, h_2)
        for p, q, ep in ((S0, S1, 8.5), (S1, S2, 6.5)):
            c.drawLine(*p, *q, peinture("#8A6A00", 1, trait=max(2.0, (ep + 2.5) * z)))
            c.drawLine(*p, *q, peinture("#F2B705", 1, trait=max(1.5, ep * z)))
        godet = [S2, P.p(b2[0] + ca * 10, b2[1] + sa * 10, h_2 - 6), P.p(b2[0] - ca * 3, b2[1] - sa * 3, h_2 - 11)]
        c.drawPath(chemin(godet, True), peinture("#3A3D45"))
        c.restore(); c.restore()

    def _tas_un(self, c, P, r, tas, k, a):
        u, v, R, h = tas; kk = overshoot(clamp(k / 0.5))
        if kk <= 0.01: return
        x, y = self.w(u, v); h0 = r * self.hb(u, v); Rw = R * self.L * min(1.0, 0.4 + 0.6 * kk); z = P.z
        base = [P.p(x + Rw * math.cos(t), y + Rw * math.sin(t), h0) for t in (i / 28 * 2 * math.pi for i in range(28))]
        sommet = P.p(x, y, h0 + h * kk)
        cx, cy = sum(p[0] for p in base) / 28, sum(p[1] for p in base) / 28
        pt = skia.Paint(); pt.setAlphaf(clamp(a)); c.saveLayer(None, pt)
        c.drawPath(chemin([(cx + (p[0] - cx) * 1.25, cy + (p[1] - cy) * 1.25 + 4 * z) for p in base], True), peinture("#000000", 0.25))
        c.drawPath(chemin(enveloppe(base + [sommet]), True), peinture(_ombre(LATERITE, 0.82)))
        arc = [P.p(x + Rw * math.cos(t), y + Rw * math.sin(t), h0) for t in (math.radians(45 + 180 * i / 14) for i in range(15))]
        c.drawPath(chemin([sommet] + arc, True), peinture(_ombre(LATERITE, 1.02)))
        c.restore()

    def _fil(self, c, P, r, k, a):
        """Le futur bâtiment en fil de fer (maquette) : arêtes en tirets lumineux, planchers."""
        u0, v0, u1, v1 = self.emp; z = P.z; base = r * self.hp; hb = self.hbat * ease_out(clamp(k * 1.3))
        if hb < 1: return
        coins = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        B = [P.p(*self.w(u, v), base) for u, v in coins]; Tt = [P.p(*self.w(u, v), base + hb) for u, v in coins]
        for poly, al in (([B[3], B[2], Tt[2], Tt[3]], 0.12), ([B[1], B[2], Tt[2], Tt[1]], 0.08), (Tt, 0.16)):
            c.drawPath(chemin(poly, True), peinture(CYAN, al * a))
        lw = max(1.3, 2.8 * z)
        aretes = [(B[i], B[(i + 1) % 4]) for i in range(4)] + [(Tt[i], Tt[(i + 1) % 4]) for i in range(4)] + [(B[i], Tt[i]) for i in range(4)]
        for f in (1 / 3, 2 / 3):
            E = [P.p(*self.w(u, v), base + hb * f) for u, v in coins]; aretes += [(E[1], E[2]), (E[2], E[3])]
        lueur = peinture(CYAN, 0.35 * a, trait=lw * 3, flou=lw * 1.4); ligne = peinture(CYAN, a, trait=lw, tirets=[lw * 4, lw * 2.2])
        for p, q in aretes: c.drawLine(*p, *q, lueur)
        for p, q in aretes: c.drawLine(*p, *q, ligne)

    def _pente(self, c, P, r, k, a, T):
        """Flèche de pente qui descend le terrain, chevrons en mouvement."""
        z = P.z; lw = max(3.0, 10 * z)
        q = [self.pt(P, u, v, r, 2.0) for u, v in partiel(densifier([(0.22, 0.84), (0.95, 0.84)], 0.01), ease_in_out(clamp(k / 0.7)))]
        if len(q) < 3: return
        p = chemin(q)
        c.drawPath(p, peinture(NUIT, 0.55 * a, trait=lw * 1.7)); c.drawPath(p, peinture(JAUNE, a, trait=lw))
        fl = peinture(NUIT, 0.7 * a, trait=lw * 0.3)
        fl.setPathEffect(skia.DashPathEffect.Make([lw * 0.8, lw * 1.6], (-(T * 90 * z)) % (lw * 2.4))); c.drawPath(p, fl)
        kt = ease_out(clamp((k - 0.62) / 0.2))
        if kt > 0:
            (x1, y1), (x2, y2) = q[-3], q[-1]; ang = math.atan2(y2 - y1, x2 - x1); R = lw * 1.9 * kt
            tri = chemin([(x2 + math.cos(ang) * R * 1.2, y2 + math.sin(ang) * R * 1.2), (x2 + math.cos(ang + 2.2) * R, y2 + math.sin(ang + 2.2) * R),
                          (x2 + math.cos(ang - 2.2) * R, y2 + math.sin(ang - 2.2) * R)], True)
            c.drawPath(tri, peinture(NUIT, 0.6 * a, trait=lw * 0.5)); c.drawPath(tri, peinture(JAUNE, a))

    def _batiment(self, c, P, r, k):
        """Fouille et plateforme, soubassement, murs qui montent, planchers, fenêtres, toit-terrasse, rampe vers la porte."""
        u0, v0, u1, v1 = self.emp; z = P.z; L = self.L; hp = r * self.hp
        kpl = ease_out(clamp(k / 0.18)); kmur = ease_in_out(clamp((k - 0.14) / 0.62)); kfin = clamp((k - 0.74) / 0.24)
        def Hn(u, v): return r * self.hb(u, v)
        def X(u, v, h): return P.p(self.x0 + u * L, self.y0 + v * L, h)
        n = 16; us = [lerp(u0, u1, i / n) for i in range(n + 1)]; vs = [lerp(v0, v1, i / n) for i in range(n + 1)]
        # 1. fouille et dalle : masquées sous le talus avant, là où le terrain naturel est plus haut que la plateforme
        bord = [X(u, v1, max(hp, Hn(u, v1))) for u in us]
        masque = chemin(bord + [(bord[-1][0] + 3000, bord[-1][1]), (bord[-1][0] + 3000, -3000), (bord[0][0] - 3000, -3000),
                                (bord[0][0] - 3000, bord[0][1])], True)
        c.save(); c.clipPath(masque, skia.ClipOp.kIntersect, True)
        pt = skia.Paint(); pt.setAlphaf(kpl); c.saveLayer(None, pt)
        c.drawPath(chemin([X(u0, v, max(hp, Hn(u0, v))) for v in vs] + [X(u0, v, hp) for v in reversed(vs)], True), peinture(_ombre(LATERITE, 0.66)))
        c.drawPath(chemin([X(u, v0, max(hp, Hn(u, v0))) for u in us] + [X(u, v0, hp) for u in reversed(us)], True), peinture(_ombre(LATERITE, 0.82)))
        c.drawPath(chemin([X(u0, v0, hp), X(u1, v0, hp), X(u1, v1, hp), X(u0, v1, hp)], True), peinture(_ombre(BETON, 1.05)))
        c.restore(); c.restore()
        # 2. soubassement (remblai) sous la plateforme, côté aval
        pt = skia.Paint(); pt.setAlphaf(kpl); c.saveLayer(None, pt)
        c.drawPath(chemin([X(u, v1, hp) for u in us] + [X(u, v1, min(hp, Hn(u, v1))) for u in reversed(us)], True), peinture(_ombre(BETON, 0.98)))
        c.drawPath(chemin([X(u1, v, hp) for v in vs] + [X(u1, v, min(hp, Hn(u1, v))) for v in reversed(vs)], True), peinture(_ombre(BETON, 0.80)))
        c.restore()
        # 3. murs
        haut = hp + self.hbat * kmur; fh = self.hbat / 3
        if kmur > 0:
            bas1 = [max(hp, Hn(u, v1)) for u in us]; bas2 = [max(hp, Hn(u1, v)) for v in vs]
            m2 = [X(u1, v, b) for v, b in zip(vs, bas2)] + [X(u1, v, max(b, haut)) for v, b in reversed(list(zip(vs, bas2)))]
            m1 = [X(u, v1, b) for u, b in zip(us, bas1)] + [X(u, v1, max(b, haut)) for u, b in reversed(list(zip(us, bas1)))]
            c.drawPath(chemin(m2, True), peinture(_ombre(MUR, 0.80))); c.drawPath(chemin(m1, True), peinture(_ombre(MUR, 1.0)))
            for e in (1, 2):
                he = hp + fh * e
                if haut > he + 0.5:
                    ligne = [X(u, v1, he) for u, b in zip(us, bas1) if b < he] + [X(u1, v, he) for v in reversed(vs)]
                    if len(ligne) > 1: c.drawPath(chemin(ligne), peinture("#C9C2B4", 1, trait=max(1.0, 2.4 * z)))
            if kfin > 0:
                for e in range(3):
                    wb, wt = hp + fh * (e + 0.30), hp + fh * (e + 0.74)
                    if haut < wt: continue
                    for i in range(5):
                        uc, du = u0 + (i + 0.5) / 5 * (u1 - u0), 0.021; kw = clamp(kfin * 3 - (e * 5 + i) * 0.12)
                        if kw <= 0 or max(hp, Hn(uc - du, v1), Hn(uc + du, v1)) > wb - 2: continue
                        c.drawPath(chemin([X(uc - du, v1, wb), X(uc + du, v1, wb), X(uc + du, v1, wt), X(uc - du, v1, wt)], True),
                                   peinture("#FFD36B" if (e * 5 + i) % 4 == 1 else "#2C4A86", kw))
                    for i in range(3):
                        vc, dv = v0 + (i + 0.5) / 3 * (v1 - v0), 0.024; kw = clamp(kfin * 3 - (e * 3 + i) * 0.14)
                        if kw <= 0 or (e == 0 and i == 1): continue
                        c.drawPath(chemin([X(u1, vc - dv, wb), X(u1, vc + dv, wb), X(u1, vc + dv, wt), X(u1, vc - dv, wt)], True),
                                   peinture("#FFD36B" if (e + i) % 3 == 2 else "#24407A", kw))
                c.drawPath(chemin([X(u1, self.porte - 0.024, hp), X(u1, self.porte + 0.024, hp), X(u1, self.porte + 0.024, hp + fh * 0.74),
                                   X(u1, self.porte - 0.024, hp + fh * 0.74)], True), peinture("#5A3A28", clamp(kfin * 2)))
            # dessus : dalle en cours, puis toit-terrasse avec acrotère et réservoir d'eau
            c.drawPath(chemin([X(u0, v0, haut), X(u1, v0, haut), X(u1, v1, haut), X(u0, v1, haut)], True),
                       peinture(_ombre("#D5DBE5", 1.0) if kfin > 0 else _ombre(BETON, 1.12)))
            if kfin > 0:
                e2 = 0.018
                c.drawPath(chemin([X(u0 + e2, v0 + e2, haut - 4), X(u1 - e2, v0 + e2, haut - 4), X(u1 - e2, v1 - e2, haut - 4),
                                   X(u0 + e2, v1 - e2, haut - 4)], True), peinture(_ombre("#D5DBE5", 0.86), kfin))
                kr = overshoot(clamp((kfin - 0.3) / 0.5))
                if kr > 0.02: _boite_simple(c, P, _rect(*self.w(u0 + 0.07, v0 + 0.07), 18, 18), haut - 4, haut - 4 + 16 * kr, "#2B2D33", "#3A3D45")
        # 4. rampe d'accès (de la porte vers la route)
        kr = ease_in_out(clamp((k - 0.5) / 0.3))
        if kr > 0:
            ra = self.rampe; ue = lerp(ra[0], ra[2], kr)
            def hr(u, v): return lerp(hp, Hn(ra[2], v), (u - ra[0]) / (ra[2] - ra[0]))
            uu = [lerp(ra[0], ue, i / 12) for i in range(13)]
            c.drawPath(chemin([X(u, ra[3], max(hr(u, ra[3]), Hn(u, ra[3]))) for u in uu] + [X(u, ra[3], Hn(u, ra[3])) for u in reversed(uu)], True),
                       peinture(_ombre(BETON, 0.92)))
            c.drawPath(chemin([X(u, ra[1], hr(u, ra[1])) for u in uu] + [X(u, ra[3], hr(u, ra[3])) for u in reversed(uu)], True),
                       peinture(_ombre(BETON, 1.12)))
            vm = (ra[1] + ra[3]) / 2
            for uc in (0.785, 0.85, 0.915):
                if uc + 0.015 > ue: continue
                ch = [(uc - 0.022, ra[1] + 0.025), (uc + 0.014, vm), (uc - 0.022, ra[3] - 0.025)]
                c.drawPath(chemin([X(u, v, hr(u, v) + 0.5) for u, v in ch]), peinture("#FFFFFF", 0.9, trait=max(1.0, 2.6 * z)))


# ------------------------------------------------------------------ mixin de la classe Video
class ChantierElements:
    """État des couches du chantier, extra de la ville, éléments « plan » et « profil », bruitages."""

    def chantier_etat(self, idx, sc, t):
        S = {k: 0.0 for k in COUCHES}; A = {k: 1.0 for k in COUCHES}
        def cible(v): return float(v if isinstance(v, (int, float)) else v.get("a", 1.0))
        if idx is None:                                    # couverture : valeurs fixes
            for k, v in sc.get("chantier", {}).items(): S[k] = cible(v)
            for k, v in sc.get("opacite", {}).items(): A[k] = float(v)
            return S, A
        for j in range(idx):
            for k, v in self.scenes[j].get("chantier", {}).items(): S[k] = cible(v)
        for k, v in sc.get("chantier", {}).items():
            sp = v if isinstance(v, dict) else {"a": v}
            de, a = float(sp.get("de", S[k])), cible(v)
            t0 = self.instant(sc, sp.get("debut"), 0.0); kk = clamp((t - t0) / max(1e-3, sp.get("duree", 0.9)))
            if a < de and k in FONDUES:
                S[k] = de; A[k] = lerp(1.0, a / de, ease_in_out(kk))
            else:
                S[k] = de + (a - de) * (kk if (k in PROGRESSIVES and a > de) else ease_in_out(kk))
        return S, A

    def extra_chantier(self, sc, t, T):
        ch = getattr(self.monde, "chantier", None)
        if ch is None: return None
        S, A = self.chantier_etat(getattr(self, "_idx", None), sc, t)
        return (ch.centre[0], ch.centre[1], lambda c, P: ch.dessine(c, P, S, A, T))

    def el_plan(self, c, sc, el, k, a, P):
        """Plan de fondation (blueprint, effets n°3124-3126) : axes, longrines et semelles se dessinent ; à "vers_sol",
        le plan se projette sur le terrain (faisceaux vers les angles de l'emprise, idée n°409)."""
        t_sc = self._t
        x, y = el.get("x", W / 2), el.get("y", 500); w, h = el.get("largeur", 660), el.get("hauteur", 440)
        x0, y0 = x - w / 2, y - h / 2
        ke = ease_out(clamp(k / 0.45)); al = a * clamp(k / 0.25)
        if getattr(self, "d3", None) is not None:
            b = self.d3.site.bat; du, dv = b[2] - b[0], b[3] - b[1]
        else:
            u0, v0, u1, v1 = self.monde.chantier.emp; du, dv = u1 - u0, v1 - v0
        zx, zy, zw, zh = x0 + 120, y0 + 150, w - 200, h - 196
        e = min(zw / du, zh / dv); pw, ph = du * e, dv * e; px0, py0 = zx + (zw - pw) / 2, zy + (zh - ph) / 2
        coins = [(px0, py0), (px0 + pw, py0), (px0 + pw, py0 + ph), (px0, py0 + ph)]
        s = el.get("echelle", 1.0); coins = [(x + (qx - x) * s, y + (qy - y) * s) for qx, qy in coins]
        c.save(); c.translate(x, y); c.scale(s, s); c.translate(-x, -y)
        c.save(); c.translate(0, -(1 - ke) * 90)
        pt = skia.Paint(); pt.setAlphaf(al); c.saveLayer(None, pt)
        boite(c, (x0, y0, w, h), couleur("#0B3A86"), rayon=28)
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, y0, w, h), 28, 28)
        c.save(); c.clipRRect(rr, skia.ClipOp.kIntersect, True)
        g = peinture("#FFFFFF", 0.07, trait=1.2)
        for gx in range(int(x0) + 14, int(x0 + w), 26): c.drawLine(gx, y0, gx, y0 + h, g)
        for gy in range(int(y0) + 14, int(y0 + h), 26): c.drawLine(x0, gy, x0 + w, gy, g)
        c.restore()
        c.drawRRect(rr, peinture(CYAN, 0.55, trait=3))
        c.drawString(el.get("titre", "PLAN DE FONDATION"), x0 + 38, y0 + 62, police(36, "ExtraBold"), peinture("#FFFFFF"))
        c.drawRect(skia.Rect.MakeXYWH(x0 + 38, y0 + 78, 86, 6), peinture(JAUNE))
        kd = clamp((k - 0.25) / 1.1)
        ax_u, ax_v = [px0, px0 + pw / 2, px0 + pw], [py0, py0 + ph / 2, py0 + ph]
        k1 = ease_in_out(clamp(kd / 0.4)); axe = peinture(CYAN, 0.9, trait=2, tirets=[16, 6, 3, 6])
        for X_ in ax_u: c.drawLine(X_, py0 - 44, X_, lerp(py0 - 44, py0 + ph + 16, k1), axe)
        for Y_ in ax_v: c.drawLine(px0 - 44, Y_, lerp(px0 - 44, px0 + pw + 16, k1), Y_, axe)
        kb = overshoot(clamp((kd - 0.2) / 0.35)); fb = police(22, "ExtraBold")
        if kb > 0:
            for (bx, by), l in list(zip([(X_, py0 - 62) for X_ in ax_u], "ABC")) + list(zip([(px0 - 62, Y_) for Y_ in ax_v], "123")):
                c.drawCircle(bx, by, 17 * kb, peinture("#0B3A86")); c.drawCircle(bx, by, 17 * kb, peinture(CYAN, 1, trait=2.5))
                c.drawString(l, bx - fb.measureText(l) / 2, by + 8, fb, peinture("#FFFFFF", clamp(kb)))
        k2 = ease_in_out(clamp((kd - 0.35) / 0.4)); lg = peinture("#FFFFFF", 0.95, trait=2.4)
        if k2 > 0:
            for X_ in ax_u:
                for o in (-6, 6): c.drawLine(X_ + o, py0, X_ + o, lerp(py0, py0 + ph, k2), lg)
            for Y_ in ax_v:
                for o in (-6, 6): c.drawLine(px0, Y_ + o, lerp(px0, px0 + pw, k2), Y_ + o, lg)
        for i, X_ in enumerate(ax_u):
            for j, Y_ in enumerate(ax_v):
                ks = overshoot(clamp((kd - 0.62 - 0.035 * (i + 3 * j)) / 0.3))
                if ks <= 0: continue
                s = 17 * ks; r_ = skia.Rect.MakeXYWH(X_ - s, Y_ - s, 2 * s, 2 * s)
                c.drawRect(r_, peinture(CYAN, 0.35)); c.drawRect(r_, peinture("#FFFFFF", 1, trait=2.4, rond=False))
        c.restore(); c.restore(); c.restore()
        tv = self.instant(sc, el.get("vers_sol"), None)
        if tv is not None and t_sc >= tv: self._faisceaux(c, coins, t_sc - tv, a, P, sc)

    def _faisceaux(self, c, coins, d, a, P, sc):
        if getattr(self, "d3", None) is not None:
            # angles de l'emprise projetés, associés aux coins de la carte sans croiser les faisceaux
            b = self.d3.site.bat; z = self.d3.site.hp + 0.05
            sol = [P.p(b[0], b[1], z), P.p(b[2], b[1], z), P.p(b[2], b[3], z), P.p(b[0], b[3], z)]
            if any(q is None for q in sol): return
            ordres = [[(i + j) % 4 for j in range(4)] for i in range(4)]; ordres += [o[::-1] for o in ordres]
            sol = [sol[i] for i in min(ordres, key=lambda o: sum((coins[j][0] - sol[i][0]) ** 2 + (coins[j][1] - sol[i][1]) ** 2
                                                                     for j, i in enumerate(o)))]
        else:
            ch = self.monde.chantier; r = self.chantier_etat(getattr(self, "_idx", None), sc, self._t)[0]["relief"]
            u0, v0, u1, v1 = ch.emp
            sol = [ch.pt(P, u0, v0, r, 1), ch.pt(P, u1, v0, r, 1), ch.pt(P, u1, v1, r, 1), ch.pt(P, u0, v1, r, 1)]
        kb = ease_out(clamp(d / 0.5)); al = a * (1 - 0.45 * clamp((d - 1.2) / 0.6))
        bouts = [(lerp(p[0], q[0], kb), lerp(p[1], q[1], kb)) for p, q in zip(coins, sol)]
        for i in range(4):
            j = (i + 1) % 4; c.drawPath(chemin([coins[i], coins[j], bouts[j], bouts[i]], True), peinture(CYAN, 0.07 * al))
        for p, q in zip(coins, bouts):
            c.drawLine(*p, *q, peinture(CYAN, 0.45 * al, trait=8, flou=5)); c.drawLine(*p, *q, peinture("#E6FAFF", 0.95 * al, trait=2.2))
            c.drawCircle(*p, 6, peinture("#FFFFFF", al))
        ks = clamp((d - 0.45) / 0.4)
        if ks > 0:
            c.drawPath(chemin(sol, True), peinture(CYAN, 0.22 * al * ks)); c.drawPath(chemin(sol, True), peinture(CYAN, al * ks, trait=3))

    def el_profil(self, c, sc, el, k, a, P):
        """Coupe du terrain et pente réelle (effet n°1269, compteur) : dénivelé, distance, pourcentage qui défile,
        formule et exemple chiffré, puis les décisions éclairées (puces)."""
        t_sc = self._t
        x, oy = el.get("x", W / 2), el.get("y", 815); w, h = el.get("largeur", 900), el.get("hauteur", 550); ox = x - w / 2
        ke = ease_out(clamp(k / 0.45)); al = a * clamp(k / 0.25)
        s = el.get("echelle", 1.0); c.save(); c.translate(x, oy); c.scale(s, s); c.translate(-x, -oy)
        c.save(); c.translate(0, (1 - ke) * 120)
        pt = skia.Paint(); pt.setAlphaf(al); c.saveLayer(None, pt)
        boite(c, (ox, oy, w, h), couleur("#FFFFFF"), rayon=30)
        c.drawString(el.get("titre", "PENTE RÉELLE DU TERRAIN"), ox + 44, oy + 66, police(38, "ExtraBold"), peinture(NUIT))
        c.drawRect(skia.Rect.MakeXYWH(ox + 44, oy + 82, 90, 6), peinture(JAUNE))
        # coupe du terrain
        A_, B_ = (ox + 200, oy + 128), (ox + 840, oy + 268); C_ = (A_[0], B_[1]); fond = oy + 318
        sol = [(ox + 40, A_[1])] + [(lerp(A_[0], B_[0], s), A_[1] + (B_[1] - A_[1]) * (0.5 - 0.5 * math.cos(math.pi * s)))
                                    for s in (i / 30 for i in range(31))] + [(ox + w - 40, B_[1])]
        kc = ease_in_out(clamp((k - 0.25) / 0.7))
        c.save(); c.clipRect(skia.Rect.MakeXYWH(ox + 40, oy + 100, (w - 80) * kc, 240))
        c.drawPath(chemin(sol + [(ox + w - 40, fond), (ox + 40, fond)], True), peinture("#F0C6A1"))
        for f0 in (0.42, 0.74):
            c.drawPath(chemin([(px, py + (fond - py) * f0) for px, py in sol]), peinture("#D9A27A", 1, trait=2.5))
        c.drawPath(chemin(sol), peinture("#8A4A2C", 1, trait=5))
        c.restore()
        kl = ease_out(clamp((k - 0.8) / 0.4))
        if kl > 0:
            tir = peinture(NUIT, kl, trait=3, tirets=[10, 7])
            c.drawLine(A_[0], A_[1], A_[0], lerp(A_[1], C_[1], kl), tir); c.drawLine(C_[0], C_[1], lerp(C_[0], B_[0], kl), C_[1], tir)
            for (px, py), ang in ((A_, -math.pi / 2), (C_, math.pi / 2), (C_, math.pi), (B_, 0)):
                if (px, py) == B_ and kl < 1: continue
                c.drawPath(chemin([(px + 13 * math.cos(ang), py + 13 * math.sin(ang)), (px + 13 * math.cos(ang + 2.5), py + 13 * math.sin(ang + 2.5)),
                                   (px + 13 * math.cos(ang - 2.5), py + 13 * math.sin(ang - 2.5))], True), peinture(NUIT, kl))
            f = police(27, "Bold")
            c.drawString("dénivelé", A_[0] - 18 - f.measureText("dénivelé"), (A_[1] + C_[1]) / 2 + 10, f, peinture(NUIT, kl))
            c.drawString("distance", (C_[0] + B_[0]) / 2 - f.measureText("distance") / 2, C_[1] + 40, f, peinture(NUIT, kl))
        # compteur, formule, exemple
        tc = self.instant(sc, el.get("compteur"), self.instant(sc, el.get("debut"), 0) + 0.9)
        kn = ease_out(clamp((t_sc - tc) / el.get("duree_compteur", 1.3)))
        if t_sc >= tc - 0.15:
            n = int(round(el.get("valeur", 15) * kn)); fN, fP = police(118, "Black"), police(80, "Black"); s = str(n)
            wn = fN.measureText(s); wP = fP.measureText("%")
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(ox + 34, oy + 382, (wn + wP + 40) * ease_out(clamp((t_sc - tc) / 0.4)), 92), 18, 18),
                        peinture(JAUNE))
            c.drawString(s, ox + 46, oy + 466, fN, peinture(NUIT)); c.drawString("%", ox + 46 + wn + 12, oy + 466, fP, peinture(NUIT))
        kf = clamp((t_sc - tc - 0.45) / 0.4)
        if kf > 0:
            c.drawString(el.get("formule", "dénivelé ÷ distance × 100"), ox + 372, oy + 414, police(31, "Bold"), peinture(NUIT, kf))
            c.drawString(el.get("exemple", "Exemple : 1,5 m de dénivelé sur 10 m"), ox + 372, oy + 456, police(27, "Medium"), peinture("#5A6372", kf))
        td = self.instant(sc, el.get("decisions"), None)
        if td is not None and t_sc >= td:
            fx, fc = ox + 44, police(27, "Bold")
            for i, it in enumerate(el.get("items", ["Terrassements", "Fondations", "Rampes"])):
                kp = clamp((t_sc - td - 0.16 * i) / 0.4)
                wi = fc.measureText(it) + 86
                if kp > 0:
                    s = overshoot(kp); cx, cy = fx + wi / 2, oy + 506
                    c.save(); c.translate(cx, cy); c.scale(s, s); c.translate(-cx, -cy)
                    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(fx, oy + 482, wi, 48), 24, 24), peinture(NUIT))
                    coche(c, fx + 28, oy + 506, 22, _hex(JAUNE), 4.5)
                    c.drawString(it, fx + 54, oy + 516, fc, peinture("#FFFFFF")); c.restore()
                fx += wi + 14
        c.restore(); c.restore(); c.restore()

    def el_annotation(self, c, sc, el, k, a, P):
        """Repère de présentation de chantier (vue drone) : point au sol qui pulse, trait de rappel et étiquette, qui
        suivent la caméra. "chantier": [u, v] ou [u, v, dh] (dh : hauteur au-dessus du terrain, unités monde),
        "decalage": [dx, dy] (étiquette par rapport au point, pixels), "numero" (facultatif),
        "style": "sombre" (défaut), "accent" ou "rouge"."""
        if getattr(self, "d3", None) is not None:
            # vue drone 3D : "ancre" = nom (site3d.Site3D.ancres) ou [x, y] (sol de l'instant) ou [x, y, z] ; "dh" en mètres
            S = self.chantier_etat(getattr(self, "_idx", None), sc, self._t)[0]; site = self.d3.site
            q = el["ancre"]
            if isinstance(q, str): x, y, z = site.ancre(q)
            else: x, y = q[0], q[1]; z = q[2] if len(q) > 2 else site.hauteur(x, y, S["terrassement"])
            pp = P.p(x, y, z + el.get("dh", 0.0))
            if pp is None: return
            X, Y = pp
        else:
            ch = self.monde.chantier
            r = self.chantier_etat(getattr(self, "_idx", None), sc, self._t)[0]["relief"]
            q = el["chantier"]; dh = el.get("dh", q[2] if len(q) > 2 else 0.0)
            X, Y = ch.pt(P, q[0], q[1], r, dh)
        dx, dy = el.get("decalage", [0, -170])
        style = el.get("style", "sombre")
        fond, texte, marque = {"sombre": (NUIT, "#FFFFFF", JAUNE), "accent": (JAUNE, NUIT, NUIT),
                               "rouge": ("#D93A30", "#FFFFFF", "#FFFFFF")}[style]
        taille = el.get("taille", 36); f = police(taille, "ExtraBold"); fn = police(27, "Black")
        num = str(el["numero"]) if el.get("numero") is not None else None
        pad, rn = 26, 21
        w = f.measureText(el["texte"]) + 2 * pad + (2 * rn + 12 if num else 0); h = taille + 34
        lx = min(max(X + dx, w / 2 + 50), W - w / 2 - 50); ly = min(max(Y + dy, 262), 1296)
        if abs(Y - ly) < h / 2 + 12: ax, ay = (lx - w / 2 if X < lx else lx + w / 2), ly    # point à côté : attache latérale
        else: ax, ay = lx, (ly + h / 2 if Y > ly else ly - h / 2)
        kp = clamp(k / 0.25)
        if kp > 0:                                           # point au sol et onde
            ph = (k * 0.85) % 1.0; s = overshoot(kp)
            c.drawCircle(X, Y, 10 + 28 * ph, peinture("#FFFFFF", a * 0.65 * (1 - ph), trait=3))
            c.drawCircle(X, Y, 12 * s, peinture(NUIT, a * 0.6)); c.drawCircle(X, Y, 8.5 * s, peinture(JAUNE, a))
            c.drawCircle(X, Y, 3.5 * s, peinture("#FFFFFF", a))
        kl = ease_out(clamp((k - 0.12) / 0.3))
        if kl > 0:                                           # trait de rappel
            bx, by = lerp(X, ax, kl), lerp(Y, ay, kl)
            c.drawLine(X, Y, bx, by, peinture(NUIT, a * 0.45, trait=8)); c.drawLine(X, Y, bx, by, peinture("#FFFFFF", a, trait=3.4))
        ke = clamp((k - 0.3) / 0.3)
        if ke > 0:                                           # étiquette
            s = overshoot(ke)
            c.save(); c.translate(ax, ay); c.scale(s, s); c.translate(-ax, -ay)
            pt = skia.Paint(); pt.setAlphaf(a * clamp(ke * 1.6)); c.saveLayer(None, pt)
            boite(c, (lx - w / 2, ly - h / 2, w, h), _hex(fond), rayon=h / 2)
            x = lx - w / 2 + pad
            if num:
                c.drawCircle(x + rn, ly, rn, peinture(marque))
                c.drawString(num, x + rn - fn.measureText(num) / 2, ly + 10, fn, peinture(fond)); x += 2 * rn + 12
            c.drawString(el["texte"], x, ly + taille * 0.36, f, peinture(texte))
            c.restore(); c.restore()

    def sons_chantier(self):
        """Bruitages des couches du chantier et des éléments plan / profil (instant absolu, type, volume)."""
        ev = []; S = {k: 0.0 for k in COUCHES}
        for sc in self.scenes:
            d0 = sc["_debut"]
            for k, v in sc.get("chantier", {}).items():
                sp = v if isinstance(v, dict) else {"a": v}
                a = float(v if isinstance(v, (int, float)) else sp.get("a", 1.0)); de = float(sp.get("de", S[k]))
                t0 = d0 + self.instant(sc, sp.get("debut"), 0.0); d = sp.get("duree", 0.9)
                if a > de + 0.01:
                    if k == "relief": ev += [(t0, "grave", 0.9), (t0 + 0.05, "whoosh", 0.35)]
                    elif k in ("fil", "plan_sol"): ev.append((t0, "trace", 0.45))
                    elif k == "tas": ev += [(t0, "grave", 0.5)] + [(t0 + d * (0.12 * i + 0.25), "pop", 0.4) for i in range(3)]
                    elif k == "station": ev.append((t0 + 0.12, "pop", 0.5))
                    elif k == "implantation":
                        ev += [(t0, "trace", 0.4)] + [(t0 + d * kp, "pop", 0.4) for kp in K_PIQUETS] + [(t0 + d * 0.82, "trace", 0.3)]
                    elif k == "pente": ev.append((t0, "glisse", 0.5))
                    elif k == "scan": ev += [(t0, "whoosh", 0.35), (t0 + 0.05, "glisse", 0.4)]
                    elif k == "batiment": ev += [(t0, "grave", 0.6), (t0 + d * 0.5, "whoosh", 0.3), (t0 + d * 0.95, "ding", 0.4)]
                    elif k == "terrassement": ev += [(t0, "grave", 0.85), (t0 + 0.08, "whoosh", 0.35), (t0 + d * 0.9, "pop", 0.3)]
                    elif k == "rampe": ev.append((t0, "glisse", 0.4))
                    elif k == "amenagement": ev += [(t0 + d * (0.1 + 0.13 * i), "pop", 0.32) for i in range(5)] + [(t0 + d, "ding", 0.35)]
                S[k] = a
            for j, el in enumerate(sc.get("elements", [])):
                ty = el.get("type")
                if ty not in ("plan", "profil", "annotation"): continue
                T0 = d0 + self.instant(sc, el.get("debut"), 0.2 + 0.25 * j)
                if ty == "annotation": ev.append((T0 + 0.3, "pop", 0.4)); continue
                if ty == "plan":
                    ev += [(T0, "papier", 0.7), (T0 + 0.35, "trace", 0.35)]
                    tv = self.instant(sc, el.get("vers_sol"), None)
                    if tv is not None: ev.append((d0 + tv, "whoosh", 0.45))
                else:
                    ev.append((T0, "pop", 0.5))
                    tc = self.instant(sc, el.get("compteur"), self.instant(sc, el.get("debut"), 0) + 0.9)
                    ev += [(d0 + tc, "glisse", 0.45), (d0 + tc + el.get("duree_compteur", 1.3), "ding", 0.5)]
                    td = self.instant(sc, el.get("decisions"), None)
                    if td is not None: ev += [(d0 + td + 0.16 * i, "ding", 0.35) for i in range(len(el.get("items", [0, 0, 0])))]
        return ev
