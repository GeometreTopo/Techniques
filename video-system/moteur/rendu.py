#!/usr/bin/env python3
"""Moteur de rendu motion design Géomètre Topo — vertical 1080x1920, 30 i/s.

    python3 moteur/rendu.py projets/<projet> [--brouillon] [--sortie DOSSIER]

Lit projets/<projet>/storyboard.json (format : docs/STORYBOARD.md), les voix audio/sceneNN.mp3
(+ audio/sceneNN.json pour l'horodatage mot à mot s'il existe) et les images du projet.
Produit sortie/<projet>/video.mp4, couverture.png, couverture.jpg, planche-controle.jpg.
"""
import sys, os, json, math, re, subprocess, argparse, unicodedata, wave
import numpy as np
import skia

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monde import Monde, centre, chemin, perimetre_partiel, LARGEUR, HAUTEUR

W, H = 1080, 1920
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
POLICES = ["/usr/share/fonts/opentype/inter/", os.path.join(RACINE, "polices") + "/"]

# ------------------------------------------------------------------ utilitaires
def clamp(x): return max(0.0, min(1.0, x))
def ease_out(t): t = clamp(t); return 1 - (1 - t) ** 3
def ease_in_out(t): t = clamp(t); return t * t * (3 - 2 * t)
def overshoot(t, s=2.2): t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1
def lerp(a, b, k): return a + (b - a) * k

def couleur(h, a=255):
    h = h.lstrip("#"); return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(a))

_tf = {}
def police(taille, graisse="ExtraBold"):
    if graisse not in _tf:
        for d in POLICES:
            for n in (f"Inter-{graisse}.otf", "Inter-Bold.otf"):
                if os.path.exists(d + n): _tf[graisse] = skia.Typeface.MakeFromFile(d + n); break
            if graisse in _tf: break
        else:
            _tf[graisse] = skia.Typeface("DejaVu Sans", skia.FontStyle.Bold())
    f = skia.Font(_tf[graisse], taille); f.setSubpixel(True); return f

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
        for mot in ligne.split():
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

MONDE_TYPES = ("trace", "cloture", "surbrillance", "emprise")

