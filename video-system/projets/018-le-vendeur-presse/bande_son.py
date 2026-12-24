"""018 · bande-son : voix, musique et bruitages posés sur l'image -> audio/mixage.mp3 (« mixage » du storyboard).

  bash projets/018-…/sons.sh                                             bruitages (Earshot)
  python3 projets/018-…/bande_son.py chrono                              instants des scènes et des mots (chrono.json)
  ~/lemo-opuscar/.venv/bin/python projets/018-…/bande_son.py mix

La mineur, 126 à la minute : tic-tac et marimba pressés tant que le vendeur est là. Tout s'arrête sur « notaire » ; il s'enfuit ; la musique passe
en do majeur et marche tranquillement avec l'honnête vendeuse."""
import json, math, os, sys

P = os.path.dirname(os.path.abspath(__file__)); CHRONO = os.path.join(P, "chrono.json"); sys.path.insert(0, os.path.join(P, "..", "..", "moteur")); B = 60 / 126


def chrono():
    import rendu
    v = rendu.Video(P); r = []
    for i, s in enumerate(v.scenes):
        r.append({"debut": s["_debut"], "duree": s["_duree"], "voix": [os.path.relpath(s["_audio"], P), s["_debut"] + s["_voix"]],
                  "mots": [[rendu.normalise(m), round(s["_debut"] + a, 3)] for m, a, _ in s["_mots"] if rendu.normalise(m)]})
        print(f"{i + 1:2d}  {s['_debut']:6.2f}  {s['_duree']:5.2f}  " + " ".join(f"{m}:{a - s['_debut']:.2f}" for m, a in r[-1]["mots"]))
    json.dump({"total": v.total, "scenes": r}, open(CHRONO, "w", encoding="utf-8"), ensure_ascii=False, indent=0); print("total", round(v.total, 2))


