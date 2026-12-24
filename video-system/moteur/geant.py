"""Lettres géantes (style « titres américains ») : chaque mot fait ce qu'il dit.

Fonds unis à grain de papier ("fond" : papier, jaune, rouge, nuit, ciel, vert ; "fonds" pour en changer sur un mot), mots
géants serrés (Mona Sans) et lignes en italique (Playfair Display) qui apparaissent avec la voix. Format et liste des
éléments : docs/STORYBOARD.md, « Lettres géantes ». Les lettres debout dans le quartier 3D sont dans lettres3d.py."""
import math
from functools import lru_cache
import numpy as np
import skia

import lettres as L
from outils import clamp, ease_out, ease_in_out, overshoot, lerp, couleur, normalise, image, _img

W, H = 1080, 1920
FONDS = {"papier": "#F4F0E7", "jaune": "#F7BE0B", "rouge": "#E23B42", "nuit": "#0D1B4B", "ciel": "#BFE1FF", "vert": "#2FB45A", "village": "#D3ECF8"}
CHUTE = 0.24                                  # durée de la chute d'un mot : l'impact tombe sur le mot de la voix


def fluide(t, p=4): t = clamp(t); return 1 - (1 - t) ** p
def vif(t): t = clamp(t); return 4 * t ** 3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


