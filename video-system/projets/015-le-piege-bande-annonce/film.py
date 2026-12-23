"""015 · « Le piège », bande-annonce (28 s, 24 images par seconde, 96 à la noire : 15 images par temps).

  python3 projets/015-le-piege-bande-annonce/film.py voir 0.5 3.9 …   images fixes -> sortie/015-…/voir.jpg
  python3 projets/015-le-piege-bande-annonce/film.py rendre           film complet, son compris -> sortie/015-…/video.mp4

Images de terrain du propriétaire (004 et sa Page), sols en 3D rendus par Blender (blender/), mots posés par moteur/cinema.py.
Voix du Nord, demandée par le propriétaire pour ce film ; instants des mots dans audio/calage.json, communs à l'image et au son."""
import json, math, os, subprocess, sys
from functools import lru_cache
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(ICI)); sys.path.insert(0, os.path.join(R, "moteur"))
import cv2, skia
import cinema as C
import lettres as L
from cinema import W, H, calque, geant, italique, poser, devant, peindre, vers, cadrer, main_levee, bouger, teinte
from geant import fluide, vif
from outils import clamp, ease_in_out, lerp

FPS = 24; M = os.path.join(ICI, "medias"); M4 = os.path.join(R, "projets", "004-leve-bornes-courbes-niveau", "medias"); SORTIE = os.path.join(R, "sortie", os.path.basename(ICI))
plan = lru_cache(None)(lambda f, ms=None, **k: C.Plan(f, ms, **k))
photo = lru_cache(None)(lambda f, filtre=C.SOLEIL: C.lire(f, filtre)[0])
gris = lru_cache(None)(lambda f: C.lire(f, masque=True)[0])
CAL = json.load(open(os.path.join(ICI, "audio", "calage.json"), encoding="utf-8"))      # premières images des scènes, instants des mots (s)
DEB = CAL["scenes"]; TOTAL = CAL["total"]


def w(mot, i): return CAL["mots"][mot] - DEB[i - 1] / FPS                       # instant d'un mot depuis le début de la scène i


k_ = lambda t, a, d: clamp((t - a) / d)                                         # avancement entre a et a + d


def mots(c, t, lignes, taille, col, x, y, pas, ombre=0.5, aligne="gauche"):
    """Mots en italique qui arrivent un à un, flous, en montant, sur l'instant où la voix les dit : [(mot, instant)] par ligne."""
    f = L.police_geante(taille); esp = f.measureText(" ")
    for i, lg in enumerate(lignes):
        tot = sum(f.measureText(m) for m, _ in lg) + esp * (len(lg) - 1); cx = x if aligne == "gauche" else x - tot if aligne == "droite" else x - tot / 2
        for m, a in lg:
            k = k_(t, a, 0.20); e = fluide(k, 3)
            if k > 0: italique(c, m, cx, y + i * pas + 30 * (1 - e), taille, col, alpha=clamp(k * 2), flou=(1 - e) * taille * 0.10, ombre=ombre)
            cx += f.measureText(m) + esp


def mot_choc(c, texte, x, y, larg, col, k, etire=1.0, **o):
    """Mot géant qui frappe l'écran : il arrive trop grand, s'écrase, puis se pose."""
    if k <= 0: return
    s = 1 + 0.42 * (1 - fluide(k, 5)); c.save(); c.translate(x + larg / 2, y - 100); c.scale(s, s); c.translate(-x - larg / 2, -y + 100); geant(c, texte, x, y, larg, col, etire, alpha=clamp(k * 5), **o); c.restore()


