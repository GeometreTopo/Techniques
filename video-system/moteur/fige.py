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


class Fige:
    """Élément « fige » du moteur de rendu."""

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
        t = self._t; pas = math.floor(t * 12) / 12; x, y = el.get("x", 540), el.get("y", 1600); pose, miroir, dk = el["pose"], el.get("miroir", False), k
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
        if dk > 0 or k > 0.42: r = math.exp(-dk / 0.09); e *= 1 + 0.09 * r * math.cos(dk * 38); angle += 5 * r * math.sin(dk * 34)
        if el.get("parle") and any(m - 0.02 <= t <= f + 0.06 for _, m, f in sc["_mots"]): angle += 1.1 * (1 if int(pas * 12) // 2 % 2 else -1); dy -= 7 * (int(pas * 12) // 2 % 2)
        if el.get("sortie"):
            u = clamp((t - self.instant(sc, el["sortie"]["debut"], 1e9)) / 0.3) ** 2; g = el["sortie"].get("type", "bas")
            dx += {"gauche": -1400, "droite": 1400}.get(g, 0) * u; dy += 1700 * u * (g == "bas")
        im, fiche, ref = self._pose(el.get("personnage", "geometre"), pose); z = el.get("hauteur", 1100) / ref * e
        c.translate(x + dx, y + dy); c.rotate(angle); c.scale(-z if miroir else z, z)
        p = skia.Paint(AntiAlias=True, ImageFilter=skia.ImageFilters.DropShadow(0, 16, 15, 15, skia.Color(6, 12, 40, 105))); p.setAlphaf(a)
        c.drawImage(im, -fiche["pied"], -fiche["hauteur"], skia.SamplingOptions(skia.CubicResampler.Mitchell()), p)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest="cmd", required=True)
    d = sp.add_parser("decouper"); d.add_argument("planche"); d.add_argument("dossier"); d.add_argument("--noms", required=True); d.add_argument("--contour", type=int, default=22); d.add_argument("--rangees", type=int, default=2)
    d.add_argument("--ajour", default="", help="poses dont les grands vides fermés sont à ouvrir")
    o = ap.parse_args(); decouper(o.planche, o.dossier, o.noms.split(","), o.contour, o.rangees, o.ajour.split(","))
