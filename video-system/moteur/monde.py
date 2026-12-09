"""Le « monde cadastral » : un plan de ville vectoriel continu dans lequel la caméra voyage.

Idées des catalogues appliquées : n°1 « La ville-carte » (un seul espace, la caméra glisse d'un lieu
à l'autre) et n°9 « Cadastre vivant » (parcelles en lignes fines, la parcelle de l'histoire pulse).

Le monde est déterministe (graine fixe) : une même référence de parcelle [bx, by, k] désigne toujours
la même parcelle, d'une vidéo à l'autre.
  bx, by : colonne et ligne de l'îlot (0..COLS-1, 0..ROWS-1)
  k      : numéro de la parcelle dans l'îlot (0..NX*NY-1, de gauche à droite puis de haut en bas)
"""
import math, random
import skia

BLOC, ROUTE = 640, 70          # taille d'un îlot et largeur des routes (unités monde)
COLS, ROWS = 7, 9              # îlots
NX, NY = 2, 3                  # parcelles par îlot
LARGEUR, HAUTEUR = COLS * BLOC, ROWS * BLOC


def _hex(h, a=255):
    h = h.lstrip("#")
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


class Monde:
    def __init__(self, pal, graine=7, options=None):
        self.pal = pal
        self.options = options or {}
        self.style = self.options.get("style", "plan")
        rnd = random.Random(graine)
        self.parcelles = {}      # (bx,by,k) -> liste de 4 points
        self.batiments = []      # rectangles (x,y,w,h,angle)
        self.arbres = []         # (x,y,r)
        for by in range(ROWS):
            for bx in range(COLS):
                x0, y0 = bx * BLOC + ROUTE / 2, by * BLOC + ROUTE / 2
                w, h = BLOC - ROUTE, BLOC - ROUTE
                # sommets internes jitterés, bords alignés sur la route
                pts = {}
                for j in range(NY + 1):
                    for i in range(NX + 1):
                        jx = 0 if i in (0, NX) else rnd.uniform(-0.16, 0.16) * w / NX
                        jy = 0 if j in (0, NY) else rnd.uniform(-0.16, 0.16) * h / NY
                        pts[(i, j)] = (x0 + i * w / NX + jx, y0 + j * h / NY + jy)
                for j in range(NY):
                    for i in range(NX):
                        poly = [pts[(i, j)], pts[(i + 1, j)], pts[(i + 1, j + 1)], pts[(i, j + 1)]]
                        k = j * NX + i
                        self.parcelles[(bx, by, k)] = poly
                        cx, cy = centre(poly)
                        r = rnd.random()
                        if r < 0.55:      # maison
                            bw, bh = rnd.uniform(70, 130), rnd.uniform(60, 110)
                            self.batiments.append((cx + rnd.uniform(-30, 30), cy + rnd.uniform(-30, 30), bw, bh,
                                                   rnd.uniform(-8, 8)))
                        elif r < 0.8:     # jardin
                            for _ in range(rnd.randint(2, 5)):
                                self.arbres.append((cx + rnd.uniform(-90, 90), cy + rnd.uniform(-70, 70),
                                                    rnd.uniform(14, 26)))
        # rivière
        self.riviere = skia.Path()
        for i in range(0, 61):
            y = i / 60 * HAUTEUR
            x = LARGEUR * 0.82 + math.sin(i / 60 * 7.0) * 260 + math.sin(i / 60 * 17) * 40
            (self.riviere.moveTo if i == 0 else self.riviere.lineTo)(x, y)
        self.picture = self._enregistrer()           # plan à plat (style v1, mini-carte)
        if self.style == "iso":
            from ville import preparer_ville
            preparer_ville(self, graine)

    def parcelle(self, ref):
        return self.parcelles[tuple(ref)]

    def lieu(self, nom):
        """Lieu nommé de la ville (bâtiment administratif) : dict avec centre, hauteur, nom affiché, icône."""
        ch = getattr(self, "chantier", None)
        if nom == "chantier" and ch is not None: return {"centre": ch.centre, "h": 0, "nom": "chantier"}
        lieux = getattr(self, "lieux", {})
        if nom not in lieux: raise KeyError(f"lieu inconnu : {nom} (connus : {', '.join(lieux) or 'aucun, style plan'})")
        return lieux[nom]

    def _enregistrer(self):
        pal = self.pal
        rec = skia.PictureRecorder()
        c = rec.beginRecording(skia.Rect.MakeWH(LARGEUR, HAUTEUR))
        c.drawRect(skia.Rect.MakeWH(LARGEUR, HAUTEUR), skia.Paint(Color=_hex(pal["route"])))
        # courbes de niveau en filigrane sous les îlots
        pc = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3,
                        Color=skia.Color(255, 255, 255, 16))
        for k in range(26):
            p = skia.Path(); r0 = 140 + k * 120
            for a in range(0, 361, 4):
                rad = math.radians(a)
                r = r0 + 40 * math.sin(3 * rad + k * .7) + 22 * math.sin(5 * rad - k * .3)
                x, y = LARGEUR * 0.35 + r * math.cos(rad), HAUTEUR * 0.45 + r * 1.2 * math.sin(rad)
                (p.moveTo if a == 0 else p.lineTo)(x, y)
            p.close(); c.drawPath(p, pc)
        fill = skia.Paint(AntiAlias=True, Color=_hex(pal["parcelle"]))
        trait = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.5,
                           Color=skia.Color(255, 255, 255, 70))
        for poly in self.parcelles.values():
            p = chemin(poly); c.drawPath(p, fill); c.drawPath(p, trait)
        # axe des routes (tirets)
        tir = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3,
                         Color=skia.Color(255, 255, 255, 40),
                         PathEffect=skia.DashPathEffect.Make([26, 22], 0))
        for bx in range(COLS + 1):
            c.drawLine(bx * BLOC, 0, bx * BLOC, HAUTEUR, tir)
        for by in range(ROWS + 1):
            c.drawLine(0, by * BLOC, LARGEUR, by * BLOC, tir)
        # rivière
        c.drawPath(self.riviere, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=90,
                                            StrokeCap=skia.Paint.kRound_Cap, Color=skia.Color(40, 120, 200, 150)))
        # bâtiments (toit + ombre)
        for (x, y, w, h, ang) in self.batiments:
            c.save(); c.rotate(ang, x, y)
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - w / 2 + 8, y - h / 2 + 10, w, h), 8, 8),
                        skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 60)))
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h), 8, 8),
                        skia.Paint(AntiAlias=True, Color=skia.Color(225, 232, 245, 255)))
            c.drawRect(skia.Rect.MakeXYWH(x - w / 2, y - 3, w, 6), skia.Paint(Color=skia.Color(180, 192, 215, 255)))
            c.restore()
        for (x, y, r) in self.arbres:
            c.drawCircle(x + 5, y + 6, r, skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 50)))
            c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Color=_hex(pal["vert"], 230)))
        return rec.finishRecordingAsPicture()


def centre(poly):
    return sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly)


def chemin(poly, ferme=True):
    p = skia.Path(); p.moveTo(*poly[0])
    for q in poly[1:]: p.lineTo(*q)
    if ferme: p.close()
    return p


def perimetre_partiel(poly, k):
    """Chemin du contour de la parcelle tracé à k (0..1) : effet « tracé du géomètre »."""
    pts = poly + [poly[0]]
    longs = [math.dist(pts[i], pts[i + 1]) for i in range(len(poly))]
    total = sum(longs) * max(0.0, min(1.0, k))
    p = skia.Path(); p.moveTo(*pts[0])
    for i, L in enumerate(longs):
        if total <= 0: break
        if total >= L: p.lineTo(*pts[i + 1]); total -= L
        else:
            f = total / L
            p.lineTo(pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f)
            total = 0
    return p
