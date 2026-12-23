"""015 · bande-son de la bande-annonce -> audio/mixage.mp3. Musique originale, 96 à la noire (15 images par temps).

  bash projets/015-le-piege-bande-annonce/sons.sh                                       bruitages (earshot)
  ~/lemo-opuscar/.venv/bin/python projets/015-le-piege-bande-annonce/bande_son.py       mixage

Mi mineur, le vent et des coups sourds tant que le piège se cache ; silence net sur « Arrêtez tout » ; sol majeur dès le métier.
La voix (Voix du Nord) et tous les instants viennent de audio/calage.json, comme les images."""
import json, math, os, sys

P = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(P, "..", "..", "moteur"))
from orchestre import orchestre

CAL = json.load(open(os.path.join(P, "audio", "calage.json"), encoding="utf-8")); W = CAL["mots"]      # même calage que film.py
T = [i / 24 for i in CAL["scenes"] + [CAL["total"]]]; B = 0.625; TOTAL = T[-1]
VOIX = [(os.path.join(P, "audio", f), *r) for f, *r in CAL["voix"]]


def mix():
    o = orchestre(TOTAL, os.path.join(P, "sons"), 15); np, S, SR = o.np, o.S, o.SR
    pose, son, nappe, guitare, basse, corde, harmonica, pied, mains, tom, grain, impact, env, bus = (o.pose, o.son, o.nappe, o.guitare, o.basse, o.corde, o.harmonica, o.pied, o.mains, o.tom, o.grain, o.impact, o.env, o.bus)
    crash = lambda t, v, g, d=3.0: pose("musique", S.hit("clash", "crash", v)[:int(d * SR)], t, g)
    for n, a, z, g in (("vent", 0, T[2], 0.15), ("oiseaux", 0, T[1] + 0.1, 0.20), ("vent", T[5], T[7], 0.13), ("oiseaux", T[5], T[6] + 0.1, 0.12)):
        x, _ = o.sf.read(os.path.join(P, "sons", n + ".wav")); x = x if x.ndim > 1 else np.stack([x, x], 1); y = x[:int((z - a) * SR)].copy(); pose("ambiance", y * env(len(y), 0.10, 0.20)[:, None], a, g)

    # 1. la piste : des pas, une corde grave
    son("boom", 0.02, 0.55, pic=False); pied(0.0, 0.9, 0.9); guitare("E2", 0.0, 2.6, 0.85, 1.0, tremolo=0.5); nappe(["E1", "B1", "E2"], 0.0, T[1] + 0.2, 0.045, (170, 520), 0.15, 0.5); harmonica("E4", 0.9, 1.6, 0.5, 0.28)
    for i in range(4): son("pas", 0.16 + 0.64 * i, 0.42, (-0.2, 0.2)[i % 2], vit=0.72)
    # 2. le sol intact, puis chaque lettre s'effondre
    g0 = round(W["piege"] * 24) / 24; nappe(["E1", "F1"], T[1], g0 - T[1] + 0.1, 0.040, (90, 300), 0.6, 0.05); son("montee", g0 + 0.02, 0.36); son("cymbale_inv", g0 + 0.02, 0.30)
    for j in range(5):
        t = g0 + 0.04 + 2 * j / 24 + 0.17; pan = -0.5 + 0.25 * j; son("roche", t, 0.42 + 0.05 * j, pan, vit=0.86 - 0.05 * j); son("terre", t, 0.60, pan, vit=0.8); pied(t, 0.6 + 0.08 * j, 0.55 + 0.08 * j)
    son("grondement", g0 + 0.5, 0.50, dur=1.7); son("sub", g0 + 0.25, 0.55); son("braam", g0 + 0.62, 0.62, vit=0.982); nappe(["E1", "B1", "E2"], g0 + 0.2, T[2] - g0 - 0.1, 0.055, (520, 140), 0.05, 0.5)
    # 3. vendu, vendu, vendu
    a, z = T[2], T[3]; H = [W["vendu"], W["trois"], W["fois"]]
    for i in range(10):
        t = a + i * B / 2; basse("E2" if i % 4 else "G2", t, 0.26, 0.42 + 0.02 * i, 1.2 if i % 2 == 0 else 0.85); grain(t, 0.45, 0.42 if i % 2 else 0.3)
    nappe(["E1", "B1"], a, z - a, 0.032, (150, 420), 0.1)
    for i, t in enumerate(H): son("marteau", t, 0.70 + 0.1 * i, (-0.3, 0.1, 0.0)[i]); son("slam", t, 0.34 + 0.08 * i); pied(t, 0.85, 0.85 + 0.1 * i); son("spray", t + 0.10, 0.34, (-0.3, 0.1, 0.2)[i], pic=False, dur=0.34)
    for i, p in enumerate(("E2", "F2", "E2")): guitare(p, H[2] + 0.30 + 0.21 * i, 0.9, 0.62, 0.6)
    # 4. la main tendue : le cœur bat, la tension monte jusqu'à l'arrêt
    a, z = T[3], T[4]; nappe(["E1", "B1", "F2"], a, z - a, 0.050, (150, 1700), 0.25, 0.02); son("tension", z - 0.03, 0.40)
    for i in range(4): son("coeur", a + 0.10 + i * B * 0.86, 0.50 + 0.06 * i)
    for i in range(13): son("bois", a + i * z_(a, z, 13), 0.12 + 0.018 * i, (-0.4, 0.4)[i % 2], dur=0.12)
    # 5. arrêtez tout : deux coups, puis plus rien
    a = T[4]; impact(a + 0.02, 1.4); son("slam", a + 0.02, 0.72); son("bandes", a + 0.02, 0.30, pic=False, dur=0.35); q = W["tout"]; impact(q, 1.6); son("slam", q, 0.85); son("sub", q + 0.1, 0.6); son("metal", q, 0.35, dur=1.2)
    # 6. la borne glisse
    a = T[5]; guitare("E2", a + 0.05, 2.4, 0.6, 0.65, tremolo=0.6); nappe(["E1", "B1"], a + 0.1, T[6] - a, 0.026, (120, 320), 0.5, 0.4); son("presse_m", W["borne"], 0.55); pied(W["borne"], 0.6, 0.55)
    d = W["deplace"]; son("roche", d + 0.12, 0.55, 0.0, vit=0.52); son("roche", d + 0.42, 0.42, 0.3, vit=0.60); son("rouleau", d + 0.30, 0.50, 0.3, vit=0.45); son("grondement", d + 0.3, 0.28, 0.2, dur=0.8); harmonica("G4", d + 0.35, 1.1, 0.5, 0.26)
    # 7. le sol intact ; le relevé révèle le piège
    a = T[6]; nappe(["E1", "B1", "F2"], a, 1.5, 0.040, (110, 420), 0.3, 0.2); son("braam2", W["piege7"] + 0.05, 0.28, vit=0.94); [son("coeur", a + 0.25 + 0.62 * i, 0.32) for i in range(2)]
    s = W["le7"] - 0.27; son("faisceau", s, 0.16, pic=False, dur=0.66); son("vif", s + 0.05, 0.30); son("scintille", s + 0.62, 0.34); nappe(["D2", "A2", "D3", "F#3"], s, T[7] - s + 0.05, 0.055, (240, 2600), 0.2, 0.05); son("montee2", T[7] - 0.02, 0.36); son("cymbale_inv", T[7] - 0.02, 0.28)
    # 8. les gestes en triolets, puis le métier : sol majeur
    a = T[7]
    for i in range(6): t = a + 5 * i / 24; tom(t, 0.55 + 0.07 * i, g=0.75, pan=(-0.4, 0.4)[i % 2]); son(("declic", "declic2")[i % 2], t, 0.50, (0.3, -0.3)[i % 2])
    impact(W["metier"], 1.0); g = a + 2 * B; crash(g, 0.8, 0.50)
    ACC = {"G": ["D3", "G3", "B3", "D4"], "D": ["D3", "F#3", "A3", "D4"], "Em": ["E3", "G3", "B3", "E4"], "C": ["E3", "G3", "C4", "E4"]}; GR = ["G", "G", "D", "D", "Em", "Em", "C", "C", "D"]; BS = {"G": ("G1", "G2"), "D": ("D2", "A2"), "Em": ("E2", "B2"), "C": ("C2", "G2")}
    for i, acc in enumerate(GR):                                               # neuf temps, du trépied au nom
        t = g + i * B; r1, r5 = BS[acc]
        if i % 2 == 0: pied(t, 0.9, 0.9); pied(t + 0.75 * B, 0.5, 0.42) if i % 4 == 2 else None; guitare({"G": "G2", "D": "D2", "Em": "E2", "C": "C2"}[acc], t, 1.6, 0.75, 0.62, -0.3, 0.25); nappe([r1, *ACC[acc][1:3]], t, 2 * B + 0.1, 0.024, (300, 1000), 0.08, 0.2)
        else: mains(t, 0.8, 0.85)
        grain(t, 0.42, 0.32); grain(t + B / 2, 0.32, 0.28); basse(r1 if i % 2 == 0 else r5, t, 0.36, 0.78, 0.95)
        for j, k in enumerate(((0, 2), (3, 1))[i % 2]): corde(ACC[acc][k], t + j * B / 2, 0.7, 0.55 if j == 0 else 0.42, 0.52, 0.35)
    # 9. vérifie ; croquis, plan, aplats, chantier
    a = T[8]; impact(W["verifie"], 0.9); d = W["projet"] - 22 / 24; son("crayon", d, 0.55, -0.2, pic=False, dur=0.38, vit=1.25); son("page", d + 9 / 24, 0.42, pic=False, dur=0.4); son("vif", d + 16 / 24, 0.32); son("cymbale_inv", d + 22 / 24, 0.30); impact(d + 23 / 24, 1.25); son("slam", d + 23 / 24, 0.45); crash(d + 23 / 24, 0.7, 0.32, 2.0)
    for i in range(3): tom(T[9] - 0.47 + 0.156 * i, 0.6 + 0.12 * i, g=0.75)
    # 10. le nom : accord final, l'appel, dernier coup
    a = T[9]; impact(a, 1.5); crash(a, 0.9, 0.60); son("grondement", a + 0.2, 0.36, dur=1.4); guitare("G2", a, 3.0, 0.95, 1.0, -0.2, 0.3); guitare("D3", a + 0.02, 3.0, 0.8, 0.7, 0.2, 0.3); nappe(["G1", "D2", "G2", "B2", "D3"], a, 2.6, 0.045, (1400, 420), 0.02, 0.6)
    for i in range(1, 5):
        t = a + i * B; pied(t, 0.6, 0.55) if i % 2 == 0 else mains(t, 0.6, 0.6); grain(t, 0.4, 0.3); grain(t + B / 2, 0.3, 0.26); basse(("G1", "G2", "G1", "D2")[i - 1], t, 0.36, 0.65, 0.85); corde(ACC["G"][i % 4], t, 0.8, 0.5, 0.5, 0.3)
    wa = W["whatsapp"]; son("vif", W["contactez"], 0.26); son("vif", wa, 0.30); son("tampon", wa + 0.08, 0.40); son("message", wa + 0.24, 0.34, pic=False); son("vif", wa + 0.34, 0.24)
    f = a + 4 * B; pied(f, 1.0, 1.1); mains(f, 0.95, 1.0); guitare("G2", f, 2.6, 0.95, 1.0, -0.2, 0.3); basse("G1", f, 1.8, 0.9, 1.0); crash(f, 0.75, 0.45); [corde(p, f + 0.03, 2.2, 0.7, 0.6) for p in ("G3", "B3", "D4", "G4")]; nappe(["G1", "D2", "G2", "B2", "D3"], f, TOTAL - f + 0.3, 0.042, (900, 260), 0.02, 1.0)
    k = int(0.30 * SR); i0, i1 = int((q + 0.42) * SR), int(T[5] * SR)            # silence après « tout » : seule la résonance reste
    for b in ("musique", "ambiance", "sons"): bus[b][i0:i0 + k] *= np.linspace(1, 0, k)[:, None]; bus[b][i0 + k:i1] = 0
    o.finir(VOIX, [(T[i], T[i + 1] - T[i]) for i in range(10)], os.path.join(P, "audio", "mixage.mp3"))


def z_(a, z, n): return (z - a) / n


if __name__ == "__main__": mix()
