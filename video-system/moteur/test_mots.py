"""Découpage des sous-titres « mots » (style Filmé) : python3 moteur/test_mots.py"""
import os, sys
from types import SimpleNamespace as N

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reel import Reel


def groupes(phrase):
    vus = []; mots = phrase.split(); acc = [m.startswith("*") for m in mots]; M = [(m.replace("*", ""), i * 1.0, i + 0.9) for i, m in enumerate(mots)]
    s = N(sb={}, C={"accent": 0}, ecrire_serre=lambda c, texte, *a, **k: vus.append(texte.replace("\u00a0", " "))); c = N(save=lambda: 0, translate=lambda *a: 0, scale=lambda *a: 0, restore=lambda: 0)
    for i in range(len(M)): Reel.mots_centre(s, c, {"_mots": M, "_accent": acc}, i + 0.5)
    return [v for i, v in enumerate(vus) if not i or v != vus[i - 1]]


if __name__ == "__main__":
    if sys.argv[1:]: print(" / ".join(groupes(" ".join(sys.argv[1:])))); sys.exit()
    assert groupes("Il veut un *levé*, et il est prêt à payer.")[:2] == ["Il veut", "un levé"]
    assert "5 août 1974" in " | ".join(groupes("une exploitation d'avant le *5* *août* *1974*, et la nationalité camerounaise."))
    assert all("Géomètre" not in g or "Géomètre Topo" in g for g in groupes("Dites-le à Géomètre Topo, sur WhatsApp."))
    g = groupes("Votre famille occupe cette terre depuis longtemps ? La voie *directe* vers le titre foncier existe.")
    g2 = groupes("« Quartier très *calme* », dit l'annonce. Normal : il n'y a pas encore de *rue* ! Avant de payer."); assert g2[0].startswith("« Quartier") and any(x.endswith("calme »") for x in g2) and any(x.endswith("rue !") for x in g2), g2
    from rendu import Video
    sc = {"_mots": [("Dites-le", 1.0, 1.4), ("à", 1.4, 1.5), ("30", 2.0, 2.4), ("à", 3.0, 3.1)]}
    assert [round(Video.instant(None, sc, s, None), 2) for s in ("@dites-le-0.15", "@30+0.1", "@à#2-0.2", "@dites-le")] == [0.85, 2.1, 2.8, 1.0]
    assert "longtemps ?" in g and any("titre foncier" in x for x in g) and not any(x.split()[-1] in ("le", "la", "vers", "un") for x in g); print("sous-titres mot à mot : bon")