def mix():
    from orchestre import orchestre
    C = json.load(open(CHRONO, encoding="utf-8")); tot = C["total"]; o = orchestre(tot, os.path.join(P, "sons"), 18)
    pose, son, nappe, note, pied, mains, grain, impact, SR, np = o.pose, o.son, o.nappe, o.note, o.pied, o.mains, o.grain, o.impact, o.SR, o.np
    T = lambda i: C["scenes"][i - 1]["debut"]
    W = lambda i, mot, dt=0.0: next(a for m, a in C["scenes"][i - 1]["mots"] if m == mot) + dt
    kal = lambda p, t, v=0.6, g=0.9, pan=0.25: (pose("musique", note("kalimba", p, 1.4, v), t, g, pan), pose("salle", note("kalimba", p, 1.4, v), t, g * 0.3, pan))
    mar = lambda p, t, v=0.6, g=0.8, pan=-0.2, d=0.8: pose("musique", note("marimba", p, d, v), t, g, pan)
    bas = lambda p, t, v=0.75, g=1.0, d=0.7: pose("musique", note("upright_bass_pizz", p, d, v), t, g)
    def fond(n, g, a, z):
        x, _ = o.sf.read(os.path.join(P, "sons", n + ".wav")); x = x if x.ndim > 1 else np.stack([x, x], 1)
        x = np.tile(x, (max(1, math.ceil((z - a) * SR / len(x))), 1))[:int((z - a) * SR)].copy(); pose("ambiance", x * o.env(len(x), 0.1, 0.25)[:, None], a, g)

    def presse(a, z, plein=1.0, vite=False):
        """Le vendeur : horloge, contrebasse et marimba sur la pointe des pieds."""
        riff = (("A3", "C4", "E4", "C4"), ("A3", "D4", "F4", "D4"), ("G#3", "B3", "E4", "B3"), ("A3", "C4", "E4", "A4")); i = 0
        while a + i * B / 2 < z - 0.08:
            t = a + i * B / 2; m = riff[(i // 8) % 4]
            son("tic", t, (0.30 if i % 2 == 0 else 0.20) * plein, 0.35, dur=0.12, vit=1.0 if i % 2 == 0 else 1.22)
            if vite: son("chrono", t + B / 4, 0.16 * plein, -0.35, dur=0.1)
            if i % 2 == 0: bas(("A1", "A1", "E1", "A1")[(i // 8) % 4] if i % 4 == 0 else ("E2", "D2", "B1", "E2")[(i // 8) % 4], t, 0.7, 0.85 * plein, 0.4)
            mar(m[i % 4], t, 0.55 if i % 2 == 0 else 0.42, 0.62 * plein, d=0.35)
            if vite and i % 2 == 1: kal(m[(i + 1) % 4][:-1] + "5", t, 0.4, 0.4 * plein)
            i += 1

    G = {"C": ("C2", "G2", ["C4", "E4", "G4", "C5"]), "F": ("F1", "C2", ["C4", "F4", "A4", "C5"]), "G": ("G1", "D2", ["B3", "D4", "G4", "B4"]), "Am": ("A1", "E2", ["C4", "E4", "A4", "C5"])}
    def marche(a, z, plein=1.0, percussions=True, depart=0):
        i = 0
        while a + i * B < z - 0.12:
            t = a + i * B; r1, r5, acc = G[("C", "G", "Am", "F")[(depart + i // 4) % 4]]
            for j, k in enumerate(((0, 2), (3, 1), (2, 3), (1, 2))[i % 4]): kal(acc[k], t + j * B / 2, 0.62 if j == 0 else 0.5, 0.8 * plein)
            if i % 2 == 0: mar(acc[0], t, 0.55, 0.65 * plein); mar(acc[2], t + 0.75 * B, 0.42, 0.45 * plein); bas(r5 if i % 4 == 2 else r1, t, 0.75, 0.9 * plein)
            if percussions:
                grain(t, 0.4, 0.32); grain(t + B / 2, 0.3, 0.26)
                if i % 2 == 0: pied(t, 0.7, 0.5)
                else: mains(t, 0.5, 0.42)
            i += 1

    # 1 et 2 : le réveil, le tic-tac, l'argent, l'heure
    son("sonnerie", 0.0, 0.30, 0.45, pic=False, dur=0.75, vit=1.25); presse(0.05, T(2), 0.9)
    son("vif", W(1, "cette", -0.05), 0.22); presse(T(2), T(3), 1.0, vite=True)
    son("bulle", T(2) + 0.02, 0.34); q = W(2, "liquide"); son("caisse", q - 0.05, 0.34, pic=False, dur=1.1); son("pieces", q + 0.02, 0.30, 0.3); impact(W(2, "en"), 0.45)
    s = W(2, "soir"); son("sonnerie", s - 0.12, 0.46, 0.3, pic=False, dur=T(3) - s + 0.1, vit=1.3); impact(W(2, "ce"), 0.45)
    # 3 : la phrase ; tout s'arrête sur « notaire »
    n = W(3, "notaire"); presse(T(3), n - 0.22, 0.75); son("bulle", W(3, "d'accord", -0.18), 0.34, vit=0.85)
    impact(n, 1.0); son("coup_bois", n, 0.4); [mar(p, n + 0.02, 0.8, 0.9, d=1.6) for p in ("E3", "G#3", "B3")]
    for i in range(3): son("tic", n + 0.62 + 0.3 * i, 0.26, 0.35, dur=0.12, vit=1.0 if i % 2 == 0 else 1.22) if n + 0.62 + 0.3 * i < T(4) + 0.4 else None
    # 4 : il détale
    d = W(4, "disparait"); mar("E4", W(4, "lui"), 0.7, 0.8); mar("F4", W(4, "lui", 0.16), 0.7, 0.8)
    for i in range(9): son("pas", d - 0.02 + 0.062 * i, 0.42 * 0.86 ** i, min(1, 0.3 + 0.09 * i), dur=0.16, vit=1.15 + 0.03 * i)
    son("file", d + 0.06, 0.62, 0.5); son("pouf", d + 0.10, 0.60, 0.35); impact(d + 0.10, 0.55); son("souffle_air", d + 0.16, 0.24, 0.3, pic=False, dur=1.4)
    for i, p in enumerate(("A5", "G5", "E5", "D5", "C5", "A4", "G4", "E4")): kal(p, d + 0.16 + 0.055 * i, 0.55 - 0.03 * i, 0.7, 0.2 + 0.08 * i)
    son("vif", d + 0.81, 0.32, 0.4)
    # 5 et 6 : l'honnête vendeuse, le notaire, la loi
    marche(T(5), W(6, "c'est") - 0.05, 1.0); k = 0
    while T(5) + 0.24 * k < T(6) - 0.05: son("pas", T(5) + 0.24 * k, 0.17, (-0.45, 0.35)[k % 2], dur=0.2, vit=0.95 + 0.12 * (k % 2)); k += 1
    son("clochette", T(6) - 0.12, 0.26, 0.3, dur=1.2); z = W(6, "nulle"); son("tampon", z, 0.75); impact(z, 0.8)
    l = W(6, "c'est"); son("page", l, 0.42, pic=False); son("feutre", W(6, "loi", 0.05), 0.34); nappe(["F1", "C2", "A2"], l - 0.05, T(7) - l + 0.1, 0.030, (240, 700), 0.1, 0.2)
    for i, p in enumerate(("F4", "A4", "C5", "G4", "B4", "D5")): kal(p, l + 0.05 + i * B / 2 + (0.0 if i < 3 else 0.3), 0.5, 0.75)
    # 7 : un billet, puis deux
    marche(T(7), W(7, "double") - 0.1, 0.95, depart=1); v = W(7, "virement"); son("scintille", v + 0.12, 0.20, -0.4, pic=False); son("presse_m", v + 0.2, 0.4, -0.4)
    e = W(7, "en"); son("presse_m", W(7, "liquide", 0.2), 0.4, 0.4); x = W(7, "double"); impact(x, 1.15); son("caisse", x - 0.05, 0.42, 0.3, pic=False, dur=1.5); son("pieces", x + 0.05, 0.34, 0.4)
    nappe(["A1", "E2", "C3"], x, T(8) - x + 0.1, 0.038, (420, 200), 0.02, 0.25); [mar(p, x + 0.02, 0.8, 0.9, d=1.4) for p in ("A2", "E3", "A3")]
    # 8 : le vrai terrain, dehors
    fond("oiseaux", 0.26, T(8), T(9)); fond("vent", 0.07, T(8), T(9)); marche(T(8), T(9) - 0.05, 0.85, percussions=False, depart=3); y = W(8, "verifier"); son("appareil", y + 0.05, 0.34, -0.3); impact(W(8, "faites"), 0.5)
    # 9 : le contact et l'accord final
    g = W(9, "geometre"); w = W(9, "whatsapp"); fin = T(9) + math.floor((w + 0.85 - T(9)) / (2 * B)) * 2 * B; marche(T(9), fin, 1.05); impact(g, 0.6)
    son("tampon", W(9, "ecriveznous"), 0.55, 0.3); son("vif", w, 0.24); son("message", w + 0.14, 0.34, pic=False)
    pied(fin, 0.9, 0.9); mains(fin, 0.8, 0.8); bas("C2", fin, 0.9, 1.1, 1.4); [(kal(p, fin + 0.05 * i, 0.7, 1.0), mar(p, fin + 0.05 * i, 0.6, 0.8, d=1.6)) for i, p in enumerate(("C4", "E4", "G4", "C5"))]
    nappe(["C2", "G2", "C3", "E3"], fin, tot - fin + 0.3, 0.030, (800, 260), 0.02, 1.0)
    o.finir([(os.path.join(P, s["voix"][0]), s["voix"][1]) for s in C["scenes"]], [(s["debut"], s["duree"]) for s in C["scenes"]], os.path.join(P, "audio", "mixage.mp3"))


if __name__ == "__main__": {"chrono": chrono, "mix": mix}[sys.argv[1]]()
