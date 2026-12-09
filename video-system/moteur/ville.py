"""Ville isométrique 2,5D : la « ville des administrations » (idée n°1) à micro-animations (idée n°18).

Le sol (parcelles, routes, rivière) est une image vectorielle à plat, transformée par la caméra. Les volumes
(maisons, administrations, arbres, palmiers, voitures) sont dessinés à chaque image, triés de l'arrière vers l'avant,
ce qui permet de relever le plan en 3D (idée n°2) et de faire circuler les taxis.

Lieux nommés (caméra : "lieu": "conservation") : conservation, cadastre, tribunal, notaire, banque.
Ils entourent l'îlot (2, 3) où se trouve la parcelle de l'histoire [2, 3, 2].
"""
import math, random
import skia
from monde import BLOC, ROUTE, COLS, ROWS, NX, NY, LARGEUR, HAUTEUR, centre, chemin, _hex

ISO_ANGLE, ISO_ECRASEMENT, ISO_HAUTEUR = 45.0, 0.58, 0.82
W_ECRAN, H_ECRAN, H_CAM = 1080, 1920, 0.42

LIEUX = {
    "conservation": dict(bloc=(3, 2), titre="CONSERVATION FONCIÈRE", icone="certificat", mur="#F4EEE2", h=150, taille=(420, 290),
                         toit="plat", drapeau=True, colonnes=6),
    "cadastre": dict(bloc=(3, 3), titre="CADASTRE", icone="cadastre", mur="#DCE7F5", h=125, taille=(380, 270), toit="plat", vitres=True),
    "tribunal": dict(bloc=(1, 3), titre="TRIBUNAL", icone="balance", mur="#EFE6D6", h=140, taille=(410, 290), toit="plat",
                     colonnes=6, fronton=True, drapeau=True),
    "notaire": dict(bloc=(2, 4), titre="NOTAIRE", icone="stylo", mur="#F1E2CF", h=100, taille=(300, 220), toit="pente", toit_coul="#B5473A"),
    "banque": dict(bloc=(1, 2), titre="BANQUE", icone="banque", mur="#E6ECF4", h=175, taille=(330, 290), toit="plat", vitres=True),
}

MURS = ["#F2E8D5", "#EED9B7", "#E8C8B0", "#F4F5F7", "#D9E4F2", "#E7D3C1", "#F0DDC4"]
TOLES = ["#AFB8C6", "#B5473A", "#3F6FB0", "#3F8E62", "#C9792E", "#9AA5B5"]
VOITURES = ["#F2C200", "#F2C200", "#F2C200", "#F4F5F7", "#C8463C", "#3F6FB0", "#8D97A8"]


class Projection:
    """Monde -> écran. iso = 0 : plan vu de dessus ; iso = 1 : vue isométrique (rotation 45°, écrasement, hauteurs).
    lacet : rotation supplémentaire autour de la verticale, en degrés (orbite du drone ; garder ISO_ANGLE*iso + lacet
    entre 10° et 80° pour que les faces visibles du décor restent les mêmes)."""
    def __init__(self, cx, cy, z, iso=0.0, lacet=0.0):
        self.cx, self.cy, self.z, self.iso, self.lacet = cx, cy, z, iso, lacet
        th = math.radians(ISO_ANGLE * iso + lacet); s = 1 - (1 - ISO_ECRASEMENT) * iso
        self.a, self.b, self.c, self.d = math.cos(th), -math.sin(th), s * math.sin(th), s * math.cos(th)
        self.kh = ISO_HAUTEUR * iso
        self.ox, self.oy = W_ECRAN / 2, H_ECRAN * H_CAM

    def p(self, x, y, h=0.0):
        dx, dy = x - self.cx, y - self.cy
        return (self.ox + self.z * (self.a * dx + self.b * dy), self.oy + self.z * (self.c * dx + self.d * dy - self.kh * h))

    def inverse(self, X, Y):
        u, v = (X - self.ox) / self.z, (Y - self.oy) / self.z
        det = self.a * self.d - self.b * self.c
        return (self.cx + (self.d * u - self.b * v) / det, self.cy + (-self.c * u + self.a * v) / det)

    def appliquer(self, c):
        """Transformation du canevas pour dessiner le sol en coordonnées monde."""
        c.translate(self.ox, self.oy); c.scale(self.z, self.z)
        m = skia.Matrix(); m.setAll(self.a, self.b, 0, self.c, self.d, 0, 0, 0, 1); c.concat(m)
        c.translate(-self.cx, -self.cy)


