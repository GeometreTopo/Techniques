"""Bibliothèque de dessins vectoriels du moteur : icônes animables et personnages.

Icônes : 30 pictogrammes au trait, dessinés dans une boîte de 100 x 100 centrée sur l'origine. Ils se tracent
progressivement (effet « trim path », catalogue n°5281/5651) puis se remplissent.
Personnages : style vectoriel plat, cohérent d'une vidéo à l'autre (rôles, émotions, gestes, respiration, clignement).
"""
import math, os
import skia

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POLICES = [os.path.join(RACINE, "polices") + "/", "/usr/share/fonts/opentype/inter/"]
_tf = {}


def police(taille, graisse="ExtraBold"):
    """Police Inter (embarquée dans polices/), graisse : Medium, SemiBold, Bold, ExtraBold, Black."""
    if graisse not in _tf:
        for d in POLICES:
            for n in (f"Inter-{graisse}.otf", "Inter-Bold.otf"):
                if os.path.exists(d + n): _tf[graisse] = skia.Typeface.MakeFromFile(d + n); break
            if graisse in _tf: break
        else:
            _tf[graisse] = skia.Typeface("DejaVu Sans", skia.FontStyle.Bold())
    f = skia.Font(_tf[graisse], taille); f.setSubpixel(True); return f


def _hex(h, a=255):
    h = h.lstrip("#")
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(a))


def _clamp(x): return max(0.0, min(1.0, x))
def _ease(t): t = _clamp(t); return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ primitives de chemins
def _poly(pts, ferme=False):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    if ferme: p.close()
    return p

def _ligne(x0, y0, x1, y1): return _poly([(x0, y0), (x1, y1)])
def _cercle(x, y, r): p = skia.Path(); p.addCircle(x, y, r); return p
def _rr(x, y, w, h, r): p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)); return p

def rogne(p, k):
    """Tracé partiel : le pinceau p ne dessine que la fraction k (0 à 1) du chemin.
    Skia renvoie None pour une fraction qui vaut 1 une fois arrondie en float32 : le chemin reste alors entier."""
    if k < 1:
        pe = skia.TrimPathEffect.Make(0, max(0.0, k))
        if pe is not None: p.setPathEffect(pe)

def _courbe(*segments):
    """_courbe((x0,y0), ('c', x1,y1,x2,y2,x3,y3), ('q', x1,y1,x2,y2), ('l', x,y)…)"""
    p = skia.Path(); p.moveTo(*segments[0])
    for s in segments[1:]:
        if s[0] == "c": p.cubicTo(*s[1:])
        elif s[0] == "q": p.quadTo(*s[1:])
        elif s[0] == "l": p.lineTo(*s[1:])
        elif s[0] == "z": p.close()
    return p


