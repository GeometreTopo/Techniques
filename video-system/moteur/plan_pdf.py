#!/usr/bin/env python3
"""Plan topographique PDF -> géométrie anonymisée (JSON) pour l'élément `plan_courbes` du storyboard.

    python3 -I moteur/plan_pdf.py extraire PLAN.pdf RECETTE.json SORTIE.json
    python3 -I moteur/plan_pdf.py voir SORTIE.json IMAGE.png

Le PDF reste hors du dépôt (son nom et son cartouche portent souvent le nom du client). Ne sont extraits que des tracés :
courbes de niveau (par couleur de trait), contour de la parcelle, bornes, bâtiment et ses hachures, voies. Aucun texte
(les glyphes sont ignorés), aucune coordonnée géoréférencée : les points sont en mètres, relatifs au centre de la parcelle
(x vers la droite du plan, y vers le bas). La recette (zone, exclusions, couleurs, numéros des tracés noirs) ne contient
ni nom ni chemin de fichier.

Recette (exemple : projets/004-leve-bornes-courbes-niveau/medias/plan-recette.json) :
  {"page": 1, "echelle": 500, "zone": [x0, y0, x1, y1], "exclure": [[x0, y0, x1, y1]],
   "courbes": {"rgb(0%, 100%, 0%)": "normale", "rgb(100%, 100%, 0%)": "intermediaire", "rgb(100%, 0%, 0%)": "maitresse"},
   "noirs": {"parcelle": [20], "batiment": [39], "hachures": [21, 38], "voies": [40, 51]}}
Coordonnées en points PDF (origine en haut à gauche). "noirs" : numéros des tracés noirs (intervalles inclusifs),
dans l'ordre de `plan_pdf.py noirs PLAN.pdf`, qui les liste avec leur emprise.
"""
import sys, os, re, json, math, subprocess, tempfile
import xml.etree.ElementTree as ET

NOIR = "rgb(0%, 0%, 0%)"
PT_M = 0.0254 / 72            # 1 point PDF en mètres, à l'échelle 1


# ------------------------------------------------------------------ lecture du SVG produit par pdftocairo
def _mul(a, b):
    return (a[0] * b[0] + a[2] * b[1], a[1] * b[0] + a[3] * b[1], a[0] * b[2] + a[2] * b[3], a[1] * b[2] + a[3] * b[3],
            a[0] * b[4] + a[2] * b[5] + a[4], a[1] * b[4] + a[3] * b[5] + a[5])

def _transform(s):
    m = (1, 0, 0, 1, 0, 0)
    for nom, args in re.findall(r"(\w+)\s*\(([^)]*)\)", s or ""):
        v = [float(x) for x in re.split(r"[ ,]+", args.strip()) if x]
        if nom == "matrix": t = tuple(v)
        elif nom == "translate": t = (1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0)
        elif nom == "scale": t = (v[0], 0, 0, v[1] if len(v) > 1 else v[0], 0, 0)
        else: continue
        m = _mul(m, t)
    return m

def _chemins(d):
    toks = re.findall(r"[MLCZHVmlczhv]|-?[\d.]+(?:e-?\d+)?", d); i = 0; cmd = None; polys = []; cur = []; x = y = 0.0
    while i < len(toks):
        t = toks[i]
        if re.match(r"[MLCZHVmlczhv]", t): cmd = t; i += 1
        if cmd in "Zz":
            if cur: cur.append(cur[0]); polys.append(cur); cur = []
            continue
        if cmd == "M":
            if cur: polys.append(cur)
            x, y = float(toks[i]), float(toks[i + 1]); i += 2; cur = [(x, y)]; cmd = "L"
        elif cmd == "L": x, y = float(toks[i]), float(toks[i + 1]); i += 2; cur.append((x, y))
        elif cmd == "H": x = float(toks[i]); i += 1; cur.append((x, y))
        elif cmd == "V": y = float(toks[i]); i += 1; cur.append((x, y))
        elif cmd == "C":
            x1, y1, x2, y2, x3, y3 = (float(v) for v in toks[i:i + 6]); i += 6
            for k in range(1, 9):
                u = k / 8
                cur.append(((1 - u) ** 3 * x + 3 * (1 - u) ** 2 * u * x1 + 3 * (1 - u) * u * u * x2 + u ** 3 * x3,
                            (1 - u) ** 3 * y + 3 * (1 - u) ** 2 * u * y1 + 3 * (1 - u) * u * u * y2 + u ** 3 * y3))
            x, y = x3, y3
        else: i += 1
    if cur: polys.append(cur)
    return polys