@lru_cache(None)
def grain():
    """Grain d'impression et deux plis de papier, en gris moyen (fusion lumière douce)."""
    from PIL import Image
    rng = np.random.default_rng(4); w, h = W + 120, H + 120
    def nuage(n): return np.asarray(Image.fromarray(rng.normal(0, 1, (n * h // w, n)).astype(np.float32)).resize((w, h), Image.BICUBIC))
    a = 128 + 9 * nuage(9) + 5 * nuage(40) + 9 * np.asarray(Image.fromarray(rng.normal(0, 1, (h // 2, w // 2)).astype(np.float32)).resize((w, h)))
    y, x = np.arange(h)[:, None], np.arange(w)[None]
    for d in (x - w * 0.5, y - h * 0.36): a = a + 26 * np.exp(-(d / 2.2) ** 2) - 20 * np.exp(-((d - 7) / 9.0) ** 2)
    v = np.clip(a, 0, 255).astype(np.uint8)
    return skia.Image.fromarray(np.dstack([v, v, v, np.full_like(v, 255)]), colorType=skia.kRGBA_8888_ColorType)


def calque(c, sx=0.0, sy=0.0, alpha=1.0):
    """Calque à opacité donnée, flouté dans une direction (flou de mouvement)."""
    p = skia.Paint(); p.setAlphaf(clamp(alpha))
    if sx > 0.5 or sy > 0.5: p.setImageFilter(skia.ImageFilters.Blur(max(sx, 0.01), max(sy, 0.01)))
    c.saveLayer(None, p)


def dessine_mot(c, m, x, y, h, coul, etire=1.0, sauf=(), trait=None, tirets=None):
    """Mot `m` : bord gauche en x, ligne de base en y, capitales hautes de h pixels."""
    p = skia.Paint(AntiAlias=True, Color=coul)
    if trait:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(trait); p.setStrokeJoin(skia.Paint.kRound_Join)
        if tirets: p.setPathEffect(skia.DashPathEffect.Make(tirets, 0))
    for i, (_, q, lx, _) in enumerate(m.lettres):
        if i in sauf: continue
        r = skia.Path(q); r.transform(skia.Matrix().setScale(h, h * etire).postTranslate(x + lx * h, y)); c.drawPath(r, p)


def symbole_borne(c, x, y, r, fond, rx=None):
    """La borne vue de dessus, mire de topographe : elle remplace la lettre O (ellipse de demi-axes rx, r)."""
    rx = rx or r; c.save(); c.translate(x, y); c.scale(rx / r, 1)
    A = lambda col: skia.Paint(AntiAlias=True, Color=col)
    c.drawCircle(0, 0, r, A(fond)); c.drawCircle(0, 0, r * 0.70, A(skia.ColorWHITE))
    o = skia.Rect.MakeLTRB(-r * 0.70, -r * 0.70, r * 0.70, r * 0.70)
    for a in (0, 180): c.drawArc(o, a, 90, True, A(couleur("#E23B42")))
    c.drawCircle(0, 0, r * 0.13, A(fond)); c.restore()


class Geant:
    # ------------------------------------------------------------------ couleurs, instants
    def col(self, nom, a=255):
        return couleur(FONDS.get(nom) or self.pal.get(nom, nom), a)

    def suite_mots(self, sc, texte, depuis=None):
        """Instant de chaque mot de `texte`, retrouvé dans l'ordre dans la phrase dite (sinon, juste après le précédent)."""
        dits = sc["_mots"]; i = 0; t = depuis if depuis is not None else 0.0
        if depuis is not None:
            while i < len(dits) and dits[i][1] < depuis - 0.02: i += 1
        res = []
        for mot in texte.split():
            n = normalise(mot); j = next((j for j in range(i, len(dits)) if n and normalise(dits[j][0]) == n), None)
            if j is not None: t = dits[j][1]; i = j + 1
            elif res: t += 0.07
            res.append((mot, t))
        return res

    # ------------------------------------------------------------------ fond, cadre et secousses
    def est_geant(self, sc): return self.fond(sc) in FONDS

    def fond_geant(self, c, sc, t):
        nom = self.fond(sc)
        for f in sc.get("fonds", []):
            if t >= self.instant(sc, f["debut"], 0.0): nom = f["fond"]
        c.drawColor(self.col(nom))
        p = skia.Paint(BlendMode=skia.BlendMode.kSoftLight); p.setAlphaf(0.9 if nom == "papier" else 0.55)
        c.drawImage(grain(), -60, -60, skia.SamplingOptions(), p)
        if nom == "village": self.decor_papier(c, nom, sc, t)                   # collines de papier (moteur/fige.py)

    def cadre_geant(self, c, sc, t):
        """Caméra à plat : poussée lente, coups de zoom ("coups"), secousse à chaque impact ("choc" des éléments)."""
        z = 1 + sc.get("poussee", 0.03) * clamp(t / sc["_duree"]); dx = dy = 0.0
        for g in sc.get("coups", []):
            z *= lerp(1, g.get("zoom", 1.08), fluide((t - self.instant(sc, g["debut"], 0)) / g.get("duree", 0.22)))
        for el in sc.get("elements", []):
            a = el.get("choc", 0)
            if not a: continue
            k = t - self.instant(sc, el.get("debut"), 0.0) - (CHUTE if el.get("entree", "chute") == "chute" else 0.09)
            if 0 <= k < 0.45:
                e = a * math.exp(-k / 0.09); dx += e * math.sin(k * 71 + 1.0) * 0.55; dy += e * math.sin(k * 57)
        z *= 1 + (abs(dx) + abs(dy)) * 0.0012
        c.translate(W / 2 + dx, H * 0.44 + dy); c.scale(z, z); c.translate(-W / 2, -H * 0.44)

    # ------------------------------------------------------------------ entrées et sorties d'un mot
    def entree_mot(self, el, k):
        """(dx, dy, échelle, échelle verticale, flou x, flou y, opacité) à k secondes de l'apparition."""
        e = el.get("entree", "chute")
        if e == "chute":                       # tombe du haut de l'image, dépasse, se pose (référence Allsop)
            if k < CHUTE:
                u = k / CHUTE; h = el.get("chute", 1500); return 0, -h * (1 - u * u), 1, 1, 0, 2 * u * h / CHUTE / 30 * 0.30, 1
            r = k - CHUTE; a = math.exp(-r / 0.085)
            return 0, 46 * a * math.sin(r * math.pi / 0.13), 1, 1 - 0.06 * a, 0, 0, 1
        if e == "frappe":                      # arrive vers l'écran et cogne
            u = clamp(k / 0.11); s = lerp(1.9, 1.0, u * u); r = max(0, k - 0.11)
            return 0, 0, s * (1 - 0.022 * math.exp(-r / 0.07) * math.sin(r * 42)), 1, (1 - u) * 26, (1 - u) * 26, clamp(k / 0.07)
        if e in ("droite", "gauche"):          # coup de fouet latéral
            u = clamp(k / 0.26); v = (1 - u) ** 3; s = 1 if e == "droite" else -1
            return s * (1300 * v - 34 * math.sin(clamp((k - 0.26) / 0.2) * math.pi) * (k > 0.26)), 0, 1, 1, 3 * (1 - u) ** 2 * 1300 / 0.26 / 30 * 0.28, 0, 1
        if e == "leve":                        # se dresse depuis la ligne de base
            u = overshoot(k / 0.38, 1.5); return 0, 0, 1, max(0.02, u), 0, (1 - clamp(k / 0.2)) * 14, 1
        if e == "flou":                        # sort du flou
            u = fluide(k / 0.22, 3); return 0, 0, lerp(1.08, 1, u), 1, (1 - u) * 30, (1 - u) * 30, clamp(k / 0.12)
        return 0, 0, 1, 1, 0, 0, 1

    def sortie_mot(self, sc, el, t):
        s = el.get("sortie")
        if not s: return 0, 0, 0, 0
        k = t - self.instant(sc, s["debut"], 1e9)
        if k <= 0: return 0, 0, 0, 0
        d = s.get("duree", 0.24); u = clamp(k / d); v = u ** 3; vit = 3 * u * u / d / 30 * 0.28; l = s.get("course", 1900)
        return {"haut": (0, -l * v, 0, l * vit), "bas": (0, l * v, 0, l * vit),
                "droite": (l * v, 0, l * vit, 0), "gauche": (-l * v, 0, l * vit, 0)}[s.get("type", "haut")]

    # ------------------------------------------------------------------ mot géant
    def el_mot(self, c, sc, el, k, a, P):
        """Mot géant ajusté à une largeur. Voir docs/STORYBOARD.md pour les options (barre, presse, etire, fantome, remplit,
        pente, borne, oeil)."""
        t = self._t; lg = el.get("largeur", 980); x0 = el.get("x", (W - lg) / 2); y = el.get("y", 960)
        m, h = L.ajuste(el["texte"], lg, el.get("hauteur"), el.get("serre", 0.045)); coul = self.col(el.get("couleur", "nuit"))
        dx, dy, s, sv, fx, fy, al = self.entree_mot(el, k); ox, oy, gx, gy = self.sortie_mot(sc, el, t)
        cx, cy = x0 + lg / 2, y - h / 2
        if el.get("fantome") is not None:      # le mot arraché laisse son contour en pointillés
            kf = t - self.instant(sc, el["fantome"], 0.0)
            if kf > 0: calque(c, 0, 0, clamp(kf / 0.12)); dessine_mot(c, m, x0, y, h, self.col(el.get("couleur", "nuit"), 150), trait=5, tirets=[20, 14]); c.restore()
        if abs(ox) + abs(oy) > 1850: return
        c.save(); c.translate(dx + ox, dy + oy)
        c.translate(cx, y); c.rotate(el.get("angle", 0)); c.scale(s, s * sv); c.translate(-cx, -y)
        flou = fx + gx > 0.5 or fy + gy > 0.5 or al * a < 0.999
        if flou: calque(c, fx + gx, fy + gy, al * a)
        if el.get("ombre"):
            c.save(); c.translate(0, h * 0.045); calque(c, 16, 16, 0.42); dessine_mot(c, m, x0, y, h, self.col("nuit")); c.restore(); c.restore()
        if el.get("presse"): self._presse(c, sc, el, t, y, h, coul)
        elif el.get("etire"): self._etire(c, sc, el, t, m, x0, y, h, coul)
        elif el.get("remplit"): self._remplit(c, sc, el, t, m, x0, y, h, coul)
        elif el.get("pente"): self._pente(c, sc, el, k, m, x0, y, h, coul)
        elif el.get("lettre_a_lettre"):
            for i in range(len(m.lettres)):
                kl = k - i * el["lettre_a_lettre"]
                if kl <= 0: continue
                _, ly, _, _, _, lf, _ = self.entree_mot({"entree": "chute", "chute": 1100}, kl)
                c.save(); c.translate(0, ly); (calque(c, 0, lf) if lf > 0.5 else None)
                dessine_mot(c, m, x0, y, h, coul, sauf=[j for j in range(len(m.lettres)) if j != i]); (c.restore() if lf > 0.5 else None); c.restore()
        else:
            o = el.get("borne", el.get("oeil")); ks = t - self.instant(sc, el["suite"], 0.0) if "suite" in el else 1e9
            if ks > 0:                          # "suite" : le O arrive d'abord, le reste du mot tombe à cet instant
                _, ly, _, _, _, lf, _ = self.entree_mot({"entree": "chute"}, ks); c.save(); c.translate(0, ly); calque(c, 0, lf)
                dessine_mot(c, m, x0, y, h, coul, sauf=() if o is None else (o,)); c.restore(); c.restore()
            if o is not None: self._o(c, sc, el, t, m, x0, y, h, coul, o)
        b = el.get("barre")
        if b:
            kb = fluide((t - self.instant(sc, b["debut"], 1e9)) / 0.16, 3)
            if kb > 0:
                e = h * b.get("epaisseur", 0.13); yb = y - h * 0.5
                c.drawPath(skia.Path().addPoly([skia.Point(x0 - 24, yb + e * 0.9), skia.Point(x0 - 24, yb - e * 0.1),
                           skia.Point(x0 - 24 + (lg + 48) * kb, yb - e * 0.9), skia.Point(x0 - 24 + (lg + 48) * kb, yb + e * 0.1)], True),
                           skia.Paint(AntiAlias=True, Color=self.col(b.get("couleur", "rouge"))))
        if flou: c.restore()
        c.restore()

    def _presse(self, c, sc, el, t, y, h, coul):
        """Le mot est pris entre deux mâchoires : il se resserre et s'allonge."""
        e = el["presse"]; u = vif((t - self.instant(sc, e["debut"], 0)) / e.get("duree", 0.45)); de, a = el.get("largeur", 980), e.get("a", 430)
        r = t - self.instant(sc, e["debut"], 0) - e.get("duree", 0.45)
        lg = lerp(de, a, u) + (7 * math.sin(r * 60) * math.exp(-r / 0.12) if r > 0 else 0)
        m = L.mot(el["texte"], round(lerp(L.WDTH_MAX, L.WDTH_MIN, clamp(u * 1.25)), 0)); hh = lerp(h, e.get("hauteur", 620), u)
        x0 = W / 2 - lg / 2; yb = y + (hh - h) / 2; p = skia.Paint(AntiAlias=True, Color=coul)
        c.save(); c.translate(x0, yb); c.scale(lg / m.larg, hh)
        for _, q, lx, _ in m.lettres: c.save(); c.translate(lx, 0); c.drawPath(q, p); c.restore()
        c.restore()
        rg = skia.Paint(AntiAlias=True, Color=self.col("rouge")); hm = 760; ym = y - h / 2 - hm / 2; ka = fluide((t - self.instant(sc, e["debut"], 0) + 0.25) / 0.3)
        for s in (-1, 1):
            xb = W / 2 + s * (lg / 2 + 26 + (1 - ka) * 500)
            c.drawRect(skia.Rect.MakeLTRB(min(xb, xb + s * 900), ym, max(xb, xb + s * 900), ym + hm), rg)
            for i in range(9):                                     # dents de la mâchoire
                yy = ym + (i + 0.5) * hm / 9
                c.drawPath(skia.Path().addPoly([skia.Point(xb + s * 2, yy - hm / 18), skia.Point(xb - s * 22, yy), skia.Point(xb + s * 2, yy + hm / 18)], True), rg)

    def _etire(self, c, sc, el, t, m, x0, y, h, coul):
        """Les fûts des lettres s'allongent jusqu'en bas de l'image : des barreaux."""
        e = el["etire"]; u = fluide((t - self.instant(sc, e["debut"], 1e9)) / e.get("duree", 0.5), 4); dy = e.get("dy", 1200) * u / h
        p = skia.Paint(AntiAlias=True, Color=coul)
        for _, q, lx, _ in m.lettres:
            r = L.etirer(q, e.get("coupe", -0.29), dy) if dy > 0.001 else skia.Path(q)
            r.transform(skia.Matrix().setScale(h, h).postTranslate(x0 + lx * h, y)); c.drawPath(r, p)

    def _remplit(self, c, sc, el, t, m, x0, y, h, coul):
        """Le contour vide se remplit colonne par colonne, une marche à la fois, avec son numéro."""
        T = [self.instant(sc, v, 0.0) for v in el["remplit"]]; n = len(T); lg = m.larg * h; w = lg / n
        clip = skia.Path()
        for i, ti in enumerate(T):
            u = overshoot((t - ti) / 0.3, 1.4)
            if t > ti: clip.addRect(skia.Rect.MakeLTRB(x0 + i * w - 1, y - (h * 1.06) * u, x0 + (i + 1) * w + 1, y + 20))
        c.save(); c.clipPath(clip, skia.ClipOp.kDifference, True); dessine_mot(c, m, x0, y, h, self.col("nuit", 150), trait=5, tirets=[20, 14]); c.restore()
        c.save(); c.clipPath(clip, skia.ClipOp.kIntersect, True); dessine_mot(c, m, x0, y, h, coul); c.restore()
        for i, ti in enumerate(T):
            u = overshoot((t - ti) / 0.28)
            if t <= ti: continue
            r = 58 * u; cx, cy = x0 + (i + 0.5) * w, y + 120 - (i * el.get("marche", 0))
            c.drawCircle(cx, cy, r, skia.Paint(AntiAlias=True, Color=self.col(el.get("pastille", "jaune"))))
            q = L.mot(str(i + 1), 100.0); dessine_mot(c, q, cx - q.larg * 27 * u, cy + 27 * u, 54 * u, self.col("nuit"))

    def _pente(self, c, sc, el, k, m, x0, y, h, coul):
        """Le haut des lettres reste de niveau ; leurs fûts descendent chercher la vraie pente, comme des fondations."""
        e = el["pente"]; lg = m.larg * h; ys = lambda x: y + lerp(e.get("gauche", 40), e.get("droite", 420), (x - x0) / lg)
        p = skia.Paint(AntiAlias=True, Color=coul)
        for i, (_, q, lx, _) in enumerate(m.lettres):
            u = fluide((k - CHUTE - 0.05 - i * 0.07) / 0.3, 4); b = q.getBounds(); xg, xd = x0 + (lx + b.left()) * h, x0 + (lx + b.right()) * h
            dy = max(ys(xg), ys(xd)) + 30 - y
            r = L.etirer(q, e.get("coupe", -0.27), dy * u / h); r.transform(skia.Matrix().setScale(h, h).postTranslate(x0 + lx * h, y)); c.drawPath(r, p)

    def _o(self, c, sc, el, t, m, x0, y, h, coul, i):
        """La lettre O devient une borne (qui peut quitter le mot) ou un œil (qui la suit du regard)."""
        _, q, lx, _ = m.lettres[i]; b = q.getBounds(); cx, cy = x0 + (lx + (b.left() + b.right()) / 2) * h, y - h / 2
        rx, r = b.width() * h / 2, b.height() * h / 2
        if "oeil" in el:
            c.save(); c.translate(cx, cy); A = lambda col: skia.Paint(AntiAlias=True, Color=col)
            c.scale(rx / r, 1); c.drawCircle(0, 0, r, A(coul)); ouvre = clamp((t - self.instant(sc, el.get("suite", el.get("debut")), 0) - CHUTE) / 0.16)
            c.save(); c.clipRect(skia.Rect.MakeLTRB(-r, -r * 0.74 * ouvre, r, r * 0.74 * ouvre)); c.drawCircle(0, 0, r * 0.74, A(skia.ColorWHITE))
            u = vif((t - self.instant(sc, el.get("regard"), 1e9)) / 0.7); px, py = lerp(-0.05, 0.30, u) * r, lerp(0.0, 0.26, u) * r
            c.drawCircle(px, py, r * 0.40, A(self.col("jaune"))); c.drawCircle(px, py, r * 0.24, A(coul)); c.drawCircle(px - r * 0.09, py - r * 0.10, r * 0.07, A(skia.ColorWHITE))
            c.restore(); c.restore(); return
        d = el.get("deplace"); u = vif((t - self.instant(sc, d["debut"], 1e9)) / d.get("duree", 0.7)) if d else 0.0
        if u > 0:
            ex, ey = cx + d["dx"] * u, cy + d["dy"] * u; tr = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=6, Color=self.col("rouge"))
            tr2 = skia.Paint(tr); tr2.setPathEffect(skia.DashPathEffect.Make([18, 14], 0))
            c.drawOval(skia.Rect.MakeLTRB(cx - rx, cy - r, cx + rx, cy + r), tr2); c.drawLine(cx, cy, ex, ey, tr2)
            c.save(); c.translate(ex, ey); c.rotate(d.get("tour", 220) * u); symbole_borne(c, 0, 0, lerp(r, d.get("rayon", r), u), coul, lerp(rx, d.get("rayon", r), u)); c.restore()
        else: symbole_borne(c, cx, cy, r, coul, rx)

    # ------------------------------------------------------------------ lignes fines : les mots arrivent avec la voix
    def el_ligne(self, c, sc, el, k, a, P):
        """Petite ligne (italique « serif » ou « sans ») dont chaque mot sort du flou quand la voix le dit."""
        st = el.get("style", "serif"); ta = el.get("taille", 104)
        sans = st == "sans"; f = L.police_geante(ta, "serif", 100.0, el.get("graisse", 800)); t = self._t
        dep = self.instant(sc, el.get("debut"), None)
        mots = [(v, dep + i * el["cascade"]) for i, v in enumerate(el["texte"].split())] if "cascade" in el else self.suite_mots(sc, el["texte"], dep)
        ox, oy, gx, gy = self.sortie_mot(sc, el, t)
        if abs(ox) + abs(oy) > 1850: return
        serre = -0.004 * ta; esp = ta * 0.24 if sans else f.measureText(" ") * 0.92
        def larg(s): return L.mot(s, 100.0, 0.075, "sans", 800).larg * ta * 0.72 if sans else sum(f.getWidths(f.textToGlyphs(s))) + serre * max(0, len(s) - 1)
        lignes, cur, lw = [], [], 0
        for mot, tm in mots:
            w = larg(mot)
            if cur and lw + esp + w > el.get("largeur", 960): lignes.append((cur, lw)); cur, lw = [], 0
            cur.append((mot, tm, w)); lw += w + (esp if len(cur) > 1 else 0)
        lignes.append((cur, lw)); coul, acc = self.col(el.get("couleur", "nuit")), self.col(el.get("accent", "rouge")); al = el.get("aligne", "centre")
        c.save(); c.translate(ox, oy); c.rotate(el.get("angle", 0), el.get("x", W / 2), el.get("y", 400))
        for li, (ligne, lw) in enumerate(lignes):
            x = el.get("x", W / 2) - (lw / 2 if al == "centre" else lw if al == "droite" else 0); y = el.get("y", 400) + li * ta * el.get("interligne", 1.02)
            for mot, tm, w in ligne:
                kk = t - tm + el.get("avance", 0.04)
                if kk > 0:
                    u = fluide(kk / 0.2, 3); fl = (1 - u) * ta * 0.16; voile = fl > 0.6 or gx + gy > 0.6 or a < 0.999
                    if voile: calque(c, fl + gx, fl + gy, clamp(kk / 0.1) * a)
                    c.save(); c.translate(0, (1 - u) * ta * 0.22)
                    if el.get("ombre"):
                        po = skia.Paint(AntiAlias=True, Color=self.col("nuit", 150), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, ta * 0.07))
                        self._mot_fin(c, mot, x, y + ta * 0.03, f, serre, po, sans)
                    self._mot_fin(c, mot, x, y, f, serre, skia.Paint(AntiAlias=True, Color=acc if normalise(mot) in [normalise(v) for v in el.get("mots_cles", [])] else coul), sans)
                    c.restore()
                    if voile: c.restore()
                x += w + esp
        c.restore()

    @staticmethod
    def _mot_fin(c, mot, x, y, f, serre, p, sans=False):
        if sans: dessine_mot(c, L.mot(mot, 100.0, 0.075, "sans", 800), x, y, f.getSize() * 0.72, p.getColor()); return
        gl = f.textToGlyphs(mot); xs = []
        for w in f.getWidths(gl): xs.append(x); x += w + serre
        b = skia.TextBlobBuilder(); b.allocRunPosH(f, gl, xs, 0); c.drawTextBlob(b.make(), 0, y, p)

    # ------------------------------------------------------------------ rectangle qui devient un mot
    def el_bandeau(self, c, sc, el, k, a, P):
        """Un rectangle file de gauche à droite, puis le mot apparaît dedans (référence Fad Edits)."""
        lg = el.get("largeur", 980); x0 = el.get("x", (W - lg) / 2); y = el.get("y", 960); m, h = L.ajuste(el["texte"], lg - 56); cx = x0 + lg / 2; B = [q.getBounds() for _, q, _, _ in m.lettres]
        ht, bs = max(30, (-1 - min(b.top() for b in B)) * h + 16), max(30, max(b.bottom() for b in B) * h + 16)      # place des accents et des virgules
        u, v = fluide(k / 0.2, 4), fluide((k - 0.13) / 0.2, 4); r = skia.Rect.MakeLTRB(x0, y - h - ht, x0 + lg * u, y + bs)
        c.save(); c.translate(cx, y - h / 2); c.rotate(el.get("angle", 0)); c.translate(-cx, -(y - h / 2))
        if el.get("tampon"):
            s = lerp(1.7, 1, clamp(k / 0.1) ** 2); c.translate(cx, y - h / 2); c.scale(s, s); c.translate(-cx, -(y - h / 2)); u = v = 1; r = skia.Rect.MakeLTRB(x0, y - h - ht, x0 + lg, y + bs)
        c.drawRect(r, skia.Paint(AntiAlias=True, Color=self.col(el.get("fond", "rouge"))))
        c.clipRect(skia.Rect.MakeLTRB(x0, y - h - ht, x0 + lg * v, y + bs), skia.ClipOp.kIntersect, True)
        dessine_mot(c, m, x0 + 28, y, h, self.col(el.get("couleur", "blanc"))); c.restore()

    # ------------------------------------------------------------------ fenêtre qui s'ouvre au milieu d'un mot
    def el_fenetre(self, c, sc, el, k, a, P):
        """Le mot géant s'écarte ; une fenêtre à marches s'ouvre au milieu et nos images y défilent (référence Fad Edits)."""
        t = self._t; u = vif((t - self.instant(sc, el["ouvre"], 1e9)) / 0.34); dx, dy, s, sv, fx, fy, al = self.entree_mot(el, k)
        m, h0 = L.ajuste(el["texte"], 980); h = h0 * lerp(1, el.get("largeur", 570) / 980, u)      # plein cadre, puis il se serre
        y = el.get("y", 960) - (h0 - h) / 2; x0 = (W - m.larg * h) / 2
        R = el.get("rayon", 180) * u; rh = el.get("haut", 1.9); n = len(m.lettres); cp = el.get("coupe", n // 2)
        g = (m.lettres[cp - 1][2] + m.lettres[cp - 1][1].getBounds().right()) * h; d = (m.lettres[cp][2] + m.lettres[cp][1].getBounds().left()) * h
        cx = W / 2 + u * (g - (m.larg * h - d)) / 2; j = R + 26 + 14      # la fenêtre se place pour laisser entières les deux moitiés du mot
        eg, ed = u * (cx - j - g - x0), u * (cx + j - d - x0)
        c.save(); c.translate(dx, dy); (calque(c, fx, fy, al) if fx + fy > 0.5 else None)
        for i in range(n):
            e = eg if i < cp else ed
            dessine_mot(c, m, x0 + e, y, h, self.col(el.get("couleur", "nuit")), sauf=[j for j in range(n) if j != i])
        if fx + fy > 0.5: c.restore()
        c.restore()
        if u <= 0.01: return
        cy = y - h / 2; forme = lambda r: self._marches(cx, cy, r, r * rh, 46)
        c.drawPath(forme(R + 26), skia.Paint(AntiAlias=False, Color=self.col("nuit"))); c.save(); c.clipPath(forme(R), skia.ClipOp.kIntersect, False)
        im = el["images"]; kk = t - self.instant(sc, el["ouvre"], 0); j = int(kk / el.get("rythme", 0.16)) % len(im); g = image(self.chemin_projet(im[j]))
        z = max(2 * R / g.width(), 2 * R * rh / g.height()) * (1.06 + 0.05 * (kk / el.get("rythme", 0.16) % 1)); iw, ih = g.width() * z, g.height() * z
        c.drawImageRect(g, skia.Rect.MakeXYWH(cx - iw / 2, cy - ih / 2, iw, ih), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)); c.restore()

    @staticmethod
    def _marches(cx, cy, rx, ry, pas):
        p = skia.Path(); n = max(1, int(round(ry / pas))); nx = max(1, int(round(rx / pas)))
        for i in range(-n, n):
            yy = (i + 0.5) / n; w = max(1, round(min(1, 1.25 * math.sqrt(max(0, 1 - yy * yy))) * nx)) / nx * rx
            p.addRect(skia.Rect.MakeLTRB(cx - w, cy + i * ry / n - 0.5, cx + w, cy + (i + 1) * ry / n + 0.5))
        return p

    # ------------------------------------------------------------------ trois portes : panneaux en accordéon
    def el_portes(self, c, sc, el, k, a, P):
        """Trois panneaux de couleur, une porte numérotée sur chacun. Au bon mot, le panneau prend tout l'écran et sa porte
        s'ouvre sur l'image."""
        t = self._t; Po = el["portes"]; n = len(Po); T = [self.instant(sc, p["ouvre"], 1e9) for p in Po]
        def part(j): return [1 / n] * n if j < 0 else [1.0 if i == j else 0.0 for i in range(n)]
        j = max([i for i in range(n) if t >= T[i] - 0.18], default=-1); u = vif((t - T[j] + 0.18) / 0.42) if j >= 0 else 1.0
        A, B = part(j - 1), part(j); parts = [lerp(p, q, u) for p, q in zip(A, B)]; x = 0.0
        for i, p in enumerate(Po):
            w = parts[i] * W; xa, x = x, x + w
            if w < 1: continue
            o = clamp((parts[i] - 1 / n) / (1 - 1 / n)) if j >= 0 else 0.0
            ent = fluide((k - i * 0.13) / 0.34, 4) if j < 0 or t < T[0] + 0.3 else 1.0
            c.save(); c.translate(0, (1 - ent) * 1700); c.clipRect(skia.Rect.MakeLTRB(xa, -200, x + 0.6, H + 200))
            c.drawColor(self.col(p["fond"])); g = skia.Paint(BlendMode=skia.BlendMode.kSoftLight); g.setAlphaf(0.55); c.drawImage(grain(), -60, -60, skia.SamplingOptions(), g)
            self._porte(c, p, i + 1, (xa + x) / 2, o, t - T[i] if t >= T[i] - 0.18 else -1.0, el); c.restore()

    def _porte(self, c, p, num, cx, o, k, el):
        w, h = lerp(236, 700, o), lerp(860, 840, o); y1 = lerp(1450, 1190, o); x0, y0 = cx - w / 2, y1 - h
        cad = skia.Paint(AntiAlias=True, Color=self.col("nuit")); e = lerp(12, 20, o)
        c.drawRect(skia.Rect.MakeLTRB(x0 - e, y0 - e, x0 + w + e, y1), cad)
        g = image(self.chemin_projet(p["image"])); z = max(w / g.width(), h / g.height()) * (1.04 + 0.05 * clamp(k / 4)); iw, ih = g.width() * z, g.height() * z
        c.save(); c.clipRect(skia.Rect.MakeLTRB(x0, y0, x0 + w, y1), skia.ClipOp.kIntersect, True)
        c.drawImageRect(g, skia.Rect.MakeXYWH(cx - iw / 2, (y0 + y1) / 2 - ih / 2, iw, ih), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)); c.restore()
        th = math.radians(112 * overshoot((k - 0.16) / 0.5, 1.2)) if k >= 0 else 0.0            # le battant tourne sur son gond gauche, vers nous
        zf = w * math.sin(th); pr = 1500 / (1500 - zf * 0.9); xf = x0 + w * math.cos(th); ym = (y0 + y1) / 2
        q = [(x0, y0), (xf, ym + (y0 - ym) * pr), (xf, ym + (y1 - ym) * pr), (x0, y1)]; M = skia.Matrix()
        src = [skia.Point(*v) for v in ((0, 0), (w, 0), (w, h), (0, h))]
        if abs(xf - x0) > 2 and M.setPolyToPoly(src, [skia.Point(*v) for v in q]):
            c.save(); c.concat(M); revers = th > math.pi / 2; f1, f2 = self.col("#DDE6F3" if revers else p.get("battant", "blanc")), self.col("nuit", 46)
            c.drawRect(skia.Rect.MakeWH(w, h), skia.Paint(AntiAlias=True, Color=f1))
            tr = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=lerp(5, 7, o), Color=f2); mg = w * 0.11
            for (a0, a1) in ((0.40, 0.66), (0.70, 0.95)): c.drawRect(skia.Rect.MakeLTRB(mg, h * a0, w - mg, h * a1), tr)
            c.drawCircle(w * 0.88, h * 0.53, lerp(11, 20, o), skia.Paint(AntiAlias=True, Color=self.col("nuit")))
            m, hh = L.ajuste(str(num), w * 0.46)
            if not revers: dessine_mot(c, m, w * 0.27, h * 0.05 + hh, hh, self.col("nuit"))
            c.restore()

    # ------------------------------------------------------------------ guides d'implantation, sol en pente
    def el_guides(self, c, sc, el, k, a, P):
        """Axes d'implantation : quatre lignes qui se croisent aux coins d'un rectangle, puis un piquet à chaque coin."""
        x0, y0, x1, y1 = el["rect"]; u = vif(k / 0.4); p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4, Color=self.col(el.get("couleur", "#2B6BE4")))
        for y in (y0, y1): c.drawLine(-60, y, lerp(-60, W + 60, u), y, p)
        for x in (x0, x1): c.drawLine(x, el.get("haut", y0 - 200), x, lerp(el.get("haut", y0 - 200), el.get("bas", y1 + 160), u), p)
        kp = self._t - self.instant(sc, el.get("piquets"), 1e9)
        for i, (x, y) in enumerate(((x0, y0), (x1, y0), (x1, y1), (x0, y1))):
            s = overshoot((kp - i * 0.09) / 0.26)
            if kp > i * 0.09: symbole_borne(c, x, y, 34 * s, self.col("nuit"))

    def el_sol(self, c, sc, el, k, a, P):
        """Terrain en pente sous le mot : la surface et ses courbes de niveau."""
        u = vif(k / 0.5); g, d = el["gauche"], el["droite"]; bas = H + 80; y = lambda x: lerp(g, d, (x + 40) / (W + 80)) + (1 - u) * 700
        c.drawPath(skia.Path().addPoly([skia.Point(-40, y(-40)), skia.Point(W + 40, y(W + 40)), skia.Point(W + 40, bas), skia.Point(-40, bas)], True),
                   skia.Paint(AntiAlias=True, Color=self.col(el.get("couleur", "rouge"))))
        p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4, Color=skia.Color(255, 255, 255, 90))
        for i in range(1, 9):
            q = skia.Path(); e = i * 74
            for j in range(0, 45):
                x = -40 + j * (W + 80) / 44; yy = y(x) + e + 13 * math.sin(x / 150 + i * 0.9) * min(1, i / 3)
                (q.moveTo if j == 0 else q.lineTo)(x, yy)
            c.drawPath(q, p)

    # ------------------------------------------------------------------ bulle, étiquette de prix
    def el_bulle(self, c, sc, el, k, a, P):
        """Bulle de parole à plat (le texte se pose dessus avec « ligne ») ; « queue » : [x, y] de sa pointe, « ombre » : papier découpé."""
        x0, y0, x1, y1 = el["rect"]; qx, qy = el.get("queue", (x0 + 90, y1 + 120)); bx = min(max(qx + (30 if "queue" not in el else 0), x0 + 120), x1 - 290); s = overshoot(k / 0.32, 1.4)
        c.translate(bx + 40, y1); c.scale(s, s); c.translate(-bx - 40, -y1)
        p = skia.Path(); p.addRoundRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), 70, 70); q = skia.Path().addPoly([skia.Point(bx, y1 - 40), skia.Point(qx, qy), skia.Point(bx + 170, y1 - 40)], True)
        c.drawPath(skia.Op(p, q, skia.kUnion_PathOp), skia.Paint(AntiAlias=True, Color=self.col(el.get("couleur", "blanc")), ImageFilter=skia.ImageFilters.DropShadow(0, 12, 14, 14, skia.Color(6, 12, 40, 80)) if el.get("ombre") else None))

    def el_prix(self, c, sc, el, k, a, P):
        """Étiquette de prix qui se balance au bout de son fil."""
        an = 9 * math.exp(-k / 0.9) * math.cos(k * 5.2) + el.get("angle", -5); x, y = el.get("x", W / 2), el.get("y", 420); w, h = el.get("largeur", 720), el.get("hauteur", 380)
        ent = fluide(k / 0.26, 4); c.translate(0, -(1 - ent) * 900); c.translate(x, y - 520); c.rotate(an); c.translate(0, 520)
        c.drawLine(0, -560, 0, 10, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=8, Color=self.col("nuit")))
        p = skia.Path().addPoly([skia.Point(-w / 2 + 90, 0), skia.Point(w / 2 - 90, 0), skia.Point(w / 2, 100), skia.Point(w / 2, h + 60), skia.Point(-w / 2, h + 60), skia.Point(-w / 2, 100)], True)
        c.drawPath(p, skia.Paint(AntiAlias=True, Color=self.col(el.get("couleur", "blanc")))); c.drawCircle(0, 52, 22, skia.Paint(AntiAlias=True, Color=self.col("nuit")))
        m, hh = L.ajuste(el["texte"], w - 130); dessine_mot(c, m, -w / 2 + 65, h + 18, hh, self.col("nuit"))

    # ------------------------------------------------------------------ lettres debout dans le quartier 3D
    def etat_lettres(self, sc, t):
        """État de lettres3d.SiteLettres à l'instant t (instants « @mot » résolus)."""
        def k(e, cle, d0=0.7):
            s = e.get(cle)
            if s is None: return None
            return clamp((t - self.instant(sc, s.get("debut"), 0.0)) / s.get("duree", d0))
        E = {"sans_passants": sc.get("sans_passants", False), "lettres": []}
        for e in sc.get("lettres", []):
            v = dict(e); u = k(e, "leve"); v["k"] = 1.0 if u is None else overshoot(u, 0.9)
            u = k(e, "tombe", 0.5)
            if u is not None: v["k"] *= 1 - ease_in_out(u)
            E["lettres"].append(v)
        s = sc.get("soleil")
        if s:
            u = 0.0 if "vers" not in s else ease_in_out(k(s, "vers", 1.4)); vs = s.get("vers", {})
            E["soleil"] = {q: lerp(s[q], vs.get(q, s[q]), u) for q in ("azimut", "hauteur")}
        if sc.get("releve"): E["releve"] = {**sc["releve"], "k": k(sc, "releve", 1.2)}
        if sc.get("livre"): E["livre"] = {**sc["livre"], "o": ease_in_out(k(sc["livre"], "ouvre", 1.0) or 0.0)}
        if sc.get("maison"): E["maison"] = {**sc["maison"], "k": k(sc, "maison", 1.0)}
        return E

    def camera_cles(self, sc, t):
        """Caméra 3D par cadrages successifs ("cles") : passage continu de l'un à l'autre (spline cubique)."""
        C = sc["camera"]["cles"]; T = [self.instant(sc, q.get("t", 0), 0.0) for q in C]
        V = np.array([[*q["cible"], q["distance"], q.get("zoom", 1.0), *q.get("ecran", (0, 0)), q["altitude"], q["cap"]] for q in C], float)
        if len(C) == 1 or t <= T[0]: return tuple(V[0])
        if t >= T[-1]: t = T[-1]
        i = min(max(np.searchsorted(T, t) - 1, 0), len(C) - 2); h = T[i + 1] - T[i]; u = (t - T[i]) / h
        d = lambda j: np.zeros(9) if j in (0, len(C) - 1) and not sc["camera"].get("lance") else (V[min(j + 1, len(C) - 1)] - V[max(j - 1, 0)]) / (T[min(j + 1, len(C) - 1)] - T[max(j - 1, 0)])
        a, b, c_, e = 2 * u ** 3 - 3 * u * u + 1, u ** 3 - 2 * u * u + u, -2 * u ** 3 + 3 * u * u, u ** 3 - u * u
        return tuple(a * V[i] + b * h * d(i) + c_ * V[i + 1] + e * h * d(i + 1))