# ------------------------------------------------------------------ icônes
# Chaque icône : liste de (chemin, rôle) ; rôle « t » = trait, « p » = remplissage plein (couleur d'accent).
def _icones():
    I = {}
    I["document"] = [(_poly([(-28, -40), (14, -40), (30, -24), (30, 40), (-28, 40)], True), "t"),
                     (_poly([(14, -40), (14, -24), (30, -24)]), "t"),
                     (_ligne(-16, -8, 18, -8), "t"), (_ligne(-16, 6, 18, 6), "t"), (_ligne(-16, 20, 6, 20), "t")]
    I["certificat"] = [(_rr(-32, -40, 64, 66, 6), "t"), (_ligne(-20, -24, 20, -24), "t"), (_ligne(-20, -11, 20, -11), "t"),
                       (_ligne(-20, 2, 2, 2), "t"), (_cercle(16, 22, 12), "p"), (_ligne(10, 32, 6, 46), "t"), (_ligne(22, 32, 26, 46), "t")]
    I["plan"] = [(_poly([(-40, -30), (-14, -38), (14, -30), (40, -38), (40, 30), (14, 38), (-14, 30), (-40, 38)], True), "t"),
                 (_ligne(-14, -38, -14, 30), "t"), (_ligne(14, -30, 14, 38), "t"), (_cercle(0, -2, 7), "p")]
    I["borne"] = [(_poly([(-11, -20), (11, -20), (20, 32), (-20, 32)], True), "t"), (_rr(-3.5, -36, 7, 16, 1.5), "p"), (_ligne(-36, 32, 36, 32), "t")]      # modèle : marque/borne/
    I["maison"] = [(_poly([(-38, -2), (0, -36), (38, -2)]), "t"), (_poly([(-26, -10), (-26, 34), (26, 34), (26, -10)]), "t"),
                   (_rr(-8, 12, 16, 22, 2), "p")]
    I["balance"] = [(_ligne(0, -34, 0, 32), "t"), (_ligne(-22, 34, 22, 34), "t"), (_ligne(-36, -22, 36, -22), "t"),
                    (_cercle(0, -36, 4), "p"),
                    (_ligne(-36, -22, -46, 6), "t"), (_ligne(-36, -22, -26, 6), "t"), (_courbe((-48, 6), ("q", -36, 20, -24, 6), ("z",)), "p"),
                    (_ligne(36, -22, 26, 6), "t"), (_ligne(36, -22, 46, 6), "t"), (_courbe((24, 6), ("q", 36, 20, 48, 6), ("z",)), "p")]
    I["banque"] = [(_poly([(-42, -16), (0, -40), (42, -16)], True), "p"), (_ligne(-42, 36, 42, 36), "t"), (_ligne(-36, 27, 36, 27), "t"),
                   (_ligne(-26, -8, -26, 20), "t"), (_ligne(-9, -8, -9, 20), "t"), (_ligne(9, -8, 9, 20), "t"), (_ligne(26, -8, 26, 20), "t")]
    I["stylo"] = [(_poly([(22, -36), (36, -22), (-12, 26), (-26, 12)], True), "t"), (_poly([(-26, 12), (-12, 26), (-36, 36)], True), "p")]
    I["signature"] = [(_courbe((-40, 8), ("c", -30, -24, -20, 30, -10, 0), ("c", 0, -26, 10, 26, 20, 0), ("c", 26, -12, 34, 8, 42, -4)), "t"),
                      (_ligne(-40, 24, 40, 24), "t")]
    I["loupe"] = [(_cercle(-8, -8, 22), "t"), (_ligne(8, 8, 34, 34), "t"), (_cercle(-8, -8, 9), "p")]
    I["alerte"] = [(_poly([(0, -38), (42, 34), (-42, 34)], True), "t"), (_ligne(0, -12, 0, 10), "t"), (_cercle(0, 21, 3), "p")]
    cad = skia.Path(); cad.moveTo(-18, -6); cad.lineTo(-18, -16); cad.arcTo(skia.Rect.MakeXYWH(-18, -34, 36, 36), 180, 180, False); cad.lineTo(18, -6)
    I["cadenas"] = [(cad, "t"), (_rr(-28, -6, 56, 42, 7), "t"), (_cercle(0, 12, 5), "p"), (_ligne(0, 16, 0, 26), "t")]
    I["argent"] = [(_rr(-42, -24, 84, 48, 6), "t"), (_cercle(0, 0, 12), "p"), (_ligne(-32, -14, -24, -14), "t"), (_ligne(24, 14, 32, 14), "t")]
    I["horloge"] = [(_cercle(0, 0, 36), "t"), (_ligne(0, 0, 0, -22), "t"), (_ligne(0, 0, 17, 9), "t"), (_cercle(0, 0, 4), "p")]
    I["sablier"] = [(_ligne(-26, -38, 26, -38), "t"), (_ligne(-26, 38, 26, 38), "t"),
                    (_poly([(-20, -38), (20, -38), (0, 0), (20, 38), (-20, 38), (0, 0)], True), "t"), (_poly([(-10, 26), (10, 26), (0, 14)], True), "p")]
    I["coche"] = [(_cercle(0, 0, 38), "t"), (_poly([(-18, 2), (-5, 15), (20, -14)]), "t")]
    I["croix"] = [(_cercle(0, 0, 38), "t"), (_ligne(-15, -15, 15, 15), "t"), (_ligne(15, -15, -15, 15), "t")]
    I["route"] = [(_ligne(-34, 40, -10, -40), "t"), (_ligne(34, 40, 10, -40), "t"), (_ligne(0, 34, 0, 20), "t"),
                  (_ligne(0, 8, 0, -4), "t"), (_ligne(0, -16, 0, -26), "t")]
    I["personne"] = [(_cercle(0, -18, 15), "p"), (_courbe((-30, 38), ("c", -30, 4, 30, 4, 30, 38)), "t")]
    I["groupe"] = [(_cercle(-16, -16, 12), "p"), (_courbe((-40, 30), ("c", -40, 2, 8, 2, 8, 30)), "t"),
                   (_cercle(20, -8, 10), "p"), (_courbe((2, 36), ("c", 2, 12, 40, 12, 40, 36)), "t")]
    I["telephone"] = [(_rr(-22, -40, 44, 80, 9), "t"), (_ligne(-7, -31, 7, -31), "t"), (_cercle(0, 29, 4), "p")]
    I["bulle"] = [(_courbe((-26, -30), ("l", 26, -30), ("q", 40, -30, 40, -16), ("l", 40, 8), ("q", 40, 22, 26, 22), ("l", 2, 22),
                           ("l", -18, 38), ("l", -14, 22), ("l", -26, 22), ("q", -40, 22, -40, 8), ("l", -40, -16), ("q", -40, -30, -26, -30), ("z",)), "t"),
                  (_cercle(-14, -4, 4), "p"), (_cercle(0, -4, 4), "p"), (_cercle(14, -4, 4), "p")]
    I["cloche"] = [(_courbe((-28, 18), ("c", -28, -34, 28, -34, 28, 18)), "t"), (_ligne(-34, 18, 34, 18), "t"),
                   (_cercle(0, 27, 6), "p"), (_ligne(0, -30, 0, -38), "t")]
    I["partage"] = [(_cercle(22, -24, 9), "p"), (_cercle(-22, 0, 9), "p"), (_cercle(22, 24, 9), "p"),
                    (_ligne(-14, -4, 14, -20), "t"), (_ligne(-14, 4, 14, 20), "t")]
    I["pouce"] = [(_rr(-44, -6, 16, 46, 4), "p"),
                  (_courbe((-22, -6), ("l", -8, -32), ("q", -3, -44, 7, -38), ("q", 13, -34, 9, -16), ("l", 30, -16),
                           ("q", 40, -16, 38, -4), ("l", 34, 28), ("q", 32, 40, 20, 40), ("l", -22, 40), ("z",)), "t"),
                  (_ligne(14, 4, 35, 4), "t"), (_ligne(14, 20, 33, 20), "t")]
    I["coeur"] = [(_courbe((0, 34), ("c", -52, 0, -32, -44, 0, -18), ("c", 32, -44, 52, 0, 0, 34), ("z",)), "p")]
    I["epingle"] = [(_courbe((0, 42), ("c", -34, 0, -32, -38, 0, -38), ("c", 32, -38, 34, 0, 0, 42), ("z",)), "t"), (_cercle(0, -10, 10), "p")]
    I["cadastre"] = [(_rr(-40, -40, 80, 80, 6), "t"), (_ligne(-40, -4, 40, 6), "t"), (_ligne(-6, -40, 4, 40), "t"),
                     (_poly([(-34, -34), (-10, -34), (-11, -8), (-34, -10)], True), "p")]
    I["tampon"] = [(_cercle(0, -30, 10), "t"), (_rr(-6, -21, 12, 15, 2), "t"), (_rr(-30, -6, 60, 18, 5), "p"), (_ligne(-36, 26, 36, 26), "t")]
    I["envoyer"] = [(_poly([(-34, -30), (38, 0), (-34, 30), (-22, 0)], True), "p")]
    I["fleche"] = [(_ligne(-36, 0, 32, 0), "t"), (_poly([(12, -20), (34, 0), (12, 20)]), "t")]
    I["drapeau"] = [(_ligne(-26, 40, -26, -38), "t"), (_poly([(-26, -36), (30, -26), (-26, -6)], True), "p")]
    I["etoile"] = [(_etoile(0, 0, 38, 16), "p")]
    I["oeil"] = [(_courbe((-42, 0), ("q", 0, -44, 42, 0), ("q", 0, 44, -42, 0), ("z",)), "t"), (_cercle(0, 0, 15), "t"),
                 (_cercle(0, 0, 7), "p")]
    return I


