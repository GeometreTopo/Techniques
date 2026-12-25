"""020 · les modèles du propriétaire en 3D : l'homme (avatars Rocketbox, MIT, habillés d'après sa planche), le GNSS Hi-Target, la borne. Mètres ; l'homme regarde vers -Y."""
import bpy, math, os
import numpy as np
from mathutils import Matrix, Vector

RB = os.environ.get("ROCKETBOX", "/home/user/microsoft/microsoft-rocketbox/Assets/"); TEX = os.environ.get("TEX020", "/tmp/claude-0/s/735348525586/scratchpad/b3d/tex/")


# ---------- matières
def image(f, couleur=True):
    i = bpy.data.images.load(f if os.path.isabs(f) else TEX + f, check_existing=True); i.colorspace_settings.name = "sRGB" if couleur else "Non-Color"; return i


def matiere(nom, coul=(0.8, 0.8, 0.8), rug=0.6, metal=0.0, tex=None, normale=None, sss=0.0, vernis=0.0, alpha=False, emission=0.0, relief=0.8):
    m = bpy.data.materials.new(nom); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; p.inputs["Base Color"].default_value = (*coul, 1); p.inputs["Roughness"].default_value = rug; p.inputs["Metallic"].default_value = metal
    p.inputs["Coat Weight"].default_value = vernis; p.inputs["Subsurface Weight"].default_value = sss; p.inputs["Subsurface Radius"].default_value = (0.012, 0.005, 0.003); p.inputs["Subsurface Scale"].default_value = 1.0
    if tex:
        t = N.new("ShaderNodeTexImage"); t.image = image(tex); L.new(t.outputs["Color"], p.inputs["Base Color"])
        if alpha: L.new(t.outputs["Alpha"], p.inputs["Alpha"])
        if emission: L.new(t.outputs["Color"], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = emission
    if normale:
        t = N.new("ShaderNodeTexImage"); t.image = image(normale, False); n = N.new("ShaderNodeNormalMap"); n.inputs["Strength"].default_value = relief; L.new(t.outputs["Color"], n.inputs["Color"]); L.new(n.outputs["Normal"], p.inputs["Normal"])
    return m


# ---------- maillages
def objet(nom, V, F, mat=None, lisse=True, uv=None, coll=None):
    me = bpy.data.meshes.new(nom); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F]); me.update(); o = bpy.data.objects.new(nom, me); (coll or bpy.context.scene.collection).objects.link(o)
    if uv is not None: c = me.uv_layers.new(name="UV").data; c.foreach_set("uv", np.float32(uv).ravel())
    if mat: [me.materials.append(m) for m in (mat if isinstance(mat, (list, tuple)) else [mat])]
    if lisse: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return o


def tour(nom, profil, mat, n=64, ferme=True, ang=None):
    """Solide de révolution autour de Z : profil [(rayon, z)…], de bas en haut."""
    A = np.linspace(0, 2 * np.pi, n, endpoint=False); V = [(r * math.cos(a), r * math.sin(a), z) for r, z in profil for a in A]; F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(profil) - 1) for j in range(n)]
    if ferme: F += [tuple(reversed(range(n))), tuple(range((len(profil) - 1) * n, len(profil) * n))]
    o = objet(nom, V, F, mat); o.data.set_sharp_from_angle(angle=math.radians(ang or 40)); return o