# ------------------------------------------------------------------ préparation (une fois)
def _rect(cx, cy, w, h, ang=0.0):
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    return [(cx + ca * x - sa * y, cy + sa * x + ca * y) for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]


def _dans(poly, x, y):
    dedans = False
    for i in range(len(poly)):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % len(poly)]
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0: dedans = not dedans
    return dedans


def preparer_ville(m, graine):
    rnd = random.Random(graine + 1000)          # générateur séparé : le plan de base reste identique au style v1
    opt = m.options
    nus = {tuple(r) for r in opt.get("terrains_nus", [])}
    lieux_cfg = {k: dict(v) for k, v in LIEUX.items()}
    for k, v in opt.get("lieux", {}).items(): lieux_cfg.setdefault(k, {}).update(v)
    blocs_lieux = {tuple(v["bloc"]): k for k, v in lieux_cfg.items()}
    cfg_ch = opt.get("chantier")
    bloc_ch = tuple(cfg_ch.get("bloc", (3, 5))) if cfg_ch else None
    if cfg_ch:
        from chantier import Chantier          # terrain en pente de la vidéo d'implantation (chantier.py)
        m.chantier = Chantier(cfg_ch)

    def parcelle_de(x, y):
        bx, by = int(x // BLOC), int(y // BLOC)
        for k in range(NX * NY):
            p = m.parcelles.get((bx, by, k))
            if p and _dans(p, x, y): return (bx, by, k)
        return None

    m.lieux, m.bat3d, m.arbres3d = {}, [], []
    for nom, L in lieux_cfg.items():
        bx, by = L["bloc"]; w, d = L["taille"]
        cx, cy = bx * BLOC + BLOC / 2, by * BLOC + BLOC / 2 - 40
        pts = _rect(cx, cy, w, d)
        L.update(nom=nom, centre=(cx, cy), pts=pts, lieu=True, id=len(m.bat3d), toit_coul=L.get("toit_coul", "#D5DBE5"))
        m.lieux[nom] = L; m.bat3d.append(L)
        for (ox, oy) in ((-1, 1), (1, 1), (-1, -1), (1, -1)):        # palmiers aux coins de l'esplanade
            m.arbres3d.append(dict(x=bx * BLOC + BLOC / 2 + ox * (BLOC / 2 - 75), y=by * BLOC + BLOC / 2 + oy * (BLOC / 2 - 75),
                                   r=20, type="palmier", ph=rnd.random() * 6))
    for (x, y, w, h, ang) in m.batiments:
        ref = parcelle_de(x, y)
        if ref is None or ref in nus or (ref[0], ref[1]) in blocs_lieux or (ref[0], ref[1]) == bloc_ch: continue
        haut = 42 if rnd.random() < 0.65 else 82
        pente = rnd.random() < 0.7
        m.bat3d.append(dict(pts=_rect(x, y, w * 1.25, h * 1.25, ang), centre=(x, y), h=haut, mur=rnd.choice(MURS),
                            toit="pente" if pente else "plat", toit_coul=rnd.choice(TOLES) if pente else "#D3D9E3",
                            id=len(m.bat3d), lieu=False))
    for (x, y, r) in m.arbres:
        ref = parcelle_de(x, y)
        if ref is None or ref in nus or (ref[0], ref[1]) in blocs_lieux or (ref[0], ref[1]) == bloc_ch: continue
        m.arbres3d.append(dict(x=x, y=y, r=r, type="palmier" if rnd.random() < 0.35 else "manguier", ph=rnd.random() * 6))
    for b in m.bat3d:
        xs = [p[0] for p in b["pts"]]; ys = [p[1] for p in b["pts"]]
        b["rayon"] = max(max(xs) - min(xs), max(ys) - min(ys))
    # taxis et voitures : chacun sur une route, dans un sens
    m.voitures = []
    for i in range(18):
        vertical = rnd.random() < 0.5
        idx = rnd.randint(1, (COLS if vertical else ROWS) - 1)
        sens = rnd.choice((-1, 1))
        m.voitures.append(dict(vertical=vertical, axe=idx * BLOC + sens * 17, sens=sens, v=rnd.uniform(70, 130),
                               o=rnd.uniform(0, 6000), coul=rnd.choice(VOITURES)))
    m.nus = nus
    m.picture_sol = _sol(m, nus, blocs_lieux, bloc_ch)


def _sol(m, nus, blocs_lieux, bloc_ch=None):
    pal = m.pal
    rec = skia.PictureRecorder(); c = rec.beginRecording(skia.Rect.MakeWH(LARGEUR, HAUTEUR))
    c.drawRect(skia.Rect.MakeWH(LARGEUR, HAUTEUR), skia.Paint(Color=_hex("#0E1E55")))
    pc = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3, Color=skia.Color(255, 255, 255, 14))
    for k in range(26):
        p = skia.Path(); r0 = 140 + k * 120
        for a in range(0, 361, 4):
            rad = math.radians(a); r = r0 + 40 * math.sin(3 * rad + k * .7) + 22 * math.sin(5 * rad - k * .3)
            (p.moveTo if a == 0 else p.lineTo)(LARGEUR * 0.35 + r * math.cos(rad), HAUTEUR * 0.45 + r * 1.2 * math.sin(rad))
        p.close(); c.drawPath(p, pc)
    trottoir = skia.Paint(AntiAlias=True, Color=_hex("#2B3F86"))
    for by in range(ROWS):
        for bx in range(COLS):
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(bx * BLOC + ROUTE / 2 - 10, by * BLOC + ROUTE / 2 - 10,
                                                                  BLOC - ROUTE + 20, BLOC - ROUTE + 20), 18, 18), trottoir)
    fill = skia.Paint(AntiAlias=True, Color=_hex("#1A3277"))
    trait = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.5, Color=skia.Color(255, 255, 255, 60))
    laterite = skia.Paint(AntiAlias=True, Color=_hex("#B8653C"))
    rnd = random.Random(5)
    if bloc_ch:      # chantier : un seul terrain de latérite (le relief est dessiné par chantier.py)
        bx, by = bloc_ch
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(bx * BLOC + ROUTE / 2, by * BLOC + ROUTE / 2, BLOC - ROUTE, BLOC - ROUTE), 12, 12),
                    skia.Paint(AntiAlias=True, Color=_hex("#9A5232")))
    for ref, poly in m.parcelles.items():
        if (ref[0], ref[1]) in blocs_lieux or (ref[0], ref[1]) == bloc_ch: continue
        p = chemin(poly)
        if ref in nus:
            c.drawPath(p, laterite)
            c.save(); c.clipPath(p, skia.ClipOp.kIntersect, True)
            cx, cy = centre(poly)
            for _ in range(140):
                c.drawCircle(cx + rnd.uniform(-170, 170), cy + rnd.uniform(-130, 130), rnd.uniform(2, 5),
                             skia.Paint(AntiAlias=True, Color=skia.Color(120, 60, 30, 90) if rnd.random() < .5 else skia.Color(230, 150, 100, 80)))
            for _ in range(10):
                gx, gy = cx + rnd.uniform(-150, 150), cy + rnd.uniform(-110, 110)
                c.drawCircle(gx, gy, rnd.uniform(10, 18), skia.Paint(AntiAlias=True, Color=skia.Color(90, 150, 70, 150)))
            c.restore()
            c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3, Color=skia.Color(255, 230, 200, 110)))
        else:
            c.drawPath(p, fill); c.drawPath(p, trait)
    # esplanades des administrations
    for (bx, by), nom in blocs_lieux.items():
        x0, y0 = bx * BLOC + ROUTE / 2, by * BLOC + ROUTE / 2; w = BLOC - ROUTE
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, y0, w, w), 12, 12), skia.Paint(AntiAlias=True, Color=_hex("#3A5299")))
        pav = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2, Color=skia.Color(255, 255, 255, 22))
        for i in range(1, 12):
            c.drawLine(x0 + i * w / 12, y0, x0 + i * w / 12, y0 + w, pav); c.drawLine(x0, y0 + i * w / 12, x0 + w, y0 + i * w / 12, pav)
        gazon = skia.Paint(AntiAlias=True, Color=_hex("#3E8E5E", 200))
        for (ox, oy) in ((0, 0), (w - 120, 0), (0, w - 120), (w - 120, w - 120)):
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0 + ox + 10, y0 + oy + 10, 110, 110), 22, 22), gazon)
        c.drawRect(skia.Rect.MakeXYWH(x0 + w / 2 - 50, y0 + w * 0.62, 100, w * 0.38), skia.Paint(AntiAlias=True, Color=_hex("#4A63AA")))
    tir = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4, Color=skia.Color(255, 255, 255, 55),
                     PathEffect=skia.DashPathEffect.Make([30, 24], 0))
    for bx in range(COLS + 1): c.drawLine(bx * BLOC, 0, bx * BLOC, HAUTEUR, tir)
    for by in range(ROWS + 1): c.drawLine(0, by * BLOC, LARGEUR, by * BLOC, tir)
    c.drawPath(m.riviere, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=110,
                                     StrokeCap=skia.Paint.kRound_Cap, Color=_hex("#2C77C0", 210)))
    c.drawPath(m.riviere, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=60,
                                     StrokeCap=skia.Paint.kRound_Cap, Color=_hex("#4C97DC", 120)))
    return rec.finishRecordingAsPicture()


