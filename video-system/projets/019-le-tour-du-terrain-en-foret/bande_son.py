"""019 · bande-son sans voix : forêt, pas, bip à chaque borne ; un instrument de plus à chaque borne, tout l'ensemble quand le plan se ferme.

  bash projets/019-…/sons.sh                                             bruitages (Earshot)
  ~/lemo-opuscar/.venv/bin/python projets/019-…/bande_son.py             -> audio/mixage.mp3 (« mixage » du storyboard)

Sol majeur, 108 à la minute."""
import json, math, os, sys

P = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(P, "..", "..", "moteur")); B = 60 / 108
PAS = 0.82                                                                      # durée d'un pas à l'image (mesurée sur le casque, qui descend à chaque pas)


def mix():
    from orchestre import orchestre
    sb = json.load(open(os.path.join(P, "storyboard.json"), encoding="utf-8")); sc = sb["scenes"][0]; carnet = next(e for e in sc["elements"] if e["type"] == "carnet"); L = carnet["leves"]; plein = carnet["grand"]
    avant, fin = sb.get("avant", 0.35), sb.get("fin", 2.5); tot = avant + sc["duree"] + fin; o = orchestre(tot, os.path.join(P, "sons"), 19)
    pose, son, nappe, note, pied, mains, grain, impact, SR, np = o.pose, o.son, o.nappe, o.note, o.pied, o.mains, o.grain, o.impact, o.SR, o.np
    kal = lambda p, t, v=0.6, g=0.9, pan=0.25: (pose("musique", note("kalimba", p, 1.4, v), t, g, pan), pose("salle", note("kalimba", p, 1.4, v), t, g * 0.3, pan))
    mar = lambda p, t, v=0.55, g=0.7, pan=-0.2, d=0.9: pose("musique", note("marimba", p, d, v), t, g, pan)
    bas = lambda p, t, v=0.75, g=1.0, d=0.8: pose("musique", note("upright_bass_pizz", p, d, v), t, g)
    for n, g in (("oiseaux", 0.30), ("vent", 0.06)):
        x, _ = o.sf.read(os.path.join(P, "sons", n + ".wav")); x = x if x.ndim > 1 else np.stack([x, x], 1)
        x = np.tile(x, (math.ceil(tot * SR / len(x)), 1))[:int(tot * SR)].copy(); pose("ambiance", x * o.env(len(x), 0.05, 0.8)[:, None], 0, g)
    G = (("G1", "D2", ["B3", "D4", "G4", "B4"]), ("E2", "B1", ["B3", "E4", "G4", "B4"]), ("C2", "G2", ["C4", "E4", "G4", "C5"]), ("D2", "A1", ["A3", "D4", "F#4", "A4"]))
    i = 0; dernier = plein + math.floor((tot - 1.3 - plein) / B) * B
    while i * B < dernier - 0.05:
        t = i * B; r1, r5, acc = G[(i // 4) % 4]; e = sum(t >= v - 0.05 for v in L)                    # e : bornes déjà relevées, donc instruments en jeu
        for j, k in enumerate(((0, 2), (3, 1), (2, 3), (1, 2))[i % 4]): kal(acc[k], t + j * B / 2, 0.62 if j == 0 else 0.48, 0.85)
        if e >= 2 and i % 2 == 0: bas(r5 if i % 4 == 2 else r1, t, 0.75, 0.95)
        if e >= 3: grain(t, 0.42, 0.34); grain(t + B / 2, 0.3, 0.28)
        if e >= 4: mar(acc[0], t + B / 2, 0.5, 0.55); (pied(t, 0.7, 0.5) if i % 2 == 0 else mains(t, 0.5, 0.42))
        if e >= 5: mar(acc[2], t + 0.75 * B, 0.42, 0.5); mar(acc[3], t + 0.25 * B, 0.4, 0.45, 0.2)
        i += 1
    plans = sc["plans"] + [{"debut": sc["duree"]}]                               # pas dans les feuilles, seulement dans les plans où il marche
    for p, q in zip(plans, plans[1:]):
        for n in range(int((q["debut"] - p["debut"] - 0.3) / PAS) + 1 if any(m in p["fichier"] for m in ("marche", "layon")) else 0):
            son("pas", p["debut"] + 0.15 + PAS * n, 0.24, (-0.2, 0.2)[n % 2], dur=0.45, vit=0.95 + 0.08 * (n % 3))
    for j, t in enumerate(L[:4]): son("canne", t - (0.24 if j == 1 else 0), 0.55 if j == 1 else 0.42, 0.15); son("bip", t + 0.03, 0.30, -0.35, vit=1.0 + 0.06 * j); impact(t, 0.35)
    impact(L[4], 0.8); son("fini", L[4] + 0.05, 0.34, -0.2, pic=False); son("vif", plein + 0.1, 0.26); son("scintille", plein + 0.5, 0.18, pic=False)
    pied(dernier, 0.9, 0.9); mains(dernier, 0.8, 0.8); bas("G1", dernier, 0.9, 1.1, 1.6); [(kal(p, dernier + 0.05 * j, 0.7, 1.0), mar(p, dernier + 0.05 * j, 0.6, 0.8, d=1.6)) for j, p in enumerate(("G4", "B4", "D5", "G5"))]
    nappe(["G1", "D2", "G2", "B2"], dernier, tot - dernier + 0.3, 0.030, (800, 260), 0.02, 0.9)
    o.finir([], [(0.0, tot)], os.path.join(P, "audio", "mixage.mp3"))


if __name__ == "__main__": mix()
