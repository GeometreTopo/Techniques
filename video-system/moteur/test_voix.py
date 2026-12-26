"""Contrôle du calage des mots sur les silences : python3 moteur/test_voix.py"""
from voix import _recaler, _silence_entre

# « se voit. » [pause 1,00-1,70] « Un piège » : la transcription fait commencer « Un » dans la pause
dits = [("voit.", 0.80, 1.20), ("Un", 1.24, 1.85), ("piège", 1.85, 2.30)]
assert _recaler(dits, [(1.00, 1.70)]) == [("voit.", 0.80, 1.00), ("Un", 1.70, 1.85), ("piège", 1.85, 2.30)]
# « Un » garde le temps d'être dit avant « piège »
assert _recaler([("Un", 1.24, 1.71), ("piège", 1.71, 2.30)], [(1.00, 1.70)])[1][1] == 1.81
# un silence loin avant le premier mot (souffle entre les deux) et un silence après le dernier ne déplacent rien
assert _recaler(dits, [(0.0, 0.05), (2.40, 3.00)]) == dits
# « … du terrain ? » [2,60-3,20] « Sous le matelas ? » « Dans la valise ? » enchaînés sans silence : ne pas couper dans celui d'avant
assert _silence_entre([(2.60, 3.20)], 3.95, 4.10, 3.24, 5.11) is None
assert _silence_entre([(2.60, 3.20), (6.30, 6.88)], 6.26, 6.90, 5.25, 12.02) == (6.30, 6.88)
print("calage des mots : bon")