# ------------------------------------------------------------------ dessin des volumes (à chaque image)
_peintures = {}
def _peint(col):
    p = _peintures.get(col)
    if p is None: p = _peintures[col] = skia.Paint(AntiAlias=True, Color=col)
    return p

def _ombre(hexa, k):
    h = hexa.lstrip("#"); k = max(0.0, min(1.08, k))
    return skia.Color(*(min(255, int(int(h[i:i + 2], 16) * k)) for i in (0, 2, 4)))

def _poly(c, pts, col):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    p.close(); c.drawPath(p, _peint(col))


def _boite(c, P, b, T):
    pts, h = b["pts"], b["h"]; z = P.z
    base = [P.p(x, y, 0) for x, y in pts]; top = [P.p(x, y, h) for x, y in pts]
    aire = sum(base[i][0] * base[(i + 1) % 4][1] - base[(i + 1) % 4][0] * base[i][1] for i in range(4))
    faces = []
    for i in range(4):
        (ax, ay), (bx2, by2) = base[i], base[(i + 1) % 4]; ex, ey = bx2 - ax, by2 - ay
        nx, ny = (ey, -ex) if aire > 0 else (-ey, ex); n = math.hypot(nx, ny) or 1
        faces.append((ny / n, nx / n))
    eleve = P.kh * h * z > 0.8
    pente = b["toit"] == "pente"
    # côtés longs / courts (toit à deux pans)
    L = [math.dist(pts[i], pts[(i + 1) % 4]) for i in range(4)]
    o = 0 if L[0] >= L[1] else 1
    if eleve:
        for i in range(4):
            ny, nx = faces[i]
            if ny <= 0.02: continue
            j = (i + 1) % 4
            col = _ombre(b["mur"], 0.95 - 0.17 * nx)
            _poly(c, [base[i], base[j], top[j], top[i]], col)
            _details_mur(c, P, b, i, j, ny, faces, T)
    # toit
    if pente and eleve:
        q = [pts[(o + k) % 4] for k in range(4)]; Tq = [P.p(x, y, h) for x, y in q]
        rh = min(min(L) * 0.42, 48)
        m12 = ((q[1][0] + q[2][0]) / 2, (q[1][1] + q[2][1]) / 2); m30 = ((q[3][0] + q[0][0]) / 2, (q[3][1] + q[0][1]) / 2)
        R1, R2 = P.p(*m12, h + rh), P.p(*m30, h + rh)
        fA = faces[o % 4][0] > 0.02          # le long pan côté q0-q1 fait-il face à la caméra ?
        pans = [([Tq[0], Tq[1], R1, R2], fA), ([Tq[2], Tq[3], R2, R1], not fA)]
        pans.sort(key=lambda p: p[1])         # pan arrière d'abord
        pan_arr, pan_av = pans[0][0], pans[1][0]
        _poly(c, pan_arr, _ombre(b["toit_coul"], 0.72))
        for (k1, k2, R, fi) in ((1, 2, R1, (o + 1) % 4), (3, 0, R2, (o + 3) % 4)):
            if faces[fi][0] > 0.02: _poly(c, [Tq[k1], Tq[k2], R], _ombre(b["mur"], 0.95 - 0.17 * faces[fi][1]))
        _poly(c, pan_av, _ombre(b["toit_coul"], 1.0))
        if z > 0.85:      # ondulations de la tôle
            ln = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=max(1.0, 1.4 * z), Color=_ombre(b["toit_coul"], 0.8))
            a0, a1, r0, r1 = pan_av[0], pan_av[1], pan_av[3], pan_av[2]
            n = max(4, int(math.dist(a0, a1) / (9 * z)))
            for k in range(1, n):
                u = k / n
                c.drawLine(a0[0] + (a1[0] - a0[0]) * u, a0[1] + (a1[1] - a0[1]) * u, r0[0] + (r1[0] - r0[0]) * u, r0[1] + (r1[1] - r0[1]) * u, ln)
    else:
        _poly(c, top, _ombre(b["toit_coul"], 1.0))
        cx = sum(p[0] for p in top) / 4; cy = sum(p[1] for p in top) / 4
        _poly(c, [(cx + (x - cx) * 0.86, cy + (y - cy) * 0.86) for x, y in top], _ombre(b["toit_coul"], 0.88))
        if pente:      # vu de dessus : faîtage
            q = [top[(o + k) % 4] for k in range(4)]
            c.drawLine((q[1][0] + q[2][0]) / 2, (q[1][1] + q[2][1]) / 2, (q[3][0] + q[0][0]) / 2, (q[3][1] + q[0][1]) / 2,
                       skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=max(1, 3 * z), Color=_ombre(b["toit_coul"], 0.7)))
    if b.get("lieu"): _lieu_details(c, P, b, T, top)


