"""022 · la maison en maquette : décor, personnages de papier debout, lumières. Mètres ; la caméra regarde vers +Y. Employé par film.py."""
import bpy, json, math, os, sys
import numpy as np
from mathutils import Vector

ICI = os.path.dirname(os.path.abspath(__file__)); VS = os.path.abspath(os.path.join(ICI, "..", "..", "..")); sys.path.insert(0, os.path.join(VS, "projets", "020-les-bornes-n-ont-qu-une-version", "blender"))
from modeles import boite, borne, image, matiere, objet, tour

PERSOS = os.path.join(VS, "marque", "personnages"); C = {}                        # C : matières déjà faites, par nom


def hexa(h): return tuple(((v / 255 + 0.055) / 1.055) ** 2.4 if v > 10 else v / 255 / 12.92 for v in (int(h[i:i + 2], 16) for i in (1, 3, 5)))


def carton(coul, rug=0.86, relief=0.22, emission=0.0):
    """Papier ou carton peint : très mat, une fibre à peine visible."""
    k = (coul, rug, relief, emission)
    if k in C: return C[k]
    m = matiere("carton " + coul, hexa(coul), rug); N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; g = N.new("ShaderNodeNewGeometry"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 38; n.inputs["Detail"].default_value = 4; L.new(g.outputs["Position"], n.inputs["Vector"])
    b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = relief; b.inputs["Distance"].default_value = 0.02; L.new(n.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], p.inputs["Normal"]); p.inputs["Specular IOR Level"].default_value = 0.25
    if emission: p.inputs["Emission Color"].default_value = (*hexa(coul), 1); p.inputs["Emission Strength"].default_value = emission; m.cycles.emission_sampling = "NONE"
    C[k] = m; return m


def bloc(dim, pos, coul, biseau=0.02, rot=0.0, parent=None, nom="bloc"):
    """Boîte de carton posée sur z = pos[2]."""
    o = boite(nom, dim, carton(coul), biseau, (pos[0], pos[1], pos[2] + dim[2] / 2)); o.rotation_euler = (0, 0, math.radians(rot)); o.parent = parent; return o


def rond(r, h, pos, coul, n=40, parent=None, haut=None):
    o = tour("rond", [(r, 0), (r * (haut or 1), h)], carton(coul), n); o.location = pos; b = o.modifiers.new("b", "BEVEL"); b.width = min(r, h) * 0.18; b.segments = 2; b.limit_method = "ANGLE"; o.parent = parent; return o


def mot(texte, taille, pos, parent, coul="#16315F"):
    """Lettres en relief, tournées vers la caméra."""
    c = bpy.data.curves.new(texte, "FONT"); c.body = texte; c.font = bpy.data.fonts.load(os.path.join(VS, "polices", "Inter-Black.otf"), check_existing=True); c.size = taille; c.extrude = taille * 0.07; c.align_x = c.align_y = "CENTER"; o = bpy.data.objects.new(texte, c); bpy.context.scene.collection.objects.link(o)
    o.location = pos; o.rotation_euler = (math.pi / 2, 0, 0); c.materials.append(carton(coul)); o.parent = parent; return o


def vide(nom, pos=(0, 0, 0)): o = bpy.data.objects.new(nom, None); bpy.context.scene.collection.objects.link(o); o.location = pos; return o


def lampe(pos, puissance, coul="#FFC77D", taille=0.5, nom="lampe"):
    l = bpy.data.lights.new(nom, "POINT"); l.energy = puissance; l.color = hexa(coul); l.shadow_soft_size = taille; o = bpy.data.objects.new(nom, l); bpy.context.scene.collection.objects.link(o); o.location = pos; o["plein"] = puissance; return o


# ---------- personnages de papier : une plaque par pose, un socle rond
def feuille_image(fichier, larg, haut, nom, bas=0.0, emission=0.10, dx=0.0):
    k = "image " + fichier
    if k not in C:
        m = matiere(k, rug=0.8, tex=fichier, alpha=True, emission=emission); m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.15; m.cycles.emission_sampling = "NONE"; C[k] = m
    return objet(nom, [(dx - larg / 2, 0, bas), (dx + larg / 2, 0, bas), (dx + larg / 2, 0, bas + haut), (dx - larg / 2, 0, bas + haut)], [(0, 1, 2, 3)], C[k], lisse=False, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])


