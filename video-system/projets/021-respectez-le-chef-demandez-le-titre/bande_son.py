"""021 · bande-son : voix, musique et bruitages posés sur l'image -> audio/mixage.mp3 (« mixage » du storyboard).

  bash projets/018-le-vendeur-presse/sons.sh                               bruitages (Earshot), ceux de la 018
  python3 projets/021-…/bande_son.py chrono                              instants des scènes et des mots (chrono.json)
  ~/lemo-opuscar/.venv/bin/python projets/021-…/bande_son.py mix

100 à la minute. La question reste en suspens en ré mineur ; le thème du chef est en ré majeur, sur des tambours graves ; il revient, plus ample, sur « Respectez le chef »."""
import json, math, os, sys

P = os.path.dirname(os.path.abspath(__file__)); CHRONO = os.path.join(P, "chrono.json"); sys.path.insert(0, os.path.join(P, "..", "..", "moteur")); B = 60 / 100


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
    C = json.load(open(CHRONO, encoding="utf-8")); tot = C["total"]; o = orchestre(tot, os.path.join(P, "..", "018-le-vendeur-presse", "sons"), 21)
    pose, son, nappe, note, pied, mains, grain, impact, tom = o.pose, o.son, o.nappe, o.note, o.pied, o.mains, o.grain, o.impact, o.tom
    T = lambda i: C["scenes"][i - 1]["debut"] if i <= len(C["scenes"]) else tot
    W = lambda i, mot, dt=0.0, n=1: [a for m, a in C["scenes"][i - 1]["mots"] if m == mot][n - 1] + dt
    kal = lambda p, t, v=0.6, g=0.9, pan=0.25: (pose("musique", note("kalimba", p, 1.4, v), t, g, pan), pose("salle", note("kalimba", p, 1.4, v), t, g * 0.3, pan))
    mar = lambda p, t, v=0.6, g=0.8, pan=-0.2, d=0.8: pose("musique", note("marimba", p, d, v), t, g, pan)
    bas = lambda p, t, v=0.75, g=1.0, d=0.7: pose("musique", note("upright_bass_pizz", p, d, v), t, g)

    def suspens(a, z):
        """La question : deux accords mineurs, notes piquées, rien ne se résout."""
        riff = (("D4", "F4", "A4", "F4"), ("C4", "E4", "G4", "E4")); i = 0
        while a + i * B / 2 < z - 0.1:
            t = a + i * B / 2; m = riff[(i // 8) % 2]; mar(m[i % 4], t, 0.55 if i % 2 == 0 else 0.42, 0.72, d=0.3); grain(t, 0.32 if i % 2 == 0 else 0.22, 0.24)
            if i % 4 == 0: bas(("D2", "C2")[(i // 8) % 2], t, 0.7, 0.9, 0.5)
            i += 1

    G = {"D": ("D2", "A1", ["D4", "F#4", "A4", "D5"]), "G": ("G1", "D2", ["D4", "G4", "B4", "D5"]), "A": ("A1", "E2", ["C#4", "E4", "A4", "C#5"]), "Bm": ("B1", "F#2", ["D4", "F#4", "B4", "D5"])}
    def chef(a, z, plein=1.0, tambours=True, depart=0):
        """Le thème du chef : tambours graves, posés ; le kalimba répond."""
        i = 0
        while a + i * B < z - 0.12:
            t = a + i * B; r1, r5, acc = G[("D", "G", "Bm", "A")[(depart + i // 4) % 4]]
            for j, k in enumerate(((0, 2), (3, 2), (1, 2), (3, 1))[i % 4]): kal(acc[k], t + j * B / 2, 0.62 if j == 0 else 0.48, 0.8 * plein)
            if i % 2 == 0: mar(acc[0], t, 0.55, 0.62 * plein); bas(r5 if i % 4 == 2 else r1, t, 0.75, 0.95 * plein)
            if tambours:
                if i % 4 == 0: pied(t, 0.7, 0.5 * plein)
                tom(t, 0.62 if i % 2 == 0 else 0.45, "low_mallet", 0.55 * plein, -0.2 if i % 2 == 0 else 0.25)
                if i % 4 == 3: tom(t + B / 2, 0.5, "low_mallet", 0.5 * plein, 0.3); tom(t + 0.75 * B, 0.42, "low_mallet", 0.45 * plein, 0.1)
                grain(t + B / 2, 0.3, 0.26)
            i += 1

    # 1 : la question
    p = W(1, "payez"); suspens(0.05, W(1, "vous", -0.1, 2)); son("page", 0.05, 0.34, 0.1, pic=False); son("vif", W(1, "papier", 0.12), 0.26); son("feutre", W(1, "signe"), 0.34); tom(W(1, "chef"), 0.6, "low_mallet", 0.6); son("caisse", p - 0.02, 0.34, 0.3, pic=False, dur=1.1); son("pieces", p + 0.08, 0.28, 0.35); impact(W(1, "vous", -0.03, 2), 0.7)
    # 2 : arrêt net, puis le chef signe
    impact(T(2) + 0.02, 0.95); son("coup_bois", T(2) + 0.02, 0.4); c = W(2, "ce"); chef(c, T(3), 0.95); son("vif", W(2, "papier"), 0.24, -0.3); son("feutre", W(2, "papier"), 0.36, -0.3); son("bandes", W(2, "papier", 0.05), 0.30, 0.3, pic=False)
    [impact(W(2, m, -0.08), 0.42) for m in ("terre", "occupee")]
    # 3 : utile, mais différent
    u = W(3, "utile"); mar("D4", T(3) + 0.05, 0.6, 0.7); mar("A3", T(3) + 0.05, 0.5, 0.6); son("page", T(3), 0.34, -0.3, pic=False); son("tampon", u, 0.7, -0.3)
    q = W(3, "pas"); son("choc", W(3, "ce", -0.02), 0.34); [son("presse_m", q + 0.06 * k, 0.36, 0.1 * k) for k in range(3)]; impact(q, 0.9); son("page", q + 0.12, 0.38, 0.35, pic=False); x = W(3, "titre"); impact(x - 0.02, 0.8)
    nappe(["B1", "F#2", "D3"], q, T(4) - q + 0.1, 0.034, (300, 700), 0.05, 0.25); [mar(n, x + 0.02, 0.7, 0.85, d=1.4) for n in ("B2", "F#3", "B3")]
    # 4 : le texte officiel, le tampon
    m = W(4, "ministere"); son("page", m - 0.12, 0.42, pic=False); nappe(["G1", "D2", "B2"], T(4), T(5) - T(4), 0.030, (240, 760), 0.1, 0.3); a = W(4, "aucune"); son("feutre", a, 0.34); son("tampon", a + 0.12, 0.85, -0.25); impact(a + 0.12, 0.85)
    for i, n in enumerate(("G4", "B4", "D5", "F#4", "A4", "D5", "G4", "B4")):
        if m + i * B / 2 < T(5) - 0.2: kal(n, m + i * B / 2, 0.48, 0.7)
    # 5 : la phrase à retenir
    chef(T(5), T(6), 1.15); impact(W(5, "chef", -0.04), 0.8); d = W(5, "titre", -0.04); impact(d, 1.1); son("scintille", d + 0.05, 0.24, 0.35, pic=False); son("page", W(5, "titre", -0.1), 0.3, 0.4, pic=False)
    # 6 : la mesure
    chef(T(6), T(7), 0.95, depart=1); [son("pas", T(6) + 0.05 + 0.27 * k, 0.24, -0.6 + 0.12 * k, dur=0.2, vit=0.95 + 0.1 * (k % 2)) for k in range(4)]; b = W(6, "mesurer"); son("bandes", b - 0.1, 0.32, 0.3, pic=False); [son("clou", b + 0.12 + 0.2 * k, 0.26, 0.2 + 0.1 * k) for k in range(4)]; impact(W(6, "terrain", -0.06), 0.6)
    # 7 : le contact, l'accord final
    g, w = W(7, "geometre"), W(7, "whatsapp"); fin = T(7) + math.ceil((w + 0.7 - T(7)) / B) * B; chef(T(7), fin, 1.0); impact(g, 0.6); son("vif", w, 0.24); son("message", w + 0.14, 0.34, pic=False)
    pied(fin, 0.9, 0.9); mains(fin, 0.8, 0.8); bas("D2", fin, 0.9, 1.1, 1.4); [(kal(n, fin + 0.05 * i, 0.7, 1.0), mar(n, fin + 0.05 * i, 0.6, 0.8, d=1.6)) for i, n in enumerate(("D4", "F#4", "A4", "D5"))]
    nappe(["D2", "A2", "D3", "F#3"], fin, tot - fin + 0.3, 0.030, (800, 260), 0.02, 1.0)
    o.finir([(os.path.join(P, s["voix"][0]), s["voix"][1]) for s in C["scenes"]], [(s["debut"], s["duree"]) for s in C["scenes"]], os.path.join(P, "audio", "mixage.mp3"))


if __name__ == "__main__": {"chrono": chrono, "mix": mix}[sys.argv[1]]()