def _etoile(cx, cy, R, r, n=5):
    p = skia.Path()
    for i in range(2 * n):
        a = -math.pi / 2 + i * math.pi / n; rr = R if i % 2 == 0 else r
        (p.moveTo if i == 0 else p.lineTo)(cx + rr * math.cos(a), cy + rr * math.sin(a))
    p.close(); return p


ICONES = _icones()


def dessine_icone(c, nom, x, y, taille, coul, k=1.0, epaisseur=7.5, coul_plein=None, alpha=1.0):
    """Dessine l'icône `nom` centrée en (x, y), de `taille` px. k (0..1) : progression du tracé (1 = complète)."""
    elements = ICONES.get(nom) or ICONES["document"]
    s = taille / 100.0
    c.save(); c.translate(x, y); c.scale(s, s)
    kt = _clamp(k / 0.75); kp = _ease((k - 0.55) / 0.45)
    for chemin, role in elements:
        if role == "p" and kp > 0:
            p = skia.Paint(AntiAlias=True, Color=coul_plein if coul_plein is not None else coul); p.setAlphaf(alpha * kp)
            c.drawPath(chemin, p)
            pt = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=epaisseur * 0.6, StrokeJoin=skia.Paint.kRound_Join,
                            Color=coul_plein if coul_plein is not None else coul); pt.setAlphaf(alpha * kp)
            c.drawPath(chemin, pt)
        if role == "t" and kt > 0:
            p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=epaisseur, StrokeCap=skia.Paint.kRound_Cap,
                           StrokeJoin=skia.Paint.kRound_Join, Color=coul)
            p.setAlphaf(alpha)
            rogne(p, kt)
            c.drawPath(chemin, p)
    c.restore()