class Papier:
    """Un personnage figé : poses en papier (marque/personnages), que l'on déplace, retourne et change de pose."""
    def __init__(s, qui, poses, taille=1.75, miroir=False, socle=True):
        d = os.path.join(PERSOS, qui); J = json.load(open(os.path.join(d, "poses.json"))); e = taille / J["reference"]; s.o = vide(qui); s.poses = {}; s.m = -1 if miroir else 1
        for p in poses: q = J["poses"][p]; w = q["largeur"]; x = feuille_image(os.path.join(d, p + ".png"), w * e, q["hauteur"] * e, f"{qui} {p}", 0.015, dx=(w / 2 - q["pied"]) * e); x.parent = s.o; s.poses[p] = x
        if socle: s.socle = rond(0.27, 0.035, (0, 0.02, 0), "#F4EFE4"); s.socle.parent = s.o
    def poser(s, pos, pose, cap=0.0, ech=1.0, penche=0.0, tourne=1.0, incline=-9.0, visible=True):
        """cap : vers où la plaque regarde (0 = la caméra) ; tourne : 1 de face, 0 de chant ; incline : la plaque se couche un peu en arrière, pour la caméra qui plonge."""
        s.o.location = pos; s.o.rotation_euler = (math.radians(incline), math.radians(penche), math.radians(cap)); s.o.scale = (max(0.02, abs(tourne)) * ech * s.m, ech, ech)
        for k, x in s.poses.items(): x.hide_render = x.hide_viewport = not (visible and k == pose)
        if hasattr(s, "socle"): s.socle.hide_render = not visible


# ---------- la maison : salon et cuisine devant, chambre et débarras derrière
SOL = 0.16
def mur(x0, y0, x1, y1, h, coul, parent=None, ep=0.13):
    """Mur de carton, tranche blanche dessus."""
    dx, dy = abs(x1 - x0), abs(y1 - y0); d = (max(dx, ep), max(dy, ep)); c = ((x0 + x1) / 2, (y0 + y1) / 2); bloc((*d, h), (*c, SOL), coul, 0.012, parent=parent, nom="mur"); return bloc((d[0] + 0.012, d[1] + 0.012, 0.05), (*c, SOL + h - 0.045), "#FFFDF7", 0.012, parent=parent, nom="tranche")


def fenetre(x, y, z, l=0.95, h=0.85, cote="y"):
    """Fenêtre collée au mur du fond (cote y) ou de côté (cote x), avec ses rideaux."""
    g = vide("fenetre", (x, y, SOL + z)); g.rotation_euler = (0, 0, 0 if cote == "y" else math.pi / 2)
    for o in (boite("vitre", (l, 0.03, h), C["ciel"]), *(boite("cadre", d, carton("#FFFFFF"), 0.01, p) for d, p in (((l + 0.12, 0.06, 0.07), (0, 0, h / 2)), ((l + 0.2, 0.12, 0.07), (0, -0.02, -h / 2)), ((0.07, 0.06, h), (-l / 2, 0, 0)), ((0.07, 0.06, h), (l / 2, 0, 0)), ((0.045, 0.05, h), (0, 0, 0)))),
              *(boite("rideau", (0.24, 0.07, h + 0.12), carton("#F2A65A"), 0.03, (sx * (l / 2 - 0.04), -0.05, 0.02)) for sx in (-1, 1))): o.parent = g


def carrelage(x0, y0, x1, y1, a, b, pas=0.42):
    m = matiere("carrelage", rug=0.6); N, L = m.node_tree.nodes, m.node_tree.links; t, c = N.new("ShaderNodeTexChecker"), N.new("ShaderNodeNewGeometry"); t.inputs["Scale"].default_value = 1 / pas; t.inputs["Color1"].default_value, t.inputs["Color2"].default_value = (*hexa(a), 1), (*hexa(b), 1); L.new(c.outputs["Position"], t.inputs["Vector"]); L.new(t.outputs[0], N["Principled BSDF"].inputs["Base Color"])
    return boite("carrelage", (x1 - x0, y1 - y0, 0.03), m, 0, ((x0 + x1) / 2, (y0 + y1) / 2, SOL + 0.005))


def parquet(x0, y0, x1, y1, tons=("#D9A066", "#CF9359", "#E2AD74", "#D49A60"), larg=0.27):
    r = np.random.default_rng(int(abs(x0) * 10 + y0)); y = y0; i = 0
    while y < y1 - 0.01: d = min(larg, y1 - y); boite("lame", (x1 - x0, d - 0.012, 0.03), carton(tons[r.integers(len(tons))], 0.6, 0.12), 0.004, ((x0 + x1) / 2, y + d / 2, SOL + 0.005)); y += d; i += 1


