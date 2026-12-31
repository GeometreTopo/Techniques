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
from dessins import police, POLICES, dessine_icone, dessine_personne, dessine_curseur, dessine_plan, rogne
from ville import Projection, dessine_ville, enseigne
from interfaces import Interfaces
from chantier import ChantierElements
from reel import Reel
from geant import Geant
from fige import Fige
from carnet import Carnet
from sons import synth_musique, piste_bruitages

W, H = 1080, 1920
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)

from outils import *          # clamp, ease_*, overshoot, lerp, couleur, segments, dessine_texte, boite, image…
from outils import _img

MONDE_TYPES = ("trace", "cloture", "surbrillance", "emprise", "fil", "panneau")

# ------------------------------------------------------------------ moteur
class Video(Interfaces, ChantierElements, Reel, Geant, Fige, Carnet):
    def __init__(self, dossier, brouillon=False):
        self.dossier = os.path.abspath(dossier); self.brouillon = brouillon
        self.sb = json.load(open(os.path.join(self.dossier, "storyboard.json"), encoding="utf-8"))
        mq = os.path.join(self.dossier, self.sb.get("marque", "../../marque/marque.json"))
        self.dossier_marque = os.path.dirname(os.path.abspath(mq))
        self.marque = json.load(open(mq, encoding="utf-8"))
        self.pal = dict(self.marque["palette"]); self.pal.update(self.sb.get("palette", {}))
        self.C = {k: couleur(v) for k, v in self.pal.items()}
        self.fps = 15 if brouillon else self.sb.get("fps", 30)
        self.echelle = 0.5 if brouillon else 1.0
        self.taille = None                  # --taille : taille cible en Mo (tranches sans perte, puis H.264 en deux passes)
        self.son_kbps = 192                 # débit AAC ; --taille le baisse à 128 kbit/s quand l'image manque de débit
        mopt = dict(self.sb.get("monde", {}))
        self.style = mopt.get("style", "plan")
        self.miniature = mopt.get("miniature", False)
        dr = mopt.get("drone")                       # présentation filmée par drone : dérive, viseur (docs/STORYBOARD.md)
        self.drone = (dict(dr) if isinstance(dr, dict) else {}) if dr else None
        self.monde = Monde(self.pal, self.sb.get("graine", 7), mopt)
        self.d3 = None
        if self.style == "drone3d":                  # vue drone 3D (moteur/drone3d.py) : décor et rendu OpenGL
            from drone3d import Drone3D
            o3 = dict(self.drone or {}); o3.update({k: mopt[k] for k in ("site", "soleil") if k in mopt})
            self.d3 = Drone3D(o3, self.sb.get("graine", 7), W * self.echelle, H * self.echelle)
        self.iso_defaut = 1.0 if self.style == "iso" else 0.0
        self.logo_badge = os.path.join(self.dossier_marque, self.marque["logo_badge"])
        self.logo_tr = os.path.join(self.dossier_marque, self.marque["logo_transparent"])
        self.chrono()
        if self.d3 is not None: self.preparer_drone3d()
        self.sons = self.planifier_sons() if hasattr(self, "planifier_sons") else []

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
        """Résout un instant : nombre (s depuis début de scène) ou '@mot', '@mot+0.3', '@mot#2' (deuxième fois que le mot est dit)."""
        if spec is None: return defaut
        if isinstance(spec, (int, float)): return float(spec)
        m = re.match(r"@(.+?)(?:#(\d+))?([+\-]\d[\d.]*)?$", str(spec).strip())      # « @dites-le-0.15 » : le trait d'union appartient au mot
        if not m: return defaut
        cible, rang, dec = normalise(m.group(1)), int(m.group(2) or 1), float(m.group(3) or 0)
        for mot, d, _ in sc["_mots"]:              # le mot exact d'abord : « @ça » ne doit pas tomber sur « cadastre »
            if normalise(mot) == cible:
                rang -= 1
                if rang == 0: return d + dec
        for mot, d, _ in sc["_mots"]:
            if normalise(mot).startswith(cible): return d + dec
        print(f"  ! déclencheur introuvable : {spec}", file=sys.stderr); return defaut

    # -------- caméra
    def cam_cible(self, cam):
        """Cadrage visé : (x, y, zoom, iso, lacet, h, ex, ey).
        cam : {"vue": "ensemble"} | {"lieu": …} | {"parcelle": […]} | {"chantier": [u, v]} | {"x", "y"}
        + "zoom", "iso" (0 plan, 1 isométrique), "lacet" (rotation en degrés), "dx"/"dy" (décalage monde),
        "ecran": [dx, dy] (décalage en pixels : la cible apparaît en (540 − dx, 806 − dy)).
        "chantier": [u, v] vise le point du terrain à sa hauteur réelle ; la caméra tourne autour de lui (orbite)."""
        if self.d3 is not None and "cles" in (cam or {}): return self.camera_cles({"camera": cam, "_mots": []}, 0.0)
        if self.d3 is not None: return self.cadrage3d(cam) + ((cam or {}).get("cap", -120.0),)
        cam = cam or {"vue": "ensemble"}
        iso = cam.get("iso", self.iso_defaut); lacet = cam.get("lacet", 0.0)
        if "chantier" in cam:
            ch = self.monde.chantier; u, v = cam["chantier"][:2]; x, y = ch.w(u, v)
            h = cam.get("hauteur", ch.hb(u, v) * cam.get("relief", 1.0)); ex, ey = cam.get("ecran", (0, 0))
            return (x + cam.get("dx", 0), y + cam.get("dy", 0), cam.get("zoom", 1.4), iso, lacet, h, ex, ey)
        if cam.get("vue") == "ensemble":
            x, y, z = LARGEUR / 2, HAUTEUR / 2, cam.get("zoom", 0.24 if iso < 0.5 else 0.19)
        else:
            if "lieu" in cam: x, y = self.monde.lieu(cam["lieu"])["centre"]
            elif "parcelle" in cam: x, y = centre(self.monde.parcelle(cam["parcelle"]))
            else: x, y = cam.get("x", LARGEUR / 2), cam.get("y", HAUTEUR / 2)
            x, y, z = x + cam.get("dx", 0), y + cam.get("dy", 0), cam.get("zoom", 1.6 if iso < 0.5 else 1.2)
        if "ecran" in cam:
            dx, dy = cam["ecran"]; x, y = Projection(x, y, z, iso, lacet).inverse(W / 2 + dx, H * 0.42 + dy)
        return (x, y, z, iso, lacet, 0.0, 0.0, 0.0)

    # -------- caméra du drone 3D
    def preparer_drone3d(self):
        """Orbite globale (le drone fait le tour du chantier : 360° par défaut, vitesse lissée entre les scènes) et
        départ des engins calé sur la fin du terrassement."""
        dr = self.drone or {}; n = len(self.scenes)
        imposes = {i: sc.get("camera", {}).get("orbite") for i, sc in enumerate(self.scenes)
                   if sc.get("camera", {}).get("orbite") is not None}
        reste = 360.0 * dr.get("tours", 1.0) - sum(imposes.values())
        dlibre = sum(sc["_duree"] for i, sc in enumerate(self.scenes) if i not in imposes) or 1.0
        pas = 0.01; ts = np.arange(0, self.total + pas, pas); om = np.zeros_like(ts)
        for i, sc in enumerate(self.scenes):
            w = imposes[i] / sc["_duree"] if i in imposes else reste / dlibre
            om[(ts >= sc["_debut"]) & (ts < sc["_debut"] + sc["_duree"] + (pas if i == n - 1 else 0))] = w
        noyau = np.exp(-0.5 * (np.arange(-120, 121) * pas / 0.35) ** 2); noyau /= noyau.sum()
        oml = np.convolve(np.pad(om, 120, mode="edge"), noyau, mode="valid")
        cum = np.concatenate([[0.0], np.cumsum((oml[1:] + oml[:-1]) / 2 * pas)])
        cum *= (sum(imposes.values()) + reste) / (cum[-1] or 1.0)
        self._orb_t, self._orb_cap = ts, dr.get("cap_depart", -134.0) + cum
        site = self.d3.site
        for sc in self.scenes:
            sp = sc.get("chantier", {}).get("terrassement")
            if isinstance(sp, dict) and sp.get("a", 1) >= 1:
                tf = sc["_debut"] + self.instant(sc, sp.get("debut"), 0.0) + sp.get("duree", 0.9)
                site.t_camion, site.t_pelle, site.t_compacteur = tf + 0.6, tf + 2.0, tf + 3.2

    def cap_orbite(self, T):
        return float(np.interp(T, self._orb_t, self._orb_cap))

    def cadrage3d(self, spec, sc=None, t=None):
        """(x, y, z, distance, zoom, ex, ey, altitude) : cible du regard, distance horizontale du drone, zoom, décalage
        écran, altitude du drone au-dessus de la plateforme ("altitude" de la scène, sinon celle de "drone").
        "zoom_vers": {"zoom", "distance", "altitude", "debut", "duree"} les fait varier pendant la scène."""
        spec = spec or {}; x, y, z = self.d3.site.ancre(spec.get("cible", "centre"))
        d, zm = spec.get("distance", 40.0), spec.get("zoom", 1.0); ex, ey = spec.get("ecran", (0, -60))
        alt = spec.get("altitude", (self.drone or {}).get("altitude", 30.0))
        zv = spec.get("zoom_vers")
        if zv and sc is not None:
            k = ease_in_out((t - self.instant(sc, zv.get("debut"), 0.0)) / zv.get("duree", 1.5))
            zm = math.exp(lerp(math.log(zm), math.log(zv.get("zoom", zm)), k)); d = lerp(d, zv.get("distance", d), k)
            ex, ey = lerp(ex, zv.get("ecran", (ex, ey))[0], k), lerp(ey, zv.get("ecran", (ex, ey))[1], k)
            alt = lerp(alt, zv.get("altitude", alt), k)
        return (x, y, z, d, zm, ex, ey, alt)

    def camera3d(self, idx, t):
        """Cadrage du drone à l'instant t : voyage depuis le cadrage de fin de la scène précédente (ou "depart"),
        cap donné par l'orbite globale. Renvoie (x, y, z, distance, zoom, ex, ey, altitude, cap)."""
        sc = self.scenes[idx]; spec = sc.get("camera", {})
        if "cles" in spec: return self.camera_cles(sc, t)
        cap = self.cap_orbite(sc["_debut"] + t)
        c1 = self.cadrage3d(spec, sc, t)
        k = ease_in_out(t / sc.get("voyage", spec.get("voyage", 1.2)))
        if k >= 1: return c1 + (cap,)
        if "depart" in spec: c0 = self.cadrage3d(spec["depart"])
        elif idx > 0: c0 = self.camera3d(idx - 1, self.scenes[idx - 1]["_duree"])[:8]
        else: return c1 + (cap,)
        out = [lerp(a, b, k) for a, b in zip(c0, c1)]
        out[4] = math.exp(lerp(math.log(c0[4]), math.log(c1[4]), k))
        return tuple(out) + (cap,)

    def camera(self, idx, t):
        """Cadrage à l'instant t : voyage depuis la fin de la scène précédente, puis poussée lente ("poussee", 0.035 par
        défaut ; négative = le drone recule ou monte) et orbite ("orbite" : degrés de lacet gagnés sur la scène)."""
        if self.d3 is not None: return self.camera3d(idx, t)
        sc = self.scenes[idx]; spec = sc.get("camera", {"vue": "ensemble"}); kt = clamp(t / sc["_duree"])
        x1, y1, z1, i1, l1, h1, ex1, ey1 = self.cam_cible(spec)
        z1 *= 1 + spec.get("poussee", 0.035) * kt; l1 += spec.get("orbite", 0.0) * kt
        cible = (x1, y1, z1, i1, l1, h1, ex1, ey1)
        if "depart" in spec:
            x0, y0, z0, i0, l0, h0, ex0, ey0 = self.cam_cible(spec["depart"])
        else:
            prev = next((self.scenes[j] for j in range(idx - 1, -1, -1) if self.fond(self.scenes[j]) == "monde"), None)
            if prev is None: return cible
            ps = prev.get("camera", {"vue": "ensemble"})
            x0, y0, z0, i0, l0, h0, ex0, ey0 = self.cam_cible(ps)
            z0 *= 1 + ps.get("poussee", 0.035); l0 += ps.get("orbite", 0.0)
        dvoy = sc.get("voyage", spec.get("voyage", 1.1)); k = ease_in_out(t / dvoy)
        if k >= 1: return cible
        dist = math.hypot(x1 - x0, y1 - y0)
        zmid = min(z0, z1, 1080 / max(dist * 1.4, 1)) if dist > 500 else min(z0, z1)
        lz0, lz1, lzm = math.log(z0), math.log(z1), math.log(zmid)
        if zmid >= min(z0, z1) - 1e-6: z = math.exp(lerp(lz0, lz1, k))
        else: z = math.exp(lerp(lz0, lzm, k * 2)) if k < .5 else math.exp(lerp(lzm, lz1, k * 2 - 1))
        return (lerp(x0, x1, k), lerp(y0, y1, k), z, lerp(i0, i1, k), lerp(l0, l1, k), lerp(h0, h1, k),
                lerp(ex0, ex1, k), lerp(ey0, ey1, k))

    def projection(self, cam, T=0.0):
        """Projection d'un cadrage : le point visé (à sa hauteur h) apparaît en (540 − ex, 806 − ey) et reste le centre
        de rotation. En mode drone, légère dérive de vol stationnaire (quelques pixels, lente)."""
        if self.d3 is not None:              # drone 3D : vol stationnaire (quelques pixels, lent) et léger tangage d'altitude
            x, y, z, dist, zm, ex, ey, alt, cap = cam; d = (self.drone or {}).get("derive", 3)
            br = (d * (math.sin(T * 1.37 + 0.4) + 0.5 * math.sin(T * 2.91 + 1.7)),
                  d * 0.8 * (math.sin(T * 1.11 + 2.1) + 0.5 * math.sin(T * 2.43 + 0.3)), 0.12 * math.sin(T * 0.9 + 1.1))
            return self.d3.camera((x, y, z), cap, dist, zm, (ex, ey), br, altitude=alt)
        x, y, z, iso, lacet, h, ex, ey = cam
        d = self.drone.get("derive", 4) if self.drone is not None else 0
        if d:
            ex += d * (math.sin(T * 1.37 + 0.4) + 0.5 * math.sin(T * 2.91 + 1.7))
            ey += d * 0.8 * (math.sin(T * 1.11 + 2.1) + 0.5 * math.sin(T * 2.43 + 0.3))
        if not (h or ex or ey): return Projection(x, y, z, iso, lacet)
        P0 = Projection(x, y, z, iso, lacet); X, Y = P0.p(x, y, h)
        return Projection(*P0.inverse(X + ex, Y + ey), z, iso, lacet)

    def fond(self, sc): return sc.get("fond", "monde")

    # -------- rendu d'une scène à l'instant t
    def image_scene(self, idx, t, sans_sous_titres=False, sc=None):
        sc = sc or self.scenes[idx]; s = self.echelle
        surf = skia.Surface(int(W * s), int(H * s)); c = surf.getCanvas(); c.scale(s, s)
        cam = self.camera(idx, t) if idx is not None else self.cam_cible(sc.get("camera"))
        T = (sc["_debut"] + t) if idx is not None else sc.get("instant", 5.0); P = self.projection(cam, T)
        self._P, self._T, self._t, self._idx = P, T, t, idx
        f = self.fond(sc); geant = self.est_geant(sc); c.save()
        if geant: self.cadre_geant(c, sc, t)
        if f == "monde":
            self.dessine_monde(c, sc, t, P, T)
            flou = self.rampe(idx, sc, t, "flou")
            if flou > 0.3: self.flouter(c, surf, 0, H, flou, degrade=False)
            elif self.miniature and self.style == "iso":
                self.flouter(c, surf, 0, H * 0.24, 7, degrade="haut"); self.flouter(c, surf, H * 0.72, H, 7, degrade="bas")
        elif f == "video":                  # images réelles : plans vidéo et photos (moteur/reel.py)
            self.dessine_plans(c, sc, t)
            flou = self.rampe(idx, sc, t, "flou")
            if flou > 0.3: self.flouter(c, surf, 0, H, flou, degrade=False)
        elif f == "image":
            c.drawColor(self.C["fond"])
            dessine_image(c, self.chemin_projet(sc["image"]), (0, 0, W, H), k=t / sc["_duree"],
                          kb=sc.get("kenburns", "in"), amp=sc.get("ampleur", 0.08))
        elif geant: self.fond_geant(c, sc, t)
        else:
            self.fond_abstrait(c, f, t)
        voile = self.rampe(idx, sc, t, "voile")
        if voile > 0.01: c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=couleur(self.pal["fond"], 255 * voile)))
        if sc.get("teinte"):
            kt = ease_out(t / 0.35) if idx is not None else 1
            c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=couleur(self.pal[sc["teinte"]], 255 * 0.17 * kt)))
        hb, ab, ah = (0.74, 165, 105) if (self.d3 is not None and f == "monde") else (0.74, 175, 125) if f == "video" else (0.68, 230, 150)
        fd = sc.get("degrades", self.sb.get("degrades", 1.0))     # 0 : aucun assombrissement en haut et en bas (décor clair)
        if fd > 0:
            sh = skia.GradientShader.MakeLinear([(0, H * hb), (0, H)], [couleur(self.pal["fond"], 0), couleur(self.pal["fond"], ab * fd)])
            c.drawRect(skia.Rect.MakeXYWH(0, H * hb, W, H * (1 - hb)), skia.Paint(Shader=sh))
            sh2 = skia.GradientShader.MakeLinear([(0, 0), (0, 300)], [couleur(self.pal["fond"], ah * fd), couleur(self.pal["fond"], 0)])
            c.drawRect(skia.Rect.MakeXYWH(0, 0, W, 300), skia.Paint(Shader=sh2))
        if self.drone is not None and f == "monde" and self.drone.get("viseur", True) and not sc.get("sans_viseur"):
            self.viseur(c, T, idx)
        # éléments d'interface
        sortie = 1 - ease_in_out((t - (sc["_duree"] - 0.3)) / 0.3) if idx is not None and idx + 1 < len(self.scenes) and not geant else 1.0
        for i, el in enumerate(sc.get("elements", [])):
            if el.get("type") in MONDE_TYPES: continue
            t0 = self.instant(sc, el.get("debut"), 0.2 + 0.25 * i)
            t1 = self.instant(sc, el.get("fin"), 1e9)
            if t < t0 or t > t1 + (0 if geant or el["type"] in ("mot", "ligne", "bandeau") else 0.25): continue
            k = t - t0; a = (1.0 if el.get("reste") else sortie) * (1 - ease_in_out((t - t1) / 0.25) if t > t1 else 1)
            c.save(); getattr(self, "el_" + el["type"])(c, sc, el, k, a, P); c.restore()
        c.restore()
        if not sc.get("sans_habillage"): self.habillage(c, P, f == "monde", sc, t, idx)
        if not sans_sous_titres and self.sb.get("sous_titres", True): (self.mots_centre if self.sb.get("sous_titres") == "mots" else self.sous_titres)(c, sc, t)
        return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)

    def viseur(self, c, T, idx):
        """Viseur de drone : coins de cadrage, REC qui clignote et minuteur (le temps réel de la vidéo)."""
        x0, y0, x1, y1, L = 40, 214, W - 40, 1318, 66
        ombre = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=9, StrokeCap=skia.Paint.kRound_Cap,
                           StrokeJoin=skia.Paint.kRound_Join, Color=skia.Color(8, 16, 48, 90))
        trait = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5, StrokeCap=skia.Paint.kRound_Cap,
                           StrokeJoin=skia.Paint.kRound_Join, Color=skia.Color(255, 255, 255, 215))
        for x, y, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1)):
            pa = skia.Path(); pa.moveTo(x, y + sy * L); pa.lineTo(x, y); pa.lineTo(x + sx * L, y)
            c.drawPath(pa, ombre); c.drawPath(pa, trait)
        f, fm = police(32, "ExtraBold"), police(32, "Bold")
        chrono = "" if idx is None else f"{int(T) // 60:02d}:{int(T) % 60:02d}"
        lw = 112 + (fm.measureText(chrono) + 22 if chrono else 0)
        if self.d3 is not None and hasattr(self._P, "hauteur"):     # télémétrie du drone : hauteur et zoom
            tele = f"H {self._P.hauteur:.0f} m   ×{self._P.zoom:.1f}".replace(".", ",")
            ft = police(28, "Bold"); xt = 40 + lw + 14; wt = ft.measureText(tele) + 44
            boite(c, (xt, 78, wt, 62), couleur(self.pal["fond"], 165), rayon=31, ombre=False)
            c.drawString(tele, xt + 22, 119, ft, skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, 230)))
        boite(c, (40, 78, lw, 62), couleur(self.pal["fond"], 165), rayon=31, ombre=False)
        if idx is None or (T % 1.0) < 0.62:
            c.drawCircle(72, 109, 11, skia.Paint(AntiAlias=True, Color=skia.Color(255, 59, 48)))
        c.drawString("REC", 92, 121, f, skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255)))
        if chrono: c.drawString(chrono, 172, 121, fm, skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, 220)))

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
    def couche_monde(self, c, sc, t, P, dessus=False):
        """Éléments au sol (coordonnées monde). dessus=True : seulement ceux qui passent au-dessus des bâtiments (fil)."""
        z = P.z
        for i, el in enumerate(sc.get("elements", [])):
            ty = el.get("type")
            if ty not in MONDE_TYPES or ty == "panneau": continue
            t0 = self.instant(sc, el.get("debut"), 0.3); k = t - t0
            if k < 0: continue
            if (ty == "fil") != dessus and self.style == "iso": continue
            if ty == "fil":
                self.fil(c, el, k, z); continue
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

    def fil(self, c, el, k, z):
        """Fil rouge au sol entre deux lieux (idée n°3) : tracé en pointillés qui avance, flèche à l'arrivée."""
        (ax, ay), (bx, by) = self.point_monde(el["de"]), self.point_monde(el["a"])
        mx, my = (ax + bx) / 2, (ay + by) / 2; dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy) or 1
        cx, cy = mx - dy / L * L * el.get("courbure", 0.18), my + dx / L * L * el.get("courbure", 0.18)
        kk = ease_in_out(k / el.get("duree", 1.3)); pts = []
        for i in range(61):
            u = i / 60 * kk; pts.append(((1 - u) ** 2 * ax + 2 * (1 - u) * u * cx + u * u * bx, (1 - u) ** 2 * ay + 2 * (1 - u) * u * cy + u * u * by))
        coul = self.C[el.get("couleur", "rouge")]; lw = 10 / max(z, .15) * 1.3
        c.drawPath(chemin(pts, False), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=lw * 2.4,
                   StrokeCap=skia.Paint.kRound_Cap, Color=skia.ColorSetA(coul, 70), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, lw)))
        c.drawPath(chemin(pts, False), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=lw, StrokeCap=skia.Paint.kRound_Cap,
                   Color=coul, PathEffect=skia.DashPathEffect.Make([lw * 3, lw * 1.8], -k * lw * 12)))
        if kk >= 1:
            (x1, y1), (x2, y2) = pts[-4], pts[-1]; ang = math.atan2(y2 - y1, x2 - x1); r = lw * 3.2
            tri = chemin([(x2 + math.cos(ang) * r, y2 + math.sin(ang) * r), (x2 + math.cos(ang + 2.4) * r, y2 + math.sin(ang + 2.4) * r),
                          (x2 + math.cos(ang - 2.4) * r, y2 + math.sin(ang - 2.4) * r)])
            c.drawPath(tri, skia.Paint(AntiAlias=True, Color=coul))

    # -------- éléments d'interface (coordonnées écran)
    def position(self, el, P, defaut=(W / 2, 600)):
        """Position écran d'un élément : x/y, accroché à une parcelle / un lieu de la ville, ou à un point de l'image du plan
        en cours ("point": [u, v] en fractions de l'image, fond "video") ; "decalage" : [dx, dy]."""
        if "point" in el:
            x, y = self.vers_ecran_norm(*el["point"]); dx, dy = el.get("decalage", [0, 0]); return x + dx, y + dy
        if "parcelle" in el or "lieu" in el:
            if "lieu" in el:
                L = self.monde.lieu(el["lieu"]); x, y = L["centre"]; h = el.get("hauteur", L["h"] + 40)
            else:
                x, y = centre(self.monde.parcelle(el["parcelle"])); h = el.get("hauteur", 0)
            sx, sy = P.p(x, y, h)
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
        """Titre en cartouche ; "surligne": true -> les *mots clés* reçoivent un coup de surligneur jaune (effet n°1169)."""
        taille = el.get("taille", 76); fond, texte, acc = self.styles(el.get("style", "sombre"))
        maxw = el.get("largeur", 860)
        x, y = self.position(el, cam, (W / 2, 420)); lw, lh, n = mesure_texte(el["texte"], taille, maxw=maxw)
        c.save(); a *= self.anim_entree(c, el, k, x, y)
        pad = 42; rect = (x - lw / 2 - pad, y - lh / 2 - pad * .8, lw + 2 * pad, lh + pad * 1.4)
        pt = skia.Paint(); pt.setAlphaf(a); c.saveLayer(None, pt)
        boite(c, rect, fond, rayon=34)
        if not el.get("surligne"):
            dessine_texte(c, el["texte"], x, y - lh / 2 + taille * 0.86, taille, texte, acc, maxw=maxw, ombre=False)
        else:
            f = police(taille); lignes = mise_en_lignes(segments(el["texte"]), f, maxw); esp = f.measureText(" "); ia = 0
            for li, ligne in enumerate(lignes):
                lw2 = sum(w for _, _, w in ligne) + esp * (len(ligne) - 1)
                px = x - lw2 / 2; py = y - lh / 2 + taille * 0.86 + li * taille * 1.15
                for mot, ac, w in ligne:
                    if ac:
                        kk = ease_out((k - el.get("delai_surligne", 0.3) - 0.12 * ia) / 0.35); ia += 1
                        if kk > 0:
                            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(px - 10, py - taille * 0.98, (w + 20) * kk, taille * 1.2), 10, 10),
                                        skia.Paint(AntiAlias=True, Color=self.C["accent"]))
                        col = self.C["fond"] if kk > 0.5 else acc
                    else:
                        col = texte
                    c.drawString(mot, px, py, f, skia.Paint(AntiAlias=True, Color=col)); px += w + esp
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
        if el.get("fond"):                  # fond clair derrière le tampon (lisible sur une image réelle)
            c.drawRRect(skia.RRect.MakeRectXY(r, 18, 18), skia.Paint(AntiAlias=True, Color=couleur(self.pal.get(el["fond"], el["fond"]), 232)))
        c.drawRRect(skia.RRect.MakeRectXY(r, 18, 18), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=12, Color=coul))
        dessine_texte(c, el["texte"], 0, -lh / 2 + taille * 0.86, taille, coul, coul, ombre=False)
        c.restore(); c.restore()

    def el_liste(self, c, sc, el, k, a, cam):
        """Liste en pastilles : coche verte (ok), croix rouge (non) ou icône de la bibliothèque ; "barre": true raye le texte."""
        y = el.get("y", 700); taille = el.get("taille", 50); t_sc = self._t
        for j, it in enumerate(el["items"]):
            t0 = self.instant(sc, it.get("debut"), self.instant(sc, el.get("debut"), 0.2) + 0.5 * j)
            kk = t_sc - t0
            if kk < 0: continue
            yy = y + j * (taille + 64); ic_nom = it.get("icone", "ok")
            c.save(); c.translate(-(1 - ease_out(kk / 0.45)) * 700, 0)
            pt = skia.Paint(); pt.setAlphaf(a * clamp(kk / 0.3)); c.saveLayer(None, pt)
            lw, lh, _ = mesure_texte(it["texte"], taille, "Bold", maxw=720)
            bx = 120; boite(c, (bx, yy - taille - 6, lw + 190, taille + 50), self.C["blanc"], rayon=(taille + 50) / 2)
            cx, cy = bx + 50, yy - taille / 2 + 18
            if ic_nom in ("ok", "non"):
                ok = ic_nom == "ok"
                c.drawCircle(cx, cy, 32, skia.Paint(AntiAlias=True, Color=self.C["vert"] if ok else self.C["rouge"]))
                p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=8, StrokeCap=skia.Paint.kRound_Cap, Color=self.C["blanc"])
                if ok: c.drawLine(cx - 14, cy, cx - 4, cy + 11, p); c.drawLine(cx - 4, cy + 11, cx + 15, cy - 12, p)
                else: c.drawLine(cx - 12, cy - 12, cx + 12, cy + 12, p); c.drawLine(cx + 12, cy - 12, cx - 12, cy + 12, p)
            else:
                c.drawCircle(cx, cy, 34, skia.Paint(AntiAlias=True, Color=self.C[it.get("couleur", "fond2")]))
                dessine_icone(c, ic_nom, cx, cy, 46, self.C["blanc"], k=clamp(kk / 0.5), coul_plein=self.C["accent"], epaisseur=9)
            f = police(taille, "Bold"); c.drawString(it["texte"], bx + 105, yy + 4, f, skia.Paint(AntiAlias=True, Color=self.C["fond"]))
            if el.get("barre"):
                kb = ease_in_out((kk - 0.45) / 0.35)
                if kb > 0:
                    c.drawLine(bx + 100, yy - taille * 0.3, bx + 100 + (f.measureText(it["texte"]) + 12) * kb, yy - taille * 0.34,
                               skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=7, StrokeCap=skia.Paint.kRound_Cap, Color=self.C["rouge"]))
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
        if el.get("fond"):                   # cartouche derrière le logo (lettres blanches) sur un décor clair
            lw, lh = im.width() * s, im.height() * s; pc = skia.Paint(); pc.setAlphaf(a * clamp(k / 0.4)); c.saveLayer(None, pc)
            boite(c, (x - lw / 2 - 18, y - lh / 2 + lh * 0.06, lw + 36, lh * 0.9), couleur(self.pal[el["fond"]], 235), rayon=40)
            c.restore()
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
        """Fiche document illustrée (aucune imitation de document officiel) : bandeau titre, lignes, sceau, numéro.
        "depuis": lieu ou parcelle -> la fiche sort du bâtiment ; "signature": true -> une signature se trace ; "sceau": couleur de la coche (false : aucune).
        "plan": "parcelle" | "part" | "lots" -> au lieu des lignes de texte, la parcelle dessinée comme sur un plan de géomètre."""
        x, y = self.position(el, cam, (W / 2, 820)); e = el.get("echelle", 1.0)
        kk = ease_out(k / 0.6)
        if el.get("depuis"):
            dep = el["depuis"]; px, py = self.point_monde(dep)
            hh = self.monde.lieu(dep)["h"] if isinstance(dep, str) else 0
            sx, sy = cam.p(px, py, hh)
            c.save(); c.translate(lerp(sx, x, kk), lerp(sy, y, kk)); c.rotate(lerp(0, el.get("angle", -3), kk)); c.scale(e * lerp(0.12, 1, kk), e * lerp(0.12, 1, kk))
        else:
            c.save(); c.translate(x, y + (1 - kk) * 500); c.rotate(lerp(8, el.get("angle", -3), kk)); c.scale(e, e)
        pt = skia.Paint(); pt.setAlphaf(a * clamp(k / 0.2)); c.saveLayer(None, pt)
        w, h = 620, 780
        boite(c, (-w / 2, -h / 2, w, h), self.C["blanc"], rayon=26)
        bande = self.C[el.get("couleur", "fond")]
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), 26, 26), True)
        c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, 190), skia.Paint(Color=bande)); c.restore()
        lw, lh, _ = mesure_texte(el["titre"], 50, maxw=w - 90)
        dessine_texte(c, el["titre"], 0, -h / 2 + 95 - lh / 2 + 50 * 0.86, 50, self.C["blanc"], self.C["accent"], maxw=w - 90, ombre=False)
        gris = skia.Paint(AntiAlias=True, Color=skia.Color(205, 212, 228))
        if el.get("plan"): dessine_plan(c, el["plan"], -w / 2 + 50, -h / 2 + 250, w - 100, h - 300, clamp((k - 0.2) / 0.6))
        for i, f in enumerate([] if el.get("plan") else [0.86, 0.7, 0.8, 0.55, 0.82, 0.64, 0.74]):
            kl = clamp((k - 0.35 - i * 0.05) / 0.25)
            if kl > 0:
                c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2 + 50, -h / 2 + 250 + i * 56, (w - 100) * f * kl, 20), 10, 10), gris)
        if el.get("icone"):
            dessine_icone(c, el["icone"], -w / 2 + 120, h / 2 - 120, 120, self.C["fond2"], k=clamp((k - 0.4) / 0.6), coul_plein=self.C["accent"])
        if el.get("signature"):
            ksg = clamp((k - 0.75) / 0.7)
            if ksg > 0:
                p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=6, StrokeCap=skia.Paint.kRound_Cap, Color=self.C["fond2"])
                rogne(p, ksg)
                sg = skia.Path(); sg.moveTo(-w / 2 + 60, h / 2 - 110)
                sg.cubicTo(-w / 2 + 90, h / 2 - 190, -w / 2 + 120, h / 2 - 40, -w / 2 + 150, h / 2 - 110)
                sg.cubicTo(-w / 2 + 175, h / 2 - 170, -w / 2 + 200, h / 2 - 60, -w / 2 + 240, h / 2 - 120)
                sg.cubicTo(-w / 2 + 255, h / 2 - 140, -w / 2 + 270, h / 2 - 100, -w / 2 + 300, h / 2 - 115)
                c.drawPath(sg, p)
        sx, sy = w / 2 - 120, h / 2 - 120; ks = overshoot((k - 0.55) / 0.4); sceau = el.get("sceau", not el.get("plan") and "vert")
        if ks > 0 and sceau:
            cs = self.C[sceau]
            c.drawCircle(sx, sy, 72 * ks, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=8, Color=cs))
            c.drawCircle(sx, sy, 54 * ks, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3, Color=cs))
            p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=10, StrokeCap=skia.Paint.kRound_Cap, Color=cs)
            c.drawLine(sx - 24 * ks, sy, sx - 6 * ks, sy + 20 * ks, p); c.drawLine(sx - 6 * ks, sy + 20 * ks, sx + 28 * ks, sy - 22 * ks, p)
        if el.get("numero"):
            kn = overshoot((k - 0.2) / 0.4)
            c.drawCircle(-w / 2 + 10, -h / 2 + 10, 66 * kn, skia.Paint(AntiAlias=True, Color=self.C["accent"]))
            if kn > 0.3:
                f = police(80 * kn); n = str(el["numero"])
                c.drawString(n, -w / 2 + 10 - f.measureText(n) / 2, -h / 2 + 10 + 29 * kn, f, skia.Paint(AntiAlias=True, Color=self.C["fond"]))
        c.restore(); c.restore()

    def el_dossier(self, c, sc, el, k, a, cam):
        """Chemise cartonnée qui se remplit : « quand on dit dossier, c'est un dossier qui regroupe plusieurs éléments » (le propriétaire, 31 décembre 2026).
        "items": [{"texte", "debut"}] : chaque pièce tombe dedans sur son mot et garde son nom visible (sans texte : une feuille quelconque). "titre" : sur le rabat, \\n accepté.
        "tampon": {"texte", "debut"} : qui l'a composé. x (centre), y (haut du rabat), "largeur", "hauteur" (rabat), "pas" (bande visible d'une pièce)."""
        x, y, w, h, pas = el.get("x", 540), el.get("y", 900), el.get("largeur", 760), el.get("hauteur", 230), el.get("pas", 82)
        items, taille, encre = el.get("items", []), el.get("taille", 54), self.C["fond"]; plein = lambda h_: skia.Paint(AntiAlias=True, Color=couleur(h_))
        c.save(); c.translate(x, y + (1 - ease_out(k / 0.5)) * 420)
        pt = skia.Paint(); pt.setAlphaf(a * clamp(k / 0.15)); c.saveLayer(None, pt)
        boite(c, (-w / 2, -44, w, h + 44), couleur("#B98238"), rayon=18)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -84, w * 0.34, 90), 18, 18), plein("#B98238"))
        for i, it in enumerate(items):
            ki = (self._t - self.instant(sc, it["debut"], 0)) / 0.38
            if ki <= 0: continue
            haut = -(len(items) - i) * pas - 8 - (1 - ease_out(ki)) * 380
            boite(c, (-w / 2 + 26, haut, w - 52, -haut + 60), self.C["blanc"], rayon=14, contour=couleur("#C9CFDD"))
            if it.get("texte"):
                ti = el.get("taille_items", 42); ti *= min(1, (w - 116) / police(ti, "Bold").measureText(it["texte"]))
                c.drawString(it["texte"], -w / 2 + 58, haut + pas * 0.5 + ti * 0.36, police(ti, "Bold"), skia.Paint(AntiAlias=True, Color=encre))
            else: c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2 + 58, haut + pas * 0.42, (w - 200) * (0.9, 0.7, 0.8, 0.6, 0.85)[i % 5], 16), 8, 8), plein("#CDD4E4"))
        boite(c, (-w / 2 - 8, 0, w + 16, h), couleur("#E3B263"), rayon=18)
        c.drawLine(-w / 2 + 14, 14, w / 2 - 14, 14, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3, Color=couleur("#F4D59B")))
        lh = mesure_texte(el["titre"], taille, maxw=w - 60)[1]
        dessine_texte(c, el["titre"], 0, h * (0.36 if el.get("tampon") else 0.5) - lh / 2 + taille * 0.86, taille, encre, encre, maxw=w - 60, ombre=False)
        c.restore(); c.restore()
        if el.get("tampon") and self._t >= (t0 := self.instant(sc, el["tampon"]["debut"], 0)):
            self.el_tampon(c, sc, {"texte": el["tampon"]["texte"], "x": min(x + w * 0.24, W - 262), "y": y + h - 8, "taille": 66, "couleur": "fond2", "fond": "blanc", "angle": -8}, self._t - t0, a, cam)

    def el_image(self, c, sc, el, k, a, cam):
        rect = el.get("rect", [90, 330, 900, 900]); t_sc = k + self.instant(sc, el.get("debut"), 0)
        c.save(); a *= self.anim_entree(c, el, k, rect[0] + rect[2] / 2, rect[1] + rect[3] / 2, "monte")
        if el.get("cadre", True): boite(c, (rect[0] - 14, rect[1] - 14, rect[2] + 28, rect[3] + 28), self.C["blanc"], rayon=40)
        dessine_image(c, self.chemin_projet(el["fichier"]), rect, k=t_sc / sc["_duree"], kb=el.get("kenburns", "in"),
                      amp=el.get("ampleur", 0.06), rayon=30, alpha=a)
        c.restore()

    # -------- habillage permanent : logo en haut à droite + mini-carte en haut à gauche
    def habillage(self, c, P, monde, sc=None, t=0.0, idx=None):
        """Habillage permanent : logo en haut à droite, mini-carte en haut à gauche, progression des étapes."""
        im = image(self.logo_badge)
        c.drawImageRect(im, skia.Rect.MakeXYWH(W - 50 - 116, 60, 116, 116), skia.SamplingOptions(skia.FilterMode.kLinear),
                        skia.Paint(AntiAlias=True))
        if monde and self.sb.get("monde", {}).get("minicarte", self.style not in ("iso", "drone3d")):
            mw, mh = 112, 150; x0, y0 = 50, 60; s = min(mw / LARGEUR, mh / HAUTEUR)
            boite(c, (x0 - 6, y0 - 6, mw + 12, mh + 12), self.C["blanc"], rayon=16)
            c.save(); c.clipRect(skia.Rect.MakeXYWH(x0, y0, mw, mh)); c.translate(x0, y0); c.scale(s, s)
            c.drawPicture(self.monde.picture)
            coins = [P.inverse(0, 0), P.inverse(W, 0), P.inverse(W, H), P.inverse(0, H)]
            c.drawPath(chemin(coins), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4 / s * 0.6,
                                                 Color=self.C["accent"]))
            c.restore()
        if sc is not None and sc.get("etape") is not None and self.sb.get("progression"):
            self.progression(c, sc, t, idx)

    def sous_titres(self, c, sc, t):
        """Sous-titres karaoké dans une bande lisible : mots dits en blanc, à venir atténués, mots-clés surlignés en jaune."""
        mots = sc["_mots"]
        if not mots or t < mots[0][1] - 0.1: return
        groupes, cur = [], []
        for i, (m, d, f) in enumerate(mots):
            cur.append(i)
            suiv = mots[i + 1][0] if i + 1 < len(mots) else ""
            if suiv and not any(ch.isalnum() for ch in suiv): continue      # « ? » ou « : » isolés restent avec leur phrase
            if len(cur) >= 7 or (m[-1:] in ",.;:!?" and len(cur) >= 3): groupes.append(cur); cur = []
        if cur: groupes.append(cur)
        g = next((g for g in groupes if mots[g[-1]][2] + 0.25 >= t), groupes[-1])
        taille = 56; f = police(taille, "ExtraBold"); esp = f.measureText(" "); maxw = 900
        lignes, ligne, larg = [], [], 0
        for i in g:
            w = f.measureText(mots[i][0])
            if ligne and larg + esp + w > maxw: lignes.append(ligne); ligne, larg = [], 0
            ligne.append((i, w)); larg += (esp if len(ligne) > 1 else 0) + w
        if ligne: lignes.append(ligne)
        y0 = self.sb.get("sous_titres_y", 1452); ih = taille * 1.24
        lmax = max(sum(w for _, w in l) + esp * (len(l) - 1) for l in lignes)
        boite(c, (W / 2 - lmax / 2 - 30, y0 - taille - 14, lmax + 60, ih * len(lignes) + 30), couleur(self.pal["fond"], 200),
              rayon=26, ombre=False)
        for li, l in enumerate(lignes):
            lw = sum(w for _, w in l) + esp * (len(l) - 1); x = W / 2 - lw / 2; y = y0 + li * ih
            for i, w in l:
                mot, d, fin = mots[i]; dit = t >= d; acc = sc["_accent"][i]
                if acc and dit:
                    kk = ease_out((t - d) / 0.18)
                    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 8, y - taille * 0.86, (w + 16) * kk, taille * 1.12), 10, 10),
                                skia.Paint(AntiAlias=True, Color=self.C["accent"]))
                coul = self.C["fond"] if (acc and dit) else self.C["blanc"]
                p = skia.Paint(AntiAlias=True, Color=coul); p.setAlphaf(1.0 if dit else 0.42)
                actif = d <= t <= fin + 0.05 and not acc
                if actif:
                    # pulsation plafonnée : un mot long ne doit pas déborder sur l'espace voisin
                    s = 1 + min(0.07, 0.5 * esp / max(w, 1)) * math.sin(clamp((t - d) / max(0.12, fin - d)) * math.pi)
                    c.save(); c.translate(x + w / 2, y - taille * 0.35); c.scale(s, s); c.translate(-(x + w / 2), -(y - taille * 0.35))
                    c.drawString(mot, x, y, f, p); c.restore()
                else:
                    c.drawString(mot, x, y, f, p)
                x += w + esp

    def rampe(self, idx, sc, t, cle, defaut=0.0):
        """Valeur d'un réglage de scène (flou, voile) qui glisse depuis celle de la scène précédente."""
        v1 = sc.get(cle, defaut)
        if idx is None or idx == 0: return v1
        prev = self.scenes[idx - 1]
        v0 = prev.get(cle, defaut) if self.fond(prev) == self.fond(sc) else v1
        return lerp(v0, v1, ease_in_out(t / 0.6))

    def flouter(self, c, surf, y0, y1, rayon, degrade=False):
        """Flou de profondeur (focus pull) sur une bande, éventuellement en dégradé (effet miniature, tilt-shift)."""
        s = self.echelle; img = surf.makeImageSnapshot()
        c.save(); c.resetMatrix()
        r = skia.Rect.MakeLTRB(0, y0 * s, W * s, y1 * s)
        c.saveLayer(r, None)
        c.drawImage(img, 0, 0, skia.SamplingOptions(), skia.Paint(ImageFilter=skia.ImageFilters.Blur(rayon * s, rayon * s)))
        if degrade:
            a, b = ((0, y0 * s), (0, y1 * s)) if degrade == "haut" else ((0, y1 * s), (0, y0 * s))
            g = skia.GradientShader.MakeLinear([a, b], [skia.Color(0, 0, 0, 255), skia.Color(0, 0, 0, 0)])
            c.drawRect(r, skia.Paint(Shader=g, BlendMode=skia.BlendMode.kDstIn))
        c.restore(); c.restore()

    def dessine_monde(self, c, sc, t, P, T):
        if self.d3 is not None:
            S, A = self.chantier_etat(self._idx, sc, t)
            if hasattr(self.d3.site, "etat"): self.d3.site.etat = self.etat_lettres(sc, t)
            img = self.d3.image(P, S, A, T)
            c.save(); c.resetMatrix(); c.drawImage(self.d3.skia_image(img), 0, 0); c.restore()
            self.laser3d(c, S, P, T); return
        if self.style == "iso":
            c.drawColor(couleur("#0E1E55"))
            c.save(); P.appliquer(c); c.drawPicture(self.monde.picture_sol); self.couche_monde(c, sc, t, P); c.restore()
            lieu = sc.get("camera", {}).get("lieu")
            extras = self.extras_monde(sc, t); xc = self.extra_chantier(sc, t, T)
            if xc: extras.append(xc)
            dessine_ville(c, self.monde, P, T, extras, lieux_avant=[lieu] if lieu else [],
                          enseignes=self.sb.get("monde", {}).get("enseignes", self.drone is None))
            if any(el.get("type") == "fil" for el in sc.get("elements", [])):
                c.save(); P.appliquer(c); self.couche_monde(c, sc, t, P, dessus=True); c.restore()
        else:
            c.drawColor(self.C["route"]); c.save(); P.appliquer(c)
            c.drawPicture(self.monde.picture); self.couche_monde(c, sc, t, P); c.restore()

    def laser3d(self, c, S, P, T):
        """Visée de la station totale vers le prisme du porte-jalon, pendant l'implantation."""
        site = self.d3.site; pr = getattr(site, "prisme", None)
        if pr is None or S["station"] < 0.999 or S["batiment"] > 0.01: return
        if S["implantation"] >= 0.999 and self._idx is not None: return
        a = P.p(site.station_xy[0], site.station_xy[1], site.hp + 1.69); b = P.p(pr[0], pr[1], site.hp + 2.05)
        if a is None or b is None: return
        pul = 0.75 + 0.25 * math.sin(T * 9.0)
        c.drawLine(*a, *b, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=9, StrokeCap=skia.Paint.kRound_Cap,
                                      Color=skia.Color(255, 59, 48, int(80 * pul)), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 5)))
        c.drawLine(*a, *b, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.4, StrokeCap=skia.Paint.kRound_Cap,
                                      Color=skia.Color(255, 120, 105, int(235 * pul))))
        c.drawCircle(*b, 7 + 3 * pul, skia.Paint(AntiAlias=True, Color=skia.Color(255, 90, 70, 90),
                                                 MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 4)))
        c.drawCircle(*b, 3.2, skia.Paint(AntiAlias=True, Color=skia.Color(255, 235, 230)))

    def progression(self, c, sc, t, idx):
        """Barre d'étapes en haut (format « 5 éléments », idées n°897/898) : étapes faites cochées, étape en cours en jaune.
        "libelles" (facultatif) : nom de chaque étape écrit à droite de sa pastille."""
        pr = self.sb["progression"]; n = pr.get("etapes", 5); e = sc["etape"]; lib = pr.get("libelles")
        prev = self.scenes[idx - 1].get("etape") if idx else None
        entree = ease_out(t / 0.5) if prev is None and idx is not None else 1.0
        y = 250 - (1 - entree) * 120; r = 27; fl = police(30, "ExtraBold")
        if lib:
            larg = [fl.measureText(l) for l in lib]; items = [2 * r + 14 + w for w in larg]
            gap = min(110, max(36, (760 - sum(items)) / max(1, n - 1))); x = W / 2 - (sum(items) + gap * (n - 1)) / 2; xs = []
            for it in items: xs.append(x + r); x += it + gap
            bx0, bx1 = xs[0] - r - 26, xs[-1] - r + items[-1] + 30
        else:
            x0, x1 = 205, 875; xs = [x0 + (x1 - x0) * i / (n - 1) for i in range(n)]; bx0, bx1 = x0 - 50, x1 + 50
        pt = skia.Paint(); pt.setAlphaf(entree); c.saveLayer(None, pt)
        boite(c, (bx0, y - 44, bx1 - bx0, 88), couleur(self.pal["fond"], 215), rayon=44, ombre=False,
              contour=couleur("#FFFFFF", 40))
        for i in range(n - 1):
            xa = xs[i] + r + (14 + larg[i] + 12 if lib else 0); xb = xs[i + 1] - r - (12 if lib else 0)
            if xb > xa + 4:
                c.drawLine(xa, y, xb, y, skia.Paint(AntiAlias=True, StrokeWidth=6, Style=skia.Paint.kStroke_Style,
                           Color=self.C["vert"] if i + 1 < e else couleur("#FFFFFF", 60)))
        for i in range(n):
            num = i + 1; x = xs[i]
            if num < e:
                kc = ease_out(t / 0.45) if (prev is not None and num == prev and num == e - 1) else 1.0
                c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Color=self.C["vert"]))
                p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=6, StrokeCap=skia.Paint.kRound_Cap,
                               StrokeJoin=skia.Paint.kRound_Join, Color=self.C["blanc"])
                rogne(p, kc)
                c.drawPath(chemin([(x - 11, y + 1), (x - 3, y + 9), (x + 12, y - 8)], False), p)
            elif num == e:
                kp = overshoot(t / 0.45); pul = 1 + 0.08 * math.sin(t * 5)
                c.drawCircle(x, y, r * 1.45 * pul * kp, skia.Paint(AntiAlias=True, Color=couleur(self.pal["accent"], 70)))
                c.drawCircle(x, y, r * 1.12 * kp, skia.Paint(AntiAlias=True, Color=self.C["accent"]))
                f = police(30); txt = str(num)
                c.drawString(txt, x - f.measureText(txt) / 2, y + 11, f, skia.Paint(AntiAlias=True, Color=self.C["fond"]))
            else:
                c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Color=couleur(self.pal["fond2"])))
                c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3, Color=couleur("#FFFFFF", 110)))
                f = police(28, "Bold"); txt = str(num)
                c.drawString(txt, x - f.measureText(txt) / 2, y + 10, f, skia.Paint(AntiAlias=True, Color=couleur("#FFFFFF", 170)))
            if lib:
                coul = self.C["accent"] if num == e else couleur("#FFFFFF", 235 if num < e else 150)
                c.drawString(lib[i], x + r + 14, y + 11, fl, skia.Paint(AntiAlias=True, Color=coul))
        c.restore()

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
    def encoder(self, a, b, chemin, etiquette=""):
        """Rend les images a..b-1 (30 i/s) et les encode en H.264 dans `chemin` (sans son)."""
        s = self.echelle
        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{int(W * s)}x{int(H * s)}",
               "-r", str(self.fps), "-i", "-", "-an", "-c:v", "libx264",
               *(["-qp", "0", "-preset", "ultrafast"] if self.taille else ["-preset", "medium", "-crf", "18"]),
               "-pix_fmt", "yuv420p", "-movflags", "+faststart", chemin]
        pr = subprocess.Popen(cmd, stdin=subprocess.PIPE); TR = 0.45
        couv = self.sb.get("couverture_en_ouverture", 0)       # miniature en ouverture (s), puis fondu de 0,25 s vers la scène 1
        img_couv = self.image_couverture() if couv and a < (couv + 0.25) * self.fps else None
        for fi in range(a, b):
            T = fi / self.fps
            if img_couv is not None and T < couv:
                pr.stdin.write(img_couv.tobytes()); continue
            idx = max(i for i, sc in enumerate(self.scenes) if sc["_debut"] <= T + 1e-9)
            sc = self.scenes[idx]; t = T - sc["_debut"]
            img = self.image_scene(idx, t)
            if idx + 1 < len(self.scenes) and sc["_duree"] - t < TR:
                nx = self.scenes[idx + 1]; tr = sc.get("transition", "auto")
                if tr == "auto": tr = "camera" if self.fond(sc) == "monde" and self.fond(nx) == "monde" else "fondu"
                if tr != "camera" and tr != "coupe":     # une scène vidéo suivante joue déjà pendant le fondu
                    t_nx = -(sc["_duree"] - t) if self.fond(nx) == "video" else 0.0
                    img = self.compose(img, self.image_scene(idx + 1, t_nx), tr, 1 - (sc["_duree"] - t) / TR)
            if img_couv is not None and T < couv + 0.25:
                img = self.compose(img_couv, img, "fondu", (T - couv) / 0.25)
            pr.stdin.write(img.tobytes())
            if (fi - a) % (self.fps * 5) == 0: print(f"  {etiquette}rendu {T:5.1f}/{self.total:.1f} s", flush=True)
        pr.stdin.close(); pr.wait()
        if pr.returncode: raise SystemExit(f"ffmpeg a échoué ({chemin})")

    def rendre(self, sortie, travailleurs=1):
        """Rendu complet. travailleurs > 1 : les images sont réparties en tranches rendues en parallèle, puis recollées."""
        os.makedirs(sortie, exist_ok=True)
        tmp = os.path.join(sortie, "_muet.mp4"); n = int(self.total * self.fps)
        travailleurs = max(1, min(travailleurs, n // (self.fps * 4)))
        if travailleurs == 1:
            self.encoder(0, n, tmp)
        else:
            quoi = lambda f: self.fond(next(sc for sc in reversed(self.scenes) if sc["_debut"] <= f / self.fps + 1e-9))
            cout = np.cumsum([8.0 if self.d3 is not None and quoi(f) == "monde" else 1.0 for f in range(n)])      # une image 3D coûte 8 images à plat
            bornes = [int(np.searchsorted(cout, cout[-1] * k / travailleurs)) for k in range(travailleurs)] + [n]
            parts = [os.path.join(sortie, f"_tranche{k}.mp4") for k in range(travailleurs)]
            env = dict(os.environ)
            if self.d3 is not None:
                from drone3d import fils_llvmpipe; env.setdefault("LP_NUM_THREADS", fils_llvmpipe(travailleurs))
            procs = [subprocess.Popen([sys.executable, os.path.abspath(__file__), self.dossier, "--tranche",
                                       f"{bornes[k]}:{bornes[k + 1]}", "--vers", parts[k]] + (["--brouillon"] if self.brouillon else [])
                                      + (["--taille", str(self.taille)] if self.taille else []),
                                      env=env)
                     for k in range(travailleurs)]
            if any(p.wait() for p in procs): raise SystemExit("une tranche de rendu a échoué")
            liste = os.path.join(sortie, "_tranches.txt")
            open(liste, "w").write("".join(f"file '{os.path.basename(q)}'\n" for q in parts))
            subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", liste, "-c", "copy", tmp])
            for q in parts + [liste]: os.remove(q)
        self.couverture(sortie)
        if self.taille: self.compresser(sortie, tmp)
        else: self.mixer(sortie, tmp)
        os.remove(tmp)
        instants = [sc["_debut"] + min(sc["_duree"] - 0.5, (sc["_mots"][-1][2] if sc["_mots"] else sc["_duree"] * 0.6) + 0.2)
                    for sc in self.scenes]
        planche(os.path.join(sortie, "video.mp4"), os.path.join(sortie, "planche-controle.jpg"), instants)
        rapport = {"video": os.path.join(sortie, "video.mp4"), "duree_s": round(self.total, 2),
                   "scenes": [{"n": i + 1, "debut": round(sc["_debut"], 2), "duree": round(sc["_duree"], 2),
                               "voix": bool(sc["_audio"]), "horodatage": sc["_horodatage"]} for i, sc in enumerate(self.scenes)]}
        if getattr(self, "compression", None): rapport["compression"] = self.compression
        json.dump(rapport, open(os.path.join(sortie, "rapport.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(json.dumps({k: rapport[k] for k in ("video", "duree_s")}, ensure_ascii=False))

    def compresser(self, sortie, sans_perte):
        """--taille : vidéo finale qui tient dans self.taille Mo (1 Mo = 1 000 000 octets, son compris), sans toucher à la définition
        ni à la cadence. Les tranches ont été encodées sans perte ; un seul encodage H.264 en deux passes (preset veryslow, réglage
        de reglage_compression) donne le débit aux plans qui en ont besoin (mouvement, détails) et l'économise sur les textes et les
        fonds unis. Les images de la miniature d'ouverture reçoivent 3 fois plus de débit : la première image, qui sert d'aperçu,
        reste nette. Taille très serrée (image sous 1,5 Mbit/s avec un son à 192 kbit/s) : le son passe à 128 kbit/s.
        La qualité obtenue est mesurée (SSIM par rapport aux images sans perte) et notée dans rapport.json."""
        cible = self.taille * 1e6; comp = os.path.join(sortie, "_compresse.mp4"); journal = os.path.join(sortie, "_passe")
        vig = self.vignette(sortie); vig = os.path.getsize(vig) if vig else 0
        image = lambda son: ((cible * 0.985 - vig) * 8 / self.total - son * 1e3) / 1e3   # kbit/s pour l'image (vignette à part)
        if image(192) < 1500: self.son_kbps = 128
        debit = image(self.son_kbps); reglage = self.reglage_compression()
        couv = round(self.sb.get("couverture_en_ouverture", 0) * self.fps)
        zones = ["-x264-params", f"zones=0,{couv - 1},b=3"] if couv > 0 else []
        base = ["ffmpeg", "-y", "-v", "error", "-i", sans_perte, "-an", "-c:v", "libx264", "-preset", "veryslow", "-tune", reglage,
                "-profile:v", "high", "-pix_fmt", "yuv420p", *zones, "-passlogfile", journal]
        subprocess.check_call(base + ["-b:v", f"{debit:.0f}k", "-pass", "1", "-f", "null", os.devnull])
        for essai in range(3):
            subprocess.check_call(base + ["-b:v", f"{debit:.0f}k", "-pass", "2", "-movflags", "+faststart", comp])
            self.mixer(sortie, comp)
            taille = os.path.getsize(os.path.join(sortie, "video.mp4"))
            if taille <= cible: break
            debit *= cible / taille * 0.99                                  # un peu trop gros : on resserre et on refait la passe 2
        r = subprocess.run(["ffmpeg", "-nostats", "-i", comp, "-i", sans_perte, "-lavfi", "[0:v][1:v]ssim", "-f", "null", "-"],
                           capture_output=True, text=True)
        m = re.search(r"All:([0-9.]+)", r.stderr)
        for f in os.listdir(sortie):
            if f.startswith("_passe") or f in ("_compresse.mp4", "_vignette.jpg"): os.remove(os.path.join(sortie, f))
        self.compression = {"taille_cible_mo": self.taille, "taille_mo": round(taille / 1e6, 2), "debit_image_kbps": round(debit),
                            "debit_son_kbps": self.son_kbps, "reglage": reglage,
                            "ssim": round(float(m.group(1)), 4) if m else None}
        print("compression :", json.dumps(self.compression), flush=True)

    def reglage_compression(self):
        """Réglage x264 de --taille : « film » s'il y a des plans filmés (herbe, grain), sinon « animation » (illustrations,
        motion design : aplats et traits nets, moins de blocs au même débit). "reglage_compression" dans le storyboard l'impose."""
        if self.sb.get("reglage_compression"): return self.sb["reglage_compression"]
        filme = any(str(p.get("fichier", "")).lower().endswith((".mp4", ".mov", ".m4v", ".webm"))
                    for sc in self.scenes for p in (sc.get("plans") or []))
        return "film" if filme else "animation"

    def vignette(self, sortie):
        """Miniature intégrée au fichier (vignette affichée par les téléphones et les explorateurs) : couverture.jpg,
        sauf "miniature_integree": false dans le storyboard. Avec --taille, une copie en 720 px de large laisse le débit à l'image."""
        f = os.path.join(sortie, "couverture.jpg")
        if not (self.sb.get("miniature_integree", True) and os.path.exists(f)): return None
        if not self.taille: return f
        v = os.path.join(sortie, "_vignette.jpg")
        if not os.path.exists(v):
            from PIL import Image
            src = os.path.join(sortie, "couverture.png"); im = Image.open(src if os.path.exists(src) else f).convert("RGB")
            im.resize((720, round(720 * im.height / im.width)), Image.LANCZOS).save(v, quality=88, optimize=True)
        return v

    def mixer(self, sortie, muet):
        """Voix (une piste par scène) + musique avec ducking + bruitages synchronisés, normalisés à -16 LUFS / -1,5 dBTP."""
        A = self.marque.get("audio", {}); total = self.total
        if self.sb.get("mixage"):            # bande-son complète déjà mixée sur l'image (voix, musique, bruitages) : simple report
            vig = self.vignette(sortie)
            subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", muet, "-i", self.chemin_projet(self.sb["mixage"])]
                                  + (["-i", vig, "-map", "0:v", "-map", "1:a", "-map", "2:v", "-disposition:v:1", "attached_pic"] if vig else [])
                                  + ["-c:v", "copy", "-c:a", "aac", "-b:a", f"{self.son_kbps}k", "-ar", "48000", "-t", f"{total:.3f}",
                                     "-movflags", "+faststart", os.path.join(sortie, "video.mp4")]); return
        musique = self.sb.get("musique")
        mus = self.chemin_projet(musique) if musique else os.path.join(sortie, "_musique.wav")
        if not musique: synth_musique(mus, total, tempo=self.sb.get("tempo", 96))
        evts = list(self.sons) if self.sb.get("bruitages", True) else []
        for i, sc in enumerate(self.scenes[1:], 1):
            if self.scenes[i - 1].get("transition") == "coupe" and (sc.get("plans") or [{}])[0].get("suite"):
                continue                     # la caméra continue sans coupure : ses propres mouvements ont leur son
            evts.append((sc["_debut"] - 0.25, "whoosh", 0.9 if self.fond(sc) == "monde" else 0.6))
        sfx = os.path.join(sortie, "_bruitages.wav"); piste_bruitages(sfx, evts, total)
        ins = ["-i", muet, "-stream_loop", "-1", "-i", mus, "-i", sfx]; filt = []; voix = []; k = 3
        for sc in self.scenes:
            if not sc["_audio"]: continue
            ins += ["-i", sc["_audio"]]; ms = int((sc["_debut"] + sc["_voix"]) * 1000)
            filt.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[v{k}]"); voix.append(f"[v{k}]"); k += 1
        vol = A.get("musique_volume", 0.12)
        filt.append(f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{total:.3f},volume={vol},"
                    f"afade=t=in:d=1.2,afade=t=out:st={max(0, total - 2.5):.3f}:d=2.5[mus]")
        filt.append(f"[2:a]aresample=48000,aformat=channel_layouts=stereo,volume={A.get('bruitages_volume', 0.5)}[sfx]")
        if voix:
            filt.append("".join(voix) + f"amix=inputs={len(voix)}:normalize=0:dropout_transition=0,asplit=2[vsc][vmix]")
            filt.append("[mus][vsc]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=450[duck]")
            base = "[duck][vmix][sfx]"; nb = 3
        else:
            base = "[mus][sfx]"; nb = 2
        lufs = A.get("lufs", -16) if voix else -18
        filt.append(f"{base}amix=inputs={nb}:normalize=0:dropout_transition=0,"
                    f"loudnorm=I={lufs}:TP={A.get('true_peak', -1.5) - 0.5}:LRA=11,aresample=48000[aout]")   # 0,5 dB de marge pour l'AAC
        vig = self.vignette(sortie); carte = []
        if vig: ins += ["-i", vig]; carte = ["-map", f"{k}:v", "-disposition:v:1", "attached_pic"]
        subprocess.check_call(["ffmpeg", "-y", "-v", "error"] + ins + ["-filter_complex", ";".join(filt),
                               "-map", "0:v", "-map", "[aout]"] + carte + ["-c:v", "copy", "-c:a", "aac", "-b:a", f"{self.son_kbps}k", "-ar", "48000",
                               "-t", f"{total:.3f}", "-movflags", "+faststart", os.path.join(sortie, "video.mp4")])
        for f in ("_bruitages.wav", "_musique.wav"):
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
    ap.add_argument("--parallele", type=int, default=max(1, min(4, (os.cpu_count() or 2) - 1)),
                    help="nombre de rendus en parallèle (défaut : nombre de cœurs - 1, au plus 4)")
    ap.add_argument("--taille", type=float, help="taille cible du fichier en Mo, son compris (ex. 28) : même image, débit réparti en deux passes")
    ap.add_argument("--tranche", help=argparse.SUPPRESS); ap.add_argument("--vers", help=argparse.SUPPRESS)
    a = ap.parse_args()
    v = Video(a.projet, a.brouillon); v.taille = a.taille
    if a.tranche:                       # appel interne d'un rendu parallèle
        d, f = (int(x) for x in a.tranche.split(":")); v.encoder(d, f, a.vers, etiquette=f"[{d // v.fps:>3d} s] "); sys.exit(0)
    nom = os.path.basename(os.path.abspath(a.projet).rstrip("/"))
    v.rendre(a.sortie or os.path.join(RACINE, "sortie", nom + ("-brouillon" if a.brouillon else "")), a.parallele)