def boite(nom, dim, mat, biseau=0.0, pos=(0, 0, 0)):
    x, y, z = (d / 2 for d in dim); V = [(sx * x, sy * y, sz * z) for sz in (-1, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; o = objet(nom, V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat, lisse=False); o.location = pos
    if biseau: b = o.modifiers.new("biseau", "BEVEL"); b.width = biseau; b.segments = 3; o.data.polygons.foreach_set("use_smooth", [True] * 6)
    return o


def panneau_courbe(nom, rayon, z0, z1, a0, a1, mat, n=24, dr=0.0006, incline=0.0):
    """Décalcomanie posée sur un cylindre (angles en degrés, 0 = -Y, vers +X) ; « incline » : le rayon diminue vers le bas."""
    V, uv, F = [], [], []; A = np.linspace(a0, a1, n)
    for z, w in ((z0, 0), (z1, 1)):
        r = rayon + dr - incline * (1 - w); V += [(r * math.sin(math.radians(a)), -r * math.cos(math.radians(a)), z) for a in A]
    for j in range(n - 1): F.append((j, j + 1, n + j + 1, n + j)); uv += [(j / (n - 1), 0), ((j + 1) / (n - 1), 0), ((j + 1) / (n - 1), 1), (j / (n - 1), 1)]
    return objet(nom, V, F, mat, uv=uv)


def parenter(p, *enfants):
    for e in enfants: e.parent = p
    return p


# ---------- GNSS Hi-Target (planches marque/gnss) : origine à la pointe, 1,80 m jusqu'au sommet
def arrondi(P, k=3):
    """Profil adouci (coins coupés k fois) : pas de facettes en gros plan."""
    for _ in range(k): P = [P[0], *(tuple(u * a[i] + (1 - u) * b[i] for i in (0, 1)) for a, b in zip(P, P[1:]) for u in (0.75, 0.25)), P[-1]]
    return P


def gnss(haut=1.80):
    blanc, jaune, gris = matiere("dome", (0.86, 0.87, 0.89), 0.32, vernis=0.4), matiere("bande", (0.90, 0.47, 0.012), 0.38, vernis=0.3), matiere("embase", (0.17, 0.18, 0.19), 0.55)
    alu, noir, carb, acier = matiere("alu", (0.72, 0.73, 0.75), 0.30, 1.0), matiere("noir", (0.012, 0.012, 0.013), 0.5), matiere("carbone", (0.013, 0.013, 0.014), 0.34, vernis=0.5), matiere("acier", (0.50, 0.47, 0.42), 0.35, 1.0)
    N, L = carb.node_tree.nodes, carb.node_tree.links; t, r = N.new("ShaderNodeTexChecker"), N.new("ShaderNodeMapping"); c = N.new("ShaderNodeTexCoord"); r.inputs["Scale"].default_value = (420, 420, 420); r.inputs["Rotation"].default_value = (0.5, 0.5, 0.78); t.inputs["Scale"].default_value = 1
    t.inputs["Color1"].default_value = (0.010, 0.010, 0.011, 1); t.inputs["Color2"].default_value = (0.032, 0.032, 0.035, 1); L.new(c.outputs["Object"], r.inputs["Vector"]); L.new(r.outputs["Vector"], t.inputs["Vector"]); L.new(t.outputs["Color"], N["Principled BSDF"].inputs["Base Color"])
    g = bpy.data.objects.new("GNSS", None); bpy.context.scene.collection.objects.link(g); z = haut - 0.102; R = 0.083; E = []                              # z : dessous du récepteur
    E.append(tour("embase", arrondi([(0.018, z - 0.010), (0.021, z - 0.008), (0.023, z + 0.001), (0.040, z + 0.003), (0.060, z + 0.006), (0.069, z + 0.013), (0.0745, z + 0.026), (0.0785, z + 0.040), (0.0795, z + 0.0455)]), gris, 128))
    E.append(tour("bande", [(0.0790, z + 0.0445), (0.0815, z + 0.0450), (R, z + 0.0475), (R, z + 0.0640), (0.0822, z + 0.0668), (0.0800, z + 0.0675)], jaune, 128)); D = [(0.0812, z + 0.0668), (0.0815, z + 0.074), (0.0795, z + 0.082), (0.072, z + 0.0895), (0.060, z + 0.0948), (0.044, z + 0.0985), (0.024, z + 0.1010), (0.003, z + 0.1020)]
    E.append(tour("dome", arrondi(D), blanc, 128)); E.append(panneau_courbe("panneau", 0.0775, z + 0.0125, z + 0.0365, -25, 25, matiere("temoins", tex="panneau.png", rug=0.25, emission=0.35), dr=0.0012, incline=0.0075))
    E.append(panneau_courbe("logo", 0.0815, z + 0.0695, z + 0.0800, -19, 19, matiere("logo-bleu", tex="logo-bleu.png", alpha=True, rug=0.4)))
    E += [tour("tube", [(0.0135, haut - 0.33), (0.0135, z - 0.009)], alu, 40), tour("mat", [(0.0160, 0.135), (0.0160, haut - 0.31)], carb, 40), tour("bague", [(0.0185, haut - 0.345), (0.0185, haut - 0.305), (0.0165, haut - 0.303)], noir, 40), tour("bague-bas", [(0.0180, 0.100), (0.0185, 0.103), (0.0185, 0.138), (0.0165, 0.140)], noir, 40)]
    E.append(tour("pointe", [(0.0006, 0.0), (0.0030, 0.012), (0.0085, 0.060), (0.0110, 0.088), (0.0118, 0.102)], acier, 40)); E.append(panneau_courbe("logo-mat", 0.0160, 0.62, 0.80, -52, 52, matiere("logo-blanc", tex="logo-blanc.png", alpha=True, rug=0.5)))
    uv = E[-1].data.uv_layers[0].data; q = np.empty(len(uv) * 2, np.float32); uv.foreach_get("uv", q); q = q.reshape(-1, 2); uv.foreach_set("uv", np.stack([1 - q[:, 1], 1 - q[:, 0]], 1).ravel())                       # le logo se lit de haut en bas
    zc = haut - 0.66; bras = bpy.data.objects.new("contrôleur", None); bpy.context.scene.collection.objects.link(bras); bras.location = (0, -0.052, zc); bras.rotation_euler = (math.radians(-16), 0, 0); c = boite("coque", (0.092, 0.024, 0.186), noir, 0.007)
    w, h = 0.0905, 0.182; f = objet("facade", [(-w / 2, -0.01215, -h / 2), (w / 2, -0.01215, -h / 2), (w / 2, -0.01215, h / 2), (-w / 2, -0.01215, h / 2)], [(0, 1, 2, 3)], matiere("ecran", tex="controleur.png", rug=0.22, emission=0.55), uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    parenter(bras, c, f, boite("mors-g", (0.014, 0.034, 0.036), noir, 0.004, (-0.051, 0.002, -0.008)), boite("mors-d", (0.014, 0.034, 0.036), noir, 0.004, (0.051, 0.002, -0.008)), boite("dos", (0.05, 0.016, 0.05), noir, 0.004, (0, 0.019, -0.008)))
    E += [bras, tour("pince", [(0.0245, zc - 0.028), (0.0245, zc + 0.018)], noir, 40), boite("bras", (0.018, 0.034, 0.020), noir, 0.003, (0, -0.030, zc - 0.004))]; v = tour("molette", [(0.010, -0.012), (0.010, 0.012)], noir, 14); v.rotation_euler = (0, math.pi / 2, 0); v.location = (0.034, 0, zc - 0.006); E.append(v)
    return parenter(g, *E)


# ---------- la borne (marque/borne) : origine au ras du sol, 30 cm hors de terre, 12 cm enterrés
def borne(graine=1):
    rs = np.random.default_rng(graine); m = matiere("beton", tex="borne-net.png", rug=0.92); N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; t = [x for x in N if x.type == "TEX_IMAGE"][0]; b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = 0.30; b.inputs["Distance"].default_value = 0.003
    L.new(t.outputs["Color"], b.inputs["Height"]); L.new(b.outputs["Normal"], p.inputs["Normal"]); g = N.new("ShaderNodeNewGeometry"); s = N.new("ShaderNodeSeparateXYZ"); r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = 0.0; r.inputs["From Max"].default_value = 0.075; x = N.new("ShaderNodeMix"); x.data_type = "RGBA"
    x.blend_type = "MULTIPLY"; c = N.new("ShaderNodeTexCoord"); L.new(c.outputs["Object"], s.inputs["Vector"]); L.new(s.outputs["Z"], r.inputs["Value"]); inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; L.new(r.outputs["Result"], inv.inputs[1]); L.new(inv.outputs[0], x.inputs["Factor"])
    L.new(t.outputs["Color"], x.inputs["A"]); x.inputs["B"].default_value = (0.62, 0.36, 0.22, 1); L.new(x.outputs["Result"], p.inputs["Base Color"]); m1 = m.copy(); [setattr(q, "image", image("borne-face.png")) for q in m1.node_tree.nodes if q.type == "TEX_IMAGE"]      # pied taché de terre rouge ; m1 : la face à la brindille
    bas, haut, z0, z1, n = 0.092, 0.058, -0.12, 0.30, 26; V, F, uv = [], [], []
    for k in range(4):                                                  # quatre faces : la face de sa photo, retournée une fois sur deux
        a = k * math.pi / 2; ca, sa = math.cos(a), math.sin(a); d = len(V)
        for i in range(n + 1):
            w = i / n; q = bas + (haut - bas) * w; z = z0 + (z1 - z0) * w
            for j in range(n + 1): u = j / n * 2 - 1; V.append((q * (u * ca - 1 * -sa), q * (u * sa - 1 * ca), z))
        for i in range(n):
            for j in range(n):
                F.append((d + i * (n + 1) + j, d + i * (n + 1) + j + 1, d + (i + 1) * (n + 1) + j + 1, d + (i + 1) * (n + 1) + j)); e = lambda ii, jj: ((jj / n if k % 2 == 0 else 1 - jj / n), max(0.0, (z0 + (z1 - z0) * ii / n) / z1)); uv += [e(i, j), e(i, j + 1), e(i + 1, j + 1), e(i + 1, j)]
    d = len(V); V += [(haut * (j / n * 2 - 1), haut * (i / n * 2 - 1), z1) for i in range(n + 1) for j in range(n + 1)]; g = lambda j, i: (0.1 + j / n * 0.57, 0.1 + i / n * 0.57)          # même pas que les côtés : l'arête reste fermée
    for i in range(n):
        for j in range(n): F.append((d + i * (n + 1) + j, d + i * (n + 1) + j + 1, d + (i + 1) * (n + 1) + j + 1, d + (i + 1) * (n + 1) + j)); uv += [g(j, i), g(j + 1, i), g(j + 1, i + 1), g(j, i + 1)]
    o = objet("borne", V, F, [m, m1], uv=uv); o.data.polygons.foreach_set("material_index", [int(i < n * n) for i in range(len(F))]); w = o.modifiers.new("souder", "WELD"); w.merge_threshold = 0.0005; b = o.modifiers.new("aretes", "BEVEL"); b.width = 0.009; b.segments = 3; b.limit_method = "ANGLE"; b.angle_limit = 0.7
    t = bpy.data.textures.new("grain", "CLOUDS"); t.noise_scale = 0.018; t.noise_depth = 4; d = o.modifiers.new("grain", "DISPLACE"); d.texture = t; d.strength = 0.0028; d.texture_coords = "LOCAL"; t2 = bpy.data.textures.new("bosses", "CLOUDS"); t2.noise_scale = 0.09; d = o.modifiers.new("bosses", "DISPLACE"); d.texture = t2; d.strength = 0.007; d.texture_coords = "LOCAL"
    ro = matiere("rouille", (0.115, 0.050, 0.024), 0.88, 0.15); N, L = ro.node_tree.nodes, ro.node_tree.links; q = N.new("ShaderNodeTexNoise"); q.inputs["Scale"].default_value = 260; q.inputs["Detail"].default_value = 6; q.inputs["Roughness"].default_value = 0.7; c = N.new("ShaderNodeTexCoord"); L.new(c.outputs["Object"], q.inputs[0]); e = N.new("ShaderNodeValToRGB"); e.color_ramp.elements[0].position, e.color_ramp.elements[1].position = 0.32, 0.68; e.color_ramp.elements[0].color = (0.035, 0.016, 0.010, 1); e.color_ramp.elements[1].color = (0.290, 0.115, 0.042, 1); L.new(q.outputs[0], e.inputs[0]); L.new(e.outputs[0], N["Principled BSDF"].inputs["Base Color"]); b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = 0.9; b.inputs["Distance"].default_value = 0.0012; L.new(q.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], N["Principled BSDF"].inputs["Normal"])          # fer rouillé, grenu
    fer = tour("fer", [(0.0056, 0.27), (0.0058, 0.290), (0.0054, 0.305), (0.0059, 0.318), (0.0056, 0.326), (0.0042, 0.330)], ro, 18); fer.parent = o; return o                                      # la pointe se pose à z = 0,330


# ---------- l'homme
def fbx(f):
    avant = set(bpy.data.objects); bpy.ops.wm.fbx_import(filepath=f); L = [o for o in bpy.data.objects if o not in avant]; [bpy.data.objects.remove(o) for o in L if o.type == "EMPTY"]; L = [o for o in bpy.data.objects if o not in avant]
    a, m = next(o for o in L if o.type == "ARMATURE"), next((o for o in L if o.type == "MESH"), None); bpy.context.view_layer.update()
    if m: w = m.matrix_world.copy(); m.parent = None; m.matrix_world = Matrix.Identity(4); m.data.transform(w)                              # maillage dans le repère du monde : 0 = le sol, -Y = devant
    return a, m


def garder(o, f):
    """Ne garde que les faces choisies : f(indice de matière, centre, uv moyen)."""
    me = o.data; uv = me.uv_layers[0].data; J = [p.index for p in me.polygons if not f(p.material_index, p.center, sum((uv[i].uv for i in p.loop_indices), Vector((0, 0))) / p.loop_total)]; import bmesh; b = bmesh.new(); b.from_mesh(me); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.faces[i] for i in J], context="FACES"); b.to_mesh(me); b.free(); return o