def maison():
    S = {}; m = matiere("ciel", hexa("#9CC7E8"), 0.3); p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Emission Color"].default_value = (*hexa("#A9D3F2"), 1); p.inputs["Emission Strength"].default_value = 0.35; m.cycles.emission_sampling = "NONE"; C["ciel"] = m
    bloc((6.5, 8.9, SOL), (0, 2.75, 0), "#E9DFCB", 0.03, nom="dalle")
    # murs : le fond et les côtés hauts, les cloisons basses, rien devant
    for a in ((-3.06, 0, -3.06, 7.06, 1.75, "#F6D9A8"), (3.06, 0, 3.06, 7.06, 1.75, "#BFE0D6"), (-3.12, 7.06, 0, 7.06, 1.95, "#F3C6B2"), (0, 7.06, 3.12, 7.06, 1.95, "#CFDDF0"), (-3, 3.5, -1.15, 3.5, 0.95, "#F6D9A8"), (-0.25, 3.5, 1.35, 3.5, 0.95, "#FBE7C6"), (2.2, 3.5, 3, 3.5, 0.95, "#BFE0D6"),
              (0.45, 0.9, 0.45, 3.5, 0.95, "#FBE7C6"), (0, 3.5, 0, 5.0, 0.95, "#F3C6B2"), (0, 5.85, 0, 7.06, 0.95, "#CFDDF0"), (-3.12, 0, -1.9, 0, 0.42, "#F6D9A8"), (-0.5, 0, 0.45, 0, 0.42, "#F6D9A8"), (0.45, 0, 3.12, 0, 0.42, "#BFE0D6")): mur(*a)
    parquet(-3, 0.05, 0.4, 3.45); carrelage(0.5, 0.05, 3, 3.45, "#F5F0E3", "#8FCBC0"); parquet(-3, 3.55, -0.05, 7, ("#C98B62", "#BE8058", "#D3966C")); parquet(0.05, 3.55, 3, 7, ("#D8C09A", "#CEB48C", "#E0CAA8"))
    fenetre(-1.55, 6.97, 1.18); fenetre(1.0, 6.97, 1.18, 0.8); fenetre(-2.97, 1.9, 1.1, cote="x"); fenetre(2.97, 1.4, 1.1, cote="x")
    S["guirlande"] = guirlande([(-2.95, 0.3, 1.72), (-2.95, 1.9, 1.42), (-2.95, 3.4, 1.72), (-2.95, 5.2, 1.45), (-2.95, 6.95, 1.85), (-1.5, 6.9, 1.62), (0, 6.95, 1.86), (1.5, 6.9, 1.62), (2.95, 6.95, 1.86), (2.95, 5.2, 1.45), (2.95, 3.4, 1.72), (2.95, 1.9, 1.42), (2.95, 0.3, 1.72)])
    # ---- salon
    rond(1.12, 0.03, (-1.2, 1.62, SOL + 0.02), "#E4572E", 64); rond(0.94, 0.012, (-1.2, 1.62, SOL + 0.048), "#FFF1D6", 64); rond(0.76, 0.012, (-1.2, 1.62, SOL + 0.058), "#F2A541", 64); rond(0.50, 0.012, (-1.2, 1.62, SOL + 0.068), "#FFF1D6", 64)
    k = vide("canape", (-2.52, 1.62, SOL)); [bloc(d, q, c, 0.07, parent=k) for d, q, c in (((0.86, 2.0, 0.34), (0, 0, 0.08), "#2F8F9D"), ((0.26, 2.0, 0.82), (-0.34, 0, 0.08), "#277A87"), ((0.86, 0.24, 0.58), (0, -0.98, 0.08), "#277A87"), ((0.86, 0.24, 0.58), (0, 0.98, 0.08), "#277A87"), ((0.58, 0.8, 0.16), (0.08, -0.42, 0.42), "#3AA7B6"), ((0.58, 0.8, 0.16), (0.08, 0.42, 0.42), "#3AA7B6"))]
    bloc((0.16, 0.46, 0.42), (-2.62, 1.05, SOL + 0.52), "#FFC93C", 0.07, 8); bloc((0.16, 0.46, 0.42), (-2.62, 2.2, SOL + 0.52), "#E4572E", 0.07, -8)
    k = vide("meuble tele", (-1.75, 3.2, SOL)); [bloc(d, q, c, 0.02, parent=k) for d, q, c in (((1.15, 0.36, 0.36), (0, 0, 0.04), "#A8683A"), ((0.5, 0.02, 0.26), (-0.28, -0.185, 0.09), "#C5824E"), ((0.5, 0.02, 0.26), (0.28, -0.185, 0.09), "#C5824E"), ((0.96, 0.07, 0.56), (0, 0.02, 0.46), "#20242E"), ((0.24, 0.12, 0.08), (0, 0.02, 0.40), "#20242E"))]
    t = boite("ecran", (0.88, 0.01, 0.48), C["ciel"], 0, (-1.75, 3.18, SOL + 0.74)); S["sapin"] = sapin((-0.12, 3.0, SOL)); cadres(((-3.0, 0.75, 1.15, 0.34, 0.44, "#E4572E"), (-3.0, 3.0, 1.15, 0.40, 0.32, "#2F8F9D")))
    # ---- cuisine
    k = vide("plan de travail", (2.68, 1.75, SOL)); [bloc(d, q, c, 0.02, parent=k) for d, q, c in (((0.6, 3.1, 0.72), (0, 0, 0), "#2E9C8E"), ((0.68, 3.16, 0.07), (-0.02, 0, 0.72), "#FFF7E8"), *(((0.02, 0.66, 0.54), (-0.31, y, 0.09), "#3DB3A4") for y in (-1.16, -0.39, 0.39, 1.16)), *(((0.03, 0.16, 0.03), (-0.33, y, 0.52), "#FFC93C") for y in (-1.16, -0.39, 0.39, 1.16)), ((0.5, 0.62, 0.05), (0, 0.55, 0.79), "#3A3F4B"))]
    [rond(0.13, 0.02, (2.68 + dx, 2.3 + dy, SOL + 0.84), "#15171C") for dx in (-0.12, 0.13) for dy in (-0.15, 0.15)]; rond(0.17, 0.2, (2.6, 2.45, SOL + 0.86), "#C9CDD3", haut=1.06); rond(0.18, 0.03, (2.6, 2.45, SOL + 1.06), "#AEB4BC"); rond(0.035, 0.05, (2.6, 2.45, SOL + 1.09), "#20242E")
    [rond(0.085, 0.22, (2.72, y, SOL + 0.79), c) for y, c in ((0.45, "#E4572E"), (0.68, "#F2A541"), (0.91, "#FFF1D6"))]; [rond(0.09, 0.03, (2.72, y, SOL + 1.01), "#A8683A") for y in (0.45, 0.68, 0.91)]
    k = vide("table", (1.45, 1.55, SOL)); bloc((1.02, 1.02, 0.07), (0, 0, 0.62), "#D08B4F", 0.03, parent=k); [bloc((0.09, 0.09, 0.62), (sx * 0.42, sy * 0.42, 0), "#B8743C", 0.01, parent=k) for sx in (-1, 1) for sy in (-1, 1)]; chaise((1.45, 2.45, SOL), 180); chaise((0.85, 0.72, SOL), 25)
    S["boite"] = vide("boite", (1.45, 1.5, SOL + 0.69)); rond(0.27, 0.27, (0, 0, 0), "#24508F", 56, S["boite"]); rond(0.274, 0.07, (0, 0, 0.1), "#FFC93C", 56, S["boite"]); S["couvercle"] = vide("couvercle", (0, 0, 0.27)); S["couvercle"].parent = S["boite"]; rond(0.285, 0.06, (0, 0, 0), "#1B3F74", 56, S["couvercle"]); rond(0.12, 0.012, (0, 0, 0.06), "#FFC93C", 40, S["couvercle"])
    rond(0.075, 0.11, (1.12, 1.2, SOL + 0.69), "#FFFFFF"); rond(0.075, 0.11, (1.8, 1.85, SOL + 0.69), "#E4572E")
    # ---- chambre : le matelas se soulève
    k = vide("lit", (-1.72, 5.5, SOL)); [bloc(d, q, c, 0.03, parent=k) for d, q, c in (((1.72, 2.5, 0.26), (0, 0, 0.06), "#A8683A"), ((1.78, 0.12, 1.02), (0, 1.28, 0), "#B8743C"), ((1.78, 0.1, 0.5), (0, -1.27, 0), "#B8743C"))]; [bloc((1.6, 0.14, 0.03), (0, -1.05 + i * 0.3, 0.32), "#D9A066", 0.005, parent=k) for i in range(8)]
    S["matelas"] = vide("matelas", (-0.82, 0, 0.35)); S["matelas"].parent = k; [bloc(d, q, c, b, parent=S["matelas"]) for d, q, c, b in (((1.6, 2.36, 0.24), (0.82, 0, 0), "#FFFFFF", 0.07), ((1.66, 1.62, 0.1), (0.82, -0.42, 0.2), "#4C7DD0", 0.045), ((1.66, 0.3, 0.115), (0.82, 0.3, 0.2), "#FFD166", 0.045), ((0.62, 0.42, 0.17), (0.44, 0.88, 0.24), "#FFF1D6", 0.075), ((0.62, 0.42, 0.17), (1.2, 0.88, 0.24), "#FFF1D6", 0.075))]
    bloc((0.4, 0.4, 0.5), (-0.5, 6.62, SOL), "#B8743C", 0.02); S["chevet"] = abat_jour((-0.5, 6.62, SOL + 0.5)); [bloc((0.11, 0.27, 0.05), (-2.05 + 0.2 * i, 5.3 + 0.05 * i, SOL + 0.36), "#E4572E", 0.02, 25 - 50 * i) for i in (0, 1)]
    # ---- débarras : l'armoire, la valise, les cartons
    k = vide("armoire", (2.1, 6.62, SOL)); [bloc(d, q, c, 0.02, parent=k) for d, q, c in (((1.42, 0.66, 1.86), (0, 0, 0), "#9C5F36"), ((0.64, 0.03, 1.6), (-0.34, -0.34, 0.12), "#B8743C"), ((0.64, 0.03, 1.6), (0.34, -0.34, 0.12), "#B8743C"), ((0.04, 0.05, 0.22), (-0.07, -0.37, 0.85), "#FFC93C"), ((0.04, 0.05, 0.22), (0.07, -0.37, 0.85), "#FFC93C"), ((1.52, 0.74, 0.08), (0, 0, 1.86), "#8A522D"))]
    S["cartons"] = [vide(f"carton {i}", q) for i, q in enumerate(((1.75, 6.6, SOL + 1.94), (2.42, 6.62, SOL + 1.94), (1.86, 6.62, SOL + 2.34)))]
    for g, d, c in zip(S["cartons"], ((0.66, 0.5, 0.4), (0.52, 0.48, 0.34), (0.42, 0.4, 0.3)), ("#D7A873", "#E3BC8B", "#C99763")): bloc(d, (0, 0, 0), c, 0.012, parent=g); bloc((0.09, d[1] + 0.006, d[2] + 0.004), (0, 0, 0), "#F0DDBB", 0.004, parent=g)
    S["valise"] = vide("valise", (0.95, 4.72, SOL)); S["valise"].rotation_euler = (0, 0, math.radians(-14)); bloc((1.02, 0.7, 0.2), (0, 0, 0), "#8F3B2B", 0.05, parent=S["valise"]); bloc((0.92, 0.6, 0.02), (0, 0, 0.19), "#F3E2C7", 0.01, parent=S["valise"])
    S["rabat"] = vide("rabat", (0, 0.35, 0.2)); S["rabat"].parent = S["valise"]; bloc((1.02, 0.7, 0.13), (0, -0.35, 0), "#A3452F", 0.05, parent=S["rabat"]); [bloc((0.08, 0.72, 0.14), (x, -0.35, 0), "#5E2417", 0.012, parent=S["rabat"]) for x in (-0.3, 0.3)]; bloc((0.26, 0.05, 0.05), (0, -0.72, 0.02), "#FFC93C", 0.015, parent=S["rabat"])
    S["habits"] = [bloc((0.34, 0.26, 0.07), (0, 0, 0), c, 0.03, nom="habit") for c in ("#FFC93C", "#2F8F9D", "#E4572E", "#FFFFFF", "#7AC74F", "#4C7DD0")]
    # ---- véranda
    [bloc((0.13, 0.13, 1.75), (x, -1.36, SOL), "#FFFFFF", 0.02) for x in (-2.95, 2.95)]; chaise((-2.2, -0.7, SOL), -15, "#E4572E"); chaise((2.25, -0.7, SOL), 18, "#E4572E"); plante((-1.55, -1.0, SOL)); plante((1.45, -1.05, SOL)); plante((0.15, 6.6, SOL), 0.8); bloc((1.5, 0.5, 0.08), (-1.2, -1.95, 0), "#E0D3BA", 0.02); bloc((1.1, 0.62, 0.02), (-1.2, -0.45, SOL), "#7A4B2A", 0.01)
    S["toit"] = toit(); S["lampes"] = {"salon": lampe((-1.2, 1.5, 2.35), 78), "cuisine": lampe((1.6, 1.6, 2.35), 66), "chambre": lampe((-1.6, 5.2, 2.35), 74), "debarras": lampe((1.3, 5.1, 2.45), 74), "veranda": lampe((0, -1.0, 1.9), 20)}; return S