# Parcelles vues de dessus, en fractions de la feuille : contour de borne à borne, (lot en vert, son décalage quand il se détache), ce que l'on numérote : "bornes", "lots" ou rien
PLANS = {
    "parcelle": ([[(.14, .30), (.70, .10), (.90, .58), (.56, .90), (.10, .74)]], None, "bornes"),
    "part": ([[(.04, .26), (.54, .18), (.54, .92), (.04, .84)], [(.54, .18), (.84, .13), (.84, .97), (.54, .92)]], (1, .09), None),
    "lots": ([[(.03 + .3 * i, y), (.33 + .3 * i, y), (.33 + .3 * i, y + .36), (.03 + .3 * i, y + .36)] for y in (.1, .6) for i in range(3)], None, "lots"),
}


def dessine_plan(c, nom, x, y, w, h, k):
    """La parcelle comme sur un plan de géomètre : traits fins de borne à borne, bornes en petits carrés, nord. k de 0 à 1. « Je n'aime pas le fait que tu dessine la parcelle […] comme tu le fais »
    (le propriétaire, 31 décembre 2026) : une parcelle se dessine sur une feuille, jamais sur une image du terrain."""
    lots, detache, noms = PLANS[nom]; nuit, f = _hex("#0a1c4a"), police(30, "ExtraBold")
    trait = lambda ep: skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=ep, StrokeJoin=skia.Paint.kMiter_Join, Color=nuit)
    for i, lot in enumerate(lots):
        kk = _ease(k * 1.5 - i * .5 / len(lots)); dx = 0
        if detache and i == detache[0]: dx = detache[1] * _ease((k - .7) / .3)
        pts = [(x + (u + dx) * w, y + v * h) for u, v in lot]
        if detache and i == detache[0]: c.drawPath(_poly(pts, True), skia.Paint(AntiAlias=True, Color=_hex("#4fd273", int(200 * _ease((k - .5) / .2)))))
        p = trait(5); rogne(p, kk); c.drawPath(_poly(pts, True), p)
        cx, cy = sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts)
        for j, (px, py) in enumerate(pts):
            if kk * len(pts) <= j: continue
            c.drawRect(skia.Rect.MakeXYWH(px - 8, py - 8, 16, 16), skia.Paint(Color=skia.ColorWHITE)); c.drawRect(skia.Rect.MakeXYWH(px - 8, py - 8, 16, 16), trait(4))
            if noms == "bornes":
                d = math.dist((px, py), (cx, cy)); c.drawString(f"B{j + 1}", px + (px - cx) / d * 34 - 17, py + (py - cy) / d * 34 + 11, f, skia.Paint(AntiAlias=True, Color=nuit))
        if noms == "lots" and kk == 1: c.drawString(str(i + 1), cx - 9, cy + 11, f, skia.Paint(AntiAlias=True, Color=nuit))
    nx, ny = x + w - 6, y - 8; c.drawPath(_poly([(nx, ny - 34), (nx + 13, ny + 6), (nx, ny - 4), (nx - 13, ny + 6)], True), skia.Paint(AntiAlias=True, Color=nuit)); c.drawString("N", nx - 11, ny + 36, f, skia.Paint(AntiAlias=True, Color=nuit))


