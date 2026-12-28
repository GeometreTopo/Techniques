"""Alerte de fin de calendrier et heures de sortie : python3 moteur/test_planning.py"""
import datetime as dt
from planning import HEURES, fin, heures
cal = [{"date": "2027-03-28"}, {"date": "2027-03-30"}]; J = dt.date
assert not fin(cal, J(2027, 2, 26))[0] and fin(cal, J(2027, 2, 28))[0] and fin(cal, J(2027, 3, 21))[0]      # un mois avant, puis chaque semaine
assert not fin(cal + [{"date": "2027-06-29"}], J(2027, 3, 21))[0]                                         # la suite est écrite : plus d'alerte
jours = [{"date": (J(2027, 1, 5) + dt.timedelta(7 * s + d)).isoformat()} for s in range(4) for d in (0, 2, 4, 5)]   # quatre semaines : mardi, jeudi, samedi, dimanche
h = [heures(e["date"], jours) for e in jours]
assert all(len(set(x.values())) == 3 for x in h)                                                          # trois heures différentes le même jour
for r in ("facebook", "instagram", "tiktok"):
    for d in range(4): assert {h[4 * s + d][r] for s in range(4)} == set(HEURES)                          # un même jour passe par les quatre heures en quatre semaines
    for s in range(4): assert {h[4 * s + d][r] for d in range(4)} == set(HEURES)                          # et une semaine aussi
print("calendrier : bon")
