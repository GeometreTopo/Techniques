#!/usr/bin/env python3
"""Style « figé » : personnages en papier découpé (contour blanc), plusieurs poses immobiles que l'on met en mouvement.

    .venv-voix/bin/python moteur/fige.py decouper PLANCHE.png marque/personnages/geometre --noms bras-croises,montre,marche,dos,borne,plan,stop,pouce --ajour marche

PLANCHE : un personnage répété en plusieurs poses séparées sur un fond clair uni, agrandie avant (« illustrations.py agrandir »).
Noms dans l'ordre de lecture (rangée par rangée). Chaque pose sort en PNG transparent, contour blanc compris, toutes à la même échelle.
L'élément « fige » du storyboard (docs/STORYBOARD.md, « Personnages figés ») les fait entrer, changer de pose, marcher et parler."""
import argparse, json, math, os, sys

ICI = os.path.dirname(os.path.abspath(__file__)); PERSOS = os.path.join(ICI, "..", "marque", "personnages")


def decouper(planche, dossier, noms, contour=22, rangees=2, ajour=()):
    import numpy as np
    from PIL import Image
    from scipy import ndimage as nd
    a = np.asarray(Image.open(planche).convert("RGB")).astype(int); mx, mn = a.max(2), a.min(2)
    clair = (mn > 172) & (mx - mn < 26)                                         # fond et ombre grise au sol
    # le dehors ne passe pas par une ouverture de moins de 18 px : un casque blanc au trait interrompu reste entier
    r = 9; lab, _ = nd.label(nd.distance_transform_edt(clair) > r); bord = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    dehors = (nd.distance_transform_edt(~np.isin(lab, list(bord))) <= r + 1.5) & clair
    corps = nd.binary_opening(~dehors, iterations=2); zones, n = nd.label(nd.binary_dilation(corps, iterations=6))
    aires = nd.sum(corps, zones, range(1, n + 1)); garde = [i + 1 for i, s in enumerate(aires) if s > 0.2 * max(aires)]
    if len(garde) != len(noms): sys.exit(f"{len(garde)} poses trouvées pour {len(noms)} noms")
    boites = nd.find_objects(zones); pas = a.shape[0] / rangees
    garde.sort(key=lambda i: (int((boites[i - 1][0].start + boites[i - 1][0].stop) / 2 // pas), boites[i - 1][1].start))
    os.makedirs(dossier, exist_ok=True); poses = {}
    for nom, i in zip(noms, garde):
        m = corps & (zones == i)
        if nom in ajour:                                                        # grand vide fermé (entre la canne et les jambes) : on voit au travers
            z, q = nd.label(clair & m); m &= ~np.isin(z, [j + 1 for j, g in enumerate(nd.sum(clair & m, z, range(1, q + 1))) if g > 15000])
        m = np.pad(m, contour + 4); v = np.pad(a, ((contour + 4,) * 2,) * 2 + ((0, 0),), constant_values=255)
        d = nd.distance_transform_edt(~m); alpha = np.clip(contour + 0.5 - nd.gaussian_filter(d, 1.2), 0, 1)
        v[~m] = 255; s = nd.find_objects((alpha > 0).astype(np.int8))[0]
        im = Image.fromarray(np.dstack([v, alpha * 255]).astype(np.uint8)[s], "RGBA"); im.save(os.path.join(dossier, nom + ".png"), optimize=True)
        pieds = np.nonzero(m[s][-(contour + 70):].any(0))[0]                    # milieu des appuis : point d'ancrage au sol
        poses[nom] = {"largeur": im.width, "hauteur": im.height, "pied": round(float(pieds.min() + pieds.max()) / 2)}; print(f"  {nom:14s} {im.width} × {im.height}")
    json.dump({"reference": max(p["hauteur"] for p in poses.values()), "contour": contour, "poses": poses}, open(os.path.join(dossier, "poses.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


PERIODE = 2160                                   # largeur des calques du décor : ils se répètent sans raccord quand la caméra avance
# décor « village » : ciel, soleil, collines de papier et sol de latérite ; (hauteur, relief, ondes, couleur, parallaxe)
DECORS = {"village": {"soleil": (850, 985, 135, "#FFCE4A"), "nuages": ((190, 880, 1.0), (640, 820, 0.7)),
                      "couches": ((1085, 62, ((2, 0.4), (5, 2.1)), "#BFE0C2", 0.12), (1165, 46, ((3, 1.9), (4, 0.3)), "#8CC79A", 0.35), (1275, 16, ((1, 0.8), (3, 2.6)), "#EFC592", 1.0))}}


def decoupe(c, chemin, coul, bord=12, ombre=True):
    """Forme de papier : ombre portée, bord blanc, couleur."""
    import skia
    p = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE, Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=2 * bord, StrokeJoin=skia.Paint.kRound_Join, StrokeCap=skia.Paint.kRound_Cap)
    if ombre: p.setImageFilter(skia.ImageFilters.DropShadow(0, 8, 9, 9, skia.Color(6, 12, 40, 80)))
    c.drawPath(chemin, p); c.drawPath(chemin, skia.Paint(AntiAlias=True, Color=coul))


def borne(c):
    """La borne du propriétaire (marque/borne/) en papier : tronc de pyramide en béton brut, fer au sommet ; pied en (0, 8), 100 de haut."""
    import skia
    poly = lambda *q: skia.Path().addPoly([skia.Point(*a) for a in q], True); corps = poly((-17, -80), (15, -82), (29, 6), (-28, 8)); fer = skia.Path().addRoundRect(skia.Rect.MakeXYWH(-4, -98, 7, 24), 2, 2); tout = skia.Op(corps, fer, skia.kUnion_PathOp)
    decoupe(c, tout, skia.Color(206, 201, 190), 9); p = lambda *k: skia.Paint(AntiAlias=True, Color=skia.Color(*k)); c.save(); c.clipPath(tout, True); c.drawPath(poly((4, -76), (15, -84), (30, 8), (11, 8)), p(176, 170, 158)); c.drawPath(poly((-17, -80), (15, -84), (4, -75)), p(224, 220, 210))
    c.drawPath(fer, p(126, 86, 58)); [c.drawCircle(x, y, r, p(150, 144, 132)) for x, y, r in ((-9, -56, 1.8), (-14, -30, 2.2), (-2, -40, 1.6), (0, -14, 2.0), (-18, -8, 1.8), (17, -34, 1.6), (20, -10, 1.8))]; c.restore()


def calque_decor(haut, relief, ondes, coul, touffes):
    """Une bande de papier ondulée, large d'une période, avec son grain et (au premier plan) ses touffes d'herbe."""
    import random, skia
    from geant import grain
    from outils import couleur
    s = skia.Surface(PERIODE, 1920 - haut + 160); c = s.getCanvas(); c.translate(0, 160 - haut); ch = skia.Path(); ch.moveTo(-60, 2100)
    y = lambda x: haut - relief * sum(math.sin(2 * math.pi * n * x / PERIODE + f) for n, f in ondes) / len(ondes)
    for x in range(-60, PERIODE + 61, 12): ch.lineTo(x, y(x))
    ch.lineTo(PERIODE + 60, 2100); ch.close(); decoupe(c, ch, couleur(coul))
    if touffes:
        r = random.Random(17)
        for i in range(15):
            x, yy, z = 60 + i * 143 + r.uniform(-40, 40), r.uniform(haut + 80, 1890), r.uniform(0.7, 1.15); h = skia.Path()
            for a in (-0.5, 0.0, 0.5): h.addPoly([skia.Point(x - 9 * z + 9 * a * z, yy), skia.Point(x + 34 * a * z, yy - 40 * z), skia.Point(x + 9 * z + 9 * a * z, yy)], True)
            decoupe(c, h, couleur("#7DB56B"), 5, False)
    c.clipPath(ch); p = skia.Paint(BlendMode=skia.BlendMode.kSoftLight); p.setAlphaf(0.5)
    for x in range(0, PERIODE, 1000): c.drawImage(grain(), x, haut - 160, skia.SamplingOptions(), p)
    return s.makeImageSnapshot()


class Fige:
    """Éléments « fige », « limite », « papier » et « photo », et décors de papier du moteur de rendu."""

    def defilement(self, sc, t):
        """Avance du sol, en px (« defile » de la scène) : les personnages marchent sur place, le décor passe."""
        from outils import clamp
        d = sc.get("defile")
        if not d: return 0.0
        n = d.get("duree", sc["_duree"]); u = clamp((t - self.instant(sc, d.get("debut"), 0.0)) / n); r = min(0.25, 0.5 / n)   # départ et arrêt amortis
        v = u * u / (2 * r) if u < r else u - r / 2 if u < 1 - r else 1 - r - (1 - u) ** 2 / (2 * r)
        return d.get("de", 0) + d["px"] * v / (1 - r)

    def decor_papier(self, c, nom, sc, t):
        import skia
        from outils import couleur
        if not hasattr(self, "_decors"): self._decors = {}
        d = DECORS[nom]; av = self.defilement(sc, t)
        if nom not in self._decors: self._decors[nom] = [calque_decor(h, r, o, k, i == len(d["couches"]) - 1) for i, (h, r, o, k, _) in enumerate(d["couches"])]
        x, y, r, k = d["soleil"]; decoupe(c, skia.Path().addCircle(x, y, r), couleur(k))
        for x, y, z in d["nuages"]:
            x += 7 * (self._T % 60) - av * 0.05; n = skia.Path()
            for a, b, q in ((-62, 6, 36), (0, -14, 52), (62, 4, 40), (0, 18, 34)): n = skia.Op(n, skia.Path().addCircle(x + a * z, y + b * z, q * z), skia.kUnion_PathOp)
            decoupe(c, n, couleur("#FFFFFF"), 6)
        for im, (h, _, _, _, p) in zip(self._decors[nom], d["couches"]):
            o = -((av * p) % PERIODE)
            for k in (0, 1): c.drawImage(im, o + k * PERIODE, h - 160)

    def el_papier(self, c, sc, el, k, a, P):
        """Forme découpée quelconque (« points », « lisse »), par exemple un ruisseau ; « entree » comme un personnage."""
        import skia
        from outils import clamp, overshoot
        pts = el["points"]; ch = skia.Path(); ch.moveTo(*pts[0]); n = len(pts); u = overshoot(clamp(k / 0.42), 1.3); s = {"gauche": -1, "droite": 1}.get(el.get("entree"), 0)
        if el.get("lisse"):
            m = lambda p, q: ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); ch.reset(); ch.moveTo(*m(pts[-1], pts[0]))
            for i in range(n): ch.quadTo(*pts[i], *m(pts[i], pts[(i + 1) % n]))
        else: [ch.lineTo(*p) for p in pts[1:]]
        ch.close(); c.translate(s * 1200 * (1 - u) - (self.defilement(sc, self._t) if el.get("sol") else 0), 0 if s or el.get("entree") == "fixe" else 1500 * (1 - u))
        decoupe(c, ch, self.col(el.get("couleur", "ciel")), el.get("bord", 12))

    def el_limite(self, c, sc, el, k, a, P):
        """Limite de terrain en bandes de papier : se pose bande après bande, s'envole à « efface » ; « bornes » aux sommets."""
        import random, skia
        from outils import clamp, overshoot
        t = self._t; e = el.get("epaisseur", 20); lg, vide = el.get("tirets", (e * 3, 0 if el.get("plein") else e * 1.9)); pts = el["points"] + ([el["points"][0]] if el.get("ferme") else []); r = random.Random(5); b = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            L = math.hypot(x1 - x0, y1 - y0); n = max(1, round((L + vide) / (lg + vide))); q = (L + vide) / n
            b += [(x0 + (x1 - x0) * (i * q + (q - vide) / 2) / L, y0 + (y1 - y0) * (i * q + (q - vide) / 2) / L, math.degrees(math.atan2(y1 - y0, x1 - x0)), q - vide) for i in range(n)]
        if el.get("sol"): c.translate(-self.defilement(sc, t), 0)
        te = self.instant(sc, el.get("efface"), 1e9); du = el.get("duree", 1.0); w = max(2.0, e * 0.24); p = skia.Paint(AntiAlias=True); vus = []
        for i, (x, y, an, l) in enumerate(b):                                   # h : hasard de chaque bande, qui part au vent à son tour
            h = r.random(); u = clamp((k - du * i / len(b)) / 0.16); v = max(0.0, (t - te - 0.45 * h) / 0.8)
            if u > 0 and v < 1: vus.append((x + v * v * (520 + 300 * h), y - v * (420 + 420 * h) + v * v * 140, an + v * 400 * (h - 0.4), l, overshoot(u, 1.6) * (1 - v * 0.4), 1 - v))
        for passe in ("bord", "couleur"):                                       # tous les bords d'abord : une ligne pleine n'a pas de coupure
            for x, y, an, l, z, al in vus:
                c.save(); c.translate(x, y); c.rotate(an); c.scale(z, z); g = skia.Rect.MakeXYWH(-l / 2 - 0.5, -e / 2, l + 1, e); q = g.makeOutset(w, w)
                if passe == "couleur": p.setColor(self.col(el.get("couleur", "jaune"))); p.setAlphaf(al); c.drawRect(g, p)
                else:
                    if not el.get("plein"): p.setColor(skia.Color(6, 12, 40, round(60 * al))); c.drawRoundRect(q.makeOffset(0, e * 0.35), w, w, p)
                    p.setColor(skia.Color(255, 255, 255, round(255 * al))); c.drawRoundRect(q, w, w, p)
                c.restore()
        if el.get("bornes"):
            for i, (x, y) in enumerate(el["points"]):
                u = clamp((k - du * i / len(el["points"])) / 0.3)
                if u <= 0: continue
                c.save(); c.translate(x, y - 700 * (1 - overshoot(u, 1.2))); c.scale(el["bornes"], el["bornes"]); borne(c); c.restore()

    def el_photo(self, c, sc, el, k, a, P):
        """La scène devient une photo : éclair, puis l'image pleine page (« fond », « elements ») se range dans son cadre blanc."""
        import skia
        from outils import clamp, ease_in_out
        x, y, w, h = el["rect"]; y0 = el.get("haut", 700); z1 = w / 1080; t = self._t; te = self.instant(sc, el.get("flash"), 0.0); u = ease_in_out((t - te) / 0.42); z = 1 + (z1 - 1) * u
        X, Y = x * u, (y - y0 * z1) * u; m = 30 * u; zone = skia.Rect.MakeLTRB(X, Y + y0 * z * u, X + 1080 * z, Y + (1920 * (1 - u) + (y0 + h / z1) * u) * z)
        c.save(); c.rotate(el.get("angle", -2.5) * u, x + w / 2, y + h / 2)
        if u > 0:
            p = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE, ImageFilter=skia.ImageFilters.DropShadow(0, 18, 22, 22, skia.Color(6, 12, 40, 110))); c.drawRoundRect(skia.Rect.MakeLTRB(zone.left() - m, zone.top() - m, zone.right() + m, zone.bottom() + el.get("pied", 92) * u), 8, 8, p)
        c.save(); c.clipRect(zone, True); c.translate(X, Y); c.scale(z, z); self.fond_geant(c, {**sc, "fond": el["fond"], "fonds": [], "defile": el.get("defile")}, t)
        for f in el["elements"]:
            d = self.instant(sc, f.get("debut"), 0.0)
            if t >= d: c.save(); getattr(self, "el_" + f["type"])(c, sc, f, t - d, a, P); c.restore()
        c.restore()
        if el.get("legende") and u > 0.6:
            import lettres as L
            f = L.police_geante(50, "serif", 100.0, 700); p = skia.Paint(AntiAlias=True, Color=self.col("nuit")); p.setAlphaf(clamp((u - 0.6) / 0.4)); c.drawString(el["legende"], x + w / 2 - f.measureText(el["legende"]) / 2, zone.bottom() + 64, f, p)
        c.restore(); q = t - te
        if -0.05 < q < 0.5: c.drawRect(skia.Rect.MakeXYWH(-200, -200, 1480, 2320), skia.Paint(Color=skia.Color(255, 255, 255, round(255 * (clamp((q + 0.05) / 0.05) if q < 0 else (1 - q / 0.5) ** 2)))))

    def _pose(self, perso, pose):
        import skia
        if not hasattr(self, "_figes"): self._figes = {}
        if perso not in self._figes: self._figes[perso] = (json.load(open(os.path.join(PERSOS, perso, "poses.json"), encoding="utf-8")), {})
        fiche, images = self._figes[perso]
        if pose not in fiche["poses"]: sys.exit(f"pose inconnue pour {perso} : {pose} ({', '.join(fiche['poses'])})")
        if pose not in images: images[pose] = skia.Image.open(os.path.join(PERSOS, perso, pose + ".png"))
        return images[pose], fiche["poses"][pose], fiche["reference"]

    def el_fige(self, c, sc, el, k, a, P):
        """« x », « y » : le sol sous les pieds. Les gestes avancent à 12 images par seconde, comme du papier qu'on déplace à la main."""
        import skia
        from outils import clamp, ease_in_out, overshoot
        t = self._t; pas = math.floor(t * 12) / 12; x, y = el.get("x", 540) - (self.defilement(sc, t) if el.get("sol") else 0), el.get("y", 1600); pose, miroir, dk = el["pose"], el.get("miroir", False), k
        for p in el.get("poses", []):                                           # changement de pose : le papier est remplacé d'un coup
            u = t - self.instant(sc, p["debut"], 1e9)
            if u >= 0: pose, miroir, dk = p["pose"], p.get("miroir", miroir), u
        dx = dy = angle = 0.0; e = 1.0
        for d in el.get("deplace", []):                                         # marche : avance en se balançant
            u = clamp((t - self.instant(sc, d["debut"], 1e9)) / d.get("duree", 1.2)); x0 = x; x += (d["x"] - x0) * u; y += (d.get("y", y) - y) * u
            if 0 < u < 1: f = pas * math.pi * d.get("cadence", 3.2); angle += 3.2 * math.sin(f); dy -= 26 * abs(math.sin(f))
        s = {"gauche": -1, "droite": 1}.get(el.get("entree", "bond"), 0); u = overshoot(clamp(k / 0.42), 1.3)
        if s: dx += s * 1200 * (1 - u); angle += s * 9 * (1 - u)
        elif el.get("entree", "bond") == "bond": dy += 1500 * (1 - u)
        elif el["entree"] == "pop": e *= max(0.01, u)                           # gonfle sur place (objet, nuage)
        if dk > 0 or k > 0.42: r = math.exp(-dk / 0.09); e *= 1 + 0.09 * r * math.cos(dk * 38); angle += 5 * r * math.sin(dk * 34)
        if el.get("parle") and any(m - 0.02 <= t <= f + 0.06 for _, m, f in sc["_mots"]): angle += 1.1 * (1 if int(pas * 12) // 2 % 2 else -1); dy -= 7 * (int(pas * 12) // 2 % 2)
        if el.get("sortie"):
            u = clamp((t - self.instant(sc, el["sortie"]["debut"], 1e9)) / el["sortie"].get("duree", 0.3)) ** 2; g = el["sortie"].get("type", "bas")
            dx += {"gauche": -1400, "droite": 1400}.get(g, 0) * u; dy += 1700 * u * (g == "bas")
            if g == "souffle": e *= 1 + 0.45 * u; a *= 1 - u                    # se dissipe : grandit et s'efface
        im, fiche, ref = self._pose(el.get("personnage", "geometre"), pose); z = el.get("hauteur", 1100) / ref * e
        c.translate(x + dx, y + dy); c.rotate(angle); c.scale(-z if miroir else z, z)
        p = skia.Paint(AntiAlias=True, ImageFilter=skia.ImageFilters.DropShadow(0, 16, 15, 15, skia.Color(6, 12, 40, 105))); p.setAlphaf(a)
        c.drawImage(im, -fiche["pied"], -fiche["hauteur"], skia.SamplingOptions(skia.CubicResampler.Mitchell()), p)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest="cmd", required=True)
    d = sp.add_parser("decouper"); d.add_argument("planche"); d.add_argument("dossier"); d.add_argument("--noms", required=True); d.add_argument("--contour", type=int, default=22); d.add_argument("--rangees", type=int, default=2)
    d.add_argument("--ajour", default="", help="poses dont les grands vides fermés sont à ouvrir")
    o = ap.parse_args(); decouper(o.planche, o.dossier, o.noms.split(","), o.contour, o.rangees, o.ajour.split(","))