def dessine_curseur(c, x, y, taille=56, presse=False):
    """Pointeur de souris (pointe en x, y)."""
    s = taille / 42.0 * (0.88 if presse else 1.0)
    p = _poly([(0, 0), (0, 34), (9, 26), (16, 41), (22, 38), (15, 24), (27, 24)], True)
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawPath(p, skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 90), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 3)))
    c.drawPath(p, skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255)))
    c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.6, StrokeJoin=skia.Paint.kRound_Join,
                             Color=skia.Color(15, 20, 40)))
    c.restore()


# ------------------------------------------------------------------ personnages
PEAUX = ["#6B4226", "#8D5524", "#5C3A21", "#7A4A2A", "#A0673D"]

ROLES = {
    # haut, bas, chaussures, cheveux, accessoires
    "acheteur":     {"haut": "#3D7DD8", "bas": "#22304F", "peau": 1, "cheveux": "court"},
    "acheteuse":    {"haut": "#E0703A", "bas": "#2A2F4F", "peau": 0, "cheveux": "chignon", "boucles": True},
    "vendeur":      {"haut": "#C8463C", "bas": "#3A3A3A", "peau": 2, "cheveux": "ras", "motif": True},
    "geometre":     {"haut": "#1F3C88", "bas": "#2B2B33", "peau": 3, "cheveux": "court", "casque": True, "gilet": True},
    "notaire":      {"haut": "#1B2A55", "bas": "#1B2A55", "peau": 1, "cheveux": "ras", "veste": True, "cravate": "#B8323A", "lunettes": True},
    "conservateur": {"haut": "#5A6372", "bas": "#3B414D", "peau": 4, "cheveux": "court", "veste": True, "cravate": "#F2B705"},
    "famille":      {"haut": "#2E9E6A", "bas": "#2A2F4F", "peau": 2, "cheveux": "court"},
}

GESTES = {   # positions des mains (repère : pieds en (0,0), tête en y = -850), main droite puis gauche
    "repos":     ((172, -345), (-172, -345)),
    "salut":     ((250, -1010), (-172, -345)),
    "pointe":    ((480, -690), (-172, -345)),
    "tete":      ((80, -905), (-80, -905)),
    "telephone": ((70, -850), (-172, -345)),
    "document":  ((80, -560), (-80, -560)),
    "tablette":  ((80, -560), (-80, -560)),
    "argent":    ((260, -600), (-172, -345)),
    "menton":    ((25, -790), (-60, -560)),
    "hausse":    ((250, -640), (-250, -640)),
    "bras_croises": ((-70, -600), (70, -600)),
}