def chaise(pos, cap=0, coul="#E0A458"):
    k = vide("chaise", pos); k.rotation_euler = (0, 0, math.radians(cap)); bloc((0.44, 0.42, 0.06), (0, 0, 0.38), coul, 0.02, parent=k); bloc((0.44, 0.05, 0.46), (0, 0.2, 0.44), coul, 0.02, parent=k); [bloc((0.05, 0.05, 0.38), (sx * 0.18, sy * 0.17, 0), "#9C5F36", 0.008, parent=k) for sx in (-1, 1) for sy in (-1, 1)]; return k


def plante(pos, e=1.0):
    k = vide("plante", pos); k.scale = (e,) * 3; rond(0.16, 0.26, (0, 0, 0), "#D2693C", haut=1.25, parent=k); r = np.random.default_rng(int(abs(pos[0]) * 100)); V, F = [], []
    for i in range(13):
        a = i * 2.4 + r.uniform(-0.3, 0.3); q = r.uniform(0.35, 1.05); l = r.uniform(0.42, 0.62); n = len(V); d = np.array((math.cos(a) * math.cos(q), math.sin(a) * math.cos(q), math.sin(q))); c = np.array((-math.sin(a), math.cos(a), 0)) * 0.085
        for u, w in ((0, 0.25), (0.4, 1), (0.75, 0.75), (1, 0.03)): b = np.array((0, 0, 0.27)) + d * l * u + np.array((0, 0, -0.16 * u * u)); V += [b - c * w, b + c * w]
        F += [(n + 2 * j, n + 2 * j + 1, n + 2 * j + 3, n + 2 * j + 2) for j in range(3)]
    o = objet("feuilles", V, F, carton("#3F9B57")); s = o.modifiers.new("e", "SOLIDIFY"); s.thickness = 0.012; o.parent = k; return k