def _details_mur(c, P, b, i, j, ny, faces, T):
    pts, h, z = b["pts"], b["h"], P.z
    (x0, y0), (x1, y1) = pts[i], pts[j]
    larg = math.dist(P.p(x0, y0), P.p(x1, y1))
    if larg < 24 or P.kh * z * h < 18: return
    def Q(u, v): return P.p(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, v)
    L = math.dist(pts[i], pts[j])
    face_av = ny >= max(f[0] for f in faces) - 1e-6
    if b.get("lieu"):
        if b.get("colonnes") and face_av:
            n = b["colonnes"]
            for k in range(n):
                u = 0.12 + 0.76 * k / (n - 1); du = 9 / L
                _poly(c, [Q(u - du, 0), Q(u + du, 0), Q(u + du, h * 0.74), Q(u - du, h * 0.74)], _ombre("#FFFFFF", 0.98))
                _poly(c, [Q(u + du * 0.3, 0), Q(u + du, 0), Q(u + du, h * 0.74), Q(u + du * 0.3, h * 0.74)], _ombre("#D8DCE4", 1))
            _poly(c, [Q(0.06, h * 0.74), Q(0.94, h * 0.74), Q(0.94, h * 0.86), Q(0.06, h * 0.86)], _ombre("#FFFFFF", 0.96))
            _poly(c, [Q(0.40, 0), Q(0.60, 0), Q(0.60, h * 0.42), Q(0.40, h * 0.42)], _ombre("#3B2A20", 1))
            return
        if b.get("vitres"):
            rangs = int(h / 34); cols = int(L / 42)
            for e in range(rangs):
                for k in range(cols):
                    u0, u1 = (k + 0.18) / cols, (k + 0.82) / cols; v0 = 12 + e * 34; v1 = v0 + 24
                    if v1 > h - 8: continue
                    _poly(c, [Q(u0, v0), Q(u1, v0), Q(u1, v1), Q(u0, v1)], _ombre("#5E93CF" if (k + e) % 3 else "#8FC0EA", 1))
            if face_av: _poly(c, [Q(0.42, 0), Q(0.58, 0), Q(0.58, 40), Q(0.42, 40)], _ombre("#22304F", 1))
            return
    etages = max(1, int(h / 42)); ncol = max(1, int(L / 56))
    for e in range(etages):
        for k in range(ncol):
            u = (k + 0.5) / ncol; du = 9 / L; v0 = e * 42 + 15; v1 = v0 + 17
            if v1 > h - 5: continue
            if face_av and e == 0 and k == ncol // 2 and not b.get("lieu"):
                _poly(c, [Q(u - du * 1.1, 0), Q(u + du * 1.1, 0), Q(u + du * 1.1, 28), Q(u - du * 1.1, 28)], _ombre("#5A3A28", 1))
                continue
            allume = (b["id"] * 7 + i * 3 + e * 5 + k * 11) % 10 < 3
            _poly(c, [Q(u - du, v0), Q(u + du, v0), Q(u + du, v1), Q(u - du, v1)], _ombre("#FFD36B" if allume else "#2C4A86", 1))


