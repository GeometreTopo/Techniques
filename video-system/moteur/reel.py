"""Images réelles dans le moteur : plans vidéo et photos de terrain (fond "video"), plan à courbes anonymisé.

Fond de scène "video" (docs/STORYBOARD.md, « Images réelles ») :
  "fond": "video",
  "plans": [{"fichier": "medias/route.mp4", "debut": 0, "depart": 0.4, "vitesse": 0.7,
             "zoom": [1.0, 1.08], "centre": [0.5, 0.45], "fondu": 0.2, "gel": 1.6, "flash": true, "flou": 0}]
Un plan dure jusqu'au début du suivant. Une vidéo trop courte reste figée sur sa dernière image (le zoom continue).
Les médias se préparent avec moteur/medias.py (recadrage sans visage, stabilisation, étalonnage).

Éléments :
  plan_courbes : plan topographique anonymisé (moteur/plan_pdf.py) dessiné sur une carte ("mode": "carte") ou projeté
                 au sol d'un plan réel ("mode": "sol", "quad" en pixels de l'image) ; points du levé, courbes, parcelle, bornes.
  cible        : cercle tireté posé au sol (ellipse), avec un symbole et une étiquette.
"""
import os, json, math, subprocess, random
from collections import OrderedDict
import numpy as np
import skia

from outils import clamp, ease_out, ease_in_out, overshoot, lerp, couleur, boite, dessine_texte, mesure_texte, image
from dessins import police, rogne

W, H = 1080, 1920
COULEURS_COURBES = {"normale": "#1FA25A", "intermediaire": "#E2A200", "maitresse": "#D8412F"}


# ------------------------------------------------------------------ lecture des vidéos image par image
class Lecteur:
    """Décode une vidéo à la demande (ffmpeg en flux continu) ; reprend au bon endroit si l'on recule ou saute loin.
    Le cache garde les dernières images utilisées : deux scènes peuvent lire le même clip à deux instants pendant un fondu."""
    def __init__(self, chemin, echelle=1.0):
        self.chemin = chemin
        out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                       "stream=width,height,r_frame_rate,nb_frames,duration", "-of", "json", chemin])
        st = json.loads(out)["streams"][0]
        self.w0, self.h0 = int(st["width"]), int(st["height"])
        num, den = (int(x) for x in st["r_frame_rate"].split("/")); self.fps = num / den
        n = st.get("nb_frames")
        self.n = int(n) if n and n != "N/A" else max(1, int(float(st.get("duration", 1)) * self.fps))
        self.w, self.h = max(2, int(self.w0 * echelle) // 2 * 2), max(2, int(self.h0 * echelle) // 2 * 2)
        self.proc = None; self.suiv = 0; self.cache = OrderedDict()

    def fermer(self):
        if self.proc:
            try: self.proc.stdout.close()
            except Exception: pass
            self.proc.kill(); self.proc.wait()
        self.proc = None

    def _ouvrir(self, i):
        self.fermer()
        self.proc = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{max(0.0, (i - 0.5) / self.fps):.4f}", "-i", self.chemin,
                                      "-vf", f"scale={self.w}:{self.h}:flags=bicubic", "-f", "rawvideo", "-pix_fmt", "rgba", "-"],
                                     stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=self.w * self.h * 4 * 2)
        self.suiv = i

    def image(self, i):
        i = max(0, min(self.n - 1, int(i)))
        if i in self.cache: self.cache.move_to_end(i); return self.cache[i]
        if self.proc is None or i < self.suiv or i > self.suiv + 45: self._ouvrir(i)
        taille = self.w * self.h * 4
        while self.suiv <= i:
            buf = self.proc.stdout.read(taille)
            if len(buf) < taille:                       # fin de la vidéo plus tôt que prévu : dernière image lue
                self.n = max(1, self.suiv); self.fermer()
                return self.cache[max(self.cache)] if self.cache else self.image_vide()
            if self.suiv >= i - 2:
                self.cache[self.suiv] = skia.Image.fromarray(np.frombuffer(buf, np.uint8).reshape(self.h, self.w, 4).copy(),
                                                             colorType=skia.kRGBA_8888_ColorType)
                self.cache.move_to_end(self.suiv)
                while len(self.cache) > 8: self.cache.popitem(last=False)     # oublie l'image utilisée il y a le plus longtemps
            self.suiv += 1
        return self.cache[i]

    def image_vide(self):
        return skia.Image.fromarray(np.zeros((self.h, self.w, 4), np.uint8), colorType=skia.kRGBA_8888_ColorType)


