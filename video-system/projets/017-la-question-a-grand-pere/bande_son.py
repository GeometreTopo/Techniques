"""017 · bande-son : voix, musique et bruitages posés sur l'image -> audio/mixage.mp3 (« mixage » du storyboard).

  bash projets/017-…/sons.sh                                             bruitages (Earshot)
  python3 projets/017-…/bande_son.py chrono                              instants des scènes et des mots (chrono.json)
  ~/lemo-opuscar/.venv/bin/python projets/017-…/bande_son.py mix

Do majeur, 100 à la minute : kalimba et marimba du village. La mélodie perd ses notes quand la mémoire s'en va, puis tout le monde marche."""
import json, math, os, sys

P = os.path.dirname(os.path.abspath(__file__)); CHRONO = os.path.join(P, "chrono.json"); sys.path.insert(0, os.path.join(P, "..", "..", "moteur")); B = 0.6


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
    C = json.load(open(CHRONO, encoding="utf-8")); tot = C["total"]; o = orchestre(tot, os.path.join(P, "sons"), 17)
    pose, son, nappe, note, pied, mains, grain, impact, SR, np = o.pose, o.son, o.nappe, o.note, o.pied, o.mains, o.grain, o.impact, o.SR, o.np
    T = lambda i: C["scenes"][i - 1]["debut"]
    W = lambda i, mot, dt=0.0: next(a for m, a in C["scenes"][i - 1]["mots"] if m == mot) + dt
    kal = lambda p, t, v=0.6, g=0.9, pan=0.25: (pose("musique", note("kalimba", p, 1.6, v), t, g, pan), pose("salle", note("kalimba", p, 1.6, v), t, g * 0.3, pan))
    mar = lambda p, t, v=0.6, g=0.8, pan=-0.2: pose("musique", note("marimba", p, 1.2, v), t, g, pan)
    bas = lambda p, t, v=0.75, g=1.0: pose("musique", note("upright_bass_pizz", p, 0.9, v), t, g)
    for n, g, a, z in (("oiseaux", 0.16, 0.0, W(3, "tombe")), ("eau", 0.10, W(2, "ruisseau"), T(4)), ("oiseaux", 0.12, T(4), T(7)), ("vent", 0.16, W(3, "memoire"), T(4))):
        x, _ = o.sf.read(os.path.join(P, "sons", n + ".wav")); x = x if x.ndim > 1 else np.stack([x, x], 1); y = x[:int((z - a) * SR)].copy(); pose("ambiance", y * o.env(len(y), 0.1, 0.3)[:, None], a, g)
    G = {"C": ("C2", "G2", ["C4", "E4", "G4", "C5"]), "F": ("F1", "C2", ["C4", "F4", "A4", "C5"]), "G": ("G1", "D2", ["B3", "D4", "G4", "B4"]), "Am": ("A1", "E2", ["C4", "E4", "A4", "C5"])}
    ordre = ["C", "G", "Am", "F"]

    def groove(a, z, plein=1.0, percussions=True, depart=0):
        i = 0
        while a + i * B < z - 0.12:
            t = a + i * B; r1, r5, acc = G[ordre[(depart + i // 4) % 4]]
            for j, k in enumerate(((0, 2), (3, 1), (2, 3), (1, 2))[i % 4]): kal(acc[k], t + j * B / 2, 0.62 if j == 0 else 0.5, 0.85 * plein)
            if i % 2 == 0: mar(acc[0], t, 0.55, 0.7 * plein); mar(acc[2], t + 0.75 * B, 0.42, 0.5 * plein)
            bas(r5 if i % 4 == 2 else r1, t, 0.75, 0.95 * plein) if i % 2 == 0 else None
            if percussions:
                grain(t, 0.4, 0.34); grain(t + B / 2, 0.3, 0.28)
                if i % 2 == 0: pied(t, 0.7, 0.55)
                else: mains(t, 0.55, 0.5)
            i += 1

    # 1 et 2 : la famille, la question, les trois repères
    groove(0.05, W(2, "manguier") - 0.1, 0.9, percussions=False)
    for i in range(3): son("pas", T(1) + 0.12 + 0.42 * i, 0.30, 0.6 - 0.2 * i, dur=0.45)
    son("bulle", W(1, "ou", -0.05), 0.40)
    for mot, p, n in (("manguier", "C4", "feutre"), ("pierre", "E4", "presse_m"), ("ruisseau", "G4", "oeil")):
        t = W(2, mot); son("bulle", t - 0.05, 0.34, vit=0.8); son(n, t + 0.05, 0.34, 0.4); [mar(q, t + 0.05 * k, 0.75, 1.0) for k, q in enumerate((p, p[0] + "5"))]; pied(t, 0.7, 0.6)
    for i in range(12): son("bois", W(2, "ruisseau", 0.4) + 0.066 * i, 0.16, (i % 5 - 2) * 0.25, dur=0.12, vit=1 + 0.03 * i)
    # 3 : l'arbre, la pierre, puis la mélodie qui s'éteint
    t = W(3, "tombe"); son("arbre", t + 0.02, 0.62, 0.35, dur=4.0); impact(t, 1.05); son("grondement", t + 0.05, 0.20, dur=0.9)
    b = W(3, "bouge"); son("cailloux", b + 0.10, 0.62, 0.2); son("grondement", b, 0.30, dur=0.8); impact(b, 0.7)
    m = W(3, "memoire"); nappe(["A1", "E2", "C3"], m - 0.15, T(4) - m + 0.25, 0.040, (420, 180), 0.2, 0.3); son("souffle_grave", W(3, "va", 0.05), 0.34, pic=False)
    for i, p in enumerate(("A4", "G4", "E4", "C4")): kal(p, m + 0.02 + i * 0.42, 0.55 - 0.09 * i, 0.95 - 0.16 * i)
    # 4 et 5 : le tour des limites, la signature des voisins
    groove(T(4), W(5, "c'est") - 0.05, 1.0, depart=0); son("cymbale_inv", T(4) - 0.05, 0.16, pic=True, dur=3.0)
    n = 0
    while T(4) + 0.3 * n < T(5) - 0.1: son("pas", T(4) + 0.3 * n, 0.24, (-0.35, 0.1, 0.45)[n % 3], dur=0.28, vit=1 + 0.08 * (n % 3)); n += 1
    son("bulle", W(4, "voisins"), 0.3); impact(W(5, "bornage"), 0.45); s = W(5, "signent"); son("stylo", s, 0.60, -0.3, pic=False, dur=1.0, vit=1.25); son("stylo", s + 0.18, 0.50, 0.35, pic=False, dur=0.95, vit=1.1)
    d = W(5, "c'est"); son("page", d, 0.42, pic=False); son("tampon", W(5, "decret"), 0.42); nappe(["F1", "C2", "A2"], d - 0.05, T(6) - d + 0.1, 0.030, (240, 700), 0.1, 0.2)
    for i, p in enumerate(("F4", "A4", "C5", "G4", "B4", "D5")): kal(p, d + 0.05 + i * B / 2 + (0.0 if i < 3 else 0.3), 0.5, 0.75)
    # 6 : quatre bornes, puis le plan
    groove(T(6), T(7) - 0.05, 1.0, depart=2); q = W(6, "mesurer")
    for i in range(4): son("clou", q + 0.175 * i + 0.2, 0.40, (-0.4, 0.4, 0.5, -0.3)[i], dur=0.35, vit=1 + 0.05 * i)
    son("declic", q - 0.02, 0.25); p = W(6, "dessiner"); son("page", p - 0.05, 0.36, pic=False); son("stylo", p + 0.3, 0.42, -0.2, pic=False, dur=0.8, vit=1.4)
    # 7 : la photo de famille et l'accord final
    e = W(7, "memoire", -0.1); w = W(7, "whatsapp"); groove(T(7), e - 0.02, 0.9, depart=3); impact(W(7, "geometre"), 0.5)
    son("photo", e + 0.02, 0.85); son("scintille", e + 0.06, 0.22, pic=False); fin = e + math.floor((w + 0.9 - e) / (2 * B)) * 2 * B; groove(e, fin, 1.05, depart=0)
    son("vif", W(7, "ecriveznous"), 0.2); son("vif", w, 0.24); son("message", w + 0.14, 0.34, pic=False)
    pied(fin, 0.9, 0.9); mains(fin, 0.8, 0.8); bas("C2", fin, 0.9, 1.1); [(kal(x, fin + 0.05 * i, 0.7, 1.0), mar(x, fin + 0.05 * i, 0.6, 0.8)) for i, x in enumerate(("C4", "E4", "G4", "C5"))]
    nappe(["C2", "G2", "C3", "E3"], fin, tot - fin + 0.3, 0.030, (800, 260), 0.02, 1.0)
    o.finir([(os.path.join(P, s["voix"][0]), s["voix"][1]) for s in C["scenes"]], [(s["debut"], s["duree"]) for s in C["scenes"]], os.path.join(P, "audio", "mixage.mp3"))


if __name__ == "__main__": {"chrono": chrono, "mix": mix}[sys.argv[1]]()
