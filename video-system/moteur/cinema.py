"""Cinéma : des mots posés DANS des images réelles (docs/CINEMA.md). Boîte à outils des films montés plan par plan (015).

  Plan            images d'un clip (et de son masque de detourage.py), ralenti fluide par flux optique, étalonnage déjà fait
  suivi           mouvement du décor d'une image à l'autre : un mot accroché au décor bouge avec lui
  devant          redessine le sujet par-dessus un mot : le mot passe derrière lui
  peindre         peint un mot sur une surface (mur, route, terre) en perspective, usé par la matière
  finition        halo des hautes lumières, vignette légère et grain de pellicule
  fluidifier      clip court -> plan 1080 × 1920 à 30 i/s, ralenti sans saccade : python3 moteur/cinema.py brut.mp4 medias/plan.mp4 --vitesse 0.8 [--duree 8 --queue 16]

Images : tableaux numpy (1920, 1080, 3) en uint8 RVB. Mots : calques (…, 4) RVBA, couleurs non prémultipliées."""
import math, os, subprocess, sys
from functools import lru_cache
import numpy as np
import cv2, skia

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lettres as L
from geant import FONDS, dessine_mot
from outils import couleur

W, H = 1080, 1920
# étalonnage ffmpeg : contraste doux, ombres légèrement bleues, lumières chaudes (latérite dorée, ciel qui respire)
SOLEIL = ("curves=master='0/0.015 0.22/0.19 0.5/0.535 0.78/0.835 1/0.985',colorbalance=rs=-0.05:bs=0.055:rm=0.035:bm=-0.03:rh=0.045:gh=0.012:bh=-0.055,"
          "eq=saturation=1.14,unsharp=5:5:0.35")


def lire(f, filtre=None, masque=False):
    """Toutes les images d'un clip ou d'une photo, en 1080 × 1920."""
    vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}" + ("," + filtre if filtre else ""); n = 1 if masque else 3
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", vf, "-f", "rawvideo", "-pix_fmt", "gray" if masque else "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.uint8).reshape(-1, H, W, n) if n == 3 else np.frombuffer(b, np.uint8).reshape(-1, H, W)


