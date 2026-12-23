"""Monde « drone3d » : branche le décor 3D (site3d.py) et le rendu OpenGL (rendu3d.py) dans le moteur vidéo.

Storyboard (docs/STORYBOARD.md, section « Vue drone 3D ») :
  "monde": {"style": "drone3d", "drone": {"altitude": 30, "cap_depart": -134, "tours": 1, "derive": 3}}
  scène  : "camera": {"cible": "remblai" | [x, y] | [x, y, z], "distance": 38, "zoom": 1.4, "ecran": [dx, dy],
                      "voyage": 1.2, "zoom_vers": {"zoom": 2.3, "debut": "@mot", "duree": 1.5},
                      "orbite": degrés gagnés pendant la scène (facultatif), "depart": {cadrage de départ}}
           "chantier": {"terrassement": {"a": 1, "debut": "@mouvements", "duree": 1.4}, "fil": 1, ...}
Le drone vole à 30 m au-dessus de la plateforme (ou à l'"altitude" donnée par la caméra d'une scène, qui change en
douceur pendant le voyage) et fait le tour du chantier pendant la vidéo (360° par défaut) ; chaque scène choisit ce
qu'il regarde (cible), sa distance horizontale et le zoom de la caméra.
"""
import math, os
import numpy as np
import skia

from site3d import Site3D
from rendu3d import CameraDrone

ARR = dict(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType)


def lumiere(opts=None):
    """Soleil de fin de matinée : lumière chaude, ciel bleu, brume légère au loin (unités de radiance, expo 0,4)."""
    o = opts or {}
    az, el = math.radians(o.get("azimut", 200.0)), math.radians(o.get("hauteur", 55.0))
    return dict(sun_dir=(math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)),
                sun_col=tuple(o.get("couleur", (2.6, 2.45, 2.2))), sky_up=(0.55, 0.68, 0.95), sky_down=(0.35, 0.28, 0.22),
                haze_col=(1.6, 1.9, 2.3), haze_k=o.get("brume", 0.0035), haze_d0=70.0, expo=o.get("expo", 0.40),
                ciel_haut=(0.25, 0.88, 2.07), ciel_bas=(1.6, 1.93, 2.28), rayon_ombre=o.get("rayon_ombre", 95.0))


class Drone3D:
    """Décor, maillages fixes, textures et contexte OpenGL (créés à la première image, un par processus)."""

    def __init__(self, opts, graine, W, H):
        self.opts = opts or {}
        cfg = self.opts.get("site") or {}
        if cfg.get("lettres"):                                     # lettres géantes sur un terrain nu (moteur/lettres3d.py)
            from lettres3d import SiteLettres
            self.site = SiteLettres(cfg, graine)
        else: self.site = Site3D(cfg, graine)
        self.W, self.H = int(W), int(H)
        self.lum = lumiere(self.opts.get("soleil"))
        self.R = None
        self._cle_site = self._cle_ar = None

    def _preparer(self):
        if self.R is not None: return
        from rendu3d import Rendu3D
        s = self.site
        fixe = s.maillage_fixe()                                   # remplit aussi les ombres d'arbres du sol
        loin = s.texture_sol((-256, -256, 256, 256), 0.25)
        pres = s.texture_sol((-64, -64, 64, 64), 0.0625)
        self.fond_site = s.texture_sol(Site3D.SITE_RECT, 0.025)
        self.R = R = Rendu3D(self.W, self.H, ombre_px=self.opts.get("ombre_px", 4096))
        g = s.grille; R.terrain(g["xy"], g["hn"], g["hf"], g["nn"], g["nf"], g["idx"])
        R.statique(fixe)
        R.texture("tex_env", loin.toarray(**ARR)); R.texture("tex_pres", pres.toarray(**ARR))

    def camera(self, cible, cap, distance, zoom, ecran, bruit=(0.0, 0.0, 0.0), altitude=None):
        """Caméra du drone : altitude au-dessus de la plateforme (celle de la scène, sinon celle de "drone")
        + légère dérive de vol stationnaire."""
        alt = self.site.hp + (self.opts.get("altitude", 30.0) if altitude is None else altitude) + bruit[2]
        return CameraDrone(cible, cap, distance, alt, zoom, (ecran[0] + bruit[0], ecran[1] + bruit[1]), ref=self.site.hp)

    def image(self, cam, S, A, T):
        """Image RGBA (H, W, 4) de l'instant : décalques du sol (mis en cache), maillages de l'instant, hologramme."""
        self._preparer(); s, R = self.site, self.R
        cle = tuple(round(float(S[k]), 3) for k in ("terrassement", "implantation", "batiment", "amenagement"))
        if cle != self._cle_site:
            R.texture("tex_site", s.decal_site(S, self.fond_site)); self._cle_site = cle
        cle = tuple(round(float(S[k]), 3) for k in ("plan_sol", "pente", "rampe", "implantation", "batiment")) + \
            tuple(round(float(A[k]), 3) for k in ("plan_sol", "pente", "rampe", "implantation")) + \
            (round(getattr(s, "etat", {}).get("releve", {}).get("k") or 0.0, 3),)
        if cle != self._cle_ar:
            R.texture("tex_ar", s.decal_ar(S, T, A)); self._cle_ar = cle
        dyn = s.dynamiques(S, T); holo = s.hologramme(S, T)
        ks = float(S["scan"]); a_scan = float(A["scan"])
        u = dict(env_rect=(-256, -256, 512, 512), pres_rect=(-64, -64, 128, 128),
                 site_rect=(Site3D.SITE_RECT[0], Site3D.SITE_RECT[1], Site3D.SITE_RECT[2] - Site3D.SITE_RECT[0],
                            Site3D.SITE_RECT[3] - Site3D.SITE_RECT[1]),
                 zone=self.opts.get("zone_releve", (-40.0, -23.0, 40.0, 44.0)), k_terr=float(S["terrassement"]), ar_a=1.0,
                 courbes_a=a_scan if ks > 0.001 else 0.0, scan_y=21.0 - 42.0 * ks,
                 scan_a=a_scan * min(1.0, ks * 8) * min(1.0, (1 - ks) * 8))
        lum = dict(self.lum)
        f = np.asarray(cam.cible[:2]) - np.asarray(cam.pos[:2]); n = np.linalg.norm(f) or 1.0
        lum["centre_ombre"] = (cam.cible[0] + f[0] / n * 22, cam.cible[1] + f[1] / n * 22, 0.0)
        vus, ombres = s.lettres_instant() if hasattr(s, "lettres_instant") else ([], [])
        if hasattr(s, "lumiere_instant"): lum.update(s.lumiere_instant())
        return R.image(cam, lum, u, [dyn], holo, float(S["fil"]) * float(A["fil"]), vus, ombres)

    def skia_image(self, img):
        return skia.Image.fromarray(np.ascontiguousarray(img), colorType=skia.kRGBA_8888_ColorType)


def couches_par_defaut():
    return ("terrassement", "tas", "fil", "plan_sol", "pente", "rampe", "scan", "station", "implantation", "batiment",
            "amenagement")


def fils_llvmpipe(travailleurs):
    """Nombre de fils du rendu logiciel (llvmpipe) par processus quand plusieurs tranches tournent en parallèle."""
    return str(max(1, (os.cpu_count() or 2) // max(1, travailleurs)))