def _ik(sx, sy, tx, ty, l1, l2, dehors=False):
    """Bras à deux segments : coude vers le bas (ou vers l'extérieur si `dehors`)."""
    dx, dy = tx - sx, ty - sy; d = max(1e-3, min(math.hypot(dx, dy), l1 + l2 - 1e-3))
    a = math.atan2(dy, dx); b = math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    sols = []
    for sg in (1, -1):
        ang = a + sg * b; sols.append((sx + l1 * math.cos(ang), sy + l1 * math.sin(ang)))
    ex, ey = max(sols, key=(lambda e: abs(e[0])) if dehors else (lambda e: e[1]))
    ang2 = math.atan2(ty - ey, tx - ex)
    return (ex, ey), (ex + l2 * math.cos(ang2), ey + l2 * math.sin(ang2))


def dessine_personne(c, x, y, taille, role="acheteur", emotion="neutre", geste="repos", t=0.0, kg=1.0, miroir=False,
                     alpha=1.0, graine=0):
    """Personnage debout, pieds en (x, y), hauteur `taille` px. t : temps (respiration, clignement, salut) ;
    kg (0..1) : passage de la pose de repos au geste."""
    R = dict(ROLES.get(role, ROLES["acheteur"]))
    peau = _hex(PEAUX[R.get("peau", 0) % len(PEAUX)]); haut = _hex(R["haut"]); bas = _hex(R["bas"])
    sombre = _hex("#1A1A22"); s = taille / 1000.0
    hc = R["haut"].lstrip("#"); manche_c = skia.Color(*(int(int(hc[i:i + 2], 16) * 0.8) for i in (0, 2, 4)))
    resp = math.sin(t * 2 * math.pi / 3.4 + graine) * 0.012
    c.save(); c.translate(x, y); c.scale(-s if miroir else s, s)
    lay = skia.Paint(); lay.setAlphaf(alpha); c.saveLayer(None, lay)
    # ombre au sol
    c.drawOval(skia.Rect.MakeXYWH(-170, -28, 340, 56), skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 70),
                                                                    MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 10)))
    # jambes
    pj = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=78, StrokeCap=skia.Paint.kRound_Cap, Color=bas)
    c.drawLine(-52, -420, -62, -70, pj); c.drawLine(52, -420, 62, -70, pj)
    for sx in (-1, 1):
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(sx * 66 - 62 + sx * 14, -62, 124, 54), 26, 26),
                    skia.Paint(AntiAlias=True, Color=sombre))
    # buste (respiration : léger étirement vertical)
    c.save(); c.translate(0, -400); c.scale(1, 1 + resp); c.translate(0, 400)
    buste = _courbe((-120, -730), ("l", 120, -730), ("q", 150, -730, 148, -690), ("l", 118, -430), ("q", 112, -395, 80, -395),
                    ("l", -80, -395), ("q", -112, -395, -118, -430), ("l", -148, -690), ("q", -150, -730, -120, -730), ("z",))
    c.drawPath(buste, skia.Paint(AntiAlias=True, Color=haut))
    if R.get("veste"):
        c.drawPath(_poly([(-34, -730), (0, -600), (34, -730)], True), skia.Paint(AntiAlias=True, Color=_hex("#F4F4F6")))
        if R.get("cravate"):
            c.drawPath(_poly([(-12, -712), (12, -712), (18, -560), (0, -530), (-18, -560)], True), skia.Paint(AntiAlias=True, Color=_hex(R["cravate"])))
        c.drawLine(0, -600, 0, -400, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5, Color=skia.Color(0, 0, 0, 60)))
    if R.get("gilet"):
        gi = _courbe((-130, -712), ("l", -40, -712), ("l", -40, -410), ("l", -110, -410), ("z",))
        gd = _courbe((130, -712), ("l", 40, -712), ("l", 40, -410), ("l", 110, -410), ("z",))
        for g in (gi, gd): c.drawPath(g, skia.Paint(AntiAlias=True, Color=_hex("#F2C200")))
        bande = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=16, Color=_hex("#D9DDE6"))
        c.drawLine(-126, -520, -42, -520, bande); c.drawLine(42, -520, 126, -520, bande)
    if R.get("motif"):
        for i in range(6):
            c.drawCircle(-80 + (i % 3) * 80, -660 + (i // 3) * 130, 16, skia.Paint(AntiAlias=True, Color=_hex("#F2B705", 200)))
    c.restore()
    # cou + tête
    c.drawRect(skia.Rect.MakeXYWH(-24, -790, 48, 70), skia.Paint(AntiAlias=True, Color=peau))
    hy = -860 + resp * 300
    # tête
    c.drawCircle(0, hy, 92, skia.Paint(AntiAlias=True, Color=peau))
    c.drawCircle(-90, hy + 6, 18, skia.Paint(AntiAlias=True, Color=peau)); c.drawCircle(90, hy + 6, 18, skia.Paint(AntiAlias=True, Color=peau))
    cheveux = R.get("cheveux", "court")
    ch = skia.Paint(AntiAlias=True, Color=sombre)
    if cheveux == "chignon":
        c.drawCircle(0, hy - 112, 46, ch)
        c.drawPath(_courbe((-96, hy - 4), ("c", -100, hy - 120, 100, hy - 120, 96, hy - 4), ("q", 60, hy - 70, 0, hy - 66),
                           ("q", -60, hy - 70, -96, hy - 4), ("z",)), ch)
    elif cheveux in ("court", "ras"):
        e = 16 if cheveux == "court" else 6
        c.drawPath(_courbe((-92, hy - 20), ("c", -96, hy - 110 - e, 96, hy - 110 - e, 92, hy - 20), ("q", 50, hy - 60, 0, hy - 58),
                           ("q", -50, hy - 60, -92, hy - 20), ("z",)), ch)
    if R.get("boucles"):
        for sx in (-1, 1): c.drawCircle(sx * 92, hy + 36, 10, skia.Paint(AntiAlias=True, Color=_hex("#F2B705")))
    if R.get("casque"):
        c.drawPath(_courbe((-104, hy - 36), ("c", -104, hy - 150, 104, hy - 150, 104, hy - 36), ("z",)), skia.Paint(AntiAlias=True, Color=_hex("#F7F7F2")))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-124, hy - 46, 248, 24), 12, 12), skia.Paint(AntiAlias=True, Color=_hex("#E4E4DC")))
        c.drawRect(skia.Rect.MakeXYWH(-10, hy - 140, 20, 96), skia.Paint(AntiAlias=True, Color=_hex("#E4E4DC")))
    # visage
    cligne = (t + graine * 0.7) % 3.7 < 0.13
    oeil = skia.Paint(AntiAlias=True, Color=sombre)
    sourc = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=9, StrokeCap=skia.Paint.kRound_Cap, Color=sombre)
    bouche = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=9, StrokeCap=skia.Paint.kRound_Cap, Color=_hex("#2A1410"))
    for sx in (-1, 1):
        if cligne: c.drawLine(sx * 34 - 11, hy - 6, sx * 34 + 11, hy - 6, sourc)
        else: c.drawOval(skia.Rect.MakeXYWH(sx * 34 - 9, hy - 18, 18, 24), oeil)
        if emotion == "inquiet": c.drawLine(sx * 22, hy - 44, sx * 48, hy - 36, sourc)
        elif emotion == "surpris": c.drawLine(sx * 22, hy - 50, sx * 48, hy - 52, sourc)
        elif emotion == "presse": c.drawLine(sx * 22, hy - 34, sx * 48, hy - 46, sourc)
        else: c.drawLine(sx * 22, hy - 42, sx * 48, hy - 42, sourc)
    if emotion == "content" or emotion == "presse":
        c.drawPath(_courbe((-30, hy + 34), ("q", 0, hy + 62, 30, hy + 34)), bouche)
    elif emotion == "inquiet":
        c.drawPath(_courbe((-26, hy + 50), ("q", 0, hy + 30, 26, hy + 50)), bouche)
    elif emotion == "surpris":
        c.drawOval(skia.Rect.MakeXYWH(-13, hy + 30, 26, 32), skia.Paint(AntiAlias=True, Color=_hex("#2A1410")))
    else:
        c.drawLine(-22, hy + 42, 22, hy + 42, bouche)
    if R.get("lunettes"):
        lp = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=6, Color=_hex("#111111"))
        for sx in (-1, 1): c.drawCircle(sx * 34, hy - 6, 24, lp)
        c.drawLine(-10, hy - 8, 10, hy - 8, lp)
    # bras : pose interpolée entre repos et geste
    g = GESTES.get(geste, GESTES["repos"]); rp = GESTES["repos"]
    mains = []
    for i, cote in enumerate((1, -1)):
        tx = rp[i][0] + (g[i][0] - rp[i][0]) * kg; ty = rp[i][1] + (g[i][1] - rp[i][1]) * kg
        if geste == "salut" and i == 0: tx += math.sin(t * 9) * 50 * kg
        sxp, syp = cote * 118, -700 + resp * 200
        (ex, ey), (hx, hy2) = _ik(sxp, syp, tx, ty, 190, 180, dehors=not (kg > 0.5 and geste in ("document", "tablette", "argent", "bras_croises", "pointe")) or (i == 1 and geste in ("pointe", "argent")))
        manche = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=60, StrokeCap=skia.Paint.kRound_Cap,
                            StrokeJoin=skia.Paint.kRound_Join, Color=manche_c)
        bra = skia.Path(); bra.moveTo(sxp, syp); bra.lineTo(ex, ey); bra.lineTo(hx, hy2)
        c.drawPath(bra, manche)
        mains.append((hx, hy2))
    # objets tenus
    if geste in ("document", "tablette") and kg > 0.3:
        mx = (mains[0][0] + mains[1][0]) / 2; my = (mains[0][1] + mains[1][1]) / 2
        if geste == "document":
            c.save(); c.rotate(-4)
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(mx - 110, my - 170, 220, 280), 12, 12), skia.Paint(AntiAlias=True, Color=_hex("#FFFFFF")))
            for j in range(4):
                c.drawRect(skia.Rect.MakeXYWH(mx - 80, my - 130 + j * 48, 160 - (j % 2) * 50, 14), skia.Paint(Color=_hex("#C9D1E3")))
            c.drawCircle(mx + 60, my + 70, 26, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=7, Color=_hex("#2E9E6A")))
            c.restore()
        else:
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(mx - 120, my - 150, 240, 180), 16, 16), skia.Paint(AntiAlias=True, Color=_hex("#20263A")))
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(mx - 104, my - 136, 208, 152), 8, 8), skia.Paint(AntiAlias=True, Color=_hex("#4FA3E0")))
            c.drawPath(_poly([(mx - 60, my - 40), (mx - 10, my - 100), (mx + 50, my - 60), (mx + 20, my - 10)], True),
                       skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=6, Color=_hex("#F2B705")))
    if geste == "telephone" and kg > 0.3:
        hx, hy2 = mains[0]
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(hx - 26, hy2 - 70, 52, 100), 12, 12), skia.Paint(AntiAlias=True, Color=_hex("#20263A")))
    if geste == "argent" and kg > 0.3:
        hx, hy2 = mains[0]
        for j in range(3):
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(hx - 70 + j * 6, hy2 - 60 - j * 12, 140, 76), 8, 8),
                        skia.Paint(AntiAlias=True, Color=_hex("#3FA56B" if j < 2 else "#57C084")))
        c.drawCircle(hx + 12, hy2 - 46, 16, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5, Color=_hex("#D8F5E3")))
    for (hx, hy2) in mains:
        c.drawCircle(hx, hy2, 36, skia.Paint(AntiAlias=True, Color=peau))
    if geste == "pointe" and kg > 0.5:
        hx, hy2 = mains[0]
        c.drawLine(hx + 20, hy2, hx + 70, hy2 - 4, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=22,
                                                              StrokeCap=skia.Paint.kRound_Cap, Color=peau))
    c.restore(); c.restore()
