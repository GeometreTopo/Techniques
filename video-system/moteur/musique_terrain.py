#!/usr/bin/env python3
"""Petite musique originale des vidéos « Filmé », posée sur le son du terrain : la kalimba d'abord, un instrument de plus à chaque coupe, un silence
juste avant la réponse, puis tout l'ensemble et un dernier accord.

    python3 moteur/medias.py son projets/<p> --sources DOSSIER                      audio/terrain.mp3
    ~/lemo-opuscar/.venv/bin/python moteur/musique_terrain.py projets/<p>           audio/mixage.mp3 (« mixage » du storyboard)

Lit storyboard.json : durée, coupes des plans, « revele » (seconde de la réponse, le temps fort tombe dessus). Le numéro du projet choisit l'air."""
import json, math, os, subprocess, sys

ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
AIRS = ((104, (("G1", "D2", "B3 D4 G4 B4"), ("E2", "B1", "B3 E4 G4 B4"), ("C2", "G2", "C4 E4 G4 C5"), ("D2", "A1", "A3 D4 F#4 A4"))),
        (96, (("D2", "A1", "A3 D4 F4 A4"), ("Bb1", "F2", "Bb3 D4 F4 Bb4"), ("F1", "C2", "A3 C4 F4 A4"), ("C2", "G1", "G3 C4 E4 G4"))),
        (112, (("A1", "E2", "A3 C#4 E4 A4"), ("F#1", "C#2", "A3 C#4 F#4 A4"), ("D2", "A1", "A3 D4 F#4 A4"), ("E2", "B1", "G#3 B3 E4 G#4"))),
        (100, (("E2", "B1", "G3 B3 E4 G4"), ("C2", "G1", "G3 C4 E4 G4"), ("G1", "D2", "B3 D4 G4 B4"), ("D2", "A1", "A3 D4 F#4 A4"))))


def composer(projet):
    from orchestre import orchestre
    sb = json.load(open(os.path.join(projet, "storyboard.json"), encoding="utf-8")); sc = sb["scenes"][0]; tot = sc["duree"]; R = sb["revele"]; num = sb["graine"]
    tempo, air = AIRS[num % len(AIRS)]; B = 60 / tempo; o = orchestre(tot, "", num); coupes = [p["debut"] for p in sc["plans"]][1:3] + [R, R]
    brut = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(projet, "audio", "terrain.mp3"), "-f", "f32le", "-ac", "2", "-ar", str(o.SR), "-"], capture_output=True, check=True).stdout
    o.pose("ambiance", o.np.frombuffer(brut, o.np.float32).reshape(-1, 2), 0, 1.0)
    kal = lambda p, t, v: (o.pose("musique", o.note("kalimba", p, 1.4, v), t, 0.9, 0.25), o.pose("salle", o.note("kalimba", p, 1.4, v), t, 0.28, 0.25))
    mar = lambda p, t, v, pan=-0.2, d=0.9: o.pose("musique", o.note("marimba", p, d, v), t, 0.6, pan)
    bas = lambda p, t, d=0.8: o.pose("musique", o.note("upright_bass_pizz", p, d, 0.75), t, 1.0)
    t0 = R % B - B; fin = R + math.floor((tot - 1.5 - R) / B) * B; n = round((R - t0) / B)      # la grille tombe sur la réponse
    for i in range(round((fin - t0) / B)):
        t = t0 + i * B; r1, r5, acc = air[((i - n) // 4) % 4]; acc = acc.split(); plein = t >= R - 0.01
        if t < 0 or R - 1.6 * B < t < R - 0.01: continue                                            # un temps et demi de silence avant la réponse
        for j, k in enumerate(((0, 2), (3, 1), (2, 3), (1, 2))[i % 4]): kal(acc[k], t + j * B / 2, 0.62 if j == 0 else 0.48)
        if t >= coupes[0]: o.grain(t, 0.40, 0.30); o.grain(t + B / 2, 0.28, 0.24)
        if t >= coupes[1] and i % 2 == 0: bas(r5 if i % 4 == 2 else r1, t)
        if plein: mar(acc[0], t + B / 2, 0.5); mar(acc[2], t + 0.75 * B, 0.42, 0.2); (o.pied(t, 0.65, 0.45) if (i - n) % 2 == 0 else o.mains(t, 0.45, 0.36))
    r1, _, acc = air[0]; o.pied(fin, 0.8, 0.7); bas(r1, fin, 1.6)
    for j, p in enumerate(acc.split()): kal(p, fin + 0.05 * j, 0.68); mar(p, fin + 0.05 * j, 0.55, d=1.6)
    o.finir([], [(0.0, tot)], os.path.join(projet, "audio", "mixage.mp3"))


if __name__ == "__main__": composer(sys.argv[1])
