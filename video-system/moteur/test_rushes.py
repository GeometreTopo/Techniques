#!/usr/bin/env python3
"""Un rush ne sert qu'à une vidéo, quatre lieux au plus par vidéo, une image filmée jamais floutée, une vraie borne à l'écran quand la voix dit « borne », aucune parcelle tracée sur
une photo (demandes du propriétaire, 30 et 31 décembre 2026)."""
import glob, json, os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); lire = lambda f: json.load(open(f, encoding="utf-8"))
T = lire(os.path.join(R, "references", "rushes.json")); place = {}
for sorte in ("films", "reserves", "libres", "jamais"):
    for qui, lot in T[sorte].items():
        for r in (sum(lot.values(), []) if sorte == "films" else lot):
            assert r not in place, f"{r} : {place[r]} et {qui}"; place[r] = qui
for film, lieux in T["films"].items():
    d = glob.glob(os.path.join(R, "projets", film + "-*"))[0]; siens = set(sum(lieux.values(), []))
    assert len(lieux) <= 4, f"{film} : {len(lieux)} lieux"
    plans = lire(d + "/medias/recette.json")["plans"]
    for cle, p in plans.items(): assert os.path.splitext(p["source"])[0] in siens and "flouter" not in p, f"{film}, « {cle} » : {p['source']} n'est pas à ce film, ou un visage est flouté"
    for i, s in enumerate(lire(d + "/storyboard.json")["scenes"], 1):
        for p in s.get("plans", []): assert not p.get("flou"), f"{film}, scène {i} : image floutée"
        assert f"{film}-{i}" in T["contour"]["schemas"] or all(e["type"] != "contour" for e in s.get("elements", [])), f"{film}, scène {i} : parcelle tracée sur une vraie image"
        if re.search(r"\bborn(e|es|é|ée|ées|er|age)\b", s.get("sous_titre", ""), re.I) and f"{film}-{i}" not in T["bornes"]["sans_borne"]:
            vus = {os.path.splitext(plans[os.path.splitext(os.path.basename(p["fichier"]))[0]]["source"])[0] for p in s["plans"]}
            assert vus & set(T["bornes"]["visibles"]), f"{film}, scène {i} : on dit « borne », on n'en voit pas ({sorted(vus)})"
print("rushes : tout est bon,", len(T["films"]), "films ;", len(T["libres"]), "lieux encore libres")