def abat_jour(pos):
    rond(0.07, 0.05, pos, "#FFFFFF"); rond(0.02, 0.2, pos, "#FFC93C"); m = matiere("abat-jour", hexa("#FFE3B0"), 0.8); p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Emission Color"].default_value = (*hexa("#FFD089"), 1); m.cycles.emission_sampling = "NONE"; o = tour("abat-jour", [(0.17, 0), (0.11, 0.2)], m, 40); o.location = (pos[0], pos[1], pos[2] + 0.17); return p


def cadres(L):
    for x, y, z, l, h, c in L: bloc((0.04, l + 0.08, h + 0.08), (x + 0.07, y, SOL + z - h / 2 - 0.04), "#A8683A", 0.012); bloc((0.045, l, h), (x + 0.075, y, SOL + z - h / 2), "#FFF7E8", 0.004); bloc((0.05, l * 0.5, h * 0.5), (x + 0.077, y, SOL + z - h * 0.32), c, 0.02)


def sapin(pos):
    """Le petit arbre des fêtes, en cônes de papier, avec ses boules."""
    k = vide("sapin", pos); rond(0.13, 0.2, (0, 0, 0), "#B8743C", parent=k); [rond(r, h, (0, 0, z), c, 44, k, 0.05) for r, h, z, c in ((0.44, 0.52, 0.18, "#2E8B57"), (0.36, 0.46, 0.46, "#339962"), (0.27, 0.40, 0.72, "#3BA76D"))]
    for i in range(15): z = 0.26 + i * 0.05; r = (0.42 - i * 0.022); a = i * 2.4; o = rond(0.035, 0.06, (math.cos(a) * r, math.sin(a) * r, z), ("#FFC93C", "#E4572E", "#FFFFFF")[i % 3], 16, k)
    m = carton("#FFD23F", emission=1.2); V = [((0.13 if i % 2 == 0 else 0.055) * math.sin(i * math.pi / 5), y, 1.2 + (0.13 if i % 2 == 0 else 0.055) * math.cos(i * math.pi / 5)) for y in (-0.02, 0.02) for i in range(10)]; e = objet("etoile", V, [tuple(range(10)), tuple(reversed(range(10, 20))), *((i, (i + 1) % 10, 10 + (i + 1) % 10, 10 + i) for i in range(10))], m, lisse=False); e.parent = k; return k


