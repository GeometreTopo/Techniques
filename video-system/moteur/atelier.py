#!/usr/bin/env python3
"""Atelier partagé (AGENTS.md) : les demandes du studio, les livraisons de GPT.

    python3 video-system/moteur/atelier.py                  les demandes ouvertes et ce qui manque
    python3 video-system/moteur/atelier.py controler 001    GPT, avant de pousser : noms, format, poids, manifeste, position GPS
    python3 video-system/moteur/atelier.py recevoir 001     studio : copie la livraison dans sortie/atelier/, la contrôle, en fait la planche
    python3 video-system/moteur/atelier.py sonner 001       studio : le bip, un commentaire sur la demande de fusion de GPT"""
import glob, io, json, os, re, shutil, subprocess, sys, tarfile

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ATELIER = os.path.join(RACINE, "atelier")
DEPOT, BRANCHE, STUDIO = "GeometreTopo/Techniques", "gpt/atelier", "claude/video-production-system-izs0tn"
NOM = re.compile(r"[a-z0-9][a-z0-9-]*\.(jpg|jpeg|png|webp|mp4|md)|REPONSE\.md|manifeste\.json")


def demandes():
    return {os.path.basename(f)[:-5]: json.load(open(f, encoding="utf-8")) for f in sorted(glob.glob(os.path.join(ATELIER, "demandes", "*.json")))}


def trouver(debut):
    cles = [k for k in demandes() if k.startswith(debut)]
    if len(cles) != 1: sys.exit(f"demande introuvable : {debut}")
    return cles[0]


def lieu(cle, d):
    return "idees" if d["type"] == "idees" else f"livraisons/{cle}"


def defauts(d, dossier):
    """(ce qui empêche de recevoir la livraison, ce qui manque) ; un dossier absent : tout manque."""
    from PIL import Image
    mal, noms = [], sorted(os.listdir(dossier)) if os.path.isdir(dossier) else []
    for n in noms:
        p = os.path.join(dossier, n)
        if not NOM.fullmatch(n): mal.append(f"{n} : nom ou type de fichier refusé (minuscules, tirets, jpg, png, webp ou mp4)"); continue
        if os.path.getsize(p) > (30 if n.endswith("mp4") else 4) * 2**20: mal.append(f"{n} : trop lourd (4 Mo par image, 30 Mo par vidéo)")
        if n.endswith((".md", ".mp4", ".json")): continue
        try:
            with Image.open(p) as im: im.load(); (l, h), gps = im.size, im.getexif().get_ifd(0x8825)
        except Exception as e: mal.append(f"{n} : image illisible ({e.__class__.__name__})"); continue
        if gps: mal.append(f"{n} : position GPS à retirer")
        if min(l, h) < 1024 or d.get("format") != "libre" and not 0.55 <= l / h <= 0.68: mal.append(f"{n} : {l} × {h} ; il faut une image verticale 9:16 ou 2:3, large de 1024 au moins")
    if d["type"] == "idees":
        n = sum(x.endswith(".md") and x not in ("modele.md", "REPONSE.md") for x in noms)
        return mal, [f"{d['nombre'] - n} idées"] if n < d["nombre"] else []
    if medias := {n for n in noms if not n.endswith((".md", ".json"))}:
        try: decrits = {x["filename"] for x in json.load(open(os.path.join(dossier, "manifeste.json"), encoding="utf-8")) if x["prompt"] and x["source_tool"]}
        except (OSError, ValueError, KeyError, TypeError): decrits = set()
        if sans := sorted(medias - decrits): mal.append("manifeste.json : filename, source_tool et prompt à donner pour " + ", ".join(sans))
    la = {os.path.splitext(n)[0] for n in noms if not n.endswith((".md", ".mp4", ".json"))}
    return mal, [i["nom"] for i in d.get("images", []) if i["nom"] not in la]