def traces(pdf, page=1):
    """Tous les tracés de la page (polylignes en points PDF), sans les textes : glyphes, images et masques sont ignorés."""
    with tempfile.TemporaryDirectory() as tmp:
        svg = os.path.join(tmp, "plan.svg")
        subprocess.check_call(["pdftocairo", "-svg", "-f", str(page), "-l", str(page), pdf, svg])
        racine = ET.parse(svg).getroot()
    ns = "{http://www.w3.org/2000/svg}"; out = []
    def visite(el, m):
        tag = el.tag.replace(ns, "")
        if tag in ("defs", "symbol", "clipPath", "mask", "use", "text", "image"): return
        m2 = _mul(m, _transform(el.get("transform")))
        if tag == "path":
            for p in _chemins(el.get("d", "")):
                if len(p) < 2: continue
                out.append({"stroke": el.get("stroke"), "fill": el.get("fill"),
                            "pts": [(m2[0] * x + m2[2] * y + m2[4], m2[1] * x + m2[3] * y + m2[5]) for x, y in p]})
        for ch in el: visite(ch, m2)
    visite(racine, (1, 0, 0, 1, 0, 0))
    return out

def noirs(tr): return [o for o in tr if o["stroke"] == NOIR and o["fill"] in (None, "none")]


# ------------------------------------------------------------------ géométrie
def dans(p, r): return r[0] <= p[0] <= r[2] and r[1] <= p[1] <= r[3]

def decoupe(pts, zone, exclure):
    """Garde les morceaux de la polyligne qui restent dans la zone et hors des rectangles exclus."""
    runs, cur = [], []
    for p in pts:
        if dans(p, zone) and not any(dans(p, e) for e in exclure): cur.append(p)
        else:
            if len(cur) > 1: runs.append(cur)
            cur = []
    if len(cur) > 1: runs.append(cur)
    return runs

def rdp(pts, eps):
    if len(pts) < 3: return pts
    (x0, y0), (x1, y1) = pts[0], pts[-1]; dx, dy = x1 - x0, y1 - y0; n = math.hypot(dx, dy)
    dmax, imax = 0.0, 0
    for i in range(1, len(pts) - 1):
        x, y = pts[i]
        d = abs(dy * x - dx * y + x1 * y0 - y1 * x0) / n if n > 1e-9 else math.hypot(x - x0, y - y0)
        if d > dmax: dmax, imax = d, i
    if dmax <= eps: return [pts[0], pts[-1]]
    return rdp(pts[:imax + 1], eps)[:-1] + rdp(pts[imax:], eps)

def aire(poly):
    return abs(sum(poly[i][0] * poly[i + 1][1] - poly[i + 1][0] * poly[i][1] for i in range(len(poly) - 1))) / 2

