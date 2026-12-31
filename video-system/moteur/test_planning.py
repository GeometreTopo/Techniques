"""Alerte de fin de calendrier et heures de sortie : python3 moteur/test_planning.py"""
import datetime as dt
import json
from planning import HEURES, PC, controler, fin, heures, lire
cal = [{"date": "2027-03-28"}, {"date": "2027-03-30"}]; J = dt.date
assert not fin(cal, J(2027, 2, 26))[0] and fin(cal, J(2027, 2, 28))[0] and fin(cal, J(2027, 3, 21))[0]      # un mois avant, puis chaque semaine
assert not fin(cal + [{"date": "2027-06-29"}], J(2027, 3, 21))[0]                                         # la suite est écrite : plus d'alerte
jours = [{"date": (J(2027, 1, 5) + dt.timedelta(7 * s + d)).isoformat()} for s in range(4) for d in (0, 2, 4, 5)]   # quatre semaines : mardi, jeudi, samedi, dimanche
h = [heures(e["date"], jours) for e in jours]
assert all(len(set(x.values())) == 3 for x in h)                                                          # trois heures différentes le même jour
for r in ("facebook", "instagram", "tiktok"):
    for d in range(4): assert {h[4 * s + d][r] for s in range(4)} == set(HEURES)                          # un même jour passe par les quatre heures en quatre semaines
    for s in range(4): assert {h[4 * s + d][r] for d in range(4)} == set(HEURES)                          # et une semaine aussi
cal = json.loads(lire(PC)); blagues = lambda: [p for p in controler(cal, {}, {}, {}) if "plaisanterie" in p]
assert any(e.get("blague") for e in cal) and not blagues(); cal[10]["blague"] = cal[11]["blague"] = "…"; assert blagues()      # certaines vidéos, jamais deux de suite
voix = lambda: [p for p in controler(cal, {}, {}, {}) if "voix" in p]; dites = [e for e in cal if e.get("voix")]
assert not voix(); dites[2]["voix"] = dites[1]["voix"]; assert any("même voix" in p for p in voix())      # sa répartition, jamais la même voix deux fois de suite
for e in dites: e["voix"] = "Rose"
assert any("il en veut 30 %" in p for p in voix())
print("calendrier : bon")