class Plan:
    """Plan filmé, étalonné et gardé en mémoire. `plan[i]` accepte un indice décimal : entre deux images, le mouvement est
    interpolé (ralenti sans saccade), masque compris."""

    def __init__(self, fichier, masque=None, filtre=SOLEIL, debut=0, fin=None):
        self.im = lire(fichier, filtre)[debut:fin]; self.n = len(self.im)
        self.ms = lire(masque, masque=True)[debut:fin] if masque else None
        self._flux = {}; self._det = None

    def flux(self, i, j):
        if (i, j) not in self._flux:
            g = lambda k: cv2.cvtColor(cv2.resize(self.im[k], (W // 2, H // 2), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY)
            self._det = self._det or cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
            f = self._det.calc(g(i), g(j), None); self._flux = {k: v for k, v in list(self._flux.items())[-3:]}
            self._flux[i, j] = cv2.resize(f, (W, H)) * 2
        return self._flux[i, j]

    def _entre(self, A, i, u):
        a, b = A[i], A[i + 1]; y, x = np.mgrid[0:H, 0:W].astype(np.float32); f, r = self.flux(i, i + 1), self.flux(i + 1, i)
        va = cv2.remap(a, x - u * f[..., 0], y - u * f[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        vb = cv2.remap(b, x - (1 - u) * r[..., 0], y - (1 - u) * r[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return cv2.addWeighted(va, 1 - u, vb, u, 0)

    def __getitem__(self, p):
        """(image, masque) à l'indice p."""
        p = min(max(0.0, float(p)), self.n - 1.0); i = min(int(p), max(0, self.n - 2)); u = p - i
        if u < 0.06 or self.n == 1: return self.im[i], None if self.ms is None else self.ms[i]
        if u > 0.94: return self.im[i + 1], None if self.ms is None else self.ms[i + 1]
        return self._entre(self.im, i, u), None if self.ms is None else self._entre(self.ms, i, u)


def suivi(plan, zone=None, homographie=False):
    """Mouvement cumulé du décor depuis la première image : une matrice 3 × 3 par image. `zone` : (x0, y0, x1, y1) où chercher."""
    T = [np.eye(3)]; g = [cv2.cvtColor(f, cv2.COLOR_RGB2GRAY) for f in plan.im]; x0, y0, x1, y1 = zone or (0, 0, W, H)
    for i in range(1, plan.n):
        m = np.zeros((H, W), np.uint8); m[y0:y1, x0:x1] = 255
        if plan.ms is not None: m[cv2.dilate(plan.ms[i - 1], np.ones((25, 25), np.uint8)) > 40] = 0
        p = cv2.goodFeaturesToTrack(g[i - 1], 500, 0.006, 10, mask=m); M = np.eye(3)
        if p is not None and len(p) > 12:
            q, ok, _ = cv2.calcOpticalFlowPyrLK(g[i - 1], g[i], p, None, winSize=(31, 31), maxLevel=4); ok = ok.ravel() == 1
            if homographie: E, _ = cv2.findHomography(p[ok], q[ok], cv2.RANSAC, 2.5)
            else: E, _ = cv2.estimateAffinePartial2D(p[ok], q[ok], method=cv2.RANSAC, ransacReprojThreshold=2.0)
            if E is not None: M = E if homographie else np.vstack([E, [0, 0, 1]])
        T.append(M @ T[-1])
    return T


def entre_matrices(T, p):
    p = min(max(0.0, float(p)), len(T) - 1.0); i = min(int(p), max(0, len(T) - 2)); return T[i] * (1 - (p - i)) + T[min(i + 1, len(T) - 1)] * (p - i)


# ------------------------------------------------------------------ calques de texte
def calque(dessin):
    """Calque transparent rempli par dessin(canvas) : RVBA uint8, non prémultiplié."""
    s = skia.Surface(W, H); c = s.getCanvas(); c.clear(skia.ColorTRANSPARENT); dessin(c)
    return s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)


def teinte(nom, a=255): return couleur({"blanc": "#FFFFFF", "creme": "#FFF6E2"}.get(nom) or FONDS.get(nom, nom), a)


def geant(c, texte, x, y, larg, col="blanc", etire=1.0, alpha=1.0, sauf=(), trait=None):
    """Mot en lettres géantes : bord gauche x, ligne de base y, largeur exacte ; renvoie la hauteur dessinée."""
    m, h = L.ajuste(texte, larg); dessine_mot(c, m, x, y, h, teinte(col, int(255 * alpha)), etire=etire, sauf=sauf, trait=trait); return h * etire


def italique(c, texte, x, y, taille, col="blanc", alpha=1.0, flou=0.0, ombre=0.0, aligne="gauche"):
    """Ligne en italique (Playfair Display), avec une ombre douce facultative pour rester lisible sur l'image."""
    f = L.police_geante(taille); lg = f.measureText(texte); x = x - lg if aligne == "droite" else x - lg / 2 if aligne == "centre" else x
    if ombre: c.drawString(texte, x, y + taille * 0.03, f, skia.Paint(AntiAlias=True, Color=skia.Color(20, 8, 2, int(255 * ombre * alpha)), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, taille * 0.09)))
    p = skia.Paint(AntiAlias=True, Color=teinte(col, int(255 * alpha)))
    if flou > 0.4: p.setImageFilter(skia.ImageFilters.Blur(flou, flou))
    c.drawString(texte, x, y, f, p); return lg


def poser(im, cq, alpha=1.0):
    """Pose un calque sur l'image."""
    a = cq[..., 3]; y = np.flatnonzero(a.any(1)); x = np.flatnonzero(a.any(0))
    if not len(y): return im
    z = (slice(y[0], y[-1] + 1), slice(x[0], x[-1] + 1)); o = im.copy() if not im.flags.writeable else im; k = (a[z].astype(np.float32) * (alpha / 255))[..., None]
    o[z] = (o[z] * (1 - k) + cq[z][..., :3] * k + 0.5).astype(np.uint8); return o


def devant(im, sujet, masque, gain=1.0):
    """Redessine le sujet (là où le masque est blanc) par-dessus ce qui vient d'être posé."""
    k = (masque.astype(np.float32) * (gain / 255))[..., None]; return (im * (1 - k) + sujet * k + 0.5).astype(np.uint8)


def bouger(cq, M, lisse=cv2.INTER_LINEAR): return cv2.warpPerspective(cq, np.asarray(M, np.float64), (W, H), flags=lisse)


@lru_cache(None)
def usure(graine=3, ech=26):
    """Bruit de peinture usée, 0 à 1."""
    r = np.random.default_rng(graine); n = sum(cv2.resize(r.random((H // e + 2, W // e + 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * p for e, p in ((ech, .5), (ech // 3, .3), (3, .2)))
    return (n - n.min()) / (n.max() - n.min())


def peindre(im, cq, usee=0.35, relief=0.9, graine=3, alpha=1.0):
    """Peint un calque (déjà en perspective) sur l'image : la peinture garde les ombres et les creux de la matière, et s'use."""
    a = cq[..., 3].astype(np.float32) / 255
    if a.max() == 0: return im
    g = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255; local = cv2.GaussianBlur(g, (0, 0), 28) + 1e-3; mat = np.clip(1 + relief * (g / local - 1) * 1.5, 0.25, 1.35)
    lum = np.clip(0.42 + 0.95 * local, 0.3, 1.12); creux = np.clip((g / local - 0.72) / 0.30, 0, 1); n = usure(graine)
    a = a * (1 - usee * np.clip((n - 0.52) * 5, 0, 1)) * (0.45 + 0.55 * creux) * alpha; k = a[..., None]
    return np.clip(im * (1 - k) + cq[..., :3] * (mat * lum)[..., None] * k + 0.5, 0, 255).astype(np.uint8)


def vers(quad, src=(W, H)):
    """Homographie qui envoie le calque entier (src) sur quatre points de l'image : haut gauche, haut droit, bas droit, bas gauche."""
    w, h = src; return cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), np.float32(quad))


def cadrer(im, z=1.0, cx=0.5, cy=0.5, dx=0.0, dy=0.0, rot=0.0):
    """Recadre l'image (zoom z autour de (cx, cy) en fractions, décalage en pixels, rotation en degrés)."""
    if z == 1 and not dx and not dy and not rot: return im
    M = cv2.getRotationMatrix2D((cx * W, cy * H), rot, z); M[:, 2] += (W / 2 - cx * W + dx, H / 2 - cy * H + dy)
    M[0, 2] = min(0, max(W - z * W, M[0, 2])); M[1, 2] = min(0, max(H - z * H, M[1, 2]))       # jamais de bord vide (la rotation reste minime)
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC if z > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)


def main_levee(t, amp=5.0, graine=0):
    """Léger tremblement d'une caméra tenue à la main : (dx, dy, rotation)."""
    s = lambda f, p: math.sin(2 * math.pi * f * t + p + graine * 1.7); return amp * (0.6 * s(0.55, 0) + 0.3 * s(1.3, 2) + 0.1 * s(3.1, 4)), amp * (0.6 * s(0.47, 1) + 0.3 * s(1.1, 3) + 0.1 * s(2.7, 5)), 0.05 * amp * (0.7 * s(0.35, 2) + 0.3 * s(0.9, 1))


# ------------------------------------------------------------------ finition
@lru_cache(None)
def _grains():
    r = np.random.default_rng(24); return [(cv2.GaussianBlur(r.normal(0, 1, (H + 64, W + 64)).astype(np.float32), (0, 0), 0.75) * 1.9) for _ in range(6)]


@lru_cache(None)
def _vignette(force):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); d = np.hypot((x - W / 2) / (W * 0.74), (y - H * 0.46) / (H * 0.68)); return (1 - force * np.clip(d - 0.55, 0, 1) ** 1.6)[..., None]


def finition(im, n, halo=0.22, grain=4.2, vignette=0.34):
    """Dernière étape de chaque image (numéro n) : halo chaud, vignette, grain."""
    f = im.astype(np.float32)
    if halo:
        p = cv2.resize(im, (W // 6, H // 6), interpolation=cv2.INTER_AREA).astype(np.float32); p = np.clip(p - 188, 0, 67) * (255 / 67); b = cv2.GaussianBlur(p, (0, 0), 9) * 0.6 + cv2.GaussianBlur(p, (0, 0), 24) * 0.4
        b = cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR) * np.float32([1.0, 0.78, 0.55]); f = 255 - (255 - f) * (1 - halo * b / 255)
    if vignette: f *= _vignette(vignette)
    if grain:
        g = _grains()[n % 6]; dy, dx = (n * 37) % 64, (n * 53) % 64; lum = f.mean(2, keepdims=True) / 255; f += g[dy:dy + H, dx:dx + W, None] * grain * (0.35 + 1.3 * lum * (1 - lum) * 2)
    return np.clip(f + 0.5, 0, 255).astype(np.uint8)


def fluidifier(source, sortie, vitesse=0.8, duree=0.0, queue=0, cadence=24, ips=30, filtre="unsharp=5:5:0.6"):
    """Plan ralenti par flux optique. « duree » plus longue que le plan : les « queue » dernières images (toutes par défaut) sont rejouées en va-et-vient, sans saut ; jamais pour quelqu'un qui marche."""
    plan = Plan(source, filtre=filtre); pas, fin = cadence * vitesse / ips, plan.n - 1; q = min(queue or fin, fin)
    def position(k):
        r = max(0.0, k * pas - fin) % (2 * q); return k * pas if k * pas <= fin else fin - min(r, 2 * q - r)
    ordre = [position(k) for k in range(max(int(fin / pas), round(duree * ips)) + 1)]
    f = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(ips), "-i", "-", "-an", "-c:v", "libx264", "-crf", "17",
                          "-pix_fmt", "yuv420p", "-movflags", "+faststart", sortie], stdin=subprocess.PIPE)
    for p in ordre: f.stdin.write(np.ascontiguousarray(plan[p][0]).tobytes())
    f.stdin.close()
    if f.wait(): sys.exit("échec de ffmpeg")
    print(f"{sortie} : {len(ordre) / ips:.1f} s")


if __name__ == "__main__" and len(sys.argv) > 1:
    import argparse
    a = argparse.ArgumentParser(description="Clip court -> plan 1080 × 1920 à 30 i/s, ralenti fluide"); a.add_argument("source"); a.add_argument("sortie")
    a.add_argument("--vitesse", type=float, default=0.8); a.add_argument("--duree", type=float, default=0.0); a.add_argument("--queue", type=int, default=0); a.add_argument("--cadence", type=float, default=24)
    fluidifier(**vars(a.parse_args()))
elif __name__ == "__main__":               # sans argument : contrôle : un mot derrière un sujet, une homographie exacte, une image neutre reste neutre
    im = np.full((H, W, 3), 120, np.uint8); m = np.zeros((H, W), np.uint8); m[900:1100, 500:600] = 255
    cq = calque(lambda c: geant(c, "MOT", 50, 1100, 980)); o = devant(poser(im.copy(), cq), im, m); assert (o[950:1050, 510:590] == 120).all() and o.max() > 250
    q = [(100, 200), (900, 260), (1000, 1500), (40, 1400)]; p = vers(q) @ np.array([W, H, 1.0]); assert abs(p[:2] / p[2] - q[2]).max() < 1e-3
    assert abs(finition(im, 0, grain=0, vignette=0).astype(int) - 120).max() <= 1 and cadrer(im, 1.3, 0.2, 0.9).min() == 120
    print("cinema.py : mot derrière un sujet, perspective et finition corrects")