def guirlande(P, coul=("#FFD23F", "#FF7A5C", "#FFF4D6", "#7FE0C6")):
    """Fil tendu de point en point et ses ampoules ; renvoie les quatre matières lumineuses (elles clignotent)."""
    c = bpy.data.curves.new("fil", "CURVE"); c.dimensions = "3D"; c.bevel_depth = 0.008; Q = []
    for a, b in zip(P, P[1:]):
        for i in range(10): u = i / 10; q = [a[j] + (b[j] - a[j]) * u for j in (0, 1, 2)]; q[2] += SOL - 0.10 * math.sin(math.pi * u); Q.append(q)
    s = c.splines.new("POLY"); s.points.add(len(Q) - 1); [setattr(s.points[i], "co", (*q, 1)) for i, q in enumerate(Q)]; o = bpy.data.objects.new("fil", c); bpy.context.scene.collection.objects.link(o); c.materials.append(carton("#3A3F4B")); M = []
    for h in coul: m = matiere("ampoule " + h, hexa(h), 0.35); p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Emission Color"].default_value = (*hexa(h), 1); p.inputs["Emission Strength"].default_value = 3.0; m.cycles.emission_sampling = "NONE"; M.append(m)
    for i, q in enumerate(Q[2::4]): b = tour("ampoule", [(0.012, 0), (0.042, 0.03), (0.046, 0.06), (0.03, 0.09), (0.004, 0.1)], M[i % 4], 14); b.location = (q[0], q[1], q[2] - 0.11)
    return [m.node_tree.nodes["Principled BSDF"] for m in M]