def _homographie(src, dst):
    m = skia.Matrix(); m.setPolyToPoly([skia.Point(*p) for p in src], [skia.Point(*p) for p in dst]); return m


class Reel:
    """Mélangé dans rendu.Video : fond "video" et éléments posés sur les images réelles."""

    # -------- plans
    def lecteur(self, fichier):
        if not hasattr(self, "_lecteurs"): self._lecteurs = {}; self._usage = []
        p = self.chemin_projet(fichier)
        if p not in self._lecteurs: self._lecteurs[p] = Lecteur(p, self.echelle)
        if p in self._usage: self._usage.remove(p)
        self._usage.append(p)
        for q in self._usage[:-3]:                      # au plus 3 décodeurs ouverts par processus de rendu
            self._lecteurs[q].fermer(); self._lecteurs[q].cache.clear()
        return self._lecteurs[p]

    def plans_scene(self, sc):
        """Plans de la scène avec leurs instants de début et de fin (s depuis le début de la scène)."""
        pl = sc.get("plans") or []; debuts = []
        for j, p in enumerate(pl):              # sans "debut" : 1,5 s après le plan précédent
            debuts.append(self.instant(sc, p.get("debut"), 0.0 if j == 0 else debuts[-1] + 1.5))
        res = []
        for j, p in enumerate(pl):
            fin = debuts[j + 1] + (pl[j + 1].get("fondu", 0.2)) if j + 1 < len(pl) else sc.get("_duree", 10) + 0.5
            res.append((p, debuts[j], fin))
        return res

    def cadrage_plan(self, p, k, w0, h0):
        """Zoom lent (Ken Burns) : (s, ox, oy) tel qu'un point (x, y) de l'image tombe en ((x - ox) * s, (y - oy) * s)."""
        z0, z1 = p.get("zoom", [1.0, 1.06]); ce = p.get("centre", [0.5, 0.5])
        if isinstance(ce[0], (list, tuple)): cx, cy = lerp(ce[0][0], ce[1][0], k), lerp(ce[0][1], ce[1][1], k)
        else: cx, cy = ce
        z = lerp(z0, z1, k); s = max(W / w0, H / h0) * z
        ww, wh = W / s, H / s
        wx = min(max(cx * w0, ww / 2), w0 - ww / 2); wy = min(max(cy * h0, wh / 2), h0 - wh / 2)
        return s, wx - ww / 2, wy - wh / 2

    def dessine_un_plan(self, c, p, tp, k, alpha=1.0):
        """Dessine un plan (vidéo ou photo) à tp secondes de son début ; renvoie son cadrage."""
        f = self.chemin_projet(p["fichier"]); est_video = f.lower().endswith((".mp4", ".mov", ".m4v", ".webm"))
        if est_video:
            L = self.lecteur(p["fichier"]); w0, h0 = L.w0, L.h0
            tc = max(0.0, p.get("depart", 0.0) + tp * p.get("vitesse", 1.0))      # tp < 0 : avant le début de la scène (fondu)
            if p.get("gel") is not None: tc = min(tc, p["gel"])
            pos = min(tc * L.fps, L.n - 1); i0 = int(pos); fr = pos - i0
            ims = [(L.image(i0), 1.0)]
            if fr > 0.08 and p.get("vitesse", 1.0) < 0.95 and i0 + 1 < L.n: ims.append((L.image(i0 + 1), fr))   # fondu d'images (ralenti)
        else:
            im = image(f); w0, h0 = im.width(), im.height(); ims = [(im, 1.0)]
        s, ox, oy = self.cadrage_plan(p, k, w0, h0)
        c.save(); c.translate(-ox * s, -oy * s); c.scale(s, s)
        fl = p.get("flou", 0)
        for im, a in ims:
            pt = skia.Paint(AntiAlias=True); pt.setAlphaf(alpha * a)
            if fl: pt.setImageFilter(skia.ImageFilters.Blur(fl / s, fl / s, skia.TileMode.kClamp))
            c.drawImageRect(im, skia.Rect.MakeWH(im.width(), im.height()), skia.Rect.MakeWH(w0, h0),
                            skia.SamplingOptions(skia.FilterMode.kLinear), pt)
        c.restore()
        return s, ox, oy

    def dessine_plans(self, c, sc, t):
        """Fond "video" : plan en cours, fondu avec le précédent, flash blanc, vignettage léger."""
        c.drawColor(self.C["fond"]); self._tf = (1.0, 0.0, 0.0)
        plans = self.plans_scene(sc)
        actifs = [(j, x) for j, x in enumerate(plans) if x[1] <= t + 1e-6]
        if not actifs and plans: actifs = [(0, plans[0])]
        if not actifs: return
        j, (p, d, fin) = actifs[-1]
        fondu = p.get("fondu", 0.2) if j > 0 else 0.0
        if j > 0 and fondu > 0 and t - d < fondu:                 # fondu enchaîné : le plan précédent continue dessous
            pp, dp, fp = plans[j - 1]
            self.dessine_un_plan(c, pp, t - dp, clamp((t - dp) / max(0.1, fp - dp)))
            self._tf = self.dessine_un_plan(c, p, t - d, clamp((t - d) / max(0.1, fin - d)), ease_in_out((t - d) / fondu))
        else:
            self._tf = self.dessine_un_plan(c, p, t - d, clamp((t - d) / max(0.1, fin - d)))
        if p.get("flash") and 0 <= t - d < 0.3:
            c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(255, 255, 255, int(215 * (1 - ease_out((t - d) / 0.3))))))
        vg = self.sb.get("vignettage", 0.35)
        if vg > 0:
            sh = skia.GradientShader.MakeRadial((W / 2, H * 0.47), H * 0.62, [couleur(self.pal["fond"], 0), couleur(self.pal["fond"], 0),
                                                couleur(self.pal["fond"], int(255 * vg))], [0.0, 0.55, 1.0])
            c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=sh))

    def vers_ecran(self, x, y):
        """Point (x, y) en pixels de l'image du plan en cours -> écran."""
        s, ox, oy = getattr(self, "_tf", (1.0, 0.0, 0.0)); return (x - ox) * s, (y - oy) * s

    def point_element(self, el, defaut=(W / 2, 900)):
        if "image" in el: return self.vers_ecran(*el["image"])
        return el.get("x", defaut[0]), el.get("y", defaut[1])

    # -------- plan à courbes de niveau (géométrie anonymisée : moteur/plan_pdf.py)
    def plan_json(self, fichier):
        if not hasattr(self, "_plans_json"): self._plans_json = {}
        if fichier not in self._plans_json:
            P = json.load(open(self.chemin_projet(fichier), encoding="utf-8"))
            def ch(pts, ferme=False):
                pa = skia.Path(); pa.moveTo(*pts[0])
                for q in pts[1:]: pa.lineTo(*q)
                if ferme: pa.close()
                return pa
            cx = sum(p[0] for p in P["parcelle"][:-1]) / (len(P["parcelle"]) - 1)
            cy = sum(p[1] for p in P["parcelle"][:-1]) / (len(P["parcelle"]) - 1)
            cour = []
            for cb in P["courbes"]:
                pts = cb["pts"]; m = pts[len(pts) // 2]
                dist = min(math.hypot(q[0] - cx, q[1] - cy) for q in pts[::3] + [pts[-1]])
                cour.append({"niveau": cb["niveau"], "chemin": ch(pts), "dist": dist, "milieu": m})
            dmax = max(x["dist"] for x in cour) or 1
            for x in cour: x["ordre"] = x["dist"] / dmax
            P["_courbes"] = cour; P["_parcelle"] = ch(P["parcelle"]); P["_centre"] = (cx, cy)
            P["_voies"] = [ch(v) for v in P.get("voies", []) if len(v) > 1]
            P["_hachures"] = [ch(v) for v in P.get("hachures", []) if len(v) > 1]
            P["_batiment"] = ch(P["batiment"], True) if P.get("batiment") else None
            self._plans_json[fichier] = P
        return self._plans_json[fichier]

    def cadrage_carte(self, P, el):
        cad = el.get("cadrage", "parcelle")
        if cad == "tout": return P["emprise"]
        if isinstance(cad, list): return cad
        xs = [p[0] for p in P["parcelle"]]; ys = [p[1] for p in P["parcelle"]]; mg = el.get("marge", 12)
        return [min(xs) - mg, min(ys) - mg, max(xs) + mg, max(ys) + mg]

    def points_leve(self, P, cad, pas):
        """Semis de points du levé (illustration de la méthode : grille dense, parcourue en lacets comme sur le terrain)."""
        cle = (tuple(cad), pas)
        if not hasattr(self, "_semis"): self._semis = {}
        if cle not in self._semis:
            rnd = random.Random(11); x0, y0, x1, y1 = cad; pts = []; ny = int((y1 - y0) / pas)
            for r in range(ny + 1):
                y = y0 + r * pas; ligne = []
                x = x0 + (pas / 2 if r % 2 else 0)
                while x <= x1:
                    ligne.append((x + rnd.uniform(-0.3, 0.3) * pas, y + rnd.uniform(-0.3, 0.3) * pas)); x += pas
                pts += ligne if r % 2 == 0 else ligne[::-1]
            self._semis[cle] = pts
        return self._semis[cle]

    def el_plan_courbes(self, c, sc, el, k, a, cam):
        """Plan topographique : points du levé qui apparaissent, courbes qui se tracent depuis la parcelle, contour, bornes.
        "mode": "carte" (carte papier dans "rect") ou "sol" (projeté sur le plan réel via "quad" : 4 coins, pixels de l'image)."""
        P = self.plan_json(el["fichier"]); cad = self.cadrage_carte(P, el); mode = el.get("mode", "carte")
        x0, y0, x1, y1 = cad
        t_pts = el.get("points", 0); t_cb = el.get("courbes", 1.6)
        k_cb0 = el.get("courbes_debut", t_pts * 0.55 if t_pts else 0.0)       # instants relatifs au début de l'élément
        k_par = el.get("parcelle_debut", k_cb0 + t_cb * 0.75)
        c.save()
        if mode == "carte":
            rx, ry, rw, rh = el.get("rect", [90, 380, 900, 1000])
            ke = ease_out(k / 0.5); c.translate(0, (1 - ke) * 260); pa = a * clamp(k / 0.3)
            ptc = skia.Paint(); ptc.setAlphaf(pa); c.saveLayer(None, ptc)
            fond_carte = couleur(el.get("papier", "#FBFAF5"))
            boite(c, (rx, ry, rw, rh), fond_carte, rayon=30)
            c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(rx, ry, rw, rh), 30, 30), True)
            if el.get("titre"):                 # bandeau titre de la carte
                bh = 92; c.drawRect(skia.Rect.MakeXYWH(rx, ry, rw, bh), skia.Paint(Color=couleur(self.pal["fond"])))
                f = police(40, "ExtraBold"); c.drawString(el["titre"], rx + rw / 2 - f.measureText(el["titre"]) / 2, ry + bh / 2 + 15, f,
                                                          skia.Paint(AntiAlias=True, Color=couleur("#FFFFFF")))
                ry2, rh2 = ry + bh, rh - bh
            else:
                ry2, rh2 = ry, rh
            pad = 46; s = min((rw - 2 * pad) / (x1 - x0), (rh2 - 2 * pad) / (y1 - y0))
            ox = rx + rw / 2 - (x0 + x1) / 2 * s; oy = ry2 + rh2 / 2 - (y0 + y1) / 2 * s
            # croisillons du quadrillage (tous les 10 m), comme sur le plan
            pg = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2, Color=skia.Color(30, 40, 70, 60))
            gx = math.floor(x0 / 10) * 10
            while gx <= x1:
                gy = math.floor(y0 / 10) * 10
                while gy <= y1:
                    X, Y = ox + gx * s, oy + gy * s; c.drawLine(X - 9, Y, X + 9, Y, pg); c.drawLine(X, Y - 9, X, Y + 9, pg); gy += 10
                gx += 10
            c.translate(ox, oy); c.scale(s, s); unite = 1 / s           # 1 px écran en mètres
        else:
            q = [self.vers_ecran(*p) for p in el["quad"]]
            M = _homographie([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], q)
            pa = a * clamp(k / 0.3); ptc = skia.Paint(); ptc.setAlphaf(pa); c.saveLayer(None, ptc)
            c.concat(M)
            aq = 0.5 * abs(sum(q[i][0] * q[(i + 1) % 4][1] - q[(i + 1) % 4][0] * q[i][1] for i in range(4)))
            unite = math.sqrt((x1 - x0) * (y1 - y0) / max(aq, 1))
            c.save(); c.clipRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), True)
        sol = mode == "sol"
        # voies (servitudes) en gris
        if el.get("voies", True):
            pv = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=(3 if sol else 2.4) * unite,
                            Color=skia.Color(255, 255, 255, 150) if sol else skia.Color(110, 116, 130),
                            PathEffect=skia.DashPathEffect.Make([14 * unite, 9 * unite], 0))
            for v in P["_voies"]: c.drawPath(v, pv)
        # points du levé
        if t_pts:
            pts = self.points_leve(P, cad, el.get("pas", 3.2)); n = len(pts)
            if sol: pts = pts[::-1]                     # au sol : du premier plan vers le fond
            r = (5.5 if sol else 4.2) * unite
            for i, (px, py) in enumerate(pts):
                kp = (k - 0.15 - t_pts * 0.85 * i / n) / 0.3
                if kp <= 0: break
                fade = 1 - 0.55 * clamp((k - k_par) / 0.6) if el.get("points_restent", True) else 1 - clamp((k - k_par) / 0.6)
                pp = skia.Paint(AntiAlias=True, Color=couleur(self.pal["accent"]) if sol else couleur("#24324F")); pp.setAlphaf(fade)
                c.drawCircle(px, py, r * overshoot(kp), pp)
                if kp < 1.6 and sol:          # onde quand le point est mesuré
                    po = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.5 * unite, Color=skia.Color(255, 255, 255))
                    po.setAlphaf(clamp(1 - kp / 1.6)); c.drawCircle(px, py, r * (1 + 2.6 * clamp(kp / 1.6)), po)
        # courbes de niveau, tracées en vague depuis la parcelle
        lw = {"normale": 2.6, "intermediaire": 3.6, "maitresse": 4.4}
        lw_sol = {"normale": 4.2, "intermediaire": 6.0, "maitresse": 7.0}
        for cb in P["_courbes"]:
            kc = (k - k_cb0 - t_cb * 0.45 * cb["ordre"]) / (t_cb * 0.55)
            if kc <= 0: continue
            coul = couleur(COULEURS_COURBES.get(cb["niveau"], "#1FA25A"))
            if sol:                             # au sol : traits blancs et jaunes sur un liseré sombre (lisibles sur la latérite)
                halo = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=lw_sol[cb["niveau"]] * 2.3 * unite,
                                  StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join, Color=skia.Color(8, 16, 45, 125))
                rogne(halo, kc)
                c.drawPath(cb["chemin"], halo)
                coul = couleur("#FFFFFF") if cb["niveau"] == "normale" else couleur(self.pal["accent"])
            p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=(lw_sol if sol else lw)[cb["niveau"]] * unite,
                           StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join, Color=coul)
            rogne(p, kc)
            c.drawPath(cb["chemin"], p)
        # bâtiment existant (hachures)
        kb = clamp((k - k_par - 0.3) / 0.5)
        if el.get("batiment", True) and P["_batiment"] is not None and kb > 0:
            ph = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.2 * unite,
                            Color=skia.Color(255, 255, 255) if sol else skia.Color(40, 46, 60)); ph.setAlphaf(kb)
            for h in P["_hachures"]: c.drawPath(h, ph)
            ph.setStrokeWidth(3.4 * unite); c.drawPath(P["_batiment"], ph)
        # parcelle : contour tracé, voile léger, bornes
        kpar = ease_in_out((k - k_par) / el.get("duree_parcelle", 1.0))
        if el.get("parcelle", True) and kpar > 0:
            acc = couleur(self.pal["accent"]) if sol else couleur(self.pal["fond"])
            if kpar >= 1:
                pv = skia.Paint(AntiAlias=True, Color=couleur(self.pal["accent"], 55 if sol else 40)); c.drawPath(P["_parcelle"], pv)
            pg = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=(14 if sol else 9) * unite,
                            StrokeJoin=skia.Paint.kRound_Join, StrokeCap=skia.Paint.kRound_Cap,
                            Color=skia.Color(10, 20, 50, 110) if sol else couleur(self.pal["accent"], 150))
            pp = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=(6.5 if sol else 5) * unite,
                            StrokeJoin=skia.Paint.kRound_Join, StrokeCap=skia.Paint.kRound_Cap, Color=acc)
            if kpar < 1:
                rogne(pg, kpar); rogne(pp, kpar)
            c.drawPath(P["_parcelle"], pg); c.drawPath(P["_parcelle"], pp)
            nb = len(P["bornes"])
            for i, (bx, by) in enumerate(P["bornes"]):
                kbo = (k - k_par - el.get("duree_parcelle", 1.0) * i / nb - 0.05) / 0.4
                if kbo <= 0: continue
                r = (11 if sol else 10) * unite * overshoot(kbo)
                c.drawCircle(bx, by, r * 1.55, skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 70)))
                c.drawCircle(bx, by, r, skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255)))
                c.drawCircle(bx, by, r * 0.58, skia.Paint(AntiAlias=True, Color=couleur(self.pal["rouge"])))
                if el.get("noms_bornes", True) and not sol:
                    cx, cy = P["_centre"]; dx, dy = bx - cx, by - cy; nn = math.hypot(dx, dy) or 1
                    fs = 30 * unite; f = police(fs, "ExtraBold"); txt = f"B{i + 1}"
                    pt = skia.Paint(AntiAlias=True, Color=couleur(self.pal["fond"])); pt.setAlphaf(clamp(kbo))
                    c.drawString(txt, bx + dx / nn * 34 * unite - f.measureText(txt) / 2, by + dy / nn * 34 * unite + fs * 0.36, f, pt)
        c.restore()
        if mode == "carte":
            self.cartouche_carte(c, el, (rx, ry2, rw, rh2), s, k)
        c.restore(); c.restore()

    def cartouche_carte(self, c, el, rect, s, k):
        """Nord et échelle graphique (le plan est à l'échelle : 1 m = s px)."""
        rx, ry, rw, rh = rect; kk = clamp((k - 0.4) / 0.4)
        if kk <= 0: return
        pt = skia.Paint(); pt.setAlphaf(kk); c.saveLayer(None, pt)
        nx, ny = rx + rw - 70, ry + 92; fond = couleur(self.pal["fond"])
        fl = skia.Path(); fl.moveTo(nx, ny - 44); fl.lineTo(nx + 16, ny + 14); fl.lineTo(nx, ny + 4); fl.lineTo(nx - 16, ny + 14); fl.close()
        c.drawPath(fl, skia.Paint(AntiAlias=True, Color=fond))
        f = police(30, "ExtraBold"); c.drawString("N", nx - f.measureText("N") / 2, ny + 50, f, skia.Paint(AntiAlias=True, Color=fond))
        L = el.get("barre_echelle", 10); bw = L * s; bx, by = rx + 46, ry + rh - 52
        for i in range(2):
            c.drawRect(skia.Rect.MakeXYWH(bx + i * bw / 2, by, bw / 2, 12), skia.Paint(AntiAlias=True, Color=fond if i == 0 else couleur("#FFFFFF")))
        c.drawRect(skia.Rect.MakeXYWH(bx, by, bw, 12), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.5, Color=fond))
        f2 = police(26, "Bold"); txt = f"{L} m"
        c.drawString(txt, bx + bw + 14, by + 13, f2, skia.Paint(AntiAlias=True, Color=fond))
        c.restore()

    # -------- repère au sol
    def el_cible(self, c, sc, el, k, a, cam):
        """Cercle tireté posé au sol (ellipse) qui se trace et pulse ; "symbole" au centre ; "texte" dans une étiquette au-dessus."""
        x, y = self.point_element(el); rx, ry = el.get("rayon", [170, 70]); coul = self.C[el.get("couleur", "rouge")]
        kk = ease_out(k / 0.6); pul = 1 + 0.05 * math.sin(k * 5)
        pt = skia.Paint(); pt.setAlphaf(a * clamp(k / 0.2)); c.saveLayer(None, pt)
        ov = skia.Rect.MakeLTRB(x - rx * pul, y - ry * pul, x + rx * pul, y + ry * pul)
        c.drawOval(ov, skia.Paint(AntiAlias=True, Color=couleur(self.pal[el.get("couleur", "rouge")], int(60 + 25 * math.sin(k * 5)))))
        pa = skia.Path(); pa.addOval(ov)
        ombre = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=13, Color=skia.Color(0, 0, 0, 80))
        trait = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=8, StrokeCap=skia.Paint.kRound_Cap, Color=coul)
        if kk < 1:
            rogne(ombre, kk); rogne(trait, kk)
        else:
            trait.setPathEffect(skia.DashPathEffect.Make([34, 20], -k * 40))
        c.drawPath(pa, ombre); c.drawPath(pa, trait)
        if el.get("symbole"):
            ks = overshoot((k - 0.35) / 0.45)
            if ks > 0:
                f = police(110 * ks, "ExtraBold"); s = el["symbole"]
                c.drawString(s, x - f.measureText(s) / 2 + 4, y + 40 * ks + 4, f, skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 90)))
                c.drawString(s, x - f.measureText(s) / 2, y + 40 * ks, f, skia.Paint(AntiAlias=True, Color=coul))
        c.restore()
        if el.get("texte") and k > 0.45:
            self.el_etiquette(c, sc, {"texte": el["texte"], "style": el.get("style", "rouge"), "x": x,
                                      "y": y - ry - el.get("hauteur", 90), "pointe": True, "taille": el.get("taille", 40)}, k - 0.45, a, cam)
