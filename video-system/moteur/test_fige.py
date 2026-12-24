#!/usr/bin/env python3
"""Vérifie le style « figé » : chaque pose a son image, le décor défile sans à-coup, la 017 se dessine sans déclencheur perdu."""
import contextlib, glob, io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fige, rendu

for f in glob.glob(os.path.join(fige.PERSOS, "*", "poses.json")):
    d = json.load(open(f, encoding="utf-8")); images = {os.path.basename(p)[:-4] for p in glob.glob(os.path.join(os.path.dirname(f), "*.png"))}
    assert set(d["poses"]) == images, f; assert d["reference"] == max(p["hauteur"] for p in d["poses"].values()), f

erreurs = io.StringIO()
with contextlib.redirect_stderr(erreurs):
    v = rendu.Video(os.path.join(rendu.RACINE, "projets", "017-la-question-a-grand-pere"), brouillon=True)
    sc = {"_duree": 5.0, "_mots": [], "defile": {"px": 1500}}; pas = [v.defilement(sc, 5 * i / 100) for i in range(101)]
    assert pas[0] == 0 and abs(pas[-1] - 1500) < 1e-6 and all(b >= a for a, b in zip(pas, pas[1:])) and max(b - a for a, b in zip(pas, pas[1:])) < 20
    for i, s in enumerate(v.scenes): assert v.image_scene(i, s["_duree"] * 0.9).shape == (960, 540, 4)
assert "introuvable" not in erreurs.getvalue(), erreurs.getvalue()
print("style figé : tout est bon")