def toit():
    """Toit de tôle rouge, qui se soulève comme un couvercle."""
    k = vide("toit", (0, 2.85, 1.98)); V, F = [], []; n = 92
    for x0, x1, z0, z1 in ((-3.55, 0, 0, 1.25), (0, 3.55, 1.25, 0)):
        d = len(V)
        for u in (0, 1):
            for i in range(n + 1): V.append((x0 + (x1 - x0) * u, -4.6 + 9.2 * i / n, z0 + (z1 - z0) * u + 0.035 * math.cos(i * math.pi / 1.5)))
        F += [(d + i, d + i + 1, d + n + 2 + i, d + n + 1 + i) for i in range(n)]
    o = objet("tole", V, F, carton("#C8402F", 0.55)); s = o.modifiers.new("e", "SOLIDIFY"); s.thickness = 0.05; o.parent = k; bloc((0.26, 9.3, 0.07), (0, 0, 1.24), "#A83224", 0.03, parent=k)
    for y in (-4.35, 4.35): p = objet("pignon", [(-3.2, y, 0.02), (3.2, y, 0.02), (0, y, 1.16)], [(0, 1, 2)], carton("#FFF7E8"), lisse=False); q = p.modifiers.new("e", "SOLIDIFY"); q.thickness = 0.1; p.parent = k
    return k


# ---------- dehors : le terrain, la haie, les arbres, le tribunal
TERRAIN = [(-5.1, -5.0), (5.1, -5.0), (5.1, 9.2), (-5.1, 9.2)]
def dehors():
    S = {}; bloc((400, 400, 0.4), (3, 8, -0.72), "#5478CE", 0.0, nom="table"); bloc((13.2, 17.0, 0.32), (0, 2.1, -0.32), "#7DBE6A", 0.12, nom="terrain"); bloc((1.7, 4.4, 0.03), (-1.2, -4.2, -0.005), "#C96F45", 0.01, nom="chemin"); r = np.random.default_rng(3)
    for i in range(150):                                                  # touffes d'herbe de papier
        x, y = r.uniform(-6.2, 6.2), r.uniform(-6.0, 10.2)
        if -3.6 < x < 3.6 and -2.4 < y < 7.6 or -2.3 < x < -0.1 and y < -1.8: continue
        o = objet("touffe", [(-0.07, 0, 0), (0.0, 0, 0.2), (0.03, 0, 0), (0.0, 0.0, 0), (0.09, 0, 0.16), (0.1, 0, 0), (-0.11, 0, 0.13), (-0.09, 0, 0), (-0.03, 0, 0)], [(0, 1, 2), (3, 4, 5), (6, 7, 8)], carton(("#5FA653", "#8CCB74", "#6DB35E")[i % 3]), lisse=False); o.location = (x, y, 0); o.rotation_euler = (0, 0, r.uniform(-0.6, 0.6)); o.scale = (r.uniform(0.8, 1.5),) * 3
    for i in range(4): x = 1.9 + i * 0.9; o = rond(0.42, 0.52, (x + 0.1, -4.3, 0), "#4E9A57", haut=0.72); b = o.modifiers["b"]; b.width = 0.16; b.segments = 4
    arbres = (("manguier", -4.7, 8.3, 3.9), ("manguier", 4.9, 7.4, 3.3), ("manguier", 4.6, -2.4, 2.4))
    for p, x, y, h in arbres: J = json.load(open(os.path.join(PERSOS, "decor", "poses.json")))["poses"][p]; o = feuille_image(os.path.join(PERSOS, "decor", p + ".png"), h * J["largeur"] / J["hauteur"], h, p, emission=0.06); o.location = (x, y, 0); o.rotation_euler = (math.radians(-8), 0, 0); rond(0.5, 0.05, (x, y + 0.05, 0), "#B8743C")
    S["bornes"] = [borne(i + 1) for i in range(4)]; [setattr(o, "scale", (3.1,) * 3) for o in S["bornes"]]; S["ligne"] = limite(); S["tribunal"], S["spots"] = tribunal((12.5, 3.2, -0.3)); return S


def limite(pas=0.62, vide_=0.24):
    """La limite en bandes jaunes de papier, posées l'une après l'autre."""
    L = []
    for (x0, y0), (x1, y1) in zip(TERRAIN, TERRAIN[1:] + TERRAIN[:1]):
        l = math.hypot(x1 - x0, y1 - y0) - 0.9; n = round(l / pas); a = math.degrees(math.atan2(y1 - y0, x1 - x0))
        for i in range(n): u = (0.45 + l * (i + 0.5) / n) / (l + 0.9); L.append(boite("bande", (l / n - vide_, 0.26, 0.04), carton("#FFD100", emission=0.35), 0.01, (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, 0.02))); L[-1].rotation_euler = (0, 0, math.radians(a))
    return L


