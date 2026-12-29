"""035 · bande-son : voix, musique et bruitages posés sur l'image -> audio/mixage.mp3 (« mixage » du storyboard).

  bash projets/018-le-vendeur-presse/sons.sh                               bruitages (Earshot), ceux de la 018
  python3 projets/035-…/bande_son.py chrono                              instants des scènes et des mots (chrono.json)
  ~/lemo-opuscar/.venv/bin/python projets/035-…/bande_son.py mix

108 à la minute. L'affaire se conclut en fa majeur, un peu trop gaiement ; tout s'arrête net quand la sœur arrive. Le thème de papa (sol majeur, kalimba) revient, plus large, avec le partage."""
import json, math, os, sys

P = os.path.dirname(os.path.abspath(__file__)); CHRONO = os.path.join(P, "chrono.json"); sys.path.insert(0, os.path.join(P, "..", "..", "moteur")); B = 60 / 108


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
    C = json.load(open(CHRONO, encoding="utf-8")); tot = C["total"]; o = orchestre(tot, os.path.join(P, "..", "018-le-vendeur-presse", "sons"), 35)
    pose, son, nappe, note, pied, mains, grain, impact = o.pose, o.son, o.nappe, o.note, o.pied, o.mains, o.grain, o.impact
    T = lambda i: C["scenes"][i - 1]["debut"] if i <= len(C["scenes"]) else tot
    W = lambda i, mot, dt=0.0, n=1: [a for m, a in C["scenes"][i - 1]["mots"] if m == mot][n - 1] + dt
    kal = lambda p, t, v=0.6, g=0.9, pan=0.25: (pose("musique", note("kalimba", p, 1.4, v), t, g, pan), pose("salle", note("kalimba", p, 1.4, v), t, g * 0.3, pan))
    mar = lambda p, t, v=0.6, g=0.8, pan=-0.2, d=0.8: pose("musique", note("marimba", p, d, v), t, g, pan)
    bas = lambda p, t, v=0.75, g=1.0, d=0.7: pose("musique", note("upright_bass_pizz", p, d, v), t, g)

    def affaire(a, z):
        """L'affaire conclue : contretemps de marimba, basse qui se dandine, claquements de mains."""
        i = 0; ACC = (("F2", "C3", ["F4", "A4", "C5"]), ("Bb1", "F2", ["F4", "Bb4", "D5"]), ("F2", "C3", ["F4", "A4", "C5"]), ("C2", "G2", ["E4", "G4", "C5"]))
        while a + i * B / 2 < z - 0.08:
            t = a + i * B / 2; r1, r5, acc = ACC[(i // 4) % 4]
            if i % 2 == 0: bas(r1 if i % 4 == 0 else r5, t, 0.72, 0.95, 0.35); pied(t, 0.6, 0.42 if i % 4 == 0 else 0.0)
            else: [mar(n, t, 0.55, 0.55, d=0.25) for n in acc]; mains(t, 0.45, 0.34)
            grain(t + B / 4, 0.24, 0.22); i += 1

    G = (("G1", "D2", ["D4", "G4", "B4", "D5"]), ("E2", "B1", ["E4", "G4", "B4", "E5"]), ("C2", "G2", ["E4", "G4", "C5", "E5"]), ("D2", "A1", ["D4", "F#4", "A4", "D5"]))
    def papa(a, z, plein=1.0, rythme=False, depart=0):
        """Le thème de papa : quatre accords au kalimba ; avec le partage, la basse et les mains le portent."""
        i = 0
        while a + i * B < z - 0.12:
            t = a + i * B; r1, r5, acc = G[(depart + i // 4) % 4]
            for j, k in enumerate(((0, 2), (1, 3), (2, 1), (3, 2))[i % 4]): kal(acc[k], t + j * B / 2, 0.6 if j == 0 else 0.46, 0.78 * plein)
            if i % 2 == 0: bas(r5 if i % 4 == 2 else r1, t, 0.7, 0.8 * plein, 0.9)
            if rythme:
                mar(acc[0], t, 0.5, 0.5 * plein); grain(t + B / 2, 0.3, 0.26)
                if i % 2 == 0: pied(t, 0.65, 0.46)
                else: mains(t, 0.45, 0.36)
            i += 1

    # 1 : l'affaire, puis la fausse note
    x = W(1, "sans", -0.04); affaire(0.04, x); son("vif", 0.05, 0.22, pic=False); [mar(n, x, 0.75, 0.9, d=1.1) for n in ("E3", "F3", "B3")]; impact(x, 0.85); son("choc", x, 0.3)
    # 2 : ses pas, ses valises ; tout le monde se fige ; la question tombe dans le silence
    son("arrache", T(2) + 0.02, 0.34); [son("pas", T(2) + 0.12 + 0.24 * k, 0.34, -0.7 + 0.12 * k, dur=0.2, vit=0.95 + 0.1 * (k % 2)) for k in range(5)]; q = W(2, "ma", -0.06); impact(q, 0.95); son("coup_bois", q, 0.42)
    son("bulle", q - 0.12, 0.3, -0.3); mar("A2", q + 0.02, 0.6, 0.8, d=1.2)
    # 3 : le portrait de papa
    papa(T(3) + 0.06, T(4), 0.95); son("scintille", T(3) + 0.12, 0.2, pic=False); p = W(3, "partage", -0.04); impact(p, 0.5); d = W(3, "quatre"); [son("vif", d - 0.5 + 0.15 * k, 0.2, -0.6 + 0.4 * k) for k in range(4)]; impact(d, 0.7)
    # 4 : la loi, le tampon
    nappe(["E2", "B2", "G3"], T(4), T(5) - T(4), 0.034, (240, 720), 0.1, 0.3); son("page", T(4) + 0.05, 0.44, pic=False); v = W(4, "vendre"); son("feutre", v, 0.36, -0.3); n = W(4, "nulle", 0.02); son("tampon", n, 0.95, -0.25); impact(n, 1.0)
    for i, m in enumerate(("E4", "B4", "G4", "E4", "D4", "A4", "F#4", "D4")):
        if n + 0.7 + i * B / 2 < T(5) - 0.2: kal(m, n + 0.7 + i * B / 2, 0.44, 0.62)
    # 5 : l'argent s'envole
    y = W(5, "paye"); son("caisse", y - 0.05, 0.34, 0.3, pic=False); w = W(5, "terrain", -0.06); son("pouf", w, 0.6, 0.45); [mar(m, w + 0.13 * i, 0.55, 0.7, d=0.4) for i, m in enumerate(("E4", "D4", "C4", "B3", "A3"))]; impact(W(5, "pas", -0.05), 0.85)
    nappe(["A1", "E2", "C3"], T(5), T(6) - T(5), 0.028, (260, 640), 0.05, 0.25)
    # 6 : le partage, deux chemins
    papa(T(6) + 0.05, T(7), 0.95, rythme=True); impact(W(6, "partage", -0.04), 0.7)
    for mot, pan in (("notaire", -0.35), ("tribunal", 0.35)): a = W(6, mot); son("page", a - 0.3, 0.4, pan, pic=False); son("tampon", a + 0.02, 0.55, pan)
    # 7 : les bornes, une à une
    papa(T(7), T(8), 1.05, rythme=True, depart=2); b = W(7, "borne"); son("bandes", b - 0.1, 0.3, pic=False); [son("clou", b + 0.05 + 0.17 * k, 0.32, -0.4 + 0.2 * k, dur=0.25) for k in range(5)]; [son("vif", W(7, "chacun") - 0.3 + 0.15 * k, 0.18, -0.6 + 0.4 * k) for k in range(4)]
    impact(W(7, "sienne", -0.04), 0.7)
    # 8 : la question, le contact, l'accord final
    g, h = W(8, "geometre"), W(8, "whatsapp"); fin = T(8) + math.ceil((h + 0.7 - T(8)) / B) * B; papa(T(8), g - 0.12, 0.9); papa(g, fin, 1.0, rythme=True, depart=3); impact(W(8, "partage", -0.1), 0.6); impact(g, 0.6); son("message", h + 0.14, 0.34, pic=False)
    pied(fin, 0.9, 0.9); mains(fin, 0.8, 0.8); bas("G1", fin, 0.9, 1.1, 1.4); [(kal(m, fin + 0.05 * i, 0.7, 1.0), mar(m, fin + 0.05 * i, 0.6, 0.8, d=1.6)) for i, m in enumerate(("G4", "B4", "D5", "G5"))]
    nappe(["G1", "D2", "B2", "G3"], fin, tot - fin + 0.3, 0.030, (800, 260), 0.02, 1.0)
    o.finir([(os.path.join(P, s["voix"][0]), s["voix"][1]) for s in C["scenes"]], [(s["debut"], s["duree"]) for s in C["scenes"]], os.path.join(P, "audio", "mixage.mp3"))


if __name__ == "__main__": {"chrono": chrono, "mix": mix}[sys.argv[1]]()