def profondeur(img, ms, flou=9.0, sombre=0.86):
    """Faible profondeur de champ : le décor passe flou et un peu plus sombre, le sujet reste net."""
    d = cv2.GaussianBlur(cv2.resize(img, (W // 2, H // 2), interpolation=cv2.INTER_AREA), (0, 0), flou / 2); return devant((cv2.resize(d, (W, H)) * sombre).astype(np.uint8), img, ms)


def secousse(t, coups, amp=16.0):
    """Décalage d'image après chaque coup."""
    x = y = 0.0
    for a, g in coups:
        if t >= a: e = g * amp * math.exp(-(t - a) * 11); x += e * math.sin((t - a) * 95 + a); y += e * math.cos((t - a) * 81)
    return x, y


# ---------------------------------------------------------------- 1. « Un terrain se voit. » : le mot se dresse derrière l'homme à la canne
@lru_cache(None)
def suivi1(): return [np.eye(3) * 0.45 + T * 0.55 for T in C.suivi(plan(f"{M4}/marche.mp4", f"{M}/marche.masque.mp4"), (0, 0, W, 760))]


def scene1(t):
    p = t * FPS * 0.58; img, ms = plan(f"{M4}/marche.mp4", f"{M}/marche.masque.mp4")[p]
    cq = calque(lambda c: geant(c, "TERRAIN", 30, 668, 1010, "blanc", etire=1.62))
    o = devant(poser(img.copy(), bouger(cq, C.entre_matrices(suivi1(), p))), img, ms)
    o = poser(o, calque(lambda c: (italique(c, "Un", 40, 188, 128, "blanc", ombre=0.5), italique(c, "se voit.", 36, 1010, 205, "jaune", ombre=0.6))))
    return cadrer(o, 1.0 + 0.03 * t / 2.5, 0.6, 0.35)


# ---------------------------------------------------------------- 2. « Un piège, non. » : le sol s'effondre, lettre après lettre (Blender)
SOL = os.path.join(M, "sol")


@lru_cache(None)
def sol(nom):
    """Image rendue par Blender, réchauffée et éclaircie comme les plans de terrain ; le nom est blanchi à la chaux et peint en jaune."""
    o = cv2.cvtColor(cv2.resize(cv2.imread(f"{SOL}/{nom}"), (1296, 2304), interpolation=cv2.INTER_CUBIC), cv2.COLOR_BGR2RGB); v = (np.arange(256) / 255.0) ** 0.80
    o = cv2.LUT(o, np.clip(np.dstack([v * 1.13, v * 1.03, v * 0.84]) * 255, 0, 255).astype(np.uint8))
    if nom == "nom.jpg":
        g = cv2.cvtColor(o, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255; mat = np.clip(g / (cv2.GaussianBlur(g, (0, 0), 30) + 1e-3), 0.35, 1.5)[..., None]
        for m, col in zip(np.load(f"{SOL}/nom.npz")["arr_0"], ((255, 246, 226), (250, 190, 18))):
            a = cv2.warpPerspective(m, np.diag([1.2, 1.2, 1.0]) @ camera_sol(0.55), (1296, 2304)).astype(np.float32)[..., None] / 255 * 0.90; o = np.clip(o * (1 - a) + np.float32(col) * (0.30 + 0.70 * mat) * a, 0, 255).astype(np.uint8)
    return o


def vue_sol(nom, z, dx=0.0, dy=0.0):
    """Le sol vu par la caméra du rendu, agrandi de z (l'image est rendue 1,2 fois trop grande : la poussée reste nette)."""
    s = z / 1.2; return cv2.warpAffine(sol(nom), np.float32([[s, 0, W / 2 - 648 * s + dx], [0, s, H / 2 - 1152 * s + dy]]), (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


@lru_cache(None)
def camera_sol(z=0.0):
    """Homographie du plan du sol, ou de la hauteur z (m), (grille du masque, 1170 × 2080) vers l'écran : la caméra de blender/sol.py."""
    Lx, Hy, ti, D = 13.0, 13.0 * 2080 / 1170, math.radians(13), 11.4; cy, cz, f = -D * math.sin(ti) - 0.15, D * math.cos(ti), 46.5 / 36 * W
    def pr(u, v):
        x, y = -Lx / 2 + Lx * u / 1170, Hy / 2 - Hy * v / 2080; Y, Z = math.cos(ti) * (y - cy) + math.sin(ti) * (z - cz), -math.sin(ti) * (y - cy) + math.cos(ti) * (z - cz)
        return W / 2 + f * x / -Z, H / 2 - f * Y / -Z
    s = [(0, 0), (1170, 0), (1170, 2080), (0, 2080)]; return cv2.getPerspectiveTransform(np.float32(s), np.float32([pr(*p) for p in s]))


@lru_cache(None)
def lettres_sol(): return [cv2.warpPerspective(m, camera_sol(), (W, H)) for m in np.load(f"{SOL}/lettres.npz")["arr_0"]]


@lru_cache(None)
def fumee(graine):
    r = np.random.default_rng(graine); n = sum(cv2.resize(r.random((H // e + 3, W // e + 3)).astype(np.float32), (W // 4, H // 4), interpolation=cv2.INTER_CUBIC) * p for e, p in ((300, .45), (130, .3), (60, .17), (26, .08))); return (n - n.min()) / (n.max() - n.min())


def poussiere(o, t, departs):
    """Nuage de terre qui sort de chaque lettre au moment où elle s'effondre."""
    a = np.zeros((H // 4, W // 4), np.float32)
    for j, d in enumerate(departs):
        u = t - d
        if u <= 0 or u > 2.2: continue
        m = cv2.resize(lettres_sol()[j], (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; s = 3 + 22 * (1 - math.exp(-2.4 * u))
        b = cv2.GaussianBlur(m, (0, 0), s); b = cv2.warpAffine(b, np.float32([[1, 0, 5 * u], [0, 1, -16 * u]]), (W // 4, H // 4)); n = np.roll(fumee(j), (int(-26 * u), int(14 * u)), (0, 1))
        a = np.maximum(a, np.clip(b * 1.9, 0, 1) * np.clip((n - 0.26) * 2.1, 0, 1) * min(1, u / 0.10) * math.exp(-1.55 * u))
    k = cv2.resize(np.clip(a * 0.92, 0, 0.9), (W, H), interpolation=cv2.INTER_LINEAR)[..., None]; return (o * (1 - k) + np.float32([226, 164, 112]) * k).astype(np.uint8)


CHUTES = [0.04 + 2 * j / FPS for j in range(5)]                                  # départ de chaque lettre après le mot « piège »


def scene2(t):
    c0 = round(w("piege", 2) * FPS) / FPS; n = int(round((t - c0) * FPS)); z = 1.10 - 0.10 * ease_in_out(t / (c0 + 0.6)); dx, dy = secousse(t - c0, [(d + 0.17, 0.5 + 0.12 * j) for j, d in enumerate(CHUTES)])
    if n < 0: o = vue_sol("plat.jpg", z)
    elif n < 13: o = vue_sol(f"chute_{n:02d}.jpg", z, dx, dy)
    else: o = vue_sol("trou.jpg", z, dx, dy)
    if t > c0: o = poussiere(o, t - c0, [d + 0.12 for d in CHUTES])
    return poser(o, calque(lambda c: (mots(c, t, [[("Un", w("un2", 2))]], 190, "blanc", 70, 400, 0), mots(c, t, [[("non.", w("non", 2))]], 300, "jaune", 1010, 1500, 0, aligne="droite"))))


# ---------------------------------------------------------------- 3. « Un même terrain peut être vendu trois fois. » : peint sur le mur, puis deux fois au sol
VENTES = [("rouge", [(48, 168), (836, 128), (836, 412), (48, 552)], w("vendu", 3)), ("creme", [(130, 742), (912, 690), (1052, 1064), (18, 1140)], w("trois", 3)), ("jaune", [(58, 1214), (1010, 1136), (1072, 1622), (0, 1722)], w("fois", 3))]


@lru_cache(None)
def vente(j):
    col, q, _ = VENTES[j]; m, h = L.ajuste("VENDU", 1000); s = skia.Surface(1000, int(h) + 2); c = s.getCanvas(); c.clear(skia.ColorTRANSPARENT); C.dessine_mot(c, m, 0, h, h, teinte(col))
    return bouger(s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType), vers(q, (1000, int(h) + 2)))


def scene3(t):
    P = plan(f"{M4}/mur-voisin.mp4"); o = P[min(29, t * FPS * 0.95)][0]; n = sum(t >= v[2] for v in VENTES)
    for j in range(n): o = peindre(o, vente(j), usee=0.22, relief=0.75, graine=3 + j)
    z, cx, cy = [(1.0, 0.5, 0.5), (1.24, 0.40, 0.10), (1.06, 0.5, 0.42), (1.0, 0.5, 0.5)][n]; t0 = VENTES[n - 1][2] if n else 0; dx, dy = secousse(t, [(v[2], 0.9) for v in VENTES], 20); mx, my, r = main_levee(t, 5, 3)
    o = cadrer(o, (z + 0.02 * (t - t0)) * 1.03, cx, cy, dx + mx, dy + my, r)
    if n == 0: o = poser(o, calque(lambda c: mots(c, t, [[("Un", w("un3", 3)), ("même", w("meme", 3))], [("terrain", w("terrain3", 3))], [("peut", w("peut", 3)), ("être", w("etre", 3))]], 215, "blanc", 60, 900, 215, 0.65)))
    return o


# ---------------------------------------------------------------- 4. « On fera les papiers après ? » : la main tendue du vendeur
def scene4(t):
    img, ms = plan(f"{M4}/pointe.mp4", f"{M}/pointe.masque.mp4")[6 + t * FPS * 0.6]; k = k_(t, w("apres", 4), 0.22); o = cadrer(profondeur(img, ms, 12, 0.80), 1.07 + 0.04 * t + 0.03 * ease_in_out(k), 0.52, 0.4)
    o = poser(o, calque(lambda c: mots(c, t, [[("«\u00a0On", w("on", 4)), ("fera", w("fera", 4))], [("les", w("les", 4)), ("papiers", w("papiers", 4))]], 200, "blanc", 540, 900, 215, 0.6, "centre")))
    return poser(o, calque(lambda c: mots(c, t, [[("après\u00a0?\u00a0»", w("apres", 4))]], 238, "jaune", 540, 1360, 0, 0.6, "centre")))


# ---------------------------------------------------------------- 5. « Arrêtez tout. » : arrêt sur image, marquage sur la route
ROUTE = {"ARRÊTEZ": [(170, 742), (676, 742), (932, 1082), (60, 1082)], "TOUT.": [(96, 1148), (752, 1148), (1066, 1700), (-20, 1700)]}


@lru_cache(None)
def marque(m):
    mo, h = L.ajuste(m, 1000); ht = h * 1.28 if "Ê" in m else h; s = skia.Surface(1000, int(ht) + 2); c = s.getCanvas(); c.clear(skia.ColorTRANSPARENT); C.dessine_mot(c, mo, 0, ht, h, teinte("creme"))
    return bouger(s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType), vers(ROUTE[m], (1000, int(ht) + 2)))


def scene5(t):
    o = plan(f"{M4}/route.mp4")[30][0].copy(); g = cv2.cvtColor(o, cv2.COLOR_RGB2GRAY)[..., None].astype(np.float32); s = 1 - 0.62 * k_(t, 0.0, 0.18); o = ((g + (o - g) * s) * (1 - 0.20 * k_(t, 0.0, 0.18))).astype(np.uint8)
    o = peindre(o, marque("ARRÊTEZ"), 0.12, 0.55, 5)
    if t >= w("tout", 5): o = peindre(o, marque("TOUT."), 0.16, 0.7, 6)
    if t < 2 / FPS: o = np.clip(o * 1.55 + 30, 0, 255).astype(np.uint8)
    dx, dy = secousse(t, [(0, 1.0), (w("tout", 5), 1.6)], 22); return (cadrer(o, 1.05 + 0.012 * t, 0.42, 0.62, dx, dy) * (1 - k_(t, (DEB[5] - DEB[4]) / FPS - 0.30, 0.22))).astype(np.uint8)      # noir bref, dans le silence


# ---------------------------------------------------------------- 6. « Une borne, ça se déplace. » : la vraie borne glisse, la canne reste au bon endroit
BAS = 285                                                                       # terre ajoutée sous la photo (reflet du sol seul : la chaussure est plus haut)
VUE = np.float32([[1.25, 0, -1.25 * 118], [0, 1.25, -1.25 * (H + BAS - 1536)]])  # cadrage serré sur la borne


@lru_cache(None)
def borne():
    """À l'écran : (sol sans la borne, trou, image et masque de la borne, contour de la borne, masque des jambes et de la canne)."""
    f = photo(f"{M4}/photo-canne.jpg"); m = gris(f"{M}/borne.masque.png"); z = cv2.dilate((m > 40).astype(np.uint8), np.ones((31, 31), np.uint8)); y, x = np.where(z); x0, x1, y0, y1 = x.min(), x.max(), y.min(), min(y.max(), H - 3)
    s = cv2.copyMakeBorder(f, 0, 40, 0, 0, cv2.BORDER_REFLECT); piece = np.roll(s, -262, 1)[y0:y1, x0:x1]; mz = cv2.erode(z[y0:y1, x0:x1], np.ones((5, 5), np.uint8)) * 255
    fond = cv2.seamlessClone(piece, s, mz, (int((x0 + x1) // 2), int((y0 + y1) // 2)), cv2.NORMAL_CLONE)[:H]
    trou = np.zeros((H + BAS, W), np.float32); cv2.ellipse(trou, (438, 1868), (112, 44), -4, 0, 360, 1.0, -1); trou = cv2.GaussianBlur(trou, (0, 0), 9)
    g = np.concatenate([fond, fond[-BAS:][::-1]]); fl = cv2.GaussianBlur(g, (0, 0), 14); k = np.clip((np.arange(H + BAS) - 1925) / 150, 0, 1)[:, None, None]; g = (g * (1 - k) + fl * k * 0.9).astype(np.uint8)
    e = lambda a, mode=cv2.BORDER_REFLECT: cv2.warpAffine(a, VUE, (W, H), flags=cv2.INTER_CUBIC, borderMode=mode); bas = lambda a: np.concatenate([a, np.zeros((BAS,) + a.shape[1:], a.dtype)])
    ct = max(cv2.findContours((m > 128).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len)[:, 0] @ VUE[:, :2].T + VUE[:, 2]
    return e(g), np.clip(e(trou), 0, 1), e(np.concatenate([f, f[-BAS:][::-1]])), e(bas(cv2.GaussianBlur(m, (0, 0), 1.0)), cv2.BORDER_CONSTANT), ct, e(bas(gris(f"{M}/jambes.masque.png")), cv2.BORDER_CONSTANT)


def scene6(t):
    g, trou, bi, bm, ct, jm = borne(); d0 = w("deplace", 6); u = t - d0; k = 0.0 if u < 0 else 0.42 * vif(clamp(u / 0.20)) + 0.58 * fluide(clamp((u - 0.24) / 0.42), 3); px, py = VUE[:, :2] @ (438, 1868) + VUE[:, 2]
    sol_ = (g * (1 - 0.74 * (trou * min(1, k * 4))[..., None])).astype(np.uint8); o = poser(sol_.copy(), calque(lambda c: mot_choc(c, "BORNE,", 40, 610, 1000, "blanc", k_(t, w("borne", 6) - 0.04, 0.22), 1.18))); o = devant(o, sol_, np.where(np.arange(W) < 340, 0, jm)).astype(np.float32)      # devant le jean, derrière la canne
    Mb = cv2.getRotationMatrix2D((float(px), float(py)), -5.0 * k, 1.0); Mb[:, 2] += (385 * k, -28 * k); a = cv2.warpAffine(bm, Mb, (W, H)).astype(np.float32) / 255; b = cv2.warpAffine(bi, Mb, (W, H), borderMode=cv2.BORDER_REFLECT)
    om = np.roll(cv2.GaussianBlur(a, (0, 0), 18), (12, 30), (0, 1)); o *= (1 - 0.5 * om * min(1, k * 5))[..., None]; o = np.clip(o * (1 - a[..., None]) + b * a[..., None], 0, 255).astype(np.uint8)
    def trace(c):                                                               # la vraie place de la borne reste marquée
        if k > 0.02:
            p = skia.Path(); p.addPoly([skia.Point(float(x), float(y)) for x, y in ct[::4]], True)
            c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=8, Color=teinte("jaune", int(255 * min(1, k * 3))), PathEffect=skia.DashPathEffect.Make([30, 18], -60 * t)))
    o = cadrer(poser(o, calque(trace)), 1.0 + 0.022 * t, 0.5, 0.65)
    o = (o * min(1, 0.25 + t / 0.16)).astype(np.uint8); return poser(o, calque(lambda c: (mots(c, t, [[("Une", w("une", 6))]], 140, "blanc", 44, 232, 0), mots(c, t, [[("ça", w("ca", 6)), ("se", w("se6", 6)), ("déplace.", d0)]], 150, "jaune", 1030, 920, 0, 0.75, "droite"))))


# ---------------------------------------------------------------- 7. « Vous ne voyez pas le piège ? Le voir, » : le même sol, intact ; le relevé le révèle
@lru_cache(None)
def contours():
    """Contours du mot dans le sol, et ses angles vifs : les points que lève le géomètre."""
    m = (np.max(lettres_sol(), 0) > 128).astype(np.uint8); P = [cv2.approxPolyDP(c, 2.0, True)[:, 0].astype(np.float32) for c in cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)[0] if len(c) > 60]; A = []
    for q in P:
        q = cv2.approxPolyDP(q[:, None], 7.0, True)[:, 0]; u, v = np.roll(q, 1, 0) - q, np.roll(q, -1, 0) - q; c = (u * v).sum(1) / (np.linalg.norm(u, axis=1) * np.linalg.norm(v, axis=1) + 1e-6); A += list(q[np.abs(c) < 0.45])
    return P, A


def scene7(t):
    z = 1.07 - 0.07 * ease_in_out(t / 1.6); o = vue_sol("plat.jpg", z); s0 = w("le7", 7) - 0.27; k = ease_in_out(k_(t, s0, 0.62)); y = lerp(1330, 380, k)
    def releve(c):
        if t < s0: return
        c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2, -H / 2); c.save(); c.clipRect(skia.Rect.MakeLTRB(0, y, W, H))
        p = skia.Path(); [p.addPoly([skia.Point(float(a), float(b)) for a, b in q], True) for q in contours()[0]]; p.setFillType(skia.PathFillType.kEvenOdd)
        c.save(); c.clipPath(p, skia.ClipOp.kIntersect, True); c.drawColor(teinte("nuit", 105)); h = skia.Paint(AntiAlias=True, StrokeWidth=5, Color=teinte("jaune", 170)); [c.drawLine(x, 300, x - 1100, 1400, h) for x in range(0, 2300, 34)]; c.restore()
        c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=22, Color=teinte("nuit", 120), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 7)))
        c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=9, Color=teinte("#FFD21F")))
        for a, b in contours()[1]: c.drawCircle(float(a), float(b), 12, skia.Paint(AntiAlias=True, Color=teinte("nuit"))); c.drawCircle(float(a), float(b), 8, skia.Paint(AntiAlias=True, Color=teinte("blanc")))
        c.restore()
        if k < 1:
            sh = skia.GradientShader.MakeLinear([(0, y), (0, y + 190)], [teinte("jaune", 150), teinte("jaune", 0)]); c.drawRect(skia.Rect.MakeLTRB(-60, y, W + 60, y + 190), skia.Paint(Shader=sh)); c.drawRect(skia.Rect.MakeLTRB(-60, y - 5, W + 60, y + 5), skia.Paint(Color=teinte("blanc")))
    o = poser(o, calque(releve))
    return poser(o, calque(lambda c: (mots(c, t, [[("Vous", w("vous", 7)), ("ne", w("ne", 7)), ("voyez", w("voyez", 7))], [("pas", w("pas", 7)), ("le", w("le6", 7)), ("piège\u00a0?", w("piege7", 7))]], 148, "blanc", 540, 285, 156, 0.65, "centre") if t < s0 + 0.1 else None,
                                      mots(c, t, [[("Le", w("le7", 7)), ("voir,", w("voir", 7))]], 270, "jaune", 540, 1560, 0, 0.6, "centre"))))


# ---------------------------------------------------------------- 8. « c'est notre métier. » : gestes du terrain, puis le trépied devant le mot
GESTES = [("p", f"{M}/botte.mp4", 4), ("p", f"{M4}/canne-sol.mp4", 2), ("p", f"{M4}/controleur.mp4", 6), ("p", f"{M4}/fouille.mp4", 34), ("p", f"{M4}/borne-herbes.mp4", 62), ("f", f"{M4}/photo-borne.jpg", 0)]


def scene8(t):
    n = int(round(t * FPS)); d = 30
    if n < d:
        i = min(n // 5, len(GESTES) - 1); g, f, i0 = GESTES[i]; u = n - 5 * i; img = photo(f) if g == "f" else plan(f)[i0 + u][0]
        o = cadrer(img, (2.0 if g == "f" else 1.12) + 0.03 * u, 0.44 if g == "f" else 0.5, 0.2 if g == "f" else 0.5); ms = None
    else: img, ms = plan(f"{M}/trepied.mp4", f"{M}/trepied.masque.mp4")[(n - d) * 0.85]; o = profondeur(img, ms, 7, 0.9)
    k = k_(t, w("metier", 8) - 0.03, 0.20)
    if ms is None: o = poser(o, calque(lambda c: mot_choc(c, "MÉTIER.", 34, 1010, 1012, "blanc", k, 1.5)))
    else: o = devant(poser(o, calque(lambda c: geant(c, "MÉTIER.", 34, 1010, 1012, "blanc", 1.5))), img, ms)
    dx, dy = secousse(t, [(w("metier", 8), 1.0), (d / FPS, 0.7)], 18)
    o = poser(o, calque(lambda c: mots(c, t, [[("c’est", w("cest", 8)), ("notre", w("notre", 8))]], 190, "jaune", 50, 440, 0, 0.65)))
    return cadrer(o, 1.0 + (0.03 * (t - d / FPS) if n >= d else 0), 0.5, 0.45, dx, dy)


# ---------------------------------------------------------------- 9. « Géomètre Topo vérifie votre terrain, et suit votre projet. » : du croquis au chantier
def immeuble(): return plan(f"{M}/immeuble.mp4", f"{M}/immeuble.masque.mp4", filtre=C.SOLEIL + ",eq=gamma=1.16:saturation=1.22:contrast=1.05")      # ciel couvert ce jour-là


@lru_cache(None)
def etats():
    """Le même immeuble en trois matières : croquis au crayon (deux tremblés), plan bleu, aplats ; la quatrième est la vraie image."""
    im = immeuble().im[0]; net = cv2.edgePreservingFilter(cv2.edgePreservingFilter(im, flags=1, sigma_s=45, sigma_r=0.32), flags=1, sigma_s=45, sigma_r=0.32); g = cv2.cvtColor(net, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
    dog = cv2.GaussianBlur(g, (0, 0), 3.2) - cv2.GaussianBlur(g, (0, 0), 1.6); tr = np.clip((dog - 0.010) * 26, 0, 1); f2 = cv2.boxFilter(tr, -1, (41, 41)); tr = tr * np.clip(1.25 - 2.6 * np.clip(f2 - 0.16, 0, 1), 0.10, 1); tr[1300:] *= np.linspace(1, 0.55, H - 1300)[:, None]
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.random.default_rng(5); papier = np.float32(C.usure(9, 60))[..., None] * 14; S = []
    for k in range(2):
        b = [cv2.resize(r.normal(0, 1, (24, 14)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * 2.6 for _ in range(2)]; q = cv2.remap(tr, x + b[0], y + b[1], cv2.INTER_LINEAR)[..., None]
        hach = np.clip(0.42 - g, 0, 0.4)[..., None] * (np.sin((x + y) * 0.30 + k) > 0.35)[..., None] * 1.1; S.append(np.clip((np.float32([246, 240, 226]) - papier) * (1 - np.clip(q * 0.85 + hach, 0, 1)) + np.float32([52, 48, 52]) * np.clip(q * 0.85 + hach, 0, 1), 0, 255).astype(np.uint8))
    gr = ((x % 60 < 2) | (y % 60 < 2))[..., None] * 16.0; bleu = np.clip(np.float32([13, 42, 112]) + gr + papier + np.float32([215, 225, 255]) * tr[..., None] * 0.9, 0, 255).astype(np.uint8)
    p = cv2.resize(cv2.GaussianBlur(net, (0, 0), 3), (270, 480), interpolation=cv2.INTER_AREA).reshape(-1, 3).astype(np.float32); _, e, ce = cv2.kmeans(p, 7, None, (3, 30, 0.5), 3, cv2.KMEANS_PP_CENTERS)
    ce = np.clip((ce - ce.mean(1, keepdims=True)) * 1.7 + ce.mean(1, keepdims=True) * 1.08 + 12, 0, 255); plat = cv2.resize(cv2.medianBlur(ce[e.ravel()].reshape(480, 270, 3).astype(np.uint8), 9), (W, H), interpolation=cv2.INTER_CUBIC); plat = cv2.medianBlur(cv2.medianBlur(plat, 31), 15)
    return S, bleu, plat


def scene9(t):
    n = int(round(t * FPS)); d = int(round(w("projet", 9) * FPS)) - 22              # le géomètre, puis l'immeuble : la vraie image tombe sur « projet »
    if n < d:
        img, ms = photo(f"{M4}/photo-borne.jpg"), gris(f"{M}/geometre.masque.png"); o = profondeur(img, ms, 10, 0.84); z = 1.02 + 0.05 * t
        o = devant(poser(o, calque(lambda c: mot_choc(c, "VÉRIFIE", 322, 1226, 716, "blanc", k_(t, w("verifie", 9) - 0.04, 0.2), 1.95))), img, ms)
        return poser(cadrer(o, z, 0.64, 0.55), calque(lambda c: (mots(c, t, [[("Géomètre", w("geometre", 9)), ("Topo", w("topo", 9))]], 138, "jaune", 540, 320, 0, 0.75, "centre"), mots(c, t, [[("votre", w("votre9", 9)), ("terrain,", w("terrain9", 9))]], 158, "jaune", 1035, 1420, 0, 0.75, "droite"))))
    u = n - d; S, bleu, plat = etats(); P = immeuble()
    if u < 9: o = S[(u // 3) % 2]
    elif u < 16: o = bleu
    elif u < 23: o = plat
    else:
        img, ms = P[(u - 23) * 0.7]; o = profondeur(img, ms, 5, 1.0); o = devant(poser(o, calque(lambda c: mot_choc(c, "PROJET", 54, 1150, 966, "blanc", k_(u, 22, 5), 1.42))), img, ms)
    sombre = u < 9; o = poser(o.copy(), calque(lambda c: (mots(c, t, [[("et", w("et", 9)), ("suit", w("suit", 9))], [("votre", w("votre9b", 9))]], 200, "rouge" if sombre else "jaune", 50, 330, 205, 0.0 if sombre else 0.55))))
    dx, dy = secousse(u / FPS, [(22 / FPS, 1.1)], 18); return cadrer(o, 1.02 + 0.012 * u / FPS, 0.5, 0.45, dx, dy)


# ---------------------------------------------------------------- 10. le nom se dresse sur le même sol ; WhatsApp
def bande(c, texte, x, y, larg, fond, col, k):
    """Rectangle qui file, puis le texte dedans (place gardée pour les accents)."""
    if k <= 0: return
    m, h = L.ajuste(texte, larg - 52); p = 24; u, v = fluide(k / 0.55, 4), fluide((k - 0.35) / 0.65, 4)
    c.drawRect(skia.Rect.MakeLTRB(x, y - h - p, x + larg * u, y + p), skia.Paint(AntiAlias=True, Color=teinte(fond))); c.save(); c.clipRect(skia.Rect.MakeLTRB(x, y - h - p, x + larg * v, y + p)); C.dessine_mot(c, m, x + 26, y, h, teinte(col)); c.restore()


def scene10(t):
    o = vue_sol("nom.jpg", 1.05 - 0.05 * fluide(t / 3.0, 2)); f = 1 - 0.85 * math.exp(-5 * t); o = np.clip(o * f + 0, 0, 255).astype(np.uint8) if t < 0.6 else o
    def bas(c):
        bande(c, "CONTACTEZ-NOUS SUR", 90, 1212, 640, "blanc", "nuit", k_(t, w("contactez", 10), 0.35)); wa = w("whatsapp", 10); bande(c, "WHATSAPP", 90, 1424, 900, "vert", "blanc", k_(t, wa, 0.35)); bande(c, "+237 697 813 446", 90, 1584, 900, "blanc", "nuit", k_(t, wa + 0.34, 0.4))
        k = k_(t, wa + 0.77, 0.3)
        if k > 0: f_ = L.police_geante(58); tx = "geometre-topo.vercel.app"; italique(c, tx, 540, 1690, 62, "blanc", clamp(k), 0, 0.7, "centre")
    return poser(o, calque(bas))


# ---------------------------------------------------------------- montage
SCENES = list(zip(DEB, (scene1, scene2, scene3, scene4, scene5, scene6, scene7, scene8, scene9, scene10)))


def image(n):
    d, f = next((d, f) for d, f in reversed(SCENES) if n >= d); return C.finition(f((n - d) / FPS), n)


def couverture():
    """Miniature : le mot effondré, le titre et le logo."""
    from PIL import Image
    os.makedirs(SORTIE, exist_ok=True); o = vue_sol("trou.jpg", 1.0)
    o = C.finition(poser(o, calque(lambda c: (italique(c, "Un terrain se voit.", 540, 310, 112, "blanc", ombre=0.7, aligne="centre"), italique(c, "Un", 70, 486, 150, "blanc", ombre=0.7), italique(c, "non.", 1010, 1470, 280, "jaune", ombre=0.7, aligne="droite")))), 0)
    im = Image.fromarray(o).convert("RGBA"); lg = Image.open(os.path.join(R, "marque", "logo-badge.png")).convert("RGBA"); lg = lg.resize((190, round(190 * lg.height / lg.width)), Image.LANCZOS); im.alpha_composite(lg, (70, 1360)); im.convert("RGB").save(f"{SORTIE}/couverture.jpg", quality=93)


def voir(ts, col=6):
    from PIL import Image
    os.makedirs(SORTIE, exist_ok=True); V = [Image.fromarray(image(min(TOTAL - 1, int(round(float(t) * FPS))))).resize((360, 640), Image.LANCZOS) for t in ts]
    n = min(col, len(V)); o = Image.new("RGB", (n * 360, (len(V) + n - 1) // n * 640)); [o.paste(v, (i % n * 360, i // n * 640)) for i, v in enumerate(V)]; o.save(f"{SORTIE}/voir.jpg", quality=88)


def tranche(a, b, f):
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", f], stdin=subprocess.PIPE)
    for n in range(a, b): p.stdin.write(image(n).tobytes())
    p.stdin.close(); sys.exit(p.wait())


def rendre(k=4):
    couverture(); D = [d for d, _ in SCENES] + [TOTAL]; parts = [f"{SORTIE}/_{i:02d}.mp4" for i in range(len(SCENES))]; reste = sorted(range(len(SCENES)), key=lambda i: D[i] - D[i + 1]); act = []
    while reste or act:
        while reste and len(act) < k: i = reste.pop(0); act.append(subprocess.Popen([sys.executable, os.path.abspath(__file__), "tranche", str(D[i]), str(D[i + 1]), parts[i]]))
        if act.pop(0).wait(): sys.exit("une scène a échoué")
    open(f"{SORTIE}/_l.txt", "w").write("".join(f"file '{os.path.basename(p)}'\n" for p in parts))
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{SORTIE}/_l.txt", "-i", f"{ICI}/audio/mixage.mp3", "-i", f"{SORTIE}/couverture.jpg", "-map", "0:v", "-map", "1:a", "-map", "2:v", "-c:v:0", "copy", "-c:v:1", "mjpeg", "-disposition:v:1", "attached_pic", "-c:a", "aac", "-b:a", "192k", "-t", str(TOTAL / FPS), "-movflags", "+faststart", f"{SORTIE}/video.mp4"])
    for p in parts + [f"{SORTIE}/_l.txt"]: os.remove(p)


if __name__ == "__main__":
    a = sys.argv[1:]; voir(a[1:]) if a[0] == "voir" else tranche(int(a[1]), int(a[2]), a[3]) if a[0] == "tranche" else rendre()