def tribunal(pos):
    k = vide("tribunal", pos); [bloc((7.4 - i * 0.5, 5.6 - i * 0.5, 0.2), (0, 0, i * 0.2), c, 0.02, parent=k) for i, c in enumerate(("#CFC8BA", "#DDD6C8", "#EBE5D8"))]; bloc((5.4, 3.0, 2.7), (0, 0.7, 0.6), "#F3EEE2", 0.03, parent=k)
    for i in range(6): x = -2.45 + i * 0.98; rond(0.19, 2.35, (x, -1.35, 0.78), "#FFFFFF", 36, k, 0.86); bloc((0.52, 0.52, 0.18), (x, -1.35, 0.6), "#E4DCCB", 0.03, parent=k); bloc((0.5, 0.5, 0.16), (x, -1.35, 3.1), "#E4DCCB", 0.03, parent=k)
    bloc((5.9, 4.0, 0.42), (0, 0.2, 3.26), "#FBF8F0", 0.03, parent=k); f = objet("fronton", [(-3.05, -1.85, 3.68), (3.05, -1.85, 3.68), (0, -1.85, 5.0)], [(0, 1, 2)], carton("#FFFFFF"), lisse=False); s = f.modifiers.new("e", "SOLIDIFY"); s.thickness = 0.3; s.offset = 0; f.parent = k
    for a in (-1, 1): o = bloc((3.45, 4.2, 0.14), (0, 0, 0), "#B9543F", 0.03, parent=k); o.location = (a * 1.52, 0.2, 4.42); o.rotation_euler = (0, a * math.radians(23.4), 0)
    g = boite("dedans", (1.14, 0.02, 1.9), carton("#FFD58A", emission=0.9), 0, (0, -0.815, 1.55)); g.parent = k; bloc((1.34, 0.10, 0.10), (0, -0.85, 2.5), "#E4DCCB", 0.02, parent=k); V = []
    for a in (-1, 1): h = vide("gond", (a * 0.575, -0.86, 0.6)); h.parent = k; bloc((0.565, 0.07, 1.88), (-a * 0.285, 0, 0), "#8A522D", 0.02, parent=h); bloc((0.40, 0.02, 0.66), (-a * 0.285, -0.04, 0.16), "#A8683A", 0.01, parent=h); bloc((0.40, 0.02, 0.66), (-a * 0.285, -0.04, 1.02), "#A8683A", 0.01, parent=h); bloc((0.05, 0.05, 0.16), (-a * 0.50, -0.06, 0.88), "#FFC93C", 0.01, parent=h); V.append(h)
    mot("TRIBUNAL", 0.52, (0, -1.83, 3.47), k)
    or_ = matiere("or", hexa("#F2B632"), 0.35, 0.6); b = tour("fleau", [(0.045, 0), (0.035, 0.86), (0.07, 0.9), (0.01, 0.99)], or_, 24); b.location = (0, -2.02, 3.86); b.parent = k; z = vide("balance", (0, -2.02, 4.62)); z.parent = k; q = boite("bras", (1.0, 0.05, 0.05), or_, 0.01); q.parent = z; pl = []
    for x in (-0.46, 0.46): h = vide("plateau", (x, 0, 0)); h.parent = z; p = tour("plateau", [(0.02, 0), (0.14, 0.03), (0.19, 0.08)], or_, 28); p.location = (0, 0, -0.38); p.parent = h; g = boite("chaine", (0.015, 0.015, 0.34), or_, 0, (0, 0, -0.17)); g.parent = h; pl.append(h)
    bloc((9.2, 7.6, 0.3), (0, 0, -0.29), "#B9CFA0", 0.1, parent=k); L = [lampe((pos[0] + x, pos[1] - 4.2, 1.4), 0, "#FFE0B0", 0.6, "spot") for x in (-2.4, 2.4)] + [lampe((pos[0], pos[1] - 0.95, 2.6), 0, "#FFC77D", 0.3, "porche")]; [l.__setitem__("plein", w) for l, w in zip(L, (330, 330, 60))]; return dict(gonds=V, balance=z, plateaux=pl), L


def ambiance():
    """Le ciel qui éclaire, le ciel que l'on voit (réglés image par image) et le soleil ; renvoie les réglages."""
    sc = bpy.context.scene; w = bpy.data.worlds.new("ciel"); sc.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; vu, l, m = N.new("ShaderNodeBackground"), N.new("ShaderNodeLightPath"), N.new("ShaderNodeMixShader"); L.new(l.outputs["Is Camera Ray"], m.inputs[0]); L.new(N["Background"].outputs[0], m.inputs[1]); L.new(vu.outputs[0], m.inputs[2]); L.new(m.outputs[0], N["World Output"].inputs[0]); s = bpy.data.lights.new("soleil", "SUN"); s.angle = math.radians(5); o = bpy.data.objects.new("soleil", s); sc.collection.objects.link(o); return (N["Background"], vu), o