def _lieu_details(c, P, b, T, top):
    z = P.z; h = b["h"]; cx, cy = b["centre"]
    if b.get("fronton") and P.kh * z * h > 18:
        pts = b["pts"]
        # fronton triangulaire au-dessus de la façade sud (côté pts[2] -> pts[3])
        (x0, y0), (x1, y1) = pts[3], pts[2]
        A, B = P.p(x0 + (x1 - x0) * 0.04, y0, h), P.p(x0 + (x1 - x0) * 0.96, y1, h); S = P.p((x0 + x1) / 2, y0, h + 60)
        _poly(c, [A, B, S], _ombre("#FFFFFF", 0.97))
        _poly(c, [(A[0] + (S[0] - A[0]) * 0.2 + (B[0] - A[0]) * 0.1, A[1] + (S[1] - A[1]) * 0.2), (B[0] - (B[0] - A[0]) * 0.1 + (S[0] - B[0]) * 0.2, B[1] + (S[1] - B[1]) * 0.2),
                  (S[0], S[1] + (A[1] - S[1]) * 0.25)], _ombre("#E5DCCB", 1))
    if b.get("drapeau") and P.kh > 0.1:
        x0, y0 = b["pts"][3]
        bas, haut = P.p(x0 + 30, y0 - 30, h), P.p(x0 + 30, y0 - 30, h + 95)
        c.drawLine(*bas, *haut, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=max(1.2, 3 * z), Color=_hex("#D8DCE4")))
        fw, fh = 54 * z, 34 * z
        for k, col in enumerate(("#007A5E", "#CE1126", "#FCD116")):
            ond = math.sin(T * 4 + k * 0.9) * 3 * z
            _poly(c, [(haut[0] + fw * k / 3, haut[1] + ond), (haut[0] + fw * (k + 1) / 3, haut[1] + ond * 1.3),
                      (haut[0] + fw * (k + 1) / 3, haut[1] + fh + ond * 1.3), (haut[0] + fw * k / 3, haut[1] + fh + ond)], _hex(col))
        if fw > 14:
            from dessins import _etoile
            ond = math.sin(T * 4 + 0.9) * 3 * z
            c.drawPath(_etoile(haut[0] + fw / 2, haut[1] + fh / 2 + ond * 1.15, fh * 0.22, fh * 0.09), _peint(_hex("#FCD116")))


