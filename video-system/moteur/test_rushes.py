#!/usr/bin/env python3
"""Un rush ne sert qu'à une vidéo, quatre lieux au plus par vidéo, une image filmée jamais floutée (demande du propriétaire, 30 décembre 2026)."""
import glob, json, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); lire = lambda f: json.load(open(f, encoding="utf-8"))
T = lire(os.path.join(R, "references", "rushes.json")); place = {}
for sorte in ("films", "reserves", "libres", "jamais"):
    for qui, lot in T[sorte].items():
        for r in (sum(lot.values(), []) if sorte == "films" else lot):
            assert r not in place, f"{r} : {place[r]} et {qui}"; place[r] = qui
for film, lieux in T["films"].items():
    d = glob.glob(os.path.join(R, "projets", film + "-*"))[0]; siens = set(sum(lieux.values(), []))
    assert len(lieux) <= 4, f"{film} : {len(lieux)} lieux"
    for cle, p in lire(d + "/medias/recette.json")["plans"].items(): assert os.path.splitext(p["source"])[0] in siens and "flouter" not in p, f"{film}, « {cle} » : {p['source']} n'est pas à ce film, ou un visage est flouté"
    for i, s in enumerate(lire(d + "/storyboard.json")["scenes"], 1):
        for p in s.get("plans", []): assert not p.get("flou"), f"{film}, scène {i} : image floutée"
print("rushes : tout est bon,", len(T["films"]), "films ;", len(T["libres"]), "lieux encore libres")
