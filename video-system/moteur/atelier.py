#!/usr/bin/env python3
"""Atelier partagé (AGENTS.md) : les demandes du studio, les livraisons de GPT.

    python3 video-system/moteur/atelier.py                  les demandes ouvertes et ce qui manque
    python3 video-system/moteur/atelier.py controler 001    noms, format, poids, manifeste, position GPS ; puis une planche à regarder dans sortie/atelier/"""
import glob, json, os, re, sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ATELIER = os.path.join(RACINE, "atelier")
NOM = re.compile(r"[a-z0-9][a-z0-9-]*\.(jpg|jpeg|png|webp|mp4|md)|REPONSE\.md|manifeste\.json"); TEXTES = (".md", ".json")


def demandes():
    return {os.path.basename(f)[:-5]: json.load(open(f, encoding="utf-8")) for f in sorted(glob.glob(os.path.join(ATELIER, "demandes", "*.json")))}


def lieu(cle, d):
    return os.path.join(ATELIER, "idees" if d["type"] == "idees" else os.path.join("livraisons", cle))


def defauts(d, dossier):
    """(ce qui empêche de recevoir la livraison, ce qui manque) ; un dossier absent : tout manque."""
    from PIL import Image
    mal, noms = [], sorted(os.listdir(dossier)) if os.path.isdir(dossier) else []
    for n in noms:
        p = os.path.join(dossier, n)
        if not NOM.fullmatch(n): mal.append(f"{n} : nom ou type de fichier refusé (minuscules, tirets, jpg, png, webp ou mp4)"); continue
        if os.path.getsize(p) > (20 if n.endswith("mp4") else 2) * 2**20: mal.append(f"{n} : trop lourd (2 Mo par image, 20 Mo par vidéo)")
        if n.endswith((*TEXTES, ".mp4")): continue
        try:
            with Image.open(p) as im: im.load(); (l, h), gps = im.size, im.getexif().get_ifd(0x8825)
        except Exception as e: mal.append(f"{n} : image illisible ({e.__class__.__name__})"); continue
        if gps: mal.append(f"{n} : position GPS à retirer")
        if min(l, h) < 1024 or d.get("format") != "libre" and not 0.55 <= l / h <= 0.68: mal.append(f"{n} : {l} × {h} ; il faut une image verticale 9:16 ou 2:3, large de 1024 au moins")
    if d["type"] == "idees":
        n = sum(x.endswith(".md") and x not in ("modele.md", "REPONSE.md") for x in noms)
        return mal, [f"{d['nombre'] - n} idées"] if n < d["nombre"] else []
    if medias := {n for n in noms if not n.endswith(TEXTES)}:
        try: decrits = {x["filename"] for x in json.load(open(os.path.join(dossier, "manifeste.json"), encoding="utf-8")) if x["prompt"] and x["source_tool"]}
        except (OSError, ValueError, KeyError, TypeError): decrits = set()
        if sans := sorted(medias - decrits): mal.append("manifeste.json : filename, source_tool et prompt à donner pour " + ", ".join(sans))
    la = {os.path.splitext(n)[0] for n in noms if not n.endswith((*TEXTES, ".mp4"))}
    return mal, [i["nom"] for i in d.get("images", []) if i["nom"] not in la]


def planche(cle, dossier):
    from PIL import Image
    ims = [Image.open(p).convert("RGB") for p in sorted(glob.glob(os.path.join(dossier, "*"))) if p.endswith((".jpg", ".jpeg", ".png", ".webp"))]
    if not ims: return
    pl = Image.new("RGB", (370 * len(ims) + 10, 660), "white"); f = os.path.join(RACINE, "sortie", "atelier", cle + "-planche.jpg"); os.makedirs(os.path.dirname(f), exist_ok=True)
    for k, im in enumerate(ims): im.thumbnail((360, 640)); pl.paste(im, (10 + 370 * k, 10))
    pl.save(f, quality=88); print("planche :", f)


def main(a):
    D = demandes()
    if not a:
        for cle, d in D.items():
            if d["statut"] != "reçue": print(f"{cle} · {d['statut']} · pour le {d['pour']} · {d['titre']} · manque : {', '.join(defauts(d, lieu(cle, d))[1]) or 'rien'}")
        return
    cles = [k for k in D if len(a) == 2 and a[0] == "controler" and k.startswith(a[1])]
    if len(cles) != 1: sys.exit(__doc__)
    d, dossier = D[cles[0]], lieu(cles[0], D[cles[0]])
    if not os.path.isdir(dossier): sys.exit("rien de livré")
    mal, manque = defauts(d, dossier); planche(cles[0], dossier)
    for m in mal: print("✗", m)
    if manque: print("manque :", ", ".join(manque))
    if mal: sys.exit(1)
    print("Livraison bonne" + (", incomplète" if manque else ""))


if __name__ == "__main__": main(sys.argv[1:])
