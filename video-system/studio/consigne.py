"""Une scène en une phrase devient une consigne complète : ce que Higgsfield, l'agent de Flow et Nano Banana font sans le dire.
python3 studio/consigne.py "@geometre stands still, his right hand closed around @canne, which touches @borne on @terre" [--pour flow] [-o consigne.txt]

« @nom » appelle un élément de elements.json, comme les « ingrédients » de Flow ou « @Image1 » de Muse : nommé dans l'action, puis décrit par sa fiche, toujours la même.
Écrite en anglais, langue des modèles. Ce qui manque (décor, caméra, lumière) est complété, et la commande le dit.
--pour nous (défaut, image.py) | nano-banana | flow | muse : la même scène dans la langue de chaque service, avec les images à joindre et les gestes à faire à la main."""
import argparse, json, re
from pathlib import Path

ICI = Path(__file__).resolve().parent
ELEMENTS = json.loads((ICI / "elements.json").read_text())
MOUVEMENTS = json.loads((ICI / "mouvements.json").read_text())
DEFAUTS = {"decor": "@quartier, softly out of focus", "camera": "full-frame camera, 35 mm lens held at waist height",
           "lumiere": "late-morning sun from the left, soft real shadows"}
A_LA_MAIN = {  # ce que le propriétaire fait lui-même : ces services n'ont pas d'accès gratuit par programme
    "nano-banana": "labs.google/flow, Nouveau projet, Image, Nano Banana 3, format 9:16 (20 images par jour, sans crédit)",
    "flow": "labs.google/flow, Nouveau projet, Vidéo, Omni Flash 1.2, Portrait, {duree} s, une seule sortie (3 crédits la seconde, 50 crédits par jour)",
    "muse": "application Muse, vidéo, 9:16, {duree} s"}


def ecrire(scene, decor=None, camera=None, lumiere=None, mouvement=None, duree=6, pour="nous"):
    """Renvoie {"consigne", "images" à joindre, "complete" d'office, "remarques", "a_la_main"}."""
    if pour != "nous" and pour not in A_LA_MAIN: raise SystemExit(f"Service inconnu : {pour} (nous, {', '.join(A_LA_MAIN)})")
    if mouvement and mouvement not in MOUVEMENTS: raise SystemExit(f"Mouvement inconnu : {mouvement} ({', '.join(MOUVEMENTS)})")
    film = pour in ("flow", "muse"); donne = {"decor": decor, "camera": camera, "lumiere": lumiere}
    complete = [k for k, v in donne.items() if not v]
    d = {k: v or DEFAUTS[k] for k, v in donne.items()}
    if film and not mouvement: mouvement = "avancee"; complete.append("mouvement")
    remarques, vus = [], []

    def element(m):
        nom = m.group(1)
        if nom not in ELEMENTS: raise SystemExit(f"Élément inconnu : @{nom} ({', '.join('@' + e for e in ELEMENTS)})")
        if nom in vus: return ELEMENTS[nom]["court"]
        vus.append(nom); return ELEMENTS[nom]["nom"]

    ouvrir = lambda t: re.sub(r"@([a-z]+)", element, t.strip().rstrip("."))
    phrases = lambda t: re.sub(r"(^|[.!?] +)([a-z])", lambda m: m.group(1) + m.group(2).upper(), ouvrir(t)) + "."
    for t in (scene, *[v for v in donne.values() if v]):
        if re.search(r"\b(no|not|never|without)\b", t, re.I): remarques.append(f"« {t[:50]}… » : nommer ce que l'on veut voir, pas ce que l'on refuse (le nommer le fait apparaître)")
        if re.search(r"[àâçéèêëîïôùûœ]", t): remarques.append(f"« {t[:50]}… » : écrire en anglais")
    corps = [phrases(scene)]
    corps += [ELEMENTS[e]["fiche"] for e in vus if "fiche" in ELEMENTS[e]]      # l'action d'abord, puis la fiche de chacun
    fond = "Background: " + ouvrir(d["decor"]) + "."
    style = "natural documentary style, " + ouvrir(d["camera"]) + ", " + ouvrir(d["lumiere"]) + ", true skin and fabric texture"
    images = [(e, i) for e in vus for i in ELEMENTS[e].get("images", [])] if pour != "nous" else []
    if film:                                  # guides officiels : un seul plan, demandé en toutes lettres ; sons voulus décrits ; 10 s au mieux
        en = MOUVEMENTS[mouvement]["en"]
        l = [f"One single continuous {duree}-second vertical shot, photorealistic, {style}. Camera: {en}.", *corps, fond,
             "Sound design: light wind and distant neighbourhood ambience only, no speech, no music.", "All surfaces are plain, without lettering."]
        if not 3 <= duree <= 10: remarques.append("durée : 3 à 10 s, au-delà les modèles perdent le fil")
    else:
        l = [f"Photorealistic vertical 9:16 photograph in {style}.", *corps, fond, "All surfaces are plain, without lettering."]
    if images:
        nom = "@Image{}" if pour == "muse" else "Image {}"
        l.insert(1, "References: " + "; ".join(f"{nom.format(n)} is only for {ELEMENTS[e].get('sert', e)}" for n, (e, _) in enumerate(images, 1)) + ".")
    return {"consigne": "\n".join(l), "images": [i for _, i in images], "complete": complete, "remarques": remarques,
            "a_la_main": A_LA_MAIN[pour].format(duree=duree) if pour in A_LA_MAIN else None}


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0]); p.add_argument("scene")
    for k, v in DEFAUTS.items(): p.add_argument("--" + k, help=f"défaut : {v}")
    p.add_argument("--mouvement", choices=MOUVEMENTS); p.add_argument("--duree", type=int, default=6)
    p.add_argument("--pour", default="nous", choices=["nous", *A_LA_MAIN]); p.add_argument("-o", "--sortie")
    a = p.parse_args(); r = ecrire(a.scene, a.decor, a.camera, a.lumiere, a.mouvement, a.duree, a.pour)
    if a.sortie: Path(a.sortie).write_text(r["consigne"] + "\n")
    print(r["consigne"]); print(json.dumps({k: v for k, v in r.items() if k != "consigne" and v}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
