"""Contrôle de la perspective du sol (règle et épingle posées sur une image réelle) : python3 moteur/test_sol.py"""
import math
from reel import Reel

v = Reel.__new__(Reel); v._tf = (1.0, 0.0, 0.0, 1080, 1920); S = {"hauteur": 1.55, "focale": 0.793, "horizon": -0.074, "fuite": 0.565}; p = v.au_sol(S)
x, y = p(0, 1e6); assert abs(x - 0.565 * 1080) < 1 and abs(y + 0.074 * 1920) < 1                       # très loin : le point de fuite, sur l'horizon
assert p(0, 1)[1] > p(0, 2)[1] > p(0, 6)[1] > y                                                          # plus loin, plus haut dans l'image
assert math.dist(p(0, 1), p(1, 1)) > 2 * math.dist(p(0, 5), p(1, 5))                                     # et plus petit
pied = Reel.__new__(Reel); pied._tf = (2.0, 100.0, 50.0, 1080, 1920); a, b = p(0.3, 3), pied.au_sol(S)(0.3, 3)
assert abs(b[0] - 2 * (a[0] - 100)) < 1e-6 and abs(b[1] - 2 * (a[1] - 50)) < 1e-6                        # le zoom de l'image emporte la règle
print("perspective du sol : bon")