def enseigne(c, P, b, alpha=1.0, mise_en_avant=0.0):
    """Enseigne verticale au-dessus d'une administration (toujours lisible, face caméra)."""
    from dessins import dessine_icone
    z = P.z; cx, cy = b["centre"]
    X, Y = P.p(cx, cy, b["h"] + (60 if b.get("fronton") else 0) + 20)
    fs = min(44.0, 30 * z) * (1 + 0.15 * mise_en_avant)
    pt = skia.Paint(); pt.setAlphaf(alpha); c.saveLayer(None, pt)
    if fs < 15:
        r = max(13.0, 30 * z)
        c.drawCircle(X, Y - r, r, _peint(_hex("#0D1B4B"))); c.drawCircle(X, Y - r, r * 0.86, _peint(_hex("#F2B705")))
        dessine_icone(c, b["icone"], X, Y - r, r * 1.15, _hex("#0D1B4B"), epaisseur=9, coul_plein=_hex("#0D1B4B"))
        c.restore(); return
    from dessins import police
    f = police(fs, "ExtraBold"); tw = f.measureText(b["titre"]); ic = fs * 1.25
    w, hh = tw + ic + fs * 1.4, fs * 1.75
    x0, y0 = X - w / 2, Y - hh - fs * 0.9
    poteau = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=max(2, fs * 0.12), Color=_hex("#0D1B4B"))
    c.drawLine(X - w * 0.3, y0 + hh, X - w * 0.3, Y, poteau); c.drawLine(X + w * 0.3, y0 + hh, X + w * 0.3, Y, poteau)
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, y0, w, hh), hh * 0.28, hh * 0.28)
    c.drawRRect(rr.makeOffset(0, fs * 0.12) if hasattr(rr, "makeOffset") else rr, _peint(skia.Color(0, 0, 0, 80)))
    c.drawRRect(rr, _peint(_hex("#0D1B4B")))
    c.drawRRect(rr, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=max(1.5, fs * 0.08),
                               Color=_hex("#F2B705") if mise_en_avant > 0.5 else skia.Color(255, 255, 255, 90)))
    dessine_icone(c, b["icone"], x0 + fs * 0.7 + ic / 2, y0 + hh / 2, ic, _hex("#F2B705"), epaisseur=9)
    c.drawString(b["titre"], x0 + fs * 0.9 + ic, y0 + hh / 2 + fs * 0.36, f, _peint(_hex("#FFFFFF")))
    c.restore()


