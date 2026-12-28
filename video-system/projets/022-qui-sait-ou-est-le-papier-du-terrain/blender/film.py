"""022 · le film dans la maquette, d'une seule prise : le toit s'ouvre, on cherche de pièce en pièce, le papier sort de la boîte, s'envole au tribunal, revient ; le toit se referme.

  ~/blender/blender-5.2.6-linux-x64/blender -b --factory-startup -P film.py -- --sortie DOSSIER [--larg 720] [--ech 6] [--images 0,40] [--de 0 --a 200] [--pas 1]
Les instants viennent de la voix (chrono.json, écrit par « bande_son.py chrono »). Une image déjà faite n'est pas refaite : on peut lancer plusieurs tranches et reprendre."""
import argparse, json, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector
import maison as M

P = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); IPS = 24; Z = M.SOL + 0.03
K = json.load(open(os.path.join(P, "chrono.json"), encoding="utf-8")); T = lambda i: K["scenes"][i - 1]["debut"] if i <= len(K["scenes"]) else K["total"]
W = lambda i, mot, dt=0.0, n=1: [a for m, a in K["scenes"][i - 1]["mots"] if m == mot][n - 1] + dt
borner = lambda x: max(0.0, min(1.0, x)); mel = lambda a, b, u: a + (b - a) * u
def part(t, a, d): return borner((t - a) / d)
def doux(u): return u * u * u * (u * (6 * u - 15) + 10)
def sort(u): return 1 - (1 - u) ** 3
def rebond(u, k=1.9): u = borner(u); return 1 + (k + 1) * (u - 1) ** 3 + k * (u - 1) ** 2          # dépasse un peu, puis se pose
def saut(t, a, h=0.16, d=0.34): u = (t - a) / d; return h * 4 * u * (1 - u) if 0 < u < 1 else 0.0
rgb = lambda h: np.array(M.hexa(h))
def cacher(o, oui): o.hide_render = oui; [setattr(x, "hide_render", oui) for x in o.children_recursive]


