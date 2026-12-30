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
import functools, os, json, math, subprocess, random
from collections import OrderedDict
import numpy as np
import skia
from PIL import ImageFont

from outils import clamp, ease_out, ease_in_out, overshoot, lerp, couleur, boite, dessine_texte, mesure_texte, image
from dessins import police, rogne

W, H = 1080, 1920
PETITS = set("un une le la les l' de du des d' et à au aux en sur sous dans par pour ce cet cette ces son sa ses mon ma mes votre vos notre nos on il elle ils nous vous que qu' qui ne n' se s' c'est est sont ou où si puis mais plus très deux trois quatre".split())
INSEPARABLES = {"géomètre topo", "titre foncier", "conservateur foncier", "conservation foncière"}
COULEURS_COURBES = {"normale": "#1FA25A", "intermediaire": "#E2A200", "maitresse": "#D8412F"}


@functools.lru_cache(None)
def _typo(nom): return skia.Typeface.MakeFromFile(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "polices", nom))


@functools.lru_cache(1024)
def _serre(texte, nom, taille, serre):
    """abscisse de chaque lettre (crénage de la police, puis resserrement « serre » en cadratins) et largeur totale"""
    f = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "polices", nom), taille); x, X = 0.0, []
    for a, b in zip(texte, texte[1:] + " "): X.append(x); x += f.getlength(a + b) - f.getlength(b) + serre * taille
    return X, x - serre * taille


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

    def cadre_plan(self, sc, p, d, fin, t):
        """Cadrage d'un plan à l'instant t de la scène (début du plan : d) : (zoom, cx, cy), centre en fraction de l'image.
        Sans "mouvements" : zoom lent (Ken Burns) de "zoom": [z0, z1] sur toute la durée du plan, "centre" fixe ou [[x0, y0], [x1, y1]].
        Avec "mouvements": [{"debut": s|"@mot", "duree": s, "zoom": z, "centre": [x, y]}, …] : la caméra part de "cadre"
        ({"zoom", "centre"}) et rejoint chaque cadrage en douceur (zoom géométrique) ; "derive" : zoom lent continu (par seconde).
        "suite": true (premier plan d'une scène) : départ là où le dernier plan de la scène précédente s'est arrêté."""
        mv = p.get("mouvements")
        if mv is None and not p.get("suite"):
            z0, z1 = p.get("zoom", [1.0, 1.06]); ce = p.get("centre", [0.5, 0.5]); k = clamp((t - d) / max(0.1, fin - d))
            if isinstance(ce[0], (list, tuple)): cx, cy = lerp(ce[0][0], ce[1][0], k), lerp(ce[0][1], ce[1][1], k)
            else: cx, cy = ce
            return lerp(z0, z1, k), cx, cy
        if p.get("suite"): z, cx, cy = self.cadre_fin_precedente(sc)
        else:
            cd = p.get("cadre", {}); z = cd.get("zoom", 1.0); cx, cy = cd.get("centre", [0.5, 0.5])
        for m in mv or []:
            t0 = self.instant(sc, m.get("debut"), d)
            if t <= t0: break
            kk = ease_in_out(clamp((t - t0) / max(0.05, m.get("duree", 1.2))))
            z1 = m.get("zoom", z); c1 = m.get("centre", [cx, cy])
            z = z * (z1 / z) ** kk; cx = lerp(cx, c1[0], kk); cy = lerp(cy, c1[1], kk)
        return z * (1 + p.get("derive", 0.012) * max(0.0, t - d)), cx, cy

    def index_scene(self, sc):
        return next((i for i, s in enumerate(self.scenes) if s is sc), None)

    def cadre_fin_precedente(self, sc):
        """Cadrage du dernier plan de la scène précédente à sa dernière image (raccord sans coupure d'une scène à l'autre)."""
        i = self.index_scene(sc)
        if not i: return 1.0, 0.5, 0.5
        if not hasattr(self, "_fins"): self._fins = {}
        if i not in self._fins:
            pr = self.scenes[i - 1]; p, d, fin = self.plans_scene(pr)[-1]
            self._fins[i] = self.cadre_plan(pr, p, d, fin, pr["_duree"])
        return self._fins[i]

    def fichier_plan(self, sc, p):
        if "fichier" in p: return p["fichier"]
        i = self.index_scene(sc)                     # "suite" sans fichier : même image que la fin de la scène précédente
        pr = self.scenes[i - 1]; return self.fichier_plan(pr, self.plans_scene(pr)[-1][0])

    @staticmethod
    def cadrage(z, cx, cy, w0, h0):
        """(s, ox, oy) tel qu'un point (x, y) de l'image tombe en ((x - ox) * s, (y - oy) * s) ; l'image couvre tout l'écran."""
        s = max(W / w0, H / h0) * max(1.0, z); ww, wh = W / s, H / s
        wx = min(max(cx * w0, ww / 2), w0 - ww / 2); wy = min(max(cy * h0, wh / 2), h0 - wh / 2)
        return s, wx - ww / 2, wy - wh / 2

    def photo(self, f):
        """Photo ou illustration décodée une fois, avec ses mipmaps : un grand dézoom reste net, sans scintillement."""
        if not hasattr(self, "_photos"): self._photos = {}
        if f not in self._photos: self._photos[f] = image(f).makeRasterImage().withDefaultMipmaps()
        return self._photos[f]

    def dessine_un_plan(self, c, sc, p, d, fin, t, alpha=1.0):
        """Dessine un plan (vidéo ou photo) à l'instant t de la scène ; renvoie son cadrage (s, ox, oy, w0, h0)."""
        tp = t - d
        f = self.chemin_projet(self.fichier_plan(sc, p)); est_video = f.lower().endswith((".mp4", ".mov", ".m4v", ".webm"))
        echant = skia.SamplingOptions(skia.FilterMode.kLinear)
        if est_video:
            L = self.lecteur(p["fichier"]); w0, h0 = L.w0, L.h0
            tc = max(0.0, p.get("depart", 0.0) + tp * p.get("vitesse", 1.0))      # tp < 0 : avant le début de la scène (fondu)
            if p.get("gel") is not None: tc = min(tc, p["gel"])
            pos = min(tc * L.fps, L.n - 1); i0 = int(pos + 0.02); fr = pos - i0            # + 0,02 : un instant arrondi ne retombe pas sur l'image d'avant (saccade)
            ims = [(L.image(i0), 1.0)]
            if fr > 0.08 and p.get("vitesse", 1.0) < 0.95 and i0 + 1 < L.n: ims.append((L.image(i0 + 1), fr))   # fondu d'images (ralenti)
        else:
            im = self.photo(f); w0, h0 = im.width(), im.height(); ims = [(im, 1.0)]
            echant = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
        ajuste = p.get("ajuste") and not est_video
        if ajuste:          # image entière en largeur, centrée en "ajuste_y" ; au-dessus et au-dessous, la même image floutée
            z, cx, cy = self.cadre_plan(sc, p, d, fin, t)
            s = W / w0 * max(1.0, z); ww = W / s
            ox = min(max(cx * w0, ww / 2), w0 - ww / 2) - ww / 2; oy = cy * h0 - p.get("ajuste_y", 960) / s
            self.fond_flou(c, f, alpha)
            c.saveLayer(None, None)
        else:
            s, ox, oy = self.cadrage(*self.cadre_plan(sc, p, d, fin, t), w0, h0)
        c.save(); c.translate(-ox * s, -oy * s); c.scale(s, s)
        fl = p.get("flou", 0)
        for im, a in ims:
            pt = skia.Paint(AntiAlias=True); pt.setAlphaf(alpha * a)
            if fl: pt.setImageFilter(skia.ImageFilters.Blur(fl / s, fl / s, skia.TileMode.kClamp))
            c.drawImageRect(im, skia.Rect.MakeWH(im.width(), im.height()), skia.Rect.MakeWH(w0, h0), echant, pt)
        c.restore()
        if ajuste:          # bords haut et bas fondus dans le flou (48 px)
            y0, y1 = -oy * s, (h0 - oy) * s; e = 48 / max(1.0, y1 - y0)
            sh = skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [skia.Color(0, 0, 0, 0), skia.Color(0, 0, 0, 255),
                                                skia.Color(0, 0, 0, 255), skia.Color(0, 0, 0, 0)], [0.0, e, 1 - e, 1.0])
            c.drawRect(skia.Rect.MakeXYWH(0, y0, W, y1 - y0), skia.Paint(Shader=sh, BlendMode=skia.BlendMode.kDstIn))
            c.restore()
        return s, ox, oy, w0, h0

    def fond_flou(self, c, f, alpha=1.0):
        """Fond d'un plan "ajuste" : la même image, très floutée (réduite à 120 px de large puis agrandie), éclaircie d'un voile."""
        if not hasattr(self, "_flous"): self._flous = {}
        if f not in self._flous:
            from PIL import Image as PImage, ImageFilter
            im = PImage.open(f).convert("RGB"); r = im.resize((120, max(8, round(120 * im.height / im.width))), PImage.LANCZOS)
            r = r.filter(ImageFilter.GaussianBlur(4)).convert("RGBA")
            self._flous[f] = skia.Image.fromarray(__import__("numpy").asarray(r).copy())
        im = self._flous[f]; s = max(W / im.width(), H / im.height()); w, h = im.width() * s, im.height() * s
        pt = skia.Paint(AntiAlias=True); pt.setAlphaf(alpha)
        c.drawImageRect(im, skia.Rect.MakeXYWH((W - w) / 2, (H - h) / 2, w, h), skia.SamplingOptions(skia.FilterMode.kLinear), pt)
        c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(255, 255, 255, int(46 * alpha))))

    @staticmethod
    def boite_portail(tf, zone):
        """Zone [u0, v0, u1, v1] (fractions de l'image d'un plan) -> rectangle écran au format de l'écran (9:16) qui la contient."""
        s, ox, oy, w0, h0 = tf
        x0, y0 = (zone[0] * w0 - ox) * s, (zone[1] * h0 - oy) * s; x1, y1 = (zone[2] * w0 - ox) * s, (zone[3] * h0 - oy) * s
        h = max(y1 - y0, (x1 - x0) * H / W); w = h * W / H
        return (x0 + x1) / 2 - w / 2, (y0 + y1) / 2 - h / 2, w, h

    def dessine_carte_plan(self, c, rect, dessin, alpha=1.0, bord=0.0, rayon=0.0, ombre=0.0):
        """Dessine un plan plein écran réduit dans `rect` (x, y, w, h au format de l'écran) : carte photo à bord blanc et ombre."""
        x, y, w, h = rect; k = w / W
        r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), rayon, rayon)
        if ombre > 0:
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y + 18, w, h), rayon, rayon),
                        skia.Paint(AntiAlias=True, Color=skia.Color(10, 25, 60, int(110 * ombre * alpha)),
                                   MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22)))
        pt = skia.Paint(); pt.setAlphaf(alpha); c.saveLayer(None, pt)
        c.save(); c.clipRRect(r, True); c.translate(x, y); c.scale(k, k); dessin(c); c.restore()
        if bord > 0.3:
            c.drawRRect(r, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=bord, Color=skia.Color(255, 255, 255, 245)))
        c.restore()

    def dessine_plans(self, c, sc, t):
        """Fond "video" : plan en cours et son entrée ("entree" : "fondu" par défaut, "portail" : le plan sort d'une zone du plan
        précédent ("depuis": [u0, v0, u1, v1]) et grandit jusqu'au plein écran ; "retour" : le plan précédent rentre dans une
        zone du nouveau plan ("vers": [u0, v0, u1, v1])), flash blanc, vignettage léger."""
        c.drawColor(self.C["fond"]); self._tf = (1.0, 0.0, 0.0, W, H)
        plans = self.plans_scene(sc)
        actifs = [(j, x) for j, x in enumerate(plans) if x[1] <= t + 1e-6]
        if not actifs and plans: actifs = [(0, plans[0])]
        if not actifs: return
        j, (p, d, fin) = actifs[-1]
        fondu = p.get("fondu", 0.2) if j > 0 else 0.0
        mode = p.get("entree", "fondu")
        if j > 0 and fondu > 0 and t - d < fondu:
            pp, dp, fp = plans[j - 1]; kf = ease_in_out((t - d) / fondu)
            if mode == "portail":                  # le détail sort de sa zone de la carte et grandit jusqu'au plein écran
                tf0 = self.dessine_un_plan(c, sc, pp, dp, fp, t)
                x0, y0, w0, h0 = self.boite_portail(tf0, p["depuis"])
                rect = (lerp(x0, 0, kf), lerp(y0, 0, kf), lerp(w0, W, kf), lerp(h0, H, kf))
                res = {}
                def dessin(cc): res["tf"] = self.dessine_un_plan(cc, sc, p, d, fin, t)
                self.dessine_carte_plan(c, rect, dessin, alpha=ease_out(clamp((t - d) / (0.22 * fondu))),
                                        bord=10 * (1 - kf), rayon=40 * (1 - kf), ombre=1 - kf)
                self._tf = res["tf"]
            elif mode == "retour":                 # le détail rentre dans sa zone de la carte
                self._tf = self.dessine_un_plan(c, sc, p, d, fin, t)
                x1, y1, w1, h1 = self.boite_portail(self._tf, p["vers"])
                rect = (lerp(0, x1, kf), lerp(0, y1, kf), lerp(W, w1, kf), lerp(H, h1, kf))
                self.dessine_carte_plan(c, rect, lambda cc: self.dessine_un_plan(cc, sc, pp, dp, fp, t),
                                        alpha=1 - ease_in_out(clamp((kf - 0.55) / 0.45)), bord=10 * kf, rayon=40 * kf, ombre=kf)
            else:                                  # fondu enchaîné : le plan précédent continue dessous
                self.dessine_un_plan(c, sc, pp, dp, fp, t)
                self._tf = self.dessine_un_plan(c, sc, p, d, fin, t, kf)
        else:
            self._tf = self.dessine_un_plan(c, sc, p, d, fin, t)
        if p.get("flash") and 0 <= t - d < 0.3:
            c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(255, 255, 255, int(215 * (1 - ease_out((t - d) / 0.3))))))
        vg = self.sb.get("vignettage", 0.35)
        if vg > 0:
            sh = skia.GradientShader.MakeRadial((W / 2, H * 0.47), H * 0.62, [couleur(self.pal["fond"], 0), couleur(self.pal["fond"], 0),
                                                couleur(self.pal["fond"], int(255 * vg))], [0.0, 0.55, 1.0])
            c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=sh))

    def vers_ecran(self, x, y):
        """Point (x, y) en pixels de l'image du plan en cours -> écran."""
        s, ox, oy = getattr(self, "_tf", (1.0, 0.0, 0.0, W, H))[:3]; return (x - ox) * s, (y - oy) * s

    def vers_ecran_norm(self, u, v):
        """Point (u, v) en fractions (0 à 1) de l'image du plan en cours -> écran (indépendant de la définition de l'image)."""
        s, ox, oy, w0, h0 = getattr(self, "_tf", (1.0, 0.0, 0.0, W, H)); return (u * w0 - ox) * s, (v * h0 - oy) * s

    def point_element(self, el, defaut=(W / 2, 900)):
        if "image" in el: return self.vers_ecran(*el["image"])
        if "point" in el:
            x, y = self.vers_ecran_norm(*el["point"]); dx, dy = el.get("decalage", [0, 0]); return x + dx, y + dy
        return el.get("x", defaut[0]), el.get("y", defaut[1])

    # -------- tracé sur l'image
    def el_contour(self, c, sc, el, k, a, cam):
        """Tracé posé sur l'image du plan en cours : "points" [[u, v], …] en fractions de l'image, tracé en "duree" s.
        "ferme": true -> polygone (limite de parcelle) ; "sommets": true -> une borne à chaque sommet, posée au passage du trait ;
        "remplir": opacité de l'intérieur une fois tracé ; "couleur", "epaisseur"."""
        pts = [self.vers_ecran_norm(u, v) for u, v in el["points"]]; ferme = el.get("ferme", False)
        du = el.get("duree", 1.2); kk = ease_in_out(clamp(k / du)); nom = el.get("couleur", "accent")
        coul = self.C[nom]; ep = el.get("epaisseur", 9)
        pa = skia.Path(); pa.moveTo(*pts[0])
        for q in pts[1:]: pa.lineTo(*q)
        if ferme: pa.close()
        pt = skia.Paint(); pt.setAlphaf(a); c.saveLayer(None, pt)
        if el.get("remplir") and ferme:
            kr = ease_out(clamp((k - du) / 0.5))
            if kr > 0: c.drawPath(pa, skia.Paint(AntiAlias=True, Color=couleur(self.pal[nom], int(255 * el["remplir"] * kr))))
        halo = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=ep * 2.6, StrokeCap=skia.Paint.kRound_Cap,
                          StrokeJoin=skia.Paint.kRound_Join, Color=skia.Color(255, 255, 255, 150),
                          MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, ep * 0.7))
        trait = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=ep, StrokeCap=skia.Paint.kRound_Cap,
                           StrokeJoin=skia.Paint.kRound_Join, Color=coul)
        rogne(halo, kk); rogne(trait, kk)
        c.drawPath(pa, halo); c.drawPath(pa, trait)
        if el.get("sommets"):
            seg = [math.dist(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts) - (0 if ferme else 1))]
            tot = sum(seg) or 1; cum = 0.0
            for i, q in enumerate(pts):
                kb = overshoot(clamp((kk - cum / tot) / 0.12))
                if kb > 0:
                    r = ep * 1.5 * kb
                    c.drawCircle(*q, r + 5, skia.Paint(AntiAlias=True, Color=self.C["blanc"]))
                    c.drawCircle(*q, r, skia.Paint(AntiAlias=True, Color=self.C["rouge"]))
                if i < len(seg): cum += seg[i]
        c.restore()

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

    # -------- textes du style Filmé : ceux de la vidéo 020 (projets/020-…/texte.py), grotesque grasse très serrée et italique à fort contraste
    def ecrire_serre(self, c, texte, nom, taille, y, alpha=1.0, couleur_=skia.ColorWHITE, x=None, serre=-0.05, halo=0.62, largeur=940, mots=None):
        """Une ligne centrée (ou à gauche en « x »), réduite pour tenir dans « largeur », avec le halo sombre et doux. « mots » : couleur de chaque mot. Rend la taille employée."""
        l0 = _serre(texte, nom, 200, serre)[1] / 200; taille = min(taille, largeur / l0); X, l = _serre(texte, nom, round(taille), serre)
        f = skia.Font(_typo(nom), round(taille)); f.setSubpixel(True); x0 = (W - l) / 2 if x is None else x
        blob = skia.TextBlob.MakeFromPosTextH(texte, [x0 + v for v in X], y, f)
        for r, o in ((0.34, 0.85), (0.12, 0.55)): p = skia.Paint(AntiAlias=True, Color=skia.Color(8, 12, 20), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, taille * r)); p.setAlphaf(alpha * halo * o); c.drawTextBlob(blob, 0, 0, p)
        i = 0
        for m, k in zip(texte.split(" "), mots or [couleur_] * (texte.count(" ") + 1)):
            p = skia.Paint(AntiAlias=True, Color=k); p.setAlphaf(alpha); c.drawTextBlob(skia.TextBlob.MakeFromPosTextH(m, [x0 + v for v in X[i:i + len(m)]], y, f), 0, 0, p) if m else None; i += len(m) + 1
        return taille

    def mots_centre(self, c, sc, t):
        """« sous_titres »: "mots" : la voix, trois mots au plus à la fois, au centre ; le mot clé en jaune."""
        U, G, g, ouvre = [], [], [], ""                                                                     # unités : mots clés qui se suivent, « titre foncier », « Géomètre Topo » restent ensemble
        for (m, d, f), acc in zip(sc["_mots"], sc["_accent"]):
            if not any(x.isalnum() for x in m):                                                             # « : », « ? » isolés ; un guillemet ouvrant va avec le mot suivant
                s = m.strip(",.;:"); ouvre = "«\u00a0" if s == "«" else ouvre
                if U and s != "«": U[-1][0] += "\u00a0" + s if s in ("?", "!", "»") else ""; U[-1][4] = True
                continue
            nu = ouvre + m.strip(",.;:!"); ouvre = ""; lie = U and not U[-1][4] and (acc and U[-1][3] or (U[-1][0].split("\u00a0")[-1] + " " + nu).lower() in INSEPARABLES)
            if lie: U[-1] = [U[-1][0] + "\u00a0" + nu, U[-1][1], f, acc or U[-1][3], m[-1] in ",.;:!?"]
            else: U.append([nu, d, f, acc, m[-1] in ",.;:!?"])
        for u, suite in zip(U, U[1:] + [["", 0, 0, 0, 0]]):
            g.append(u); plein = len(g) >= 3 or sum(len(x[0]) + 1 for x in g) + len(suite[0]) > 24
            if u[4] or plein: j = 0 if u[4] else next((j for j, x in enumerate(reversed(g)) if x[0].lower() not in PETITS), 0); G.append(g[:len(g) - j]); g = g[len(g) - j:]          # jamais « il veut un » puis « levé »
        G += [g] if g else []; k = max((i for i, g in enumerate(G) if g[0][1] - 0.05 <= t), default=None)
        if k is None or t > G[k][-1][2] + 0.7: return
        u = clamp((t - G[k][0][1] + 0.05) / 0.10); y = self.sb.get("mots_y", 1200); s = 0.93 + 0.07 * ease_out(u); c.save(); c.translate(W / 2, y); c.scale(s, s); c.translate(-W / 2, -y)
        self.ecrire_serre(c, " ".join(x[0] for x in G[k]), "TeXGyreHeros-Bold.otf", 100, y, u, mots=[self.C["accent"] if x[3] else skia.ColorWHITE for x in G[k]]); c.restore()

    def el_accroche(self, c, sc, el, k, a, cam):
        """Titre du style Filmé, lisible dès la première image (« debut »: -1) : « haut » en grotesque, « bas » en italique, « petit » dessous."""
        y = el.get("y", 470); u = ease_out(clamp(k / 0.35))
        t = self.ecrire_serre(c, el["haut"], "TeXGyreHeros-Bold.otf", 158, y - 14 * (1 - u), a * u, serre=-0.06)
        if el.get("bas"): t = self.ecrire_serre(c, el["bas"], "DMSerifDisplay-Italic.ttf", 214, y + 172 + 24 * (1 - u), a * u, serre=-0.03); y += 172
        if el.get("petit"): self.ecrire_serre(c, el["petit"], "TeXGyreHeros-Bold.otf", el.get("taille_petit", 62), y + 96, a * u)

    def el_point(self, c, sc, el, k, a, cam):
        """Étape numérotée en haut de l'image, avec sa source en petit : « numero », « texte », « source »."""
        y = el.get("y", 352); u = ease_out(clamp(k / 0.22)); x = 70 - 40 * (1 - u); p = skia.Paint(AntiAlias=True, Color=self.C["accent"]); p.setAlphaf(a * u); c.drawCircle(x + 50, y - 26, 50, p)
        f = skia.Font(_typo("TeXGyreHeros-Bold.otf"), 68); n = str(el["numero"]); p = skia.Paint(AntiAlias=True, Color=couleur(self.pal["fond"])); p.setAlphaf(a * u); c.drawString(n, x + 50 - f.measureText(n) / 2, y - 2, f, p)
        self.ecrire_serre(c, el["texte"], "TeXGyreHeros-Bold.otf", 84, y, a * u, x=x + 124, largeur=700)
        if el.get("source"): self.ecrire_serre(c, el["source"], "Inter-SemiBold.otf", 32, y + 54, a * u * 0.95, x=x + 126, serre=0, largeur=760)

    # -------- légende d'une vidéo filmée
    def el_legende(self, c, sc, el, k, a, cam):
        """Texte posé comme sur un téléphone, à la façon de ses propres vidéos : une boîte par ligne, noir sur blanc, sans effet (style Filmé). "fond": "nuit" pour la signature."""
        t = el.get("taille", 60); f = police(t, "Bold"); L = el["texte"].split("\n"); pas = t * 1.4; y = el.get("y", 400); nuit = el.get("fond") == "nuit"
        P = skia.Path(); P.setFillType(skia.PathFillType.kWinding)
        for i, l in enumerate(L):
            lg = f.measureText(l) + t * 1.05
            P.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH((W - lg) / 2, y + i * pas, lg, pas + (t * 0.3 if i + 1 < len(L) else 0)), t * 0.3, t * 0.3))
        p = skia.Paint(AntiAlias=True, Color=couleur(self.pal["fond"]) if nuit else skia.ColorWHITE); q = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE if nuit else skia.Color(16, 18, 24))
        p.setAlphaf(a * clamp(k / 0.1)); q.setAlphaf(a * clamp(k / 0.1)); c.drawPath(P, p)
        for i, l in enumerate(L): c.drawString(l, (W - f.measureText(l)) / 2, y + i * pas + t * 1.05, f, q)

    # -------- mesures posées au sol, en perspective
    def au_sol(self, s):
        """Perspective du sol dans l'image du plan : « sol » = {"hauteur" : de l'appareil photo (m), "focale" et "horizon" : fractions de la hauteur de l'image,
        "fuite" : où se rejoignent les lignes qui s'éloignent, fraction de la largeur}. Rend (x à droite, d devant, en mètres) -> écran."""
        w0, h0 = getattr(self, "_tf", (1.0, 0.0, 0.0, W, H))[3:]; h, f = s["hauteur"], s["focale"] * h0
        th = math.atan((0.5 - s["horizon"]) * h0 / f); ph = math.atan((s.get("fuite", 0.5) - 0.5) * w0 * math.cos(th) / f)
        def p(x, d):
            X, D = x * math.cos(ph) + d * math.sin(ph), d * math.cos(ph) - x * math.sin(ph); z = max(0.05, D * math.cos(th) + h * math.sin(th))
            return self.vers_ecran(w0 / 2 + f * X / z, h0 / 2 + f * (h * math.cos(th) - D * math.sin(th)) / z)
        return p

    def el_regle_sol(self, c, sc, el, k, a, cam):
        """Règle peinte au sol, un trait et un chiffre par mètre, qui s'allonge : « sol » (au_sol), « de » [x, d] en mètres, « longueur » (m), « duree », « zero » (le premier trait
        s'étire de tant de mètres vers la droite, jusqu'à la borne). "trajet": true : un simple ruban bleu, l'itinéraire d'un téléphone."""
        p = self.au_sol(el["sol"]); x, d = el["de"]; L = el["longueur"] * ease_in_out(clamp(k / el.get("duree", 1.2))); tr = el.get("trajet"); e = 0.16 if tr else 0.035; pa = skia.Path(); n = 0 if tr else int(L + 1e-6) + 1
        for x0, d0, x1, d1 in [(x - e, d, x + e, d + L)] + [(x - 0.2, d + i - e, x + max(0.2, 0 if i else el.get("zero", 0)), d + i + e) for i in range(n)]:
            pa.addPoly([skia.Point(*p(*q)) for q in ((x0, d0), (x1, d0), (x1, d1), (x0, d1))], True)
        for coul, flou, al in ((skia.ColorBLACK, 7, 0.45), (skia.Color(26, 115, 232) if tr else self.C["accent"], 0, 1)):
            q = skia.Paint(AntiAlias=True, Color=coul); q.setAlphaf(a * al)
            if flou: q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, flou))
            c.drawPath(pa, q)
        for i in range(1, n):
            bout = i == el["longueur"]; u = 1 if bout else clamp((L - i) * 5 + 0.2); m = p(x - (0.85 if bout else 0.36), d + i); t = 84 if bout else min(88, max(38, 0.24 * math.dist(p(x, d + i), p(x + 1, d + i)))); f = skia.Font(_typo("TeXGyreHeros-Bold.otf"), t); s = f"{i} m" if bout else str(i)
            for coul, flou in ((skia.ColorBLACK, 6), (self.C["accent"] if bout else skia.ColorWHITE, 0)):
                q = skia.Paint(AntiAlias=True, Color=coul); q.setAlphaf(a * u)
                if flou: q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, flou))
                c.drawString(s, m[0] - f.measureText(s), m[1] + t * 0.35, f, q)

    def el_position_sol(self, c, sc, el, k, a, cam):
        """L'épingle bleue d'un téléphone, debout sur le sol, dans son cercle d'incertitude : « sol » (au_sol), « de » [x, d], « vers » [x, d] en « duree » s à partir de « depart », « halo » (rayon, m),
        « tremble » (m : elle change d'avis toutes les 0,55 s), « texte » au-dessus."""
        p = self.au_sol(el["sol"]); u = ease_in_out(clamp((self._t - self.instant(sc, el.get("depart", el.get("debut")), 0.0)) / el.get("duree", 1.2))); (x, d), (x1, d1) = el["de"], el.get("vers", el["de"]); x, d = lerp(x, x1, clamp(u * 4)), lerp(d, d1, u)          # elle se range d'abord sur la règle
        if el.get("tremble"):
            pas = k / 0.55; i = int(pas); r = lambda n: random.Random(f"{el['tremble']}-{n}"); j = lambda n: ((g := r(n)).uniform(-1, 1), g.uniform(-1, 1)) if n else (0, 0); v = ease_in_out(clamp((pas - i) / 0.45)); (x2, d2), (x3, d3) = j(i), j(i + 1)
            x, d = x + el["tremble"] * lerp(x2, x3, v), d + el["tremble"] * lerp(d2, d3, v)
        h = el.get("halo", 0.7) * (1 + 0.06 * math.sin(k * 5)) * ease_out(clamp(k / 0.3)); pa = skia.Path(); pa.addPoly([skia.Point(*p(x + h * math.cos(i * math.pi / 24), d + h * math.sin(i * math.pi / 24))) for i in range(48)], True); bleu = skia.Color(26, 115, 232)
        q = skia.Paint(AntiAlias=True, Color=bleu); q.setAlphaf(a * 0.42); c.drawPath(pa, q); q = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE, Style=skia.Paint.kStroke_Style, StrokeWidth=5); q.setAlphaf(a * 0.85); c.drawPath(pa, q)
        X, Y = p(x, d); s = min(150, max(62, 0.34 * math.dist(p(x, d), p(x + 1, d)))) * overshoot(clamp(k / 0.35)); e = skia.Path(); e.moveTo(X, Y); e.cubicTo(X - 0.25 * s, Y - 0.6 * s, X - 0.62 * s, Y - 0.85 * s, X - 0.62 * s, Y - 1.28 * s)
        e.arcTo(skia.Rect.MakeXYWH(X - 0.62 * s, Y - 1.9 * s, 1.24 * s, 1.24 * s), 180, 180, False); e.cubicTo(X + 0.62 * s, Y - 0.85 * s, X + 0.25 * s, Y - 0.6 * s, X, Y); e.close()
        q = skia.Paint(AntiAlias=True, Color=bleu, ImageFilter=skia.ImageFilters.DropShadow(0, 6, 9, 9, skia.Color(0, 0, 0, 130))); q.setAlphaf(a); c.drawPath(e, q); q = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE); q.setAlphaf(a); c.drawCircle(X, Y - 1.28 * s, 0.27 * s, q)
        if el.get("texte"): self.el_etiquette(c, sc, {"texte": el["texte"], "style": "clair", "x": X + el.get("decalage", 0), "y": Y - 1.9 * s - 62, "taille": 42}, k - 0.2, a, cam)

    def el_source(self, c, sc, el, k, a, cam):
        """La source, en petit : « texte », « y »."""
        self.ecrire_serre(c, el["texte"], "Inter-SemiBold.otf", el.get("taille", 34), el.get("y", 1010), a * clamp(k / 0.2), serre=0)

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