def peser(o, arm, os_):
    g = o.vertex_groups.new(name=os_); g.add(range(len(o.data.vertices)), 1.0, "REPLACE"); m = o.modifiers.new("os", "ARMATURE"); m.object = arm; o.parent = arm; o.matrix_parent_inverse = arm.matrix_world.inverted(); return o


def gilet(corps, arm):
    """Gilet : le torse recopié, gonflé de 11 mm, peint d'après la planche (bandes, liseré) dans le repère du corps au repos."""
    g = corps.copy(); g.data = corps.data.copy(); g.name = "gilet"; bpy.context.scene.collection.objects.link(g); g.matrix_parent_inverse = corps.matrix_parent_inverse.copy(); garder(g, lambda m, c, uv: 0.325 < uv.x < 0.677 and uv.y > 0.135 and c.z > 0.86); import bmesh
    b = bmesh.new(); b.from_mesh(g.data); bmesh.ops.subdivide_edges(b, edges=b.edges[:], cuts=1, use_grid_fill=True, smooth=0.0); b.normal_update()
    for v in b.verts: v.co += v.normal * (0.011 + 0.006 * max(0, min(1, (1.05 - v.co.z) / 0.15)))
    b.to_mesh(g.data); b.free(); a = g.data.attributes.new("repos", "FLOAT_VECTOR", "POINT"); co = np.empty(len(g.data.vertices) * 3, np.float32); g.data.vertices.foreach_get("co", co); a.data.foreach_set("vector", co)
    m = bpy.data.materials.new("gilet"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; at = N.new("ShaderNodeAttribute"); at.attribute_name = "repos"; se = N.new("ShaderNodeSeparateXYZ"); L.new(at.outputs["Vector"], se.inputs[0]); x, y, z = se.outputs
    def ma(op, *q):
        n = N.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate(q):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    def bande(v, c, d, f=0.0012): return ma("SMOOTH_MIN", 1.0, ma("MAXIMUM", 0.0, ma("DIVIDE", ma("SUBTRACT", d, ma("ABSOLUTE", ma("SUBTRACT", v, c))), f)), 0.0)           # 1 dans la bande, 0 dehors
    ax = ma("ABSOLUTE", x); hz = ma("MAXIMUM", bande(z, 1.150, 0.027), bande(z, 1.030, 0.027)); ve = ma("MULTIPLY", bande(ax, 0.112, 0.024), ma("GREATER_THAN", z, 1.15)); gr = ma("MAXIMUM", hz, ve); av = ma("LESS_THAN", y, 0.0)                              # av : devant
    cou = ma("SUBTRACT", ma("SQRT", ma("ADD", ma("POWER", ax, 2.0), ma("POWER", ma("SUBTRACT", y, 0.014), 2.0))), 0.079); vee = ma("SUBTRACT", ma("ADD", 1.250, ma("MULTIPLY", ax, 2.35)), z); d1 = ma("MINIMUM", cou, ma("ADD", ma("MULTIPLY", vee, 0.42), ma("MULTIPLY", ma("GREATER_THAN", y, -0.030), 9.0)))                                              # encolure : ronde autour du cou, V devant
    em = ma("SUBTRACT", ma("ADD", 0.178, ma("MULTIPLY", ma("POWER", ma("ABSOLUTE", ma("SUBTRACT", z, 1.30)), 2.0), 1.1)), ax); em = ma("MAXIMUM", em, ma("MULTIPLY", ma("SUBTRACT", 1.215, z), 10.0)); d2 = ma("SUBTRACT", z, 0.905)                                      # emmanchure, ourlet
    d = ma("MINIMUM", ma("MINIMUM", d1, em), d2); al = ma("GREATER_THAN", d, 0.0); li = ma("MAXIMUM", ma("LESS_THAN", d, 0.0065), ma("MULTIPLY", av, bande(x, 0.0, 0.004)))
    n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 420; bu = N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = 0.25; bu.inputs["Distance"].default_value = 0.0008; L.new(at.outputs["Vector"], n.inputs["Vector"]); L.new(n.outputs[0], bu.inputs["Height"]); pl = N.new("ShaderNodeTexNoise"); pl.inputs["Scale"].default_value = 6.5; pl.inputs["Detail"].default_value = 3; pl.inputs["Distortion"].default_value = 1.4; mq = N.new("ShaderNodeMapping"); mq.inputs["Scale"].default_value = (1.5, 1.5, 0.7); L.new(at.outputs["Vector"], mq.inputs[0]); L.new(mq.outputs[0], pl.inputs[0]); b2 = N.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = 0.75; b2.inputs["Distance"].default_value = 0.030; L.new(pl.outputs[0], b2.inputs["Height"]); L.new(b2.outputs[0], bu.inputs["Normal"]); L.new(bu.outputs[0], p.inputs["Normal"])          # plis du tissu
    def mel(f, A, Bc):
        k = N.new("ShaderNodeMix"); k.data_type = "RGBA"; L.new(f, k.inputs["Factor"])
        for s, v in (("A", A), ("B", Bc)):
            if isinstance(v, tuple): k.inputs[s].default_value = (*v, 1)
            else: L.new(v, k.inputs[s])
        return k.outputs["Result"]
    c = mel(li, mel(gr, (0.56, 0.95, 0.004), (0.27, 0.285, 0.31)), (0.018, 0.018, 0.020)); us = N.new("ShaderNodeTexNoise"); us.inputs["Scale"].default_value = 11; us.inputs["Detail"].default_value = 7; us.inputs["Roughness"].default_value = 0.68; L.new(at.outputs["Vector"], us.inputs[0]); ur = N.new("ShaderNodeMapRange"); ur.inputs["From Min"].default_value, ur.inputs["From Max"].default_value, ur.inputs["To Min"].default_value, ur.inputs["To Max"].default_value = 0.34, 0.62, 0.70, 1.04; L.new(us.outputs[0], ur.inputs["Value"]); hv = N.new("ShaderNodeHueSaturation"); L.new(ur.outputs["Result"], hv.inputs["Value"]); L.new(c, hv.inputs["Color"]); L.new(hv.outputs[0], p.inputs["Base Color"]); L.new(al, p.inputs["Alpha"]); p.inputs["Roughness"].default_value = 0.72; em_ = mel(ma("MAXIMUM", gr, li), (0.55, 0.95, 0.0), (0, 0, 0)); L.new(em_, p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = 0.10
    g.data.materials.clear(); g.data.materials.append(m); s = g.modifiers.new("epaisseur", "SOLIDIFY"); s.thickness = 0.0025; s.offset = 1; g.modifiers.move(len(g.modifiers) - 1, 0); return g


def casquette(arm, tete_haut=1.803):
    """Casquette noire : calotte à six panneaux, ouverture en arc derrière, sangle et boucle en laiton, visière."""
    toile = matiere("casquette", (0.0115, 0.0115, 0.0145), 0.82); N, L = toile.node_tree.nodes, toile.node_tree.links; n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 900; b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = 0.7; b.inputs["Distance"].default_value = 0.0008; L.new(n.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], N["Principled BSDF"].inputs["Normal"])
    a, bb, h, z0, cy = 0.0925, 0.1185, 0.108, tete_haut - 0.090, -0.009; nu, nv = 96, 20; V, F = [], []; P = lambda t, w: (a * math.cos(w) * math.sin(t), cy - bb * math.cos(w) * math.cos(t), z0 + h * math.sin(w) * (1 - 0.06 * math.cos(w)))                  # t = 0 devant (-Y)
    for i in range(nv + 1):
        for j in range(nu): x, y, z = P(2 * math.pi * j / nu, math.pi / 2 * i / nv); g = 1 + 0.030 * (math.sin(math.pi * (j % 16) / 16) ** 0.55 - 0.7) * min(1, i / 3) * (1 - i / nv) ** 0.4; V.append((x * g, cy + (y - cy) * g, z))                  # six panneaux cousus, un peu bombés
    F = [(i * nu + j, i * nu + (j + 1) % nu, (i + 1) * nu + (j + 1) % nu, (i + 1) * nu + j) for i in range(nv) for j in range(nu)]; uv = [q for i in range(nv) for j in range(nu) for q in (((j / nu), i / nv), ((j + 1) / nu, i / nv), ((j + 1) / nu, (i + 1) / nv), (j / nu, (i + 1) / nv))]
    tc = toile.copy(); N, L = tc.node_tree.nodes, tc.node_tree.links; u = N.new("ShaderNodeUVMap"); m = N.new("ShaderNodeMapping"); m.inputs["Location"].default_value = (-0.5 / 0.080, 0, 0); m.inputs["Scale"].default_value = (1 / 0.080, 1 / 0.46, 0); l = N.new("ShaderNodeVectorMath"); l.operation = "LENGTH"; k = N.new("ShaderNodeMath"); k.operation = "GREATER_THAN"; k.inputs[1].default_value = 1.0
    L.new(u.outputs[0], m.inputs[0]); L.new(m.outputs[0], l.inputs[0]); L.new(l.outputs["Value"], k.inputs[0]); L.new(k.outputs[0], N["Principled BSDF"].inputs["Alpha"])                                     # l'arc de derrière, net
    c = objet("casquette", V, F, tc, uv=uv); s = c.modifiers.new("epaisseur", "SOLIDIFY"); s.thickness = 0.002; T = np.linspace(-0.62, 0.62, 25); V = []; F = []
    for t in T:
        for z in (0.0, 0.017): x, y, _ = P(math.pi + t, 0.0); V.append((x * 1.012, cy + (y - cy) * 1.012, z0 + 0.004 + z))
    F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(T) - 1)]; sg = objet("sangle", V, F, toile); s = sg.modifiers.new("epaisseur", "SOLIDIFY"); s.thickness = 0.0025; s.offset = 1
    la = matiere("laiton", (0.62, 0.43, 0.16), 0.32, 1.0); x, y, _ = P(math.pi, 0.0); bk = [boite("boucle", d, la, 0.0005, (x + q[0], y * 1.03 + 0.002, z0 + 0.0125 + q[1])) for d, q in (((0.021, 0.0025, 0.0022), (0, 0.0105)), ((0.021, 0.0025, 0.0022), (0, -0.0105)), ((0.0022, 0.0025, 0.023), (0.0105, 0)), ((0.0022, 0.0025, 0.023), (-0.0105, 0)))]
    V, F, nu, nv = [], [], 33, 9
    for i in range(nv):
        w = i / (nv - 1)
        for j in range(nu): u = j / (nu - 1) * 2 - 1; x, y, _ = P(u * 1.12, 0.0); V.append((x * (1 + 0.05 * w), y - 0.072 * w * (1 - 0.55 * abs(u) ** 2.6), z0 + 0.004 - 0.021 * w ** 1.3 - 0.013 * u * u * (0.35 + w)))
    F = [(i * nu + j, (i + 1) * nu + j, (i + 1) * nu + j + 1, i * nu + j + 1) for i in range(nv - 1) for j in range(nu - 1)]; vi = objet("visiere", V, F, toile); s = vi.modifiers.new("epaisseur", "SOLIDIFY"); s.thickness = 0.0032; bt = tour("bouton", [(0.007, 0.0), (0.006, 0.003), (0.001, 0.005)], toile, 16); bt.location = (0, cy, z0 + h - 0.001); oe = []
    for k in range(6):                                                  # œillets, un par panneau
        t, w = 2 * math.pi * (k + 0.5) / 6, 0.92; q = Vector(P(t, w)); e = 0.01; nr = (Vector(P(t + e, w)) - q).cross(Vector(P(t, w + e)) - q).normalized(); g = tour("oeillet", [(0.0018, 0.0), (0.0032, 0.0013), (0.0048, 0.0004)], toile, 16); g.data.transform(Matrix.Translation(q + nr * 0.0022 + Vector((0, 0, 0))) @ nr.to_track_quat("Z", "Y").to_matrix().to_4x4()); oe.append(g)
    return [peser(o, arm, "Bip01 Head") for o in (c, sg, vi, bt, *bk, *oe)]


