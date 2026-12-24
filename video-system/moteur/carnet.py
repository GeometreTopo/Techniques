"""Élément « carnet » : l'écran du carnet de terrain, où le plan se trace côté après côté pendant que l'on marche (vidéo 019).

    {"type": "carnet", "rect": [36, 150, 400, 560], "points": [[0, 0], [31.5, 3.2], …], "leves": [0.6, 4.2, …], "grand": 15.0, "exemple": true}

« points » : sommets en mètres, dans l'ordre de la marche ; « leves » : instant où chacun est relevé, puis un dernier instant (retour au premier point) ; longueurs et surface sont calculées, jamais écrites à
la main ; « grand » : la carte prend l'écran (« rect_grand »). « exemple » : le mot « Exemple » reste affiché (mesures inventées)."""
import math
import skia
from dessins import police
from outils import boite, clamp, couleur, ease_in_out, lerp, overshoot


def mesures(points):
    """(longueurs des côtés, périmètre, surface) d'un polygone fermé, en mètres."""
    n = len(points); cotes = [math.dist(points[i], points[(i + 1) % n]) for i in range(n)]
    return cotes, sum(cotes), abs(sum(points[i][0] * points[(i + 1) % n][1] - points[(i + 1) % n][0] * points[i][1] for i in range(n))) / 2


def fr(x, dec=2):
    """1234.5 -> « 1 234,50 »"""
    return f"{x:,.{dec}f}".replace(",", " ").replace(".", ",")


class Carnet:
    def el_carnet(self, c, sc, el, k, a, P):
        t = self._t; T = [self.instant(sc, v, 0.0) for v in el["leves"]]; pts = el["points"]; n = len(pts); cotes, _, surface = mesures(pts)
        u = ease_in_out((t - self.instant(sc, el.get("grand"), 1e9)) / 0.6); r0, r1 = el.get("rect", [36, 150, 400, 560]), el.get("rect_grand", [90, 250, 900, 1260])
        x, y, w, h = (lerp(p, q, u) for p, q in zip(r0, r1)); z = w / 400; H = h / z; e = overshoot(k / 0.35, 1.3)
        c.translate(x + w / 2, y + h / 2); c.scale(e, e); c.translate(-w / 2, -h / 2); c.scale(z, z); nuit, bleu, vert, rouge = (couleur(v) for v in ("#0D1B4B", "#1F6FEB", "#2FB45A", "#E23B42"))
        boite(c, (0, 0, 400, H), skia.ColorWHITE, rayon=26); c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeWH(400, H), 26, 26), True)
        A = lambda col, **s: skia.Paint(AntiAlias=True, Color=col, **s); c.drawRect(skia.Rect.MakeWH(400, 62), A(nuit)); c.drawString("Carnet de terrain", 22, 41, police(27, "Bold"), A(skia.ColorWHITE))
        fini = t >= T[n]
        if fini or int(t * 2.4) % 2 == 0: c.drawCircle(372, 32, 9, A(vert if fini else rouge))
        for i in range(1, 8): c.drawLine(i * 50, 62, i * 50, H, A(skia.Color(13, 27, 75, 14), StrokeWidth=1.2)); c.drawLine(0, 62 + i * 56, 400, 62 + i * 56, A(skia.Color(13, 27, 75, 14), StrokeWidth=1.2))
        X, Y = [p[0] for p in pts], [p[1] for p in pts]; haut, bas = 128, H - 142; m = min(270 / (max(X) - min(X)), (bas - haut) / (max(Y) - min(Y)))
        ecran = lambda p: ((p[0] - (max(X) + min(X)) / 2) * m + 200, (haut + bas) / 2 - (p[1] - (max(Y) + min(Y)) / 2) * m); Q = [ecran(p) for p in pts]; gx, gy = sum(q[0] for q in Q) / n, sum(q[1] for q in Q) / n
        if fini:
            q = skia.Path(); q.addPoly([skia.Point(*p) for p in Q], True); s = A(couleur("#F7BE0B")); s.setAlphaf(0.42 * clamp((t - T[n]) / 0.4)); c.drawPath(q, s)
        f, tete = police(21, "Bold"), None
        for i in range(n):
            v = clamp((t - T[i]) / max(0.01, T[i + 1] - T[i]))
            if t < T[i]: break
            (x0, y0), (x1, y1) = Q[i], Q[(i + 1) % n]; tete = (lerp(x0, x1, v), lerp(y0, y1, v)); c.drawLine(x0, y0, *tete, A(bleu, StrokeWidth=5, StrokeCap=skia.Paint.kRound_Cap))
            if v >= 1:                                                          # longueur du côté, écrite dehors, le long du trait
                L = fr(cotes[i]) + " m"; an = math.degrees(math.atan2(y1 - y0, x1 - x0)); an = an - 180 if an > 90 else an + 180 if an < -90 else an; mx, my = (x0 + x1) / 2, (y0 + y1) / 2
                d = math.hypot(mx - gx, my - gy) or 1; c.save(); c.translate(mx + (mx - gx) / d * 23, my + (my - gy) / d * 23); c.rotate(an); c.drawString(L, -f.measureText(L) / 2, 7, f, A(nuit)); c.restore()
        for i in range(n):
            s = overshoot((t - T[i]) / 0.25, 2.2) if t >= T[i] else 0
            if s <= 0: continue
            px, py = Q[i]; d = math.hypot(px - gx, py - gy) or 1; c.save(); c.translate(px, py); c.scale(s, s); c.drawRect(skia.Rect.MakeLTRB(-10, -10, 10, 10), A(skia.ColorWHITE)); c.drawRect(skia.Rect.MakeLTRB(-7, -7, 7, 7), A(rouge)); c.restore()
            c.drawString(f"B{i + 1}", px + (px - gx) / d * 32 - 14, py + (py - gy) / d * 26 + 8, police(23, "Black"), A(rouge))
        if tete and not fini: c.drawCircle(*tete, 9 + 5 * (0.5 + 0.5 * math.sin(t * 9)), A(skia.Color(31, 111, 235, 90))); c.drawCircle(*tete, 7, A(bleu))
        c.drawRect(skia.Rect.MakeLTRB(0, H - 88, 400, H), A(couleur("#EEF2FB"))); faits = sum(t >= v for v in T[:n]); lg = sum(cotes[i] * clamp((t - T[i]) / max(0.01, T[i + 1] - T[i])) for i in range(n) if t >= T[i])
        if fini:
            s = overshoot((t - T[n]) / 0.35, 1.8); c.save(); c.translate(22, H - 32); c.scale(s, s); c.drawString(f"{fr(surface, 0)} m²", 0, 0, police(46, "Black"), A(nuit)); c.restore()
        else: c.drawString(f"{faits} borne{'s' * (faits > 1)} · {fr(lg, 1)} m", 22, H - 34, police(30, "Bold"), A(nuit))
        if el.get("exemple"): g = police(20, "SemiBold"); c.drawString("Exemple", 378 - g.measureText("Exemple"), H - 14, g, A(couleur("#7A86A8")))
        c.restore()


if __name__ == "__main__":                                                      # contrôle du calcul : rectangle, puis triangle 3-4-5
    assert mesures([[0, 0], [40, 0], [40, 25], [0, 25]]) == ([40.0, 25.0, 40.0, 25.0], 130.0, 1000.0) and mesures([[0, 0], [3, 0], [0, 4]])[2] == 6.0
    assert fr(1234.5) == "1 234,50" and fr(998.6, 0) == "999"; print("carnet : tout est bon")