def _arbre(c, P, a, T):
    z = P.z; X, Y = P.p(a["x"], a["y"]); r = a["r"]
    c.drawOval(skia.Rect.MakeXYWH(X - r * z * 1.2, Y - r * z * 0.4, r * z * 2.4, r * z * 0.8), _peint(skia.Color(0, 0, 0, 55)))
    if a["type"] == "palmier":
        hx, hy = P.p(a["x"], a["y"], 78); sw = math.sin(T * 1.3 + a["ph"]) * 2.5 * z
        tr = skia.Path(); tr.moveTo(X, Y); tr.quadTo(X + 6 * z, (Y + hy) / 2, hx + sw, hy)
        c.drawPath(tr, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=max(1.2, 6 * z), StrokeCap=skia.Paint.kRound_Cap,
                                  Color=_hex("#8A6240")))
        for k in range(7):
            ang = k * 2 * math.pi / 7 + a["ph"] + math.sin(T * 1.7 + a["ph"] + k) * 0.06
            L = 44 * z; ex, ey = hx + sw + math.cos(ang) * L, hy + math.sin(ang) * L * 0.55 + 10 * z
            f = skia.Path(); f.moveTo(hx + sw, hy); f.quadTo(hx + sw + math.cos(ang) * L * 0.6, hy + math.sin(ang) * L * 0.33 - 12 * z, ex, ey)
            c.drawPath(f, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=max(1.5, 9 * z), StrokeCap=skia.Paint.kRound_Cap,
                                     Color=_hex("#2F8F55" if k % 2 else "#45B06A")))
        c.drawCircle(hx + sw, hy + 4 * z, max(1, 5 * z), _peint(_hex("#6B4A2A")))
    else:
        hx, hy = P.p(a["x"], a["y"], 16 + r)
        if P.kh > 0.05:
            c.drawLine(X, Y, hx, hy, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=max(1.2, 6 * z), Color=_hex("#7A5232")))
        R = r * z * 1.25
        c.drawCircle(hx, hy, R, _peint(_hex("#2E7D4F"))); c.drawCircle(hx - R * 0.25, hy - R * 0.25, R * 0.68, _peint(_hex("#46A865")))