def centres_bornes(tr, zone, exclure):
    """Bornes : petits cercles noirs fermés (4 à 8 points PDF de diamètre), dédoublonnés."""
    res = []
    for o in noirs(tr):
        p = o["pts"]
        if len(p) < 12 or p[0] != p[-1]: continue
        xs = [q[0] for q in p]; ys = [q[1] for q in p]
        if not (4 <= max(xs) - min(xs) <= 8 and 4 <= max(ys) - min(ys) <= 8): continue
        c = ((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2)
        if dans(c, zone) and not any(dans(c, e) for e in exclure) and all(math.hypot(c[0] - r[0], c[1] - r[1]) > 2 for r in res):
            res.append(c)
    return res


# ------------------------------------------------------------------ extraction
def extraire(pdf, recette, sortie):
    R = json.load(open(recette, encoding="utf-8"))
    tr = traces(pdf, R.get("page", 1)); zone = R["zone"]; exclure = R.get("exclure", [])
    m = PT_M * R.get("echelle", 500); eps = R.get("simplifier", 0.12)
    nr = noirs(tr)
    def choix(cle):
        res = []
        for iv in R.get("noirs", {}).get(cle, []):
            a, b = (iv, iv) if isinstance(iv, int) else iv
            res += nr[a:b + 1]
        return res
    parcelle = max((o["pts"] for o in choix("parcelle")), key=lambda p: aire(p) if p[0] == p[-1] else 0)
    cx = sum(q[0] for q in parcelle[:-1]) / (len(parcelle) - 1); cy = sum(q[1] for q in parcelle[:-1]) / (len(parcelle) - 1)
    def conv(pts): return [[round((x - cx) * m, 2), round((y - cy) * m, 2)] for x, y in pts]
    out = {"note": "Géométrie anonymisée tirée d'un plan topographique : aucun texte, aucune coordonnée géoréférencée. "
                   "Mètres relatifs au centre de la parcelle (x vers la droite du plan, y vers le bas ; nord en haut).",
           "echelle_plan": R.get("echelle", 500), "courbes": [], "voies": [], "hachures": []}
    for o in tr:
        niv = R.get("courbes", {}).get(o["stroke"])
        if not niv or o["fill"] not in (None, "none"): continue
        for run in decoupe(o["pts"], zone, exclure):
            run = rdp(run, eps)
            if len(run) > 1: out["courbes"].append({"niveau": niv, "pts": conv(run)})
    out["parcelle"] = conv(parcelle)
    bornes = centres_bornes(tr, zone, exclure)
    # numérotation : la borne la plus au nord d'abord, puis dans le sens des aiguilles d'une montre
    bornes.sort(key=lambda b: math.atan2(b[1] - cy, b[0] - cx))
    k0 = min(range(len(bornes)), key=lambda i: bornes[i][1]) if bornes else 0
    out["bornes"] = conv(bornes[k0:] + bornes[:k0])
    bat = [o["pts"] for o in choix("batiment")]
    if bat: out["batiment"] = conv(rdp(max(bat, key=len), eps))
    for cle in ("hachures", "voies"):
        for o in choix(cle):
            for run in decoupe(o["pts"], zone, exclure):
                out[cle].append(conv(rdp(run, eps)))
    xs = [p[0] for c in out["courbes"] for p in c["pts"]] + [p[0] for p in out["parcelle"]]
    ys = [p[1] for c in out["courbes"] for p in c["pts"]] + [p[1] for p in out["parcelle"]]
    out["emprise"] = [min(xs), min(ys), max(xs), max(ys)]
    json.dump(out, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    # contrôle à l'écran seulement (rien de plus n'est écrit) : superficie et côtés, à comparer au plan
    B = out["bornes"]; cotes = [round(math.dist(B[i], B[(i + 1) % len(B)]), 2) for i in range(len(B))]
    n = sum(len(c["pts"]) for c in out["courbes"])
    print(f"{sortie} : {len(out['courbes'])} courbes ({n} points), {len(B)} bornes, "
          f"parcelle {aire(out['parcelle']):.1f} m², côtés {cotes} m")


def voir(plan, image, largeur=1080):
    """Rendu de contrôle du JSON (fond blanc) : vérifier qu'il ne reste ni texte ni élément étranger."""
    from PIL import Image, ImageDraw
    P = json.load(open(plan, encoding="utf-8")); x0, y0, x1, y1 = P["emprise"]
    s = (largeur - 80) / (x1 - x0); h = int((y1 - y0) * s + 80)
    im = Image.new("RGB", (largeur, h), (255, 255, 255)); d = ImageDraw.Draw(im)
    f = lambda p: (40 + (p[0] - x0) * s, 40 + (p[1] - y0) * s)
    coul = {"normale": (40, 170, 80), "intermediaire": (225, 170, 0), "maitresse": (215, 50, 40)}
    for c in P["courbes"]: d.line([f(p) for p in c["pts"]], fill=coul.get(c["niveau"], (90, 90, 90)), width=2)
    for v in P["voies"]: d.line([f(p) for p in v], fill=(120, 120, 120), width=2)
    for v in P["hachures"]: d.line([f(p) for p in v], fill=(0, 0, 0), width=2)
    if P.get("batiment"): d.line([f(p) for p in P["batiment"]], fill=(0, 0, 0), width=3)
    d.line([f(p) for p in P["parcelle"]], fill=(0, 0, 0), width=4)
    for b in P["bornes"]:
        x, y = f(b); d.ellipse((x - 8, y - 8, x + 8, y + 8), outline=(200, 0, 0), width=4)
    im.save(image); print(image)


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "noirs":
        for i, o in enumerate(noirs(traces(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1))):
            xs = [p[0] for p in o["pts"]]; ys = [p[1] for p in o["pts"]]
            print(f"{i:4d} n={len(o['pts']):4d} emprise=({min(xs):6.1f},{min(ys):6.1f})-({max(xs):6.1f},{max(ys):6.1f})"
                  f"{' fermé' if o['pts'][0] == o['pts'][-1] else ''}")
    elif len(sys.argv) == 5 and sys.argv[1] == "extraire": extraire(*sys.argv[2:5])
    elif len(sys.argv) == 4 and sys.argv[1] == "voir": voir(*sys.argv[2:4])
    else: sys.exit(__doc__)