class Film:
    def __init__(s):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.S = M.maison(); s.D = M.dehors(); s.fond, s.soleil = M.ambiance()
        s.gp = M.Papier("grand-pere", ["pense", "montre", "assis"], 1.78); s.pf = M.Papier("petite-fille", ["demande", "photo", "note"], 1.70); s.vo = M.Papier("voisine", ["salue", "signe"], 1.70); s.ma = M.Papier("grand-mere", ["sait", "chemise", "joie"], 1.62); s.geo = M.Papier("geometre", ["pouce"], 3.7)
        s.papier = M.feuille_image(os.path.join(P, "medias", "duplicatum.png"), 0.84, 1.17, "duplicatum", -0.585, 0.25); s.papier.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, 1, 1, 1)
        s.ordo = M.feuille_image(os.path.join(P, "medias", "ordonnance.png"), 0.84, 1.17, "ordonnance", -0.585, 0.25); s.ordo.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, 1, 1, 1)
        s.lueur = M.lampe((1.45, 1.35, 1.5), 0, "#FFE08A", 0.25, "lueur"); s.coffret(); s.coeurs = [s.coeur(c) for c in ("#E4572E", "#FFC93C", "#E4572E", "#FFC93C")]; s.confettis(); c = bpy.data.cameras.new("c"); s.cam = bpy.data.objects.new("c", c); bpy.context.scene.collection.objects.link(s.cam); bpy.context.scene.camera = s.cam; c.clip_end = 200; c.shift_y = 0.10; s.voyage()

    def coffret(s):
        """« Une place » : une chemise rouge, dans un coffret de bois posé sur la table basse."""
        s.table = M.vide("table basse", (-1.2, 1.35, M.SOL)); [M.bloc(d, q, c, 0.03, parent=s.table) for d, q, c in (((1.12, 0.74, 0.07), (0, 0, 0.32), "#B8743C"), *(((0.07, 0.07, 0.32), (x, y, 0), "#8A522D") for x in (-0.46, 0.46) for y in (-0.28, 0.28)))]
        s.cof = M.vide("coffret", (0, 0, 0.39)); s.cof.parent = s.table; L, l, h, e = 0.86, 0.5, 0.26, 0.04
        [M.bloc(d, q, "#D9A066", 0.008, parent=s.cof) for d, q in (((L, l, e), (0, 0, 0)), ((L, e, h), (0, -l / 2, 0)), ((L, e, h), (0, l / 2, 0)), ((e, l, h), (-L / 2, 0, 0)), ((e, l, h), (L / 2, 0, 0)))]
        s.cofcouv = M.vide("couvercle du coffret", (0, l / 2, h)); s.cofcouv.parent = s.cof; M.bloc((L + 0.05, l + 0.05, 0.05), (0, -l / 2, 0), "#C88C50", 0.012, parent=s.cofcouv); M.bloc((0.34, 0.14, 0.012), (0, -l / 2, 0.05), "#FFC93C", 0.004, parent=s.cofcouv); s.chemise = M.bloc((0.72, 0.05, 0.40), (0, 0.02, 0.05), "#D7263D", 0.01, parent=s.cof); q = M.feuille_image(os.path.join(P, "medias", "etiquette.png"), 0.74, 0.214, "étiquette", 0.0, 0.12); q.parent = s.cof; q.location = (0, -l / 2 - 0.024, 0.03)

    def coeur(s, coul):
        V = [(0.017 * 16 * math.sin(a) ** 3, 0.017 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in np.linspace(0, 2 * math.pi, 44, endpoint=False)]
        o = M.objet("coeur", [(x, 0, z) for x, z in V], [tuple(range(44))], M.carton(coul, emission=0.5), lisse=False); m = o.modifiers.new("e", "SOLIDIFY"); m.thickness = 0.05; return o

    def confettis(s, n=150):
        r = np.random.default_rng(22); s.conf = []
        for i in range(n):
            o = M.objet("confetti", [(-0.055, -0.035, 0), (0.055, -0.035, 0), (0.055, 0.035, 0), (-0.055, 0.035, 0)], [(0, 1, 2, 3)], M.carton(("#FFC93C", "#E4572E", "#2F8F9D", "#FFFFFF", "#7AC74F", "#F48FB1")[i % 6], emission=0.12), lisse=False); o.hide_render = True
            s.conf.append((o, r.uniform(-4.2, 4.2), r.uniform(-2.0, 7.5), r.uniform(0, 1.6), r.uniform(1.25, 2.1), r.uniform(0, 6.3, 3), r.uniform(-5, 5, 3)))

    # ---------- la caméra : des stations, reliées par des vols
    def voyage(s):
        """(arrivée, position, visée, focale, ouverture, durée du vol, hauteur ajoutée au milieu) ; entre deux vols, elle avance encore un peu."""
        p, v, a = W(2, "matelas"), W(3, "valise"), W(4, "l'armoire"); d, q = W(5, "duplicatum"), W(6, "perdu"); m = W(7, "place")
        s.st = [(0.0, (-0.55, -9.3, 8.1), (-0.8, 1.6, 0.8), 42, 0.5, 0, 0), (1.25, (-0.75, -6.7, 5.9), (-0.92, 1.5, 0.92), 42, 0.42, 1.25, 0), (T(2) - 0.2, (-0.92, -5.0, 4.6), (-1.02, 1.4, 0.98), 42, 0.35, T(2) - 1.2, 0), (p + 0.05, (0.35, -0.6, 4.5), (-1.35, 5.15, 0.85), 40, 0.32, 0.85, 0.5), (v + 0.05, (0.75, -0.9, 4.1), (1.02, 4.95, 0.75), 42, 0.32, 0.75, 0.25), (a - 0.05, (0.9, -0.3, 4.3), (1.62, 6.2, 1.75), 40, 0.32, 0.8, 0.1),
                (W(5, "foncier"), (1.40, -4.3, 3.9), (1.45, 1.5, 1.25), 46, 0.32, 1.25, 1.6), (d + 1.2, (1.45, -4.0, 3.2), (1.45, 0.56, 1.36), 43, 0.40, 1.6, 0), (q + 1.75, (11.6, -11.0, 4.7), (12.5, 1.4, 2.25), 42, 0.45, 1.65, 3.2), (T(7) - 0.15, (12.4, -9.6, 4.3), (12.5, 1.4, 2.35), 42, 0.45, T(7) - q - 1.9, 0),
                (T(7) + 1.55, (-0.75, -6.4, 5.0), (-0.98, 1.5, 1.0), 40, 0.4, 1.7, 3.6), (T(9) - 0.2, (-0.80, -4.7, 3.95), (-0.95, 1.5, 1.02), 40, 0.35, T(9) - T(7) - 1.75, 0), (T(9) + 1.7, (1.2, -21.2, 19.8), (0.0, 1.3, 0.0), 41, 0.8, 1.9, 0.5), (K["total"] + 0.2, (0.2, -22.2, 20.8), (0.0, 1.3, 0.0), 41, 0.8, K["total"] - T(9) - 1.5, 0)]

    def camera(s, t):
        A = s.st[0]; pos, vis, f, n = Vector(A[1]), Vector(A[2]), A[3], A[4]
        for q in s.st[1:]:
            u = part(t, q[0] - q[5], q[5]); w = doux(u) if q[5] < 2.2 else (0.35 * u + 0.65 * doux(u)); pos = pos.lerp(Vector(q[1]), w) + Vector((0, 0, q[6] * math.sin(math.pi * w))); vis = vis.lerp(Vector(q[2]), w); f = mel(f, q[3], w); n = mel(n, q[4], w)
        pos += Vector((0.05 * math.sin(t * 0.9), 0, 0.03 * math.sin(t * 1.3 + 1))); c = s.cam.data; s.cam.location = pos; s.cam.rotation_euler = (vis - pos).to_track_quat("-Z", "Y").to_euler(); c.lens = f; c.dof.use_dof = True; c.dof.aperture_fstop = n; c.dof.focus_distance = (vis - pos).length; s.pos = pos

    # ---------- la lumière : le soir jusqu'au tribunal, puis le matin de la nouvelle année
    def lumieres(s, t):
        jour = doux(part(t, T(7) + 0.1, 1.9)); noir = part(t, W(6, "perdu"), 0.10) * (1 - jour); f = s.fond[0].inputs; s.fond[1].inputs[0].default_value = (*mel(rgb("#3A62B8"), rgb("#4F8BE0"), jour), 1); c = mel(rgb("#8FA6E0"), rgb("#CFE4FF"), jour); f[0].default_value = (*c, 1); f[1].default_value = mel(0.55, 0.62, jour)
        so = s.soleil; so.data.energy = mel(0.9, 4.3, jour); so.data.color = tuple(mel(rgb("#FFC2A0"), rgb("#FFEFD2"), jour)); so.rotation_euler = (math.radians(mel(66, 44, jour)), 0, math.radians(mel(-52, -34, jour)))
        L = s.S["lampes"]; on = {"salon": 1.0, "chambre": part(t, W(2, "matelas") - 0.28, 0.06), "debarras": part(t, W(3, "valise") - 0.28, 0.06), "cuisine": part(t, T(5) + 0.05, 0.06), "veranda": 1.0}
        for k, l in L.items(): u = on[k]; l.data.energy = l["plein"] * mel(0.10 + 0.90 * u, 0.22, jour) * (1 - 0.97 * noir)
        o = part(t, W(6, "ordonnance") - 0.1, 0.12); [setattr(l.data, "energy", l["plein"] * (0.12 + 0.88 * o) * (1 - jour)) for l in s.D["spots"]]
        for i, p in enumerate(s.S["guirlande"]): p.inputs["Emission Strength"].default_value = (2.2 + 2.0 * (0.5 + 0.5 * math.sin(t * 5.2 + i * 1.57))) * (1 - 0.95 * noir)
        s.S["chevet"].inputs["Emission Strength"].default_value = 2.0 * on["chambre"] * (1 - noir); bpy.context.scene.view_settings.exposure = mel(0.62, 0.12, jour)

    # ---------- les objets et les personnages
    def pose(s, perso, t, pos, L, cap=0.0, ech=1.0, visible=True, sauts=(), incline=-9.0):
        """L : [(instant, pose)…] ; à chaque changement, la plaque se retourne comme une carte."""
        i = max([k for k, (a, _) in enumerate(L) if t >= a] or [0]); a, p = L[i]; u = (t - a) / 0.22 if i else 1.0
        if i and u < 0.5: p = L[i - 1][1]
        tr = 1.0 if u >= 1 else abs(math.cos(math.pi * borner(u))); z = sum(saut(t, x) for x in sauts); perso.poser((pos[0], pos[1], pos[2] + z), p, cap, ech, 1.1 * math.sin(t * 2.6 + pos[0] * 5), tr, incline, visible)

    def objets(s, t):
        S, D = s.S, s.D; q = W(6, "perdu"); fin = T(9)
        # le toit s'ouvre comme le couvercle d'une boîte, puis se referme à la fin
        u = part(t, -0.42, 1.75); f = part(t, W(10, "whatsapp") - 0.55, 0.95); a, h = (mel(24, 78, sort(u)), 15 * u ** 3) if f == 0 else (0, 9 * (1 - f) ** 2.2); r = S["toit"]; charn = Vector((0, 7.45, 1.98)); b = Vector((0, 2.85, 1.98)) - charn; w = math.radians(-a)
        r.location = charn + Vector((0, b.y * math.cos(w) - 0.0, b.y * math.sin(w))) + Vector((0, 2.5 * u ** 3 if f == 0 else 0, h)); r.rotation_euler = (w, 0, 0); cacher(r, 1.36 < t < W(10, "whatsapp") - 0.55)
        # le matelas, la valise, les cartons
        m = W(2, "matelas"); u = rebond(part(t, m - 0.12, 0.42)) - sort(part(t, m + 1.15, 0.35)); S["matelas"].rotation_euler = (0, math.radians(-40 * u), 0); v = W(3, "valise"); u = rebond(part(t, v - 0.08, 0.40), 2.4); S["rabat"].rotation_euler = (math.radians(-112 * u), 0, 0)
        for i, o in enumerate(S["habits"]):
            x = part(t, v + 0.02 + 0.025 * i, 0.62); g = (i - 2.5) / 2.5; z = 0.24 + 1.25 * 4 * x * (1 - x) * (0.75 + 0.1 * (i % 3)) if x > 0 else 0.1; b = (0.95 + 1.0 * g * x, 4.72 - (0.35 + 0.3 * (i % 2)) * x); o.location = (*b, M.SOL + (max(0.06, z) if x < 1 else 0.06)); o.rotation_euler = (x * (3 + i), x * (2 - i), i + 2 * x); o.hide_render = x <= 0
        a = W(4, "l'armoire"); o = S["cartons"][2]; x = part(t, a + 0.06, 0.62); o.location = (1.86 - 0.42 * x, 6.62 - 1.55 * x, M.SOL + mel(2.34, 0.0, x * x) + 0.45 * math.sin(math.pi * x) * (1 - x)) if x < 1 else (1.44, 5.07, M.SOL + saut(t, a + 0.68, 0.13, 0.2)); o.rotation_euler = (2.1 * math.pi * x * 0.476, 0, 0.7 * x) if x < 1 else (math.pi, 0, 0.7)
        if x >= 1: o.location = (o.location.x, o.location.y, o.location.z + 0.30)
        # la boîte de biscuits : le couvercle saute, le papier monte, face à nous
        c = W(5, "foncier"); u = part(t, c - 0.05, 0.75); S["couvercle"].location = (0.62 * u, -0.25 * u, 0.27 + 1.05 * 4 * u * (1 - u) * 0.8 - (0.27 * u if u > 0.9 else 0)) if u < 1 else (0.62, -0.25, 0.03); S["couvercle"].rotation_euler = (0, 5.4 * u if u < 1 else 0, 0)
        mo = doux(part(t, c + 0.12, 1.05)); vo = part(t, q + 0.02, 1.35); p = s.papier; base = Vector((1.45, 1.5, 1.0)).lerp(Vector((1.45, 0.75, 2.02)), mo); e = mel(0.28, 1.0, mo) * (1 + 0.10 * saut(t, W(5, "seul"), 1.0, 0.30)); cap = 0.10 * math.sin(t * 1.7)
        if vo > 0:                                                         # « Perdu ? » : le vent l'emporte, par-dessus la haie, jusqu'au tribunal
            w = vo ** 1.5; base = Vector((mel(1.45, 12.2, w), mel(0.75, -1.2, w), 2.02 + 3.4 * math.sin(math.pi * min(1, w * 0.92)) + 0.6 * w)); p.rotation_euler = (-0.35 + 5.2 * w, 7.0 * w, 2.5 * math.sin(4 * w)); e = 1.0 - 0.55 * w
        else: p.rotation_euler = (math.radians(-16), 0.05 * math.sin(t * 2.1), cap)
        r = W(7, "donnezlui"); re = part(t, r - 0.75, 1.05); p.hide_render = t < c + 0.05 or (vo >= 1 and re <= 0) or re >= 1
        if re > 0: g = doux(re); base = Vector((mel(-3.6, -1.2, g), mel(-2.6, 1.36, g), mel(4.2, 0.74, g) + 0.9 * math.sin(math.pi * g))); p.rotation_euler = (mel(-1.0, -0.05, g), mel(-2.6, 0, g), mel(1.4, 0, g)); e = mel(0.9, 0.34, g)
        p.location = base; p.scale = (e,) * 3; s.lueur.data.energy = 26 * part(t, c, 0.12) * (1 - part(t, q, 0.08)); u = part(t, W(7, "place") - 0.08, 0.30); s.cofcouv.rotation_euler = (math.radians(-108 * (1 - rebond(u, 1.2))), 0, 0); s.chemise.scale.z = 1 - 0.5 * u; s.chemise.location.z = 0.25 - 0.10 * u; cacher(s.cof, t < q + 1.5)
        # au tribunal : la balance penche, la porte s'ouvre, l'ordonnance sort
        o = W(6, "ordonnance") - 0.12; J = D["tribunal"]; u = part(t, o, 0.42); [setattr(g, "rotation_euler", (0, 0, math.radians(k * 104 * rebond(u, 1.2)))) for g, k in zip(J["gonds"], (-1, 1))]; h = 0.16 * math.sin(t * 2.2) + 0.24 * math.sin(6 * (t - o)) * math.exp(-1.6 * (t - o)) * (t > o); J["balance"].rotation_euler = (0, h, 0); [setattr(g, "rotation_euler", (0, -h, 0)) for g in J["plateaux"]]
        u = doux(part(t, o + 0.16, 0.85)); p = s.ordo; p.hide_render = u <= 0 or t > T(7) + 0.7; e = mel(0.55, 1.75, u) * (1 + 0.08 * saut(t, W(6, "tribunal"), 1.0, 0.30)); p.location = (12.5, mel(2.0, -1.9, u), mel(1.15, 1.95, u) + 0.03 * math.sin(t * 2)); p.scale = (e,) * 3; p.rotation_euler = (math.radians(-8), 0, 0.06 * math.sin(t * 1.9))
        # les bornes et la limite
        b0 = W(9, "bornes") - 0.05; ordre = (0, 1, 2, 3)
        for i in ordre: u = rebond(part(t, b0 + 0.20 * i, 0.34), 2.2) if t > b0 + 0.20 * i else 0.0; o = D["bornes"][i]; o.location = (*M.TERRAIN[i], 0.0); o.scale = (5.2 * max(0.001, u),) * 3; cacher(o, u <= 0)
        n = len(D["ligne"]); d0 = W(9, "savez"); du = W(9, "sont") + 0.35 - d0
        for i, o in enumerate(D["ligne"]): u = part(t, d0 + du * i / n, 0.16); o.hide_render = u <= 0; o.scale = (max(0.01, rebond(u)),) * 3
        # les confettis du nouvel an
        [cacher(o, part(t, W(10, "whatsapp") - 0.1, 0.1) >= 1) for o in S["cartons"]]
        for o, x, y, a, v, ph, vr in s.conf: h = t - (T(7) + 0.9 + a); z = 6.8 - v * h; o.hide_render = not (h > 0 and z > 0.02); o.location = (x + 0.25 * math.sin(h * 2 + ph[0]), y + 0.2 * math.cos(h * 1.7 + ph[1]), z); o.rotation_euler = tuple(ph + vr * h)

    def personnages(s, t):
        m, v, a, c, q = W(2, "matelas"), W(3, "valise"), W(4, "l'armoire"), W(5, "foncier"), W(6, "perdu"); f = T(7); fam = t > q + 1.5          # ils changent de place pendant que la caméra est ailleurs
        if not fam:
            g = t < T(2) + 0.15; s.pose(s.gp, t, (-1.72, 1.30, Z) if t < v - 0.45 else (0.42, 5.62, Z), [(-9, "pense"), (v - 0.44, "montre"), (T(5) + 1.0, "pense")], sauts=(W(1, "sait"), a + 0.1)); k = t > W(5, "seul") - 0.05; s.pose(s.pf, t, (-0.42, 1.18, Z) if g else (2.28, 0.62, Z) if k else (-0.42, 4.75, Z), [(-9, "demande"), (W(5, "seul") - 0.05, "photo")], sauts=(W(1, "qui"), W(1, "papier"), m + 0.3, W(5, "seul") - 0.05, W(5, "proprietaire")), cap=0 if g else 6)
            s.pose(s.vo, t, (2.38, 5.35, Z), [(-9, "salue")], visible=t > T(2) + 0.1); s.pose(s.ma, t, (0.86, 0.26, Z) if t > W(5, "seul") - 0.13 else (1.0, 2.62, Z), [(-9, "sait")], visible=t > T(5) - 0.30, sauts=(T(5) - 0.30, W(5, "foncier"), W(5, "seul") - 0.13, W(5, "nom")), ech=0.94 if t > W(5, "seul") - 0.13 else 1.0)
        else:
            d = [W(8, "ceux"), W(8, "vous"), W(8, "aimez"), W(8, "ou")]; s.pose(s.ma, t, (-0.94, 2.46, Z), [(-9, "chemise"), (W(7, "place") + 0.35, "joie")], sauts=(W(7, "donnezlui"), d[0])); s.pose(s.gp, t, (-2.12, 1.72, Z), [(-9, "pense"), (W(8, "dites") - 0.1, "montre")], sauts=(d[1],)); s.pose(s.pf, t, (-0.10, 1.98, Z), [(-9, "demande"), (W(8, "dites"), "photo")], sauts=(d[2],)); s.pose(s.vo, t, (-0.02, 0.74, Z), [(-9, "salue")], sauts=(d[3],), ech=0.90)
            for o, x, (px, py) in zip(s.coeurs, d, ((-1.10, 2.44), (-2.28, 1.6), (-0.42, 1.88), (0.14, 0.64))): u = part(t, x, 0.30); k = part(t, T(9) - 0.1, 0.3); o.location = (px + 0.16, py + 0.12, Z + 2.26 + 0.05 * math.sin(t * 3 + px)); o.scale = (max(0.001, rebond(u, 2.6) * (1 - k)),) * 3; o.hide_render = u <= 0 or k >= 1; o.rotation_euler = (-0.2, 0.12 * math.sin(t * 3 + px), 0)
        if not fam: [setattr(o, "hide_render", True) for o in s.coeurs]
        g = W(10, "geometre") - 0.45; u = part(t, g, 0.36); s.pose(s.geo, t, (-3.45, -4.0, 0.02), [(-9, "pouce")], visible=t > g, ech=max(0.02, rebond(u, 2.0)), sauts=(W(10, "ecriveznous"),), incline=-22)

    def image(s, f): t = f / IPS; t2 = math.floor(t * 12 + 1e-6) / 12; bpy.context.scene.frame_set(f); s.camera(t); s.lumieres(t); s.objets(t2); s.personnages(t2)          # la caméra glisse, les jouets bougent douze fois par seconde, comme en image par image


def reglages(larg, ech):
    sc = bpy.context.scene; y = sc.cycles; sc.render.engine = "CYCLES"; y.samples = ech; y.use_adaptive_sampling = False; y.use_denoising = True; y.denoising_input_passes = "RGB_ALBEDO"; y.denoising_quality = "FAST"; y.max_bounces = 3; y.diffuse_bounces = 2; y.glossy_bounces = 1; y.transmission_bounces = 0; y.transparent_max_bounces = 8; y.sample_clamp_indirect = 3; y.caustics_reflective = y.caustics_refractive = False; y.use_light_tree = True
    y.use_fast_gi = True; y.fast_gi_method = "REPLACE"; y.ao_bounces_render = 1; sc.world.light_settings.distance = 2.5; sc.world.light_settings.ao_factor = 0.8; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.render.use_persistent_data = True; sc.render.resolution_x, sc.render.resolution_y = larg, larg * 16 // 9; sc.render.fps = IPS; i = sc.render.image_settings; i.file_format = "PNG"; i.color_mode = "RGB"


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--sortie", required=True); a.add_argument("--larg", type=int, default=720); a.add_argument("--ech", type=int, default=6); a.add_argument("--images"); a.add_argument("--de", type=int, default=0); a.add_argument("--a", type=int); a.add_argument("--pas", type=int, default=1); o = a.parse_args(sys.argv[sys.argv.index("--") + 1:])
    t0 = time.time(); F = Film(); reglages(o.larg, o.ech); os.makedirs(o.sortie, exist_ok=True); N = math.ceil(K["total"] * IPS); print("v-scène", round(time.time() - t0, 1), "s,", N, "images", flush=True)
    for f in ([int(x) for x in o.images.split(",")] if o.images else range(o.de, min(N, o.a or N), o.pas)):
        x = f"{o.sortie}/m_{f:04d}.png"
        if os.path.exists(x) and not o.images: continue
        t1 = time.time(); F.image(f); bpy.context.scene.render.filepath = x[:-4] + "_tmp.png"; bpy.ops.render.render(write_still=True); os.replace(x[:-4] + "_tmp.png", x); print("v-image", f, round(time.time() - t1, 1), "s", flush=True)