def recevoir(cle, d):
    if subprocess.run(["git", "fetch", "-q", "origin", BRANCHE], cwd=RACINE, capture_output=True).returncode: sys.exit(f"pas de branche {BRANCHE} : GPT n'a encore rien poussé")
    sortie = os.path.join(RACINE, "sortie", "atelier"); chemin = "video-system/atelier/" + lieu(cle, d); shutil.rmtree(os.path.join(sortie, cle), ignore_errors=True)
    r = subprocess.run(["git", "archive", "FETCH_HEAD", chemin], cwd=os.path.dirname(RACINE), capture_output=True)
    if r.returncode: sys.exit(f"rien de livré pour {cle}")
    with tarfile.open(fileobj=io.BytesIO(r.stdout)) as t:
        for m in t.getmembers():                                            # seulement les fichiers simples du dossier : ni lien, ni sous-dossier
            if m.isfile() and os.path.dirname(m.name) == chemin:
                os.makedirs(os.path.join(sortie, cle), exist_ok=True); open(os.path.join(sortie, cle, os.path.basename(m.name)), "wb").write(t.extractfile(m).read())
    return os.path.join(sortie, cle)


def planche(dossier):
    from PIL import Image
    ims = [Image.open(p).convert("RGB") for p in sorted(glob.glob(os.path.join(dossier, "*"))) if p.endswith((".jpg", ".jpeg", ".png", ".webp"))]
    if not ims: return
    pl = Image.new("RGB", (370 * len(ims) + 10, 660), "white")
    for k, im in enumerate(ims): im.thumbnail((360, 640)); pl.paste(im, (10 + 370 * k, 10))
    pl.save(dossier + "-planche.jpg", quality=88); print("planche :", dossier + "-planche.jpg")


def gh(*a):
    return json.loads(subprocess.run(["gh", "api", *a], check=True, capture_output=True, text=True).stdout or "null")


def sonner(cle, d):
    ouvertes = gh(f"repos/{DEPOT}/pulls?state=open&head={DEPOT.split('/')[0]}:{BRANCHE}")
    if not ouvertes: sys.exit("GPT n'a pas encore ouvert sa demande de fusion (atelier/README.md, « Mise en route »)")
    n = ouvertes[0]["number"]
    if not ouvertes[0]["locked"]: gh("-X", "PUT", f"repos/{DEPOT}/issues/{n}/lock")      # dépôt public : sans verrou, n'importe qui pourrait sonner
    texte = f"🔔 Demande {cle[:3]} : « {d['titre']} », pour le {d['pour']}.\nÀ lire : `video-system/atelier/demandes/{cle}.json`, branche `{STUDIO}`.\n\n---\n_Generated by [Claude Code](https://claude.ai/code)_"
    print("bip envoyé :", gh("-X", "POST", f"repos/{DEPOT}/issues/{n}/comments", "-f", f"body={texte}")["html_url"])


def main(a):
    if not a:
        for cle, d in demandes().items():
            if d["statut"] == "ouverte": print(f"{cle} · pour le {d['pour']} · {d['titre']} · manque : {', '.join(defauts(d, os.path.join(ATELIER, lieu(cle, d)))[1]) or 'rien'}")
        return
    if len(a) != 2 or a[0] not in ("controler", "recevoir", "sonner"): sys.exit(__doc__)
    cle = trouver(a[1]); d = demandes()[cle]
    if a[0] == "sonner": return sonner(cle, d)
    dossier = recevoir(cle, d) if a[0] == "recevoir" else os.path.join(ATELIER, lieu(cle, d))
    if not os.path.isdir(dossier): sys.exit("rien de livré")
    mal, manque = defauts(d, dossier)
    for m in mal: print("✗", m)
    if manque: print("manque :", ", ".join(manque))
    if a[0] == "recevoir": planche(dossier)
    if mal: sys.exit(1)
    print("Livraison bonne" + (", incomplète" if manque else ""))


if __name__ == "__main__": main(sys.argv[1:])
