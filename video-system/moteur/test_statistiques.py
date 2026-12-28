"""Règle de l'élan : python3 moteur/test_statistiques.py"""
import datetime as dt
from statistiques import elan
ici = dt.datetime(2026, 12, 28, 16, tzinfo=dt.timezone(dt.timedelta(hours=1))); il_y_a = lambda j: ici - dt.timedelta(days=j)
v = lambda i, j, vues: {"id": i, "reseau": "Instagram", "quand": il_y_a(j), "vues": vues, "titre": i}
L = [v("a", 20, 100), v("b", 15, 140), v("c", 10, 120), v("d", 8, 90), v("neuve", 1, 900), v("retombee", 5, 800), v("lente", 2, 130)]
avant = {"retombee": (il_y_a(1).isoformat(), 790), "lente": (il_y_a(1).isoformat(), 60)}
r = {x["id"]: oui for x, _, _, oui in elan(L, avant, ici)}
assert r == {"neuve": True, "retombee": False, "lente": False}, r                # 3 fois la médiane ET encore en hausse ; les vieilles ne comptent plus
assert elan(L[-3:], {}, ici) == []                                             # moins de trois vidéos pour comparer : on ne juge pas
print("règle de l'élan : bon")