def montre(arm):
    """Montre noire au poignet gauche."""
    noir = matiere("montre", (0.012, 0.012, 0.013), 0.45); m, a = (arm.matrix_world @ arm.data.bones["Bip01 L Hand"].matrix_local).translation, (arm.matrix_world @ arm.data.bones["Bip01 L Forearm"].matrix_local).translation; ax = (m - a).normalized(); c = m - ax * 0.022
    R_ = ax.to_track_quat("Z", "X").to_matrix().to_4x4(); b = tour("bracelet", [(0.0305, -0.011), (0.0320, -0.010), (0.0320, 0.010), (0.0305, 0.011)], noir, 40, ferme=False); b.scale = (1.0, 0.86, 1); d = tour("boitier", [(0.020, 0.0), (0.0215, 0.002), (0.0215, 0.009), (0.019, 0.011)], noir, 32); L = []
    for o, q in ((b, Matrix.Identity(4)), (d, Matrix.Translation((0, 0.027, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "X"))):
        T = Matrix.Translation(c) @ R_ @ q @ Matrix.Diagonal((*o.scale, 1)); o.data.transform(T); o.scale = (1, 1, 1); L.append(peser(o, arm, "Bip01 L Forearm"))
    return L


def ourlet(corps):
    """Jean droit : l'ourlet s'arrête sur la bottine (11 cm du sol) au lieu de couvrir la chaussure, et se resserre d'un cinquième."""
    for v in corps.data.vertices:
        if v.co.z < 0.42: g = 1 if v.co.x > 0 else -1; k = (v.co.z - 0.102) / 0.395; ax, ay = g * (0.117 - 0.008 * k), 0.015 - 0.031 * k; u = (0.42 - v.co.z) / 0.396; e = 1 - 0.20 * u ** 0.8; v.co = Vector((ax + (v.co.x - ax) * e, ay + (v.co.y - ay) * e, 0.42 - u * 0.310))


def bottines(arm):
    """Bottines de travail de sa planche : cuir gris sombre, semelle épaisse crantée, lacets, couture du bout."""
    cuir, sem, lac = matiere("cuir", (0.050, 0.047, 0.044), 0.68), matiere("semelle", (0.085, 0.080, 0.074), 0.88), matiere("lacet", (0.020, 0.019, 0.018), 0.85); N, L = cuir.node_tree.nodes, cuir.node_tree.links; c = N.new("ShaderNodeTexCoord"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 38; n.inputs["Detail"].default_value = 9; n.inputs["Roughness"].default_value = 0.72; L.new(c.outputs["Object"], n.inputs[0])
    b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = 0.55; b.inputs["Distance"].default_value = 0.0035; L.new(n.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], N["Principled BSDF"].inputs["Normal"]); q = N.new("ShaderNodeValToRGB"); q.color_ramp.elements[0].color = (0.032, 0.030, 0.029, 1); q.color_ramp.elements[1].color = (0.120, 0.098, 0.080, 1); q.color_ramp.elements[0].position, q.color_ramp.elements[1].position = 0.40, 0.85; L.new(n.outputs[0], q.inputs[0]); L.new(q.outputs[0], N["Principled BSDF"].inputs["Base Color"])          # cuir patiné, un peu de poussière
    S = [-0.085, -0.080, -0.068, -0.045, -0.015, 0.015, 0.035, 0.055, 0.080, 0.110, 0.140, 0.165, 0.185, 0.198, 0.205]; LA = [0.012, 0.024, 0.032, 0.0375, 0.0385, 0.039, 0.040, 0.042, 0.0455, 0.050, 0.0515, 0.048, 0.039, 0.026, 0.012]; HA = [0.062, 0.092, 0.112, 0.134, 0.150, 0.156, 0.145, 0.126, 0.106, 0.089, 0.079, 0.072, 0.063, 0.052, 0.040]
    T = np.linspace(-0.085, 0.205, 46); T = np.concatenate([[T[0]], T[1:-1], [T[-1]]]); w, h = np.interp(T, S, LA), np.interp(T, S, HA); f_ = np.float64([0.246, -0.969]); lat = np.float64([0.969, 0.246]); out = []
    for g, cote in ((1, "L"), (-1, "R")):
        pt = lambda s_, x, z: (g * (0.117 + f_[0] * s_ + lat[0] * x), 0.015 + f_[1] * s_ + lat[1] * x, z)
        def surf(i, a): e = 2 / 2.7; ca, sa = math.cos(a), math.sin(a); return w[i] * math.copysign(abs(ca) ** e, ca), 0.026 + (h[i] - 0.026) * max(0.0, sa) ** e
        m = 20; V = [pt(T[i], *surf(i, math.pi * j / m)) for i in range(len(T)) for j in range(m + 1)]; F = [(i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j)[::g] for i in range(len(T) - 1) for j in range(m)] + [tuple(range(m + 1))[::-g], tuple((len(T) - 1) * (m + 1) + j for j in range(m + 1))[::g]]; o1 = objet("tige-" + cote, V, F, cuir)
        cont = [(T[i], w[i] + 0.0045) for i in range(len(T))] + [(T[i], -w[i] - 0.0045) for i in range(len(T) - 1, -1, -1)]; k = len(cont); V, F = [], []; Zs = (0.0, 0.004, 0.012, 0.0145, 0.024, 0.031)          # semelle : crans en bas, liseré en haut
        for z in Zs:
            for i, (s_, x) in enumerate(cont): cr = 0.0028 * (1 if (i // 1) % 2 else 0) if z < 0.013 else 0.0; b_ = z + (0.007 if z < 0.003 and -0.030 < s_ < 0.045 else 0); ds = 0.0045 * (int(s_ > 0.19) - int(s_ < -0.08)); V.append(pt(s_ + ds, x - math.copysign(cr + (0.002 if z > 0.03 else 0), x), b_))
        for a_ in range(len(Zs) - 1): F += [(a_ * k + i, a_ * k + (i + 1) % k, (a_ + 1) * k + (i + 1) % k, (a_ + 1) * k + i)[::g] for i in range(k)]
        F += [tuple(range(k))[::-g], tuple((len(Zs) - 1) * k + i for i in range(k))[::g]]; o2 = objet("semelle-" + cote, V, F, sem, lisse=False)
        def tube(P, r_, mat, nom, n_=6):
            P = [Vector(p) for p in P]; V, F = [], []
            for i, p in enumerate(P):
                d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u = d.orthogonal().normalized() if i == 0 else (u - d * u.dot(d)).normalized(); v = d.cross(u); V += [tuple(p + (u * math.cos(2 * math.pi * a / n_) + v * math.sin(2 * math.pi * a / n_)) * r_) for a in range(n_)]
            F = [(i * n_ + a, i * n_ + (a + 1) % n_, (i + 1) * n_ + (a + 1) % n_, (i + 1) * n_ + a) for i in range(len(P) - 1) for a in range(n_)]; return objet(nom, V, F, mat)
        ligne = lambda s0, s1, a0, a1, dz=0.0012: [(lambda i, a: (lambda x, z: pt(T[i], x * 1.02, z + dz))(*surf(i, a)))(int(np.argmin(abs(T - (s0 + (s1 - s0) * q)))), a0 + (a1 - a0) * q) for q in np.linspace(0, 1, 9)]; L_ = [o1, o2]
        for i in range(5): s0 = 0.040 + 0.014 * i; L_ += [tube(ligne(s0, s0 + 0.014, 1.05, 2.09), 0.0021, lac, f"lacet{i}{cote}"), tube(ligne(s0 + 0.014, s0, 1.05, 2.09, 0.0020), 0.0021, lac, f"lacet{i}{cote}b")]
        L_ += [tube(ligne(0.142, 0.142, 0.12, 3.02, 0.0004), 0.0011, cuir, "bout" + cote), tube(ligne(-0.030, -0.030, 0.12, 3.02, 0.0004), 0.0010, cuir, "talon" + cote)]
        for o in L_:                                                    # le bout suit l'os des orteils
            G = {b: o.vertex_groups.new(name=f"Bip01 {cote} {b}") for b in ("Foot", "Toe0")}
            for v in o.data.vertices: s_ = (g * v.co.x - 0.117) * f_[0] + (v.co.y - 0.015) * f_[1]; t = min(1.0, max(0.0, (s_ - 0.105) / 0.045)); G["Foot"].add([v.index], 1 - t, "REPLACE"); G["Toe0"].add([v.index], t, "REPLACE")
            md = o.modifiers.new("squelette", "ARMATURE"); md.object = arm; o.parent = arm; o.matrix_parent_inverse = arm.matrix_world.inverted(); out.append(o)
    return out


def tissu(m, vetement=True):
    """Usure : grain de toile, délavage inégal, léger voile de poussière. Rien n'est uni dans la réalité."""
    if not vetement: return m
    N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; c = [l.from_socket for l in L if l.to_socket == p.inputs["Base Color"]][0]; nr = [l.from_socket for l in L if l.to_socket == p.inputs["Normal"]][0]; u = N.new("ShaderNodeUVMap")
    def bruit(e, d, b=0.6): q = N.new("ShaderNodeTexNoise"); q.inputs["Scale"].default_value = e; q.inputs["Detail"].default_value = d; q.inputs["Roughness"].default_value = b; L.new(u.outputs[0], q.inputs[0]); return q.outputs[0]
    def borne_(x, a, b, c_, d): q = N.new("ShaderNodeMapRange"); q.inputs["From Min"].default_value, q.inputs["From Max"].default_value, q.inputs["To Min"].default_value, q.inputs["To Max"].default_value = a, b, c_, d; L.new(x, q.inputs["Value"]); return q.outputs["Result"]
    f, g = bruit(620, 3, 0.7), bruit(9, 5); mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; L.new(borne_(f, 0.35, 0.65, 0.80, 1.16), mu.inputs[0]); L.new(borne_(g, 0.32, 0.68, 0.78, 1.14), mu.inputs[1]); v = N.new("ShaderNodeHueSaturation"); L.new(mu.outputs[0], v.inputs["Value"]); L.new(c, v.inputs["Color"])
    x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.inputs["B"].default_value = (0.30, 0.17, 0.10, 1); L.new(borne_(bruit(5, 6, 0.7), 0.52, 0.80, 0.0, 0.22), x.inputs["Factor"]); L.new(v.outputs[0], x.inputs["A"]); L.new(x.outputs["Result"], p.inputs["Base Color"])          # poussière rouge, par endroits
    b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = 0.35; b.inputs["Distance"].default_value = 0.0012; L.new(f, b.inputs["Height"]); L.new(nr, b.inputs["Normal"]); L.new(b.outputs[0], p.inputs["Normal"]); return m


def homme():
    a, corps = fbx(RB + "Avatars/Adults/Male_Adult_11/Export/Male_Adult_11.fbx"); b, tete = fbx(RB + "Avatars/Adults/Male_Adult_12/Export/Male_Adult_12.fbx"); a.name = "Homme"; chaussure = lambda c, uv: c.z < 0.25 and (lambda q, v: (156 < q < 226 and v > 486) or (156 < q < 272 and v > 598))(min(uv.x, 1 - uv.x) * 700, (1 - uv.y) * 700); garder(corps, lambda m, c, uv: m == 0 and not chaussure(c, uv)); ourlet(corps); garder(tete, lambda m, c, uv: m == 1)
    for o, t, n, s in ((corps, "corps.jpg", "corps-n.png", 0.02), (tete, "tete.jpg", "tete-n.png", 0.06)):
        o.data.materials.clear(); o.data.materials.append(tissu(matiere(o.name, tex=t, normale=n, rug=0.62, sss=s, relief=1.7 if o is corps else 0.9), o is corps)); o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
        for m in o.modifiers:
            if m.type == "ARMATURE": m.object = a
        o.parent = a; o.matrix_parent_inverse = a.matrix_world.inverted()
    bpy.data.objects.remove(b); corps.name, tete.name = "corps", "tete"; a.animation_data_clear(); return a, [corps, tete, gilet(corps, a), *casquette(a), *montre(a), *bottines(a)]