def _voiture(c, P, v, T):
    L = LARGEUR if not v["vertical"] else HAUTEUR
    s = (v["o"] + v["sens"] * v["v"] * T) % L
    if v["vertical"]: cx, cy, ang = v["axe"], s, 90
    else: cx, cy, ang = s, v["axe"], 0
    corps = dict(pts=_rect(cx, cy, 52, 26, ang), h=13, mur=v["coul"], toit="plat", toit_coul=v["coul"], id=0, lieu=False)
    _boite_simple(c, P, corps["pts"], 0, 13, v["coul"], v["coul"])
    _boite_simple(c, P, _rect(cx - (4 if not v["vertical"] else 0) * v["sens"], cy - (4 if v["vertical"] else 0) * v["sens"], 28, 22, ang), 13, 24,
                  "#BFD9F2", v["coul"])


def _boite_simple(c, P, pts, h0, h1, mur, toit):
    base = [P.p(x, y, h0) for x, y in pts]; top = [P.p(x, y, h1) for x, y in pts]
    aire = sum(base[i][0] * base[(i + 1) % 4][1] - base[(i + 1) % 4][0] * base[i][1] for i in range(4))
    if P.kh * P.z * (h1 - h0) > 0.6:
        for i in range(4):
            (ax, ay), (bx2, by2) = base[i], base[(i + 1) % 4]; ex, ey = bx2 - ax, by2 - ay
            nx, ny = (ey, -ex) if aire > 0 else (-ey, ex); n = math.hypot(nx, ny) or 1
            if ny / n > 0.02: _poly(c, [base[i], base[(i + 1) % 4], top[(i + 1) % 4], top[i]], _ombre(mur, 0.9 - 0.2 * nx / n))
    _poly(c, top, _ombre(toit, 1.02))


def dessine_ville(c, m, P, T, extras=(), enseignes=True, lieux_avant=()):
    """Volumes de la ville, de l'arrière vers l'avant. extras : [(x, y, fonction(c, P))] (panneaux, objets au sol)."""
    W, H = W_ECRAN, H_ECRAN; z = P.z; items = []
    mg = 220
    for b in m.bat3d:
        X, Y = P.p(*b["centre"]); r = b["rayon"] * z
        if -mg - r < X < W + mg + r and -mg - r - b["h"] * z < Y < H + mg + r: items.append((Y, 0, b))
    for a in m.arbres3d:
        X, Y = P.p(a["x"], a["y"])
        if -mg < X < W + mg and -mg < Y < H + mg: items.append((Y, 1, a))
    for v in m.voitures:
        L = LARGEUR if not v["vertical"] else HAUTEUR; s = (v["o"] + v["sens"] * v["v"] * T) % L
        X, Y = P.p(*((v["axe"], s) if v["vertical"] else (s, v["axe"])))
        if -mg < X < W + mg and -mg < Y < H + mg: items.append((Y, 2, v))
    for k, (x, y, fn) in enumerate(extras):
        items.append((P.p(x, y)[1] + 0.5, 3, fn))
    items.sort(key=lambda it: (it[0], it[1]))
    for _, ty, o in items:
        if ty == 0: _boite(c, P, o, T)
        elif ty == 1: _arbre(c, P, o, T)
        elif ty == 2: _voiture(c, P, o, T)
        else: o(c, P)
    if enseignes:
        for nom, b in m.lieux.items():
            X, Y = P.p(*b["centre"])
            if -300 < X < W + 300 and -300 < Y < H + 300:
                enseigne(c, P, b, mise_en_avant=1.0 if nom in lieux_avant else 0.0)
