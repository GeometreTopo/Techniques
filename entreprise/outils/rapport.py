"""Produit un rapport d'intervention en PDF.   python3 rapport.py RAPPORT.json SORTIE.pdf
Les photos sont des chemins relatifs au fichier JSON."""
import json
import sys
from pathlib import Path

from reportlab.lib.units import mm

import commun
from mise_en_page import G, T, P, ecrire, entete, espace, image, tableau

CHAMPS = ("id", "projet", "lieu", "date_intervention", "objet", "intervenants", "sections", "conclusion")


def manques(r, source):
    e = [f"champ vide : {c}" for c in CHAMPS if not r.get(c)]
    for p in r.get("photos", []):
        if not (Path(source).parent / p.get("fichier", "")).is_file():
            e.append(f"photo introuvable : {p.get('fichier')}")
        if not p.get("legende"):
            e.append("photo sans légende")
    return e


def produire(r, source, sortie):
    flux = entete(r.get("signataire"))
    if r.get("fictif"):
        flux += [P("EXEMPLE FICTIF, SANS VALEUR", T)]
    flux += [P("RAPPORT TECHNIQUE D'INTERVENTION", T), P(r["objet"], G),
             P(f"Rapport n° {r['id']}"), P(f"Projet : {r['projet']}"), P(f"Lieu : {r['lieu']}"),
             P(f"Date d'intervention : {r['date_intervention']}"), espace(),
             tableau([[P("Intervenant", G), P("Rôle", G)]]
                     + [[P(i["nom"]), P(i["role"])] for i in r["intervenants"]], [60 * mm, 110 * mm])]
    sections = r["sections"] + [{"titre": "Conclusion", "texte": r["conclusion"]}]
    for n, s in enumerate(sections, 1):
        flux += [espace(), P(f"{n}. {s['titre']}", G)]
        if s.get("texte"):
            flux.append(P(s["texte"]))
        flux += [P(f"• {x}") for x in s.get("points", [])]
    for n, p in enumerate(r.get("photos", []), 1):
        flux += [espace(), image(Path(source).parent / p["fichier"], 170 * mm, 100 * mm),
                 P(f"Photo {n} : {p['legende']}")]
    flux += [espace(8), P("Signature : ______________________    Date : ______________________")]
    ecrire(sortie, f"Rapport {r['id']}", flux)


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    source, sortie = Path(sys.argv[1]), Path(sys.argv[2])
    r = json.loads(source.read_text(encoding="utf-8"))
    e = manques(r, source)
    if not r.get("fictif") and (commun.dans_le_depot(source) or commun.dans_le_depot(sortie)):
        e.append("rapport réel dans le dépôt public")
    if e:
        sys.exit("Rapport refusé :\n- " + "\n- ".join(e))
    produire(r, source, sortie)
    print(sortie)


if __name__ == "__main__":
    main()