# ------------------------------------------------------------------ moteur
class Video:
    def __init__(self, dossier, brouillon=False):
        self.dossier = os.path.abspath(dossier)
        self.sb = json.load(open(os.path.join(self.dossier, "storyboard.json"), encoding="utf-8"))
        mq = os.path.join(self.dossier, self.sb.get("marque", "../../marque/marque.json"))
        self.dossier_marque = os.path.dirname(os.path.abspath(mq))
        self.marque = json.load(open(mq, encoding="utf-8"))
        self.pal = dict(self.marque["palette"]); self.pal.update(self.sb.get("palette", {}))
        self.C = {k: couleur(v) for k, v in self.pal.items()}
        self.fps = 15 if brouillon else self.sb.get("fps", 30)
        self.echelle = 0.5 if brouillon else 1.0
        self.monde = Monde(self.pal, self.sb.get("graine", 7))
        self.logo_badge = os.path.join(self.dossier_marque, self.marque["logo_badge"])
        self.logo_tr = os.path.join(self.dossier_marque, self.marque["logo_transparent"])
        self.chrono()

    # -------- chemins
    def chemin_projet(self, p): return p if os.path.isabs(p) else os.path.join(self.dossier, p)

    # -------- chronologie
    def chrono(self):
        sb = self.sb; t = 0.0
        avant, ecart, fin = sb.get("avant", 0.35), sb.get("ecart", 0.45), sb.get("fin", 2.5)
        self.scenes = sb["scenes"]
        for i, sc in enumerate(self.scenes):
            num = f"{i + 1:02d}"
            aud = sc.get("audio") or next((f"audio/scene{num}.{e}" for e in ("mp3", "wav", "m4a")
                                           if os.path.exists(self.chemin_projet(f"audio/scene{num}.{e}"))), None)
            sous = sc.get("sous_titre", "")
            segs = [sg for sg in segments(sous) if sg[0] != "\n"]
            mots_bruts = [m for m, _ in segs]; sc["_accent"] = [a for _, a in segs]
            if aud:
                sc["_audio"] = self.chemin_projet(aud); dv = duree_audio(sc["_audio"])
            else:
                sc["_audio"] = None
                dv = sc.get("duree") or (0.4 + 0.068 * len(sous.replace("*", "")) if sous else 2.5)
            lead = avant if i == 0 else 0.25
            sc["_debut"] = t; sc["_voix"] = lead
            sc["_duree"] = lead + dv + (fin if i == len(self.scenes) - 1 else ecart) + sc.get("pause", 0)
            # horodatage des mots : alignement réel si fourni, sinon estimation pondérée
            align = None
            jp = self.chemin_projet(f"audio/scene{num}.json")
            if sc["_audio"] and os.path.exists(jp):
                align = json.load(open(jp, encoding="utf-8")).get("mots")
            sc["_mots"] = self.horodater(mots_bruts, dv, align, lead)
            sc["_horodatage"] = "reel" if align and len(align) == len(mots_bruts) else "estime"
            t += sc["_duree"]
        self.total = t

    @staticmethod
    def horodater(mots, dv, align, lead):
        res = []
        if align and len(align) == len(mots):
            for m, a in zip(mots, align): res.append((m, lead + a["debut"], lead + a["fin"]))
            return res
        poids = [len(m) + 2 + (4 if m[-1:] in ",.;:!?" else 0) for m in mots]
        tot = sum(poids) or 1; t = lead; parle = dv * 0.96
        for m, p in zip(mots, poids):
            d = parle * p / tot; res.append((m, t, t + d)); t += d
        return res

    def instant(self, sc, spec, defaut):
        """Résout un instant : nombre (s depuis début de scène) ou '@mot', '@mot+0.3'."""
        if spec is None: return defaut
        if isinstance(spec, (int, float)): return float(spec)
        m = re.match(r"@([^+\-]+)([+\-][\d.]+)?$", str(spec).strip())
        if not m: return defaut
        cible, dec = normalise(m.group(1)), float(m.group(2) or 0)
        for mot, d, _ in sc["_mots"]:
            if normalise(mot).startswith(cible): return d + dec
        print(f"  ! déclencheur introuvable : {spec}", file=sys.stderr); return defaut

    # -------- caméra
    def cam_cible(self, sc):
        cam = sc.get("camera", {"vue": "ensemble"})
        if cam.get("vue") == "ensemble":
            return (LARGEUR / 2, HAUTEUR / 2, 0.24)
        if "parcelle" in cam:
            x, y = centre(self.monde.parcelle(cam["parcelle"]))
        else:
            x, y = cam.get("x", LARGEUR / 2), cam.get("y", HAUTEUR / 2)
        return (x + cam.get("dx", 0), y + cam.get("dy", 0), cam.get("zoom", 1.6))

    def camera(self, idx, t):
        sc = self.scenes[idx]; x1, y1, z1 = self.cam_cible(sc)
        derive = 1 + 0.035 * clamp(t / sc["_duree"])     # légère poussée continue
        prev = next((self.scenes[j] for j in range(idx - 1, -1, -1) if self.fond(self.scenes[j]) == "monde"), None)
        if prev is None or idx == 0:
            return x1, y1, z1 * derive
        x0, y0, z0 = self.cam_cible(prev); z0 *= 1.035
        dvoy = sc.get("voyage", 1.1); k = ease_in_out(t / dvoy)
        if k >= 1: return x1, y1, z1 * derive
        dist = math.hypot(x1 - x0, y1 - y0)
        # dézoom-glisse-zoom : on recule pendant le trajet si la distance est grande
        zmid = min(z0, z1, 1080 / max(dist * 1.4, 1)) if dist > 500 else min(z0, z1)
        z = lerp(z0, z1, k) if zmid >= min(z0, z1) else (lerp(z0, zmid, k * 2) if k < .5 else lerp(zmid, z1, k * 2 - 1))
        return lerp(x0, x1, k), lerp(y0, y1, k), z

    @staticmethod
    def projette(cam, x, y):
        cx, cy, z = cam; return (x - cx) * z + W / 2, (y - cy) * z + H * 0.42

    def fond(self, sc): return sc.get("fond", "monde")

    # -------- rendu d'une scène à l'instant t
    def image_scene(self, idx, t, sans_sous_titres=False, sc=None):
        sc = sc or self.scenes[idx]; s = self.echelle
        surf = skia.Surface(int(W * s), int(H * s)); c = surf.getCanvas(); c.scale(s, s)
        cam = self.camera(idx, t) if idx is not None else self.cam_cible(sc)
        f = self.fond(sc)
        if f == "monde":
            c.drawColor(self.C["route"]); c.save()
            cx, cy, z = cam; c.translate(W / 2, H * 0.42); c.scale(z, z); c.translate(-cx, -cy)
            c.drawPicture(self.monde.picture)
            self.couche_monde(c, sc, t, cam)
            c.restore()
        elif f == "image":
            c.drawColor(self.C["fond"])
            dessine_image(c, self.chemin_projet(sc["image"]), (0, 0, W, H), k=t / sc["_duree"],
                          kb=sc.get("kenburns", "in"), amp=sc.get("ampleur", 0.08))
        else:
            self.fond_abstrait(c, f, t)
        # voile de lisibilité
        voile = sc.get("voile", 0.0)
        if voile: c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=couleur(self.pal["fond"], 255 * voile)))
        sh = skia.GradientShader.MakeLinear([(0, H * 0.70), (0, H)], [couleur(self.pal["fond"], 0), couleur(self.pal["fond"], 225)])
        c.drawRect(skia.Rect.MakeXYWH(0, H * 0.70, W, H * 0.30), skia.Paint(Shader=sh))
        # éléments d'interface
        sortie = 1 - ease_in_out((t - (sc["_duree"] - 0.3)) / 0.3) if idx is not None and idx + 1 < len(self.scenes) else 1.0
        for i, el in enumerate(sc.get("elements", [])):
            if el.get("type") in MONDE_TYPES: continue
            t0 = self.instant(sc, el.get("debut"), 0.2 + 0.25 * i)
            t1 = self.instant(sc, el.get("fin"), 1e9)
            if t < t0 or t > t1 + 0.25: continue
            k = t - t0; a = sortie * (1 - ease_in_out((t - t1) / 0.25) if t > t1 else 1)
            getattr(self, "el_" + el["type"])(c, sc, el, k, a, cam)
        # habillage permanent
        if not sc.get("sans_habillage"): self.habillage(c, cam, f == "monde")
        if not sans_sous_titres: self.sous_titres(c, sc, t)
        return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)

    def fond_abstrait(self, c, f, t):
        c.drawColor(self.C["fond"])
        if f == "grille":
            p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2, Color=skia.Color(255, 255, 255, 26))
            off = (t * 30) % 90
            for x in range(-90, W + 90, 90): c.drawLine(x + off, 0, x + off, H, p)
            for y in range(-90, H + 90, 90): c.drawLine(0, y + off, W, y + off, p)
        elif f == "courbes":
            p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3, Color=skia.Color(255, 255, 255, 30))
            for k in range(16):
                path = skia.Path(); r0 = 100 + k * 90 + math.sin(t + k) * 8
                for a in range(0, 361, 5):
                    rad = math.radians(a)
                    r = r0 + 28 * math.sin(3 * rad + k * .7 + t * .6) + 16 * math.sin(5 * rad - t * .4)
                    (path.moveTo if a == 0 else path.lineTo)(W * .6 + r * math.cos(rad), H * .38 + r * 1.25 * math.sin(rad))
                path.close(); c.drawPath(path, p)
        elif f == "degrade":
            sh = skia.GradientShader.MakeLinear([(0, 0), (0, H)], [self.C["fond"], self.C["fond2"]])
            c.drawPaint(skia.Paint(Shader=sh))

    # -------- éléments dans le monde (coordonnées monde)
    def couche_monde(self, c, sc, t, cam):
        z = cam[2]
        for i, el in enumerate(sc.get("elements", [])):
            ty = el.get("type")
            if ty not in MONDE_TYPES: continue
            t0 = self.instant(sc, el.get("debut"), 0.3); k = t - t0
            if k < 0: continue
            poly = self.monde.parcelle(el["parcelle"]); coul = self.C[el.get("couleur", "accent")]
            if ty == "surbrillance":
                hachures(c, poly, coul, (0.55 + 0.25 * math.sin(k * 5)) * ease_out(k / 0.5), z)
            elif ty == "trace":
                dur = el.get("duree", 1.6); kk = ease_in_out(k / dur)
                if kk >= 1:
                    hachures(c, poly, coul, (0.5 + 0.2 * math.sin(k * 4)) * ease_out((k - dur) / 0.5), z)
                lw = 9 / max(z, .2) * 1.6
                c.drawPath(perimetre_partiel(poly, kk), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style,
                           StrokeWidth=lw * 2.2, StrokeJoin=skia.Paint.kRound_Join, Color=skia.Color(242, 183, 5, 70),
                           MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, lw)))
                c.drawPath(perimetre_partiel(poly, kk), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style,
                           StrokeWidth=lw, StrokeJoin=skia.Paint.kRound_Join, StrokeCap=skia.Paint.kRound_Cap, Color=coul))
                if el.get("bornes", True):
                    for j, (x, y) in enumerate(poly):
                        kb = (k - dur * j / 4 - 0.1) / 0.45
                        if kb <= 0: continue
                        r = 16 / max(z, .2) * 1.4 * overshoot(kb)
                        c.drawCircle(x, y, r * 1.5, skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 80)))
                        c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Color=self.C["blanc"]))
                        c.drawCircle(x, y, r * 0.55, skia.Paint(AntiAlias=True, Color=skia.Color(200, 40, 40)))
                        if el.get("noms_bornes", True):
                            fs = 26 / max(z, .2) * 1.3
                            p = skia.Paint(AntiAlias=True, Color=self.C["blanc"]); p.setAlphaf(clamp(kb))
                            cx, cy = centre(poly); dx, dy = x - cx, y - cy; n = math.hypot(dx, dy) or 1
                            c.drawString(f"B{j + 1}", x + dx / n * r * 2.4 - fs * .5, y + dy / n * r * 2.4 + fs * .35,
                                         police(fs, "Bold"), p)
            elif ty == "emprise":
                # emprise d'un projet (route…) : bande hachurée rouge qui traverse la parcelle
                cx, cy = centre(poly); ang = math.radians(el.get("angle", 20))
                L = el.get("longueur", 1500) * ease_in_out(k / 1.0); lg = el.get("largeur", 120)
                ux, uy = math.cos(ang), math.sin(ang); vx, vy = -uy, ux
                pts = [(cx - ux * L / 2 + vx * lg / 2, cy - uy * L / 2 + vy * lg / 2), (cx + ux * L / 2 + vx * lg / 2, cy + uy * L / 2 + vy * lg / 2),
                       (cx + ux * L / 2 - vx * lg / 2, cy + uy * L / 2 - vy * lg / 2), (cx - ux * L / 2 - vx * lg / 2, cy - uy * L / 2 - vy * lg / 2)]
                if L > 1:
                    hachures(c, pts, self.C["rouge"], 0.75 + 0.2 * math.sin(k * 5), z)
                    bord = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=6 / max(z, .2) * 1.4,
                                      Color=self.C["rouge"], PathEffect=skia.DashPathEffect.Make([28, 16], 0))
                    c.drawLine(*pts[0], *pts[1], bord); c.drawLine(*pts[3], *pts[2], bord)
            elif ty == "cloture":
                # clôture mal placée : ligne rouge tiretée décalée vers l'extérieur d'un côté de la parcelle
                cote, dec = el.get("cote", 1), el.get("decalage", 45)
                a, b = poly[cote % 4], poly[(cote + 1) % 4]; cx, cy = centre(poly)
                mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; nx, ny = mx - cx, my - cy; n = math.hypot(nx, ny) or 1
                ox, oy = nx / n * dec, ny / n * dec; kk = ease_in_out(k / 0.9)
                ax, ay, bx2, by2 = a[0] + ox, a[1] + oy, b[0] + ox, b[1] + oy
                p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=7 / max(z, .2) * 1.5,
                               Color=self.C["rouge"], PathEffect=skia.DashPathEffect.Make([24, 14], 0))
                c.drawLine(ax, ay, lerp(ax, bx2, kk), lerp(ay, by2, kk), p)
                if kk >= 1:
                    zone = skia.Paint(AntiAlias=True, Color=self.C["rouge"]); zone.setAlphaf(0.22 + 0.12 * math.sin(k * 6))
                    c.drawPath(chemin([a, b, (bx2, by2), (ax, ay)]), zone)

    # -------- éléments d'interface (coordonnées écran)
    def position(self, el, cam, defaut=(W / 2, 600)):
        if "parcelle" in el:
            x, y = centre(self.monde.parcelle(el["parcelle"])); sx, sy = self.projette(cam, x, y)
            dx, dy = el.get("decalage", [0, -140]); return sx + dx, sy + dy
        return el.get("x", defaut[0]), el.get("y", defaut[1])

    def styles(self, nom):
        C = self.C
        return {"clair": (C["blanc"], C["fond"], C["rouge"]), "sombre": (C["fond"], C["blanc"], C["accent"]),
                "rouge": (C["rouge"], C["blanc"], C["accent"]), "accent": (C["accent"], C["fond"], C["fond"]),
                "vert": (C["vert"], C["fond"], C["blanc"])}[nom]

    def anim_entree(self, c, el, k, x, y, defaut="pop"):
        a = el.get("anim", defaut)
        if a == "pop": s = overshoot(k / 0.45); c.translate(x, y); c.scale(s, s); c.translate(-x, -y)
        elif a == "monte": c.translate(0, (1 - ease_out(k / 0.5)) * 60)
        elif a == "gauche": c.translate(-(1 - ease_out(k / 0.5)) * 500, 0)
        return clamp(k / 0.3)

    def el_titre(self, c, sc, el, k, a, cam):
        taille = el.get("taille", 76); fond, texte, acc = self.styles(el.get("style", "sombre"))
        x, y = self.position(el, cam, (W / 2, 420)); lw, lh, n = mesure_texte(el["texte"], taille, maxw=el.get("largeur", 860))
        c.save(); a *= self.anim_entree(c, el, k, x, y)
        pad = 42; rect = (x - lw / 2 - pad, y - lh / 2 - pad * .8, lw + 2 * pad, lh + pad * 1.4)
        pt = skia.Paint(); pt.setAlphaf(a); c.saveLayer(None, pt)
        boite(c, rect, fond, rayon=34)
        dessine_texte(c, el["texte"], x, y - lh / 2 + taille * 0.86, taille, texte, acc, maxw=el.get("largeur", 860), ombre=False)
        c.restore(); c.restore()

    def el_etiquette(self, c, sc, el, k, a, cam):
        taille = el.get("taille", 40); fond, texte, acc = self.styles(el.get("style", "clair"))
        x, y = self.position(el, cam); lw, lh, _ = mesure_texte(el["texte"], taille, "Bold", maxw=760)
        x = min(max(x, lw / 2 + 60), W - lw / 2 - 60); y = min(max(y, 260), 1480)   # reste dans la zone sûre
        c.save(); a *= self.anim_entree(c, el, k, x, y)
        pt = skia.Paint(); pt.setAlphaf(a); c.saveLayer(None, pt)
        pad = 28; rect = (x - lw / 2 - pad, y - lh / 2 - 16, lw + 2 * pad, lh + 30)
        if el.get("pointe", "parcelle" in el):
            tri = skia.Path(); by = rect[1] + rect[3]
            tri.moveTo(x - 18, by - 2); tri.lineTo(x + 18, by - 2); tri.lineTo(x, by + 22); tri.close()
            c.drawPath(tri, skia.Paint(AntiAlias=True, Color=fond))
        boite(c, rect, fond, rayon=rect[3] / 2)
        dessine_texte(c, el["texte"], x, y - lh / 2 + taille * 0.88, taille, texte, acc, "Bold", maxw=760, ombre=False)
        c.restore(); c.restore()

    def el_tampon(self, c, sc, el, k, a, cam):
        x, y = self.position(el, cam, (W / 2, 900)); taille = el.get("taille", 96)
        coul = self.C[el.get("couleur", "rouge")]
        s = 1 + 1.6 * (1 - ease_out(k / 0.28))      # arrive de haut et frappe
        lw, lh, _ = mesure_texte(el["texte"], taille)
        c.save(); c.translate(x, y); c.rotate(el.get("angle", -9)); c.scale(s, s)
        pt = skia.Paint(); pt.setAlphaf(a * clamp(k / 0.15)); c.saveLayer(None, pt)
        r = skia.Rect.MakeXYWH(-lw / 2 - 40, -lh / 2 - 26, lw + 80, lh + 44)
        c.drawRRect(skia.RRect.MakeRectXY(r, 18, 18), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=12, Color=coul))
        dessine_texte(c, el["texte"], 0, -lh / 2 + taille * 0.86, taille, coul, coul, ombre=False)
        c.restore(); c.restore()

    def el_liste(self, c, sc, el, k, a, cam):
        y = el.get("y", 700); taille = el.get("taille", 50); t_sc = k + self.instant(sc, el.get("debut"), 0)
        for j, it in enumerate(el["items"]):
            t0 = self.instant(sc, it.get("debut"), self.instant(sc, el.get("debut"), 0.2) + 0.5 * j)
            kk = t_sc - t0
            if kk < 0: continue
            yy = y + j * (taille + 64); ok = it.get("icone", "ok") == "ok"
            c.save(); c.translate(-(1 - ease_out(kk / 0.45)) * 700, 0)
            pt = skia.Paint(); pt.setAlphaf(a * clamp(kk / 0.3)); c.saveLayer(None, pt)
            lw, lh, _ = mesure_texte(it["texte"], taille, "Bold", maxw=720)
            bx = 120; boite(c, (bx, yy - taille - 6, lw + 190, taille + 50), self.C["blanc"], rayon=(taille + 50) / 2)
            ic = self.C["vert"] if ok else self.C["rouge"]
            c.drawCircle(bx + 50, yy - taille / 2 + 18, 32, skia.Paint(AntiAlias=True, Color=ic))
            p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=8, StrokeCap=skia.Paint.kRound_Cap, Color=self.C["blanc"])
            cx, cy = bx + 50, yy - taille / 2 + 18
            if ok: c.drawLine(cx - 14, cy, cx - 4, cy + 11, p); c.drawLine(cx - 4, cy + 11, cx + 15, cy - 12, p)
            else: c.drawLine(cx - 12, cy - 12, cx + 12, cy + 12, p); c.drawLine(cx + 12, cy - 12, cx - 12, cy + 12, p)
            f = police(taille, "Bold"); c.drawString(it["texte"], bx + 105, yy + 4, f, skia.Paint(AntiAlias=True, Color=self.C["fond"]))
            c.restore(); c.restore()

    def el_chiffre(self, c, sc, el, k, a, cam):
        y = el.get("y", 760); v = float(el["valeur"]); kv = ease_out(k / 1.3)
        txt = f"{v * kv:,.0f}".replace(",", " ") if v == int(v) else f"{v * kv:.1f}".replace(".", ",")
        pt = skia.Paint(); pt.setAlphaf(a * clamp(k / 0.3)); c.saveLayer(None, pt)
        dessine_texte(c, txt + el.get("suffixe", ""), W / 2, y, el.get("taille", 260), self.C["accent"], self.C["accent"])
        if el.get("unite"): dessine_texte(c, el["unite"], W / 2, y + 120, 84, self.C["blanc"], self.C["accent"])
        if el.get("legende"): dessine_texte(c, el["legende"], W / 2, y + 220, 52, self.C["blanc"], self.C["accent"], "Bold")
        c.restore()

    def el_badge(self, c, sc, el, k, a, cam):
        x, y = self.position(el, cam, (W / 2, 640)); r = el.get("rayon", 70) * overshoot(k / 0.45)
        coul = self.C[el.get("couleur", "accent")]; pul = 1 + 0.06 * math.sin(k * 6)
        pt = skia.Paint(); pt.setAlphaf(a); c.saveLayer(None, pt)
        c.drawCircle(x, y, r * 1.35 * pul, skia.Paint(AntiAlias=True, Color=couleur(self.pal[el.get("couleur", "accent")], 70)))
        c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Color=coul))
        f = police(r * 1.2); s = el.get("symbole", "!")
        c.drawString(s, x - f.measureText(s) / 2, y + r * 0.42, f,
                     skia.Paint(AntiAlias=True, Color=self.C["fond"] if el.get("couleur", "accent") in ("accent", "vert") else self.C["blanc"]))
        c.restore()

    def el_texte(self, c, sc, el, k, a, cam):
        y = el.get("y", 640); taille = el.get("taille", 100)
        for i, l in enumerate(el["lignes"]):
            kk = k - i * 0.18
            if kk <= 0: continue
            c.save(); c.translate(0, (1 - overshoot(kk / 0.5)) * -70 if el.get("anim") == "pop" else (1 - ease_out(kk / 0.5)) * 80)
            _, h = dessine_texte(c, l, W / 2, y, taille, self.C["blanc"], self.C["accent"], maxw=el.get("largeur", 960),
                                 alpha=a * clamp(kk / 0.3))
            c.restore(); y += h + 18

    def el_logo(self, c, sc, el, k, a, cam):
        x, y = el.get("x", W / 2), el.get("y", 720); larg = el.get("largeur", 760)
        im = image(self.logo_tr); s = larg / im.width() * (0.8 + 0.2 * overshoot(k / 0.7))
        pt = skia.Paint(AntiAlias=True); pt.setAlphaf(a * clamp(k / 0.4))
        c.drawImageRect(im, skia.Rect.MakeXYWH(x - im.width() * s / 2, y - im.height() * s / 2, im.width() * s, im.height() * s),
                        skia.SamplingOptions(skia.FilterMode.kLinear), pt)

    def el_contact(self, c, sc, el, k, a, cam):
        y = el.get("y", 1180); ct = self.marque["contact"]
        lignes = el.get("lignes") or [("vert", "WhatsApp  " + ct["whatsapp"]), ("clair", ct["site"])]
        for j, (sty, txt) in enumerate(lignes):
            kk = k - j * 0.3
            if kk <= 0: continue
            self.el_etiquette(c, sc, {"texte": txt, "style": sty, "x": W / 2, "y": y + j * 120, "taille": el.get("taille", 50),
                                      "anim": "pop"}, kk, a, cam)

    def el_document(self, c, sc, el, k, a, cam):
        """Fiche document illustrée (aucune imitation de document officiel) : bandeau titre, lignes, sceau, numéro."""
        x, y = self.position(el, cam, (W / 2, 820)); e = el.get("echelle", 1.0)
        w, h = 620 * e, 780 * e; kk = ease_out(k / 0.55)
        c.save(); c.translate(x, y + (1 - kk) * 500); c.rotate(lerp(8, el.get("angle", -3), kk)); c.scale(e, e)
        pt = skia.Paint(); pt.setAlphaf(a * clamp(k / 0.25)); c.saveLayer(None, pt)
        w, h = 620, 780
        boite(c, (-w / 2, -h / 2, w, h), self.C["blanc"], rayon=26)
        bande = self.C[el.get("couleur", "fond")]
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), 26, 26), True)
        c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, 190), skia.Paint(Color=bande)); c.restore()
        lw, lh, _ = mesure_texte(el["titre"], 50, maxw=w - 90)
        dessine_texte(c, el["titre"], 0, -h / 2 + 95 - lh / 2 + 50 * 0.86, 50, self.C["blanc"], self.C["accent"], maxw=w - 90, ombre=False)
        gris = skia.Paint(AntiAlias=True, Color=skia.Color(205, 212, 228))
        for i, f in enumerate([0.86, 0.7, 0.8, 0.55, 0.82, 0.64, 0.74]):
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2 + 50, -h / 2 + 250 + i * 56, (w - 100) * f, 20), 10, 10), gris)
        sx, sy = w / 2 - 120, h / 2 - 120; ks = overshoot((k - 0.5) / 0.4)
        if ks > 0:
            cs = self.C[el.get("sceau", "vert")]
            c.drawCircle(sx, sy, 72 * ks, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=8, Color=cs))
            c.drawCircle(sx, sy, 54 * ks, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3, Color=cs))
            p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=10, StrokeCap=skia.Paint.kRound_Cap, Color=cs)
            c.drawLine(sx - 24 * ks, sy, sx - 6 * ks, sy + 20 * ks, p); c.drawLine(sx - 6 * ks, sy + 20 * ks, sx + 28 * ks, sy - 22 * ks, p)
        if el.get("numero"):
            c.drawCircle(-w / 2 + 10, -h / 2 + 10, 66, skia.Paint(AntiAlias=True, Color=self.C["accent"]))
            f = police(80); n = str(el["numero"])
            c.drawString(n, -w / 2 + 10 - f.measureText(n) / 2, -h / 2 + 10 + 29, f, skia.Paint(AntiAlias=True, Color=self.C["fond"]))
        c.restore(); c.restore()

    def el_image(self, c, sc, el, k, a, cam):
        rect = el.get("rect", [90, 330, 900, 900]); t_sc = k + self.instant(sc, el.get("debut"), 0)
        c.save(); a *= self.anim_entree(c, el, k, rect[0] + rect[2] / 2, rect[1] + rect[3] / 2, "monte")
        if el.get("cadre", True): boite(c, (rect[0] - 14, rect[1] - 14, rect[2] + 28, rect[3] + 28), self.C["blanc"], rayon=40)
        dessine_image(c, self.chemin_projet(el["fichier"]), rect, k=t_sc / sc["_duree"], kb=el.get("kenburns", "in"),
                      amp=el.get("ampleur", 0.06), rayon=30, alpha=a)
        c.restore()

    # -------- habillage permanent : logo en haut à droite + mini-carte en haut à gauche
    def habillage(self, c, cam, monde):
        im = image(self.logo_badge); s = 116 / im.width()
        c.drawImageRect(im, skia.Rect.MakeXYWH(W - 50 - 116, 60, 116, 116), skia.SamplingOptions(skia.FilterMode.kLinear),
                        skia.Paint(AntiAlias=True))
        if monde:
            mw, mh = 112, 150; x0, y0 = 50, 60; s = min(mw / LARGEUR, mh / HAUTEUR)
            boite(c, (x0 - 6, y0 - 6, mw + 12, mh + 12), self.C["blanc"], rayon=16)
            c.save(); c.clipRect(skia.Rect.MakeXYWH(x0, y0, mw, mh)); c.translate(x0, y0); c.scale(s, s)
            c.drawPicture(self.monde.picture)
            cx, cy, z = cam; vw, vh = W / z, H / z
            c.drawRect(skia.Rect.MakeXYWH(cx - vw / 2, cy - vh * 0.42, vw, vh),
                       skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4 / s * 0.6, Color=self.C["accent"]))
            c.restore()

    # -------- sous-titres karaoké : mots prononcés en blanc, à venir atténués, mots-clés en accent
    def sous_titres(self, c, sc, t):
        mots = sc["_mots"]
        if not mots or t < mots[0][1] - 0.1: return
        # découpe en groupes de 7 mots max, coupés à la ponctuation
        groupes, cur = [], []
        for i, (m, d, f) in enumerate(mots):
            cur.append(i)
            if len(cur) >= 7 or (m[-1:] in ",.;:!?" and len(cur) >= 3): groupes.append(cur); cur = []
        if cur: groupes.append(cur)
        g = next((g for g in groupes if mots[g[-1]][2] + 0.25 >= t), groupes[-1])
        texte = " ".join(("*" + mots[i][0] + "*") if sc["_accent"][i] else mots[i][0] for i in g)
        alphas = [1.0 if t >= mots[i][1] else 0.38 for i in g]
        y = self.sb.get("sous_titres_y", 1630)
        dessine_texte(c, texte, W / 2, y, 58, self.C["blanc"], self.C["accent"], "Bold", maxw=920, alphas=alphas)

    # ------------------------------------------------------------------ transitions entre scènes
    def compose(self, a, b, kind, k):
        k = ease_in_out(k); Wp = a.shape[1]
        if kind == "pousse":
            off = int(Wp * k); out = np.empty_like(a); out[:, :Wp - off] = a[:, off:]; out[:, Wp - off:] = b[:, :off]; return out
        if kind == "volet":
            x = int(Wp * k); out = a.copy(); out[:, :x] = b[:, :x]; return out
        if kind == "flash":
            w = np.full_like(a, 255); return (a * (1 - k) + w * k).astype(np.uint8) if k < .5 else (w * (1 - k) + b * k).astype(np.uint8)
        return (a * (1 - k) + b * k).astype(np.uint8)

    # ------------------------------------------------------------------ sortie
    def rendre(self, sortie):
        os.makedirs(sortie, exist_ok=True)
        s = self.echelle; tmp = os.path.join(sortie, "_muet.mp4")
        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{int(W * s)}x{int(H * s)}",
               "-r", str(self.fps), "-i", "-", "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
               "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp]
        pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        n = int(self.total * self.fps); TR = 0.45
        couv = self.sb.get("couverture_en_ouverture", 0)
        img_couv = self.image_couverture() if couv else None
        for fi in range(n):
            T = fi / self.fps
            if img_couv is not None and T < couv:
                pr.stdin.write(img_couv.tobytes()); continue
            idx = max(i for i, sc in enumerate(self.scenes) if sc["_debut"] <= T + 1e-9)
            sc = self.scenes[idx]; t = T - sc["_debut"]
            img = self.image_scene(idx, t)
            if idx + 1 < len(self.scenes) and sc["_duree"] - t < TR:
                nx = self.scenes[idx + 1]; tr = sc.get("transition", "auto")
                if tr == "auto": tr = "camera" if self.fond(sc) == "monde" and self.fond(nx) == "monde" else "fondu"
                if tr != "camera" and tr != "coupe":
                    img = self.compose(img, self.image_scene(idx + 1, 0.0), tr, 1 - (sc["_duree"] - t) / TR)
            pr.stdin.write(img.tobytes())
            if fi % (self.fps * 5) == 0: print(f"  rendu {T:5.1f}/{self.total:.1f} s", flush=True)
        pr.stdin.close(); pr.wait()
        self.mixer(sortie, tmp)
        os.remove(tmp)
        self.couverture(sortie)
        instants = [sc["_debut"] + min(sc["_duree"] - 0.5, (sc["_mots"][-1][2] if sc["_mots"] else sc["_duree"] * 0.6) + 0.2)
                    for sc in self.scenes]
        planche(os.path.join(sortie, "video.mp4"), os.path.join(sortie, "planche-controle.jpg"), instants)
        rapport = {"video": os.path.join(sortie, "video.mp4"), "duree_s": round(self.total, 2),
                   "scenes": [{"n": i + 1, "debut": round(sc["_debut"], 2), "duree": round(sc["_duree"], 2),
                               "voix": bool(sc["_audio"]), "horodatage": sc["_horodatage"]} for i, sc in enumerate(self.scenes)]}
        json.dump(rapport, open(os.path.join(sortie, "rapport.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(json.dumps({k: rapport[k] for k in ("video", "duree_s")}, ensure_ascii=False))

    def mixer(self, sortie, muet):
        A = self.marque.get("audio", {}); total = self.total
        musique = self.sb.get("musique")
        mus = self.chemin_projet(musique) if musique else os.path.join(sortie, "_musique.wav")
        if not musique: synth_musique(mus, total)
        wh = os.path.join(sortie, "_whoosh.wav"); synth_whoosh(wh)
        ins = ["-i", muet, "-stream_loop", "-1", "-i", mus]; filt = []; voix = []; k = 2
        for sc in self.scenes:
            if not sc["_audio"]: continue
            ins += ["-i", sc["_audio"]]; ms = int((sc["_debut"] + sc["_voix"]) * 1000)
            filt.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[v{k}]"); voix.append(f"[v{k}]"); k += 1
        wh_lab = []
        for i, sc in enumerate(self.scenes[1:], 1):
            ins += ["-i", wh]; ms = max(0, int((sc["_debut"] - 0.25) * 1000))
            filt.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.35,adelay={ms}|{ms}[w{k}]"); wh_lab.append(f"[w{k}]"); k += 1
        vol = A.get("musique_volume", 0.12)
        filt.append(f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{total:.3f},volume={vol},"
                    f"afade=t=in:d=1.2,afade=t=out:st={max(0, total - 2.5):.3f}:d=2.5[mus]")
        if voix:
            filt.append("".join(voix) + f"amix=inputs={len(voix)}:normalize=0:dropout_transition=0,asplit=2[vsc][vmix]")
            filt.append("[mus][vsc]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=450[duck]")
            base = "[duck][vmix]"; nb = 2
        else:
            base = "[mus]"; nb = 1
        base += "".join(wh_lab); nb += len(wh_lab)
        lufs = A.get("lufs", -16) if voix else -18
        filt.append(f"{base}amix=inputs={nb}:normalize=0:dropout_transition=0,"
                    f"loudnorm=I={lufs}:TP={A.get('true_peak', -1.5)}:LRA=11,aresample=48000[aout]")
        subprocess.check_call(["ffmpeg", "-y", "-v", "error"] + ins + ["-filter_complex", ";".join(filt),
                               "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                               "-t", f"{total:.3f}", "-movflags", "+faststart", os.path.join(sortie, "video.mp4")])
        for f in ("_whoosh.wav", "_musique.wav"):
            if os.path.exists(os.path.join(sortie, f)): os.remove(os.path.join(sortie, f))

    def image_couverture(self):
        cv = self.sb.get("couverture")
        if not cv: return None
        sc = dict(cv); sc.setdefault("fond", "monde"); sc["_duree"] = 10; sc["_mots"] = []; sc["_accent"] = []
        for el in sc.get("elements", []): el["debut"] = 0
        sauv = self.echelle
        img = self.image_scene(None, 5.0, sans_sous_titres=True, sc=sc)
        self.echelle = sauv; return img

    def couverture(self, sortie):
        if not self.sb.get("couverture"): return
        e = self.echelle; self.echelle = 1.0
        img = self.image_couverture(); self.echelle = e
        from PIL import Image
        im = Image.fromarray(img, "RGBA").convert("RGB")
        im.save(os.path.join(sortie, "couverture.png")); im.save(os.path.join(sortie, "couverture.jpg"), quality=92)

# ------------------------------------------------------------------ audio synthétique (libre de droits)
def synth_musique(p, duree, sr=48000):
    """Nappe douce (accords la m – fa – do – sol) + pulsation légère : fond musical neutre, sans droits."""
    n = int((duree + 1) * sr); t = np.arange(n) / sr; out = np.zeros(n)
    accords = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [130.81, 164.81, 196.0], [196.0, 246.94, 293.66]]
    mesure = 3.2
    for i in range(int(duree / mesure) + 2):
        a, b = int(i * mesure * sr), min(n, int((i + 1) * mesure * sr + 0.8 * sr))
        if a >= n: break
        tt = t[a:b] - t[a]; env = np.minimum(1, tt / 0.8) * np.exp(-tt * 0.25)
        for f in accords[i % 4]:
            out[a:b] += env * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt + 0.5)) * 0.12
        for j in range(4):    # pulsation basse discrète à chaque temps
            s = a + int(j * mesure / 4 * sr)
            if s >= n: break
            e = min(n, s + int(0.25 * sr)); tb = t[s:e] - t[s]
            out[s:e] += np.sin(2 * np.pi * accords[i % 4][0] / 2 * tb) * np.exp(-tb * 14) * 0.25
    out = out / (np.abs(out).max() + 1e-9) * 0.6
    ecrire_wav(p, out, sr)

def synth_whoosh(p, sr=48000):
    d = 0.55; n = int(d * sr); rnd = np.random.default_rng(3); bruit = rnd.standard_normal(n)
    # bruit filtré dont la fréquence de coupure monte puis descend
    out = np.zeros(n); y = 0.0; t = np.arange(n) / n
    for i in range(n):
        a = 0.02 + 0.25 * math.sin(math.pi * t[i]); y += a * (bruit[i] - y); out[i] = y
    out *= np.sin(np.pi * t) ** 2; out = out / (np.abs(out).max() + 1e-9) * 0.5
    ecrire_wav(p, out, sr)

def ecrire_wav(p, x, sr):
    st = np.repeat((np.clip(x, -1, 1) * 32767).astype(np.int16)[:, None], 2, axis=1)
    with wave.open(p, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(st.tobytes())

# ------------------------------------------------------------------ contrôle visuel
def planche(video, sortie, instants, colonnes=8):
    """Planche de contrôle : une image par scène, prise à la fin de la phrase (tous les éléments sont visibles)."""
    from PIL import Image, ImageDraw, ImageFont
    try: fnt = ImageFont.truetype(next(d + "Inter-Bold.otf" for d in POLICES if os.path.exists(d + "Inter-Bold.otf")), 15)
    except Exception: fnt = None
    w, h = 216, 384; lignes = (len(instants) + colonnes - 1) // colonnes
    pl = Image.new("RGB", (colonnes * (w + 6) + 6, lignes * (h + 28) + 6), (20, 20, 20)); d = ImageDraw.Draw(pl)
    for i, ts in enumerate(instants):
        raw = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", f"{ts:.2f}", "-i", video, "-frames:v", "1",
                                       "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
        x, y = 6 + (i % colonnes) * (w + 6), 6 + (i // colonnes) * (h + 28)
        pl.paste(Image.frombytes("RGB", (w, h), raw), (x, y))
        d.text((x + 4, y + h + 5), f"scène {i + 1}  {ts:.1f} s", fill=(240, 200, 40), font=fnt)
    pl.save(sortie, quality=88)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Rendu d'une vidéo Géomètre Topo")
    ap.add_argument("projet"); ap.add_argument("--brouillon", action="store_true", help="demi-résolution, 15 i/s (rapide)")
    ap.add_argument("--sortie")
    a = ap.parse_args()
    v = Video(a.projet, a.brouillon)
    nom = os.path.basename(os.path.abspath(a.projet).rstrip("/"))
    v.rendre(a.sortie or os.path.join(RACINE, "sortie", nom + ("-brouillon" if a.brouillon else "")))
