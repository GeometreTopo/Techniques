"""Contrôle du calage des mots sur les silences : python3 moteur/test_voix.py"""
from voix import _recaler

# « se voit. » [pause 1,00-1,70] « Un piège » : la transcription fait commencer « Un » dans la pause
dits = [("voit.", 0.80, 1.20), ("Un", 1.24, 1.85), ("piège", 1.85, 2.30)]
assert _recaler(dits, [(1.00, 1.70)]) == [("voit.", 0.80, 1.00), ("Un", 1.70, 1.85), ("piège", 1.85, 2.30)]
# « Un » garde le temps d'être dit avant « piège »
assert _recaler([("Un", 1.24, 1.71), ("piège", 1.71, 2.30)], [(1.00, 1.70)])[1][1] == 1.81
# un silence loin avant le premier mot (souffle entre les deux) et un silence après le dernier ne déplacent rien
assert _recaler(dits, [(0.0, 0.05), (2.40, 3.00)]) == dits
print("calage des mots : bon")
