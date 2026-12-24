"""020 · le lieu : parcelle de maïs de 936 m² bordée de forêt, sentier de terre rouge et de feuilles mortes, une borne à chaque angle. D'après les images du propriétaire (marque/borne, homme-casquette)."""
import bpy, math, os
import numpy as np
from mathutils import Vector
import modeles as M

PH = os.environ.get("POLYHAVEN", "/tmp/claude-0/s/735348525586/scratchpad/b3d/ph/")
BORNES = [(0.0, 0.0), (31.6, 3.4), (34.2, 29.8), (2.9, 33.1)]                     # mètres, dans l'ordre de la marche


def dans(p, q):
    """Points p (n, 2) dans le polygone convexe q, et distance signée au bord (positive dedans)."""
    q = np.float64(q); d = np.full(len(p), 1e9)
    for a, b in zip(q, np.roll(q, -1, 0)): e = b - a; n = np.array([-e[1], e[0]]) / np.linalg.norm(e); d = np.minimum(d, (p - a) @ n)
    return d


def relief(x, y): return 0.05 * np.sin(x * 0.31 + 0.6) * np.cos(y * 0.27) + 0.022 * np.sin(x * 1.13 + y * 0.8) + 0.012 * np.sin(x * 2.9 - y * 2.3)


def feuille(L, l, chute=0.5, pli=0.25, n=9, ondes=0.0, rs=None, tete=0.45):
    """Limbe le long de +X : largeur en fuseau, nervure pliée, pointe qui retombe. Sommets, faces, uv (v = 0,5 sur la nervure)."""
    V, uv, F = [], [], []; x = z = 0.0; a = 0.0; ds = L / (n - 1); ph = rs.uniform(0, 6) if rs is not None else 0.0
    for i in range(n):
        s = i / (n - 1); w = l / 2 * (math.sin(math.pi * min(1, s / tete) / 2) ** 0.8 if s < tete else max(0.0, math.cos(math.pi * (s - tete) / (1 - tete) / 2)) ** 0.75) + l * 0.012
        for k, t in enumerate((-1, -0.5, 0, 0.5, 1)): V.append((x, w * t, z + pli * w * abs(t) + ondes * w * abs(t) ** 2 * math.sin(s * 17 + ph + (t > 0) * 1.7))); uv.append((s, k / 4))
        a = -chute * s ** 1.3; x += ds * math.cos(a); z += ds * math.sin(a)
    for i in range(n - 1): F += [(i * 5 + k, i * 5 + k + 1, i * 5 + k + 6, i * 5 + k + 5) for k in range(4)]
    return np.float64(V), F, uv


class Plante:
    """Assemble limbes et tiges en un seul maillage à deux matières (0 : feuille, 1 : tige)."""
    def __init__(s): s.V, s.F, s.U, s.M = [], [], [], []; s.n = 0
    def limbe(s, f, pos, az, el, roulis=0.0):
        V, F, uv = f; cr, sr = math.cos(roulis), math.sin(roulis); V = np.stack([V[:, 0], V[:, 1] * cr - V[:, 2] * sr, V[:, 1] * sr + V[:, 2] * cr], 1); ce, se = math.cos(el), math.sin(el); V = np.stack([V[:, 0] * ce - V[:, 2] * se, V[:, 1], V[:, 0] * se + V[:, 2] * ce], 1); ca, sa = math.cos(az), math.sin(az)
        V = np.stack([V[:, 0] * ca - V[:, 1] * sa, V[:, 0] * sa + V[:, 1] * ca, V[:, 2]], 1) + np.float64(pos); s.V.append(V); s.F += [tuple(i + s.n for i in f_) for f_ in F]; s.U += [uv[i] for f_ in F for i in f_]; s.M += [0] * len(F); s.n += len(V)
    def tige(s, P, r0, r1, n=6):
        P = np.float64(P); A = np.linspace(0, 2 * np.pi, n, endpoint=False); V = [p + np.array([math.cos(a), math.sin(a), 0]) * (r0 + (r1 - r0) * i / (len(P) - 1)) for i, p in enumerate(P) for a in A]
        F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)]; s.V.append(np.float64(V)); s.F += [tuple(i + s.n for i in f) for f in F]; s.U += [((i % n) / n, (i // n) / len(P)) for f in F for i in f]; s.M += [1] * len(F); s.n += len(V)
    def objet(s, nom, mats, coll):
        o = M.objet(nom, np.concatenate(s.V), s.F, mats, uv=s.U, coll=coll); o.data.polygons.foreach_set("material_index", s.M); return o


def vert(nom, a, b, nervure, rug=0.45, transl=0.42):
    """Feuille vivante : teinte variable d'une plante à l'autre, nervure claire, lumière qui traverse."""
    m = bpy.data.materials.new(nom); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; o = N.new("ShaderNodeObjectInfo"); x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.inputs["A"].default_value = (*a, 1); x.inputs["B"].default_value = (*b, 1)
    ge = N.new("ShaderNodeNewGeometry"); ad = N.new("ShaderNodeMath"); ad.operation = "ADD"; mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 0.55; mv = N.new("ShaderNodeMath"); mv.operation = "MULTIPLY"; mv.inputs[1].default_value = 0.45
    L.new(o.outputs["Random"], mu.inputs[0]); L.new(ge.outputs["Random Per Island"], mv.inputs[0]); L.new(mu.outputs[0], ad.inputs[0]); L.new(mv.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], x.inputs["Factor"])
    u = N.new("ShaderNodeUVMap"); s = N.new("ShaderNodeSeparateXYZ"); L.new(u.outputs[0], s.inputs[0]); d = N.new("ShaderNodeMath"); d.operation = "SUBTRACT"; d.inputs[1].default_value = 0.5; ab = N.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = 0.012; r.inputs["From Max"].default_value = 0.05; r.inputs["To Min"].default_value = 1; r.inputs["To Max"].default_value = 0
    L.new(s.outputs["Y"], d.inputs[0]); L.new(d.outputs[0], ab.inputs[0]); L.new(ab.outputs[0], r.inputs["Value"]); y = N.new("ShaderNodeMix"); y.data_type = "RGBA"; y.inputs["B"].default_value = (*nervure, 1); L.new(r.outputs[0], y.inputs["Factor"]); L.new(x.outputs["Result"], y.inputs["A"])
    w = N.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value = 9; w.inputs["Distortion"].default_value = 1.2; mp = N.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, 0.75); mp.inputs["Scale"].default_value = (2.2, 1, 1); L.new(u.outputs[0], mp.inputs[0]); L.new(mp.outputs[0], w.inputs[0]); bu = N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = 0.22; bu.inputs["Distance"].default_value = 0.002; L.new(w.outputs[0], bu.inputs["Height"]); L.new(bu.outputs[0], p.inputs["Normal"])
    L.new(y.outputs["Result"], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = rug; p.inputs["Specular IOR Level"].default_value = 0.35; t = N.new("ShaderNodeBsdfTranslucent"); h = N.new("ShaderNodeHueSaturation"); h.inputs["Saturation"].default_value = 1.15; h.inputs["Value"].default_value = 1.5; L.new(y.outputs["Result"], h.inputs["Color"]); L.new(h.outputs[0], t.inputs["Color"])
    q = N.new("ShaderNodeMixShader"); q.inputs[0].default_value = transl; L.new(p.outputs[0], q.inputs[1]); L.new(t.outputs[0], q.inputs[2]); L.new(q.outputs[0], N["Material Output"].inputs["Surface"]); return m


def reserve(nom):
    c = bpy.data.collections.new(nom); return c                          # hors de la scène : ne sert qu'aux copies


def mais(k, c, mats):
    rs = np.random.default_rng(100 + k); p = Plante(); H = rs.uniform(1.75, 2.35); px, py = rs.uniform(-0.05, 0.05, 2); T = lambda z: (px * (z / H) ** 2, py * (z / H) ** 2, z); p.tige([T(z) for z in np.linspace(-0.05, H, 12)], 0.0150, 0.0060, 8); az = rs.uniform(0, 6.28)
    for i in range(int(rs.integers(10, 13))):
        s = (i + 1.2) / 13; z = H * (0.10 + 0.86 * s); L = 0.62 + 0.42 * math.sin(math.pi * min(1, s * 1.05)); el = rs.uniform(0.95, 1.25) * (0.80 + 0.35 * s); p.limbe(feuille(L * rs.uniform(0.9, 1.1), rs.uniform(0.072, 0.095), rs.uniform(1.9, 2.7) * (1.1 - 0.45 * s), 0.30, 15, 0.28, rs, 0.28), T(z), az + math.pi * i + rs.normal(0, 0.22), el, rs.normal(0, 0.25))
    for i in range(7): a = rs.uniform(0, 6.28); e = rs.uniform(0.25, 0.75); p.tige([np.float64(T(H)) + np.float64([math.cos(a) * e * q * 0.22, math.sin(a) * e * q * 0.22, 0.26 * q * (1 - 0.35 * e * q)]) for q in np.linspace(0, 1, 5)], 0.0028, 0.0018, 4)          # la fleur mâle
    return p.objet(f"mais{k}", mats, c)


def etoile(k, c, mats, H):
    """Arbuste aux feuilles lancéolées en étoile, comme dans son image de forêt."""
    rs = np.random.default_rng(300 + k); p = Plante(); n = 1 if H < 0.6 else int(rs.integers(2, 5))
    for t in range(n):
        a = rs.uniform(0, 6.28); w = rs.uniform(0.05, 0.30) * (n > 1); h = H * rs.uniform(0.72, 1.0); T = lambda s: (math.cos(a) * w * h * s ** 1.5, math.sin(a) * w * h * s ** 1.5, h * s); p.tige([T(s) for s in np.linspace(-0.02, 1, 9)], 0.004 + 0.0055 * h, 0.0025, 6); z = 0.22 if H > 0.6 else 0.35
        while z <= 1.001:
            m = int(rs.integers(5, 8)); b = rs.uniform(0, 6.28); L = (0.30 if H > 0.6 else 0.42 * H + 0.04) * rs.uniform(0.75, 1.15) * (1.0 - 0.25 * (z > 0.97)); [p.limbe(feuille(L * rs.uniform(0.85, 1.1), L * rs.uniform(0.23, 0.29), rs.uniform(0.7, 1.5), 0.22, 8, 0.05, rs, 0.42), T(z), b + 6.283 * i / m + rs.normal(0, 0.1), rs.uniform(0.05, 0.55) + 0.35 * (z > 0.97), rs.normal(0, 0.15)) for i in range(m)]; z += (0.17 if H > 0.6 else 0.33) * rs.uniform(0.85, 1.25)
    return p.objet(f"etoile{k}", mats, c)


def morte(k, c, m):
    rs = np.random.default_rng(500 + k); L = rs.uniform(0.055, 0.130); V, F, uv = feuille(L, L * rs.uniform(0.24, 0.40), rs.uniform(-2.2, 2.4), rs.uniform(-0.6, 1.1), 14, rs.uniform(0.15, 0.6), rs, 0.42); V[:, 0] -= L * 0.45; return M.objet(f"morte{k}", V, F, m, uv=[uv[i] for f in F for i in f], coll=c)


def tronc(k, c, mats):
    """Arbre fin de lisière : tronc de 12 à 17 cm, branches dès 2,8 m, feuilles en étoile."""
    rs = np.random.default_rng(700 + k); H = rs.uniform(6.0, 8.0); r = rs.uniform(0.060, 0.085); T = lambda z: np.float64([0.16 * math.sin(z * 0.7 + k) * z / H, 0.16 * math.cos(z * 0.55 + 2 * k) * z / H, z]); p = Plante(); n = 18; Z = np.linspace(-0.15, H, 26); V, F, uv = [], [], []
    for i, z in enumerate(Z):
        q = T(z); t = i / 25
        for j in range(n + 1): a = 2 * math.pi * j / n; w = r * (1 - 0.72 * t) * (1 + 0.30 * math.exp(-t * 40)) * (1 + 0.05 * math.sin(3 * a + i * 0.5) + 0.03 * math.sin(7 * a - i)); V.append((q[0] + w * math.cos(a), q[1] + w * math.sin(a), q[2]))
    for i in range(25):
        for j in range(n): F.append((i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j)); uv += [(jj / n, ii * H / 25 / 0.75) for ii, jj in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]
    p.V.append(np.float64(V)); p.F += F; p.U += uv; p.M += [1] * len(F); p.n += len(V)
    for b in range(int(rs.integers(15, 20))):
        z0 = rs.uniform(2.8, H * 0.98); a = rs.uniform(0, 6.28); L = rs.uniform(0.9, 1.9) * (1.15 - 0.5 * z0 / H); mt = rs.uniform(0.35, 0.8); Q = lambda q: T(z0) + np.float64([math.cos(a) * L * q, math.sin(a) * L * q, L * (mt * q - 0.35 * q * q)]); p.tige([Q(q) for q in np.linspace(0, 1, 6)], 0.012, 0.004, 5)
        for q in (0.35, 0.55, 0.72, 0.87, 1.0): m = int(rs.integers(5, 8)); f = rs.uniform(0, 6.28); [p.limbe(feuille(rs.uniform(0.20, 0.32), rs.uniform(0.055, 0.080), rs.uniform(0.8, 1.7), 0.22, 7, 0.05, rs, 0.42), Q(q), f + 6.283 * i / m, rs.uniform(-0.2, 0.5), rs.normal(0, 0.2)) for i in range(m)]
    return p.objet(f"tronc{k}", mats, c)


def motte(k, c, m):
    import bmesh; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=3, radius=1.0); rs = np.random.default_rng(900 + k); f = rs.normal(0, 1, (7, 3)) * 1.9; ph = rs.uniform(0, 6, 7); co = rs.normal(0, 1, (9, 3)); co /= np.linalg.norm(co, axis=1)[:, None]; ct = rs.uniform(0.45, 0.85, 9)
    for v in b.verts: d = sum(math.sin(float(np.dot(f[i], v.co)) + ph[i]) for i in range(7)) / 7; e = sum(math.sin(float(np.dot(f[i], v.co)) * 4.3 + ph[i]) for i in range(7)) / 7; q = np.float64(v.co); [q.__isub__(c_ * max(0.0, float(q @ c_) - t_)) for c_, t_ in zip(co, ct)]; v.co = Vector(q) * (1 + 0.30 * d + 0.13 * e + rs.normal(0, 0.025)); v.co.z *= 0.8
    me = bpy.data.meshes.new(f"motte{k}"); b.to_mesh(me); b.free(); me.materials.append(m); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); o = bpy.data.objects.new(me.name, me); c.objects.link(o); return o


def terre():
    """Terre rouge émiettée : teinte variable d'une motte à l'autre, grain fin."""
    m = M.matiere("terre", (0.2, 0.07, 0.03), 0.98); N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; o = N.new("ShaderNodeObjectInfo"); c = N.new("ShaderNodeTexCoord"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 3.5; n.inputs["Detail"].default_value = 8; n.inputs["Roughness"].default_value = 0.75; L.new(c.outputs["Object"], n.inputs[0])
    a = N.new("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = 0.6; L.new(o.outputs["Random"], a.inputs[0]); b = N.new("ShaderNodeMath"); b.operation = "MULTIPLY"; b.inputs[1].default_value = 0.6; L.new(n.outputs[0], b.inputs[0]); L.new(b.outputs[0], a.inputs[2]); r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = (0.085, 0.030, 0.014, 1); r.color_ramp.elements[1].color = (0.330, 0.150, 0.070, 1)
    L.new(a.outputs[0], r.inputs[0]); L.new(r.outputs[0], p.inputs["Base Color"]); u = N.new("ShaderNodeBump"); u.inputs["Strength"].default_value = 0.8; u.inputs["Distance"].default_value = 0.25; L.new(n.outputs[0], u.inputs["Height"]); L.new(u.outputs[0], p.inputs["Normal"]); p.inputs["Specular IOR Level"].default_value = 0.15; return m


def semer(nom, P, ech, rot, ind, c):
    """Copies d'une réserve posées sur des points, avec taille, rotation et choix du modèle."""
    n = len(P); me = bpy.data.meshes.new(nom); me.vertices.add(n); me.vertices.foreach_set("co", np.float32(P).ravel()); a = me.attributes.new("ech", "FLOAT", "POINT"); a.data.foreach_set("value", np.float32(ech)); a = me.attributes.new("rot", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", np.float32(rot).ravel()); a = me.attributes.new("ind", "INT", "POINT"); a.data.foreach_set("value", np.int32(ind))
    o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); g = bpy.data.node_groups.new(nom, "GeometryNodeTree"); g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"); N, L = g.nodes, g.links
    i, s, ip, ci = N.new("NodeGroupInput"), N.new("NodeGroupOutput"), N.new("GeometryNodeInstanceOnPoints"), N.new("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = c; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True; ip.inputs["Pick Instance"].default_value = True
    def at(k, t): q = N.new("GeometryNodeInputNamedAttribute"); q.data_type = t; q.inputs["Name"].default_value = k; return q.outputs["Attribute"]
    L.new(i.outputs[0], ip.inputs["Points"]); L.new(ci.outputs[0], ip.inputs["Instance"]); L.new(at("ind", "INT"), ip.inputs["Instance Index"]); L.new(at("ech", "FLOAT"), ip.inputs["Scale"]); L.new(at("rot", "FLOAT_VECTOR"), ip.inputs["Rotation"]); L.new(ip.outputs[0], s.inputs[0]); m = o.modifiers.new("semis", "NODES"); m.node_group = g; return o


def sol():
    """Terrain : litière brune sur terre rouge ; la terre rouge affleure sur le sentier et autour des bornes."""
    n = 760; x = np.linspace(-42, 77, n); y = np.linspace(-42, 76, n); X, Y = np.meshgrid(x, y); Z = relief(X, Y); V = np.stack([X, Y, Z], -1).reshape(-1, 3); I = np.arange(n * n).reshape(n, n); F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new("sol"); me.vertices.add(n * n); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set("use_smooth", [True] * len(F)); me.update(); me.validate()
    d = dans(V[:, :2], BORNES); r = np.min([np.hypot(V[:, 0] - a, V[:, 1] - b) for a, b in BORNES], 0); rouge = np.clip(1 - abs(d - 0.35) / 1.15, 0, 1) * 0.62 + np.clip((d - 1.0) / 1.5, 0, 1) * 0.75; rouge = np.maximum(rouge, np.clip((0.62 - r) / 0.16, 0, 1) * 1.4); a = me.attributes.new("rouge", "FLOAT", "POINT"); a.data.foreach_set("value", rouge.astype(np.float32))
    o = bpy.data.objects.new("sol", me); bpy.context.scene.collection.objects.link(o); m = bpy.data.materials.new("sol"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; co = N.new("ShaderNodeTexCoord")
    def jeu(dossier, e, rot):
        q = N.new("ShaderNodeMapping"); q.inputs["Scale"].default_value = (e, e, e); q.inputs["Rotation"].default_value = (0, 0, rot); L.new(co.outputs["Object"], q.inputs[0]); s = []
        for k in ("Diffuse", "Rough", "nor_gl", "Displacement"): t = N.new("ShaderNodeTexImage"); t.image = M.image(f"{PH}{dossier}/{k}.jpg", k == "Diffuse"); L.new(q.outputs[0], t.inputs[0]); s.append(t.outputs[0])
        return s
    A, B = jeu("forest_leaves_03", 1 / 1.7, 0.4), jeu("red_laterite_soil_stones", 1 / 1.9, 1.1); at = N.new("ShaderNodeAttribute"); at.attribute_name = "rouge"; no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1.7; no.inputs["Detail"].default_value = 9; no.inputs["Roughness"].default_value = 0.68; L.new(co.outputs["Object"], no.inputs[0])
    s1 = N.new("ShaderNodeMath"); s1.operation = "MULTIPLY_ADD"; s1.inputs[1].default_value = 2.6; s1.inputs[2].default_value = -1.62; L.new(no.outputs[0], s1.inputs[0]); s2 = N.new("ShaderNodeMath"); s2.operation = "MULTIPLY_ADD"; s2.inputs[1].default_value = 1.75; s2.use_clamp = True; L.new(at.outputs["Fac"], s2.inputs[0]); L.new(s1.outputs[0], s2.inputs[2])
    def mel(a, b, rgba=True):
        k = N.new("ShaderNodeMix"); k.data_type = "RGBA"; L.new(s2.outputs[0], k.inputs["Factor"]); L.new(a, k.inputs["A"]); L.new(b, k.inputs["B"]); return k.outputs["Result"]
    ha, hb = N.new("ShaderNodeHueSaturation"), N.new("ShaderNodeHueSaturation"); ha.inputs["Saturation"].default_value = 1.0; ha.inputs["Value"].default_value = 1.05; L.new(A[0], ha.inputs["Color"]); hb.inputs["Hue"].default_value = 0.512; hb.inputs["Saturation"].default_value = 1.05; hb.inputs["Value"].default_value = 1.35; L.new(B[0], hb.inputs["Color"])
    L.new(mel(ha.outputs[0], hb.outputs[0]), p.inputs["Base Color"]); L.new(mel(A[1], B[1]), p.inputs["Roughness"]); nm = N.new("ShaderNodeNormalMap"); nm.space = "OBJECT" if False else "TANGENT"; bu = N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = 0.9; bu.inputs["Distance"].default_value = 0.028; L.new(mel(A[3], B[3]), bu.inputs["Height"]); L.new(bu.outputs[0], p.inputs["Normal"]); N.remove(nm); o.data.materials.append(m); return o


def lieu(proche=None, graine=7):
    """Tout le lieu. « proche » : (x, y, rayon) où la litière, les mottes et les jeunes plants sont denses (autour de la caméra)."""
    rs = np.random.default_rng(graine); sol(); B = np.float64(BORNES); C = B.mean(0); obj = [M.borne(k + 1) for k in range(4)]
    for k, (o, (x, y)) in enumerate(zip(obj, BORNES)): o.location = (x, y, float(relief(x, y)) - 0.005); o.rotation_euler = (0, 0, [0.35, -0.5, 0.9, -0.15][k]); o.name = f"borne{k + 1}"
    tige = M.matiere("tige", (0.17, 0.24, 0.055), 0.6); bois = M.matiere("bois-vert", (0.12, 0.10, 0.045), 0.8); fm = [vert("mais", (0.050, 0.150, 0.014), (0.105, 0.230, 0.022), (0.34, 0.42, 0.14)), tige]; fe = [vert("etoile", (0.055, 0.165, 0.016), (0.155, 0.300, 0.030), (0.36, 0.46, 0.13), 0.38), bois]
    ec = bpy.data.materials.new("ecorce"); ec.use_nodes = True; N, L = ec.node_tree.nodes, ec.node_tree.links; t = N.new("ShaderNodeTexImage"); t.image = M.image(PH + "bark_brown_02/Diffuse.jpg"); L.new(t.outputs[0], N["Principled BSDF"].inputs["Base Color"]); d = N.new("ShaderNodeTexImage"); d.image = M.image(PH + "bark_brown_02/Displacement.jpg", False); b = N.new("ShaderNodeBump"); b.inputs["Distance"].default_value = 0.012; L.new(d.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], N["Principled BSDF"].inputs["Normal"]); N["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    mm = vert("morte", (0.105, 0.050, 0.022), (0.330, 0.195, 0.105), (0.30, 0.19, 0.11), 0.8, 0.22); mo = terre(); cm, cg, cp, cf, ct, cc = (reserve(n) for n in ("r-mais", "r-grands", "r-petits", "r-mortes", "r-troncs", "r-mottes"))
    [mais(k, cm, fm) for k in range(7)]; [etoile(k, cg, fe, (1.3, 1.7, 2.1, 2.5, 2.9, 1.0)[k]) for k in range(6)]; [etoile(20 + k, cp, fe, (0.16, 0.24, 0.32, 0.45)[k]) for k in range(4)]; [morte(k, cf, mm) for k in range(16)]; [tronc(k, ct, [fe[0], ec]) for k in range(5)]; [motte(k, cc, mo) for k in range(5)]
    z = lambda P: np.column_stack([P, relief(P[:, 0], P[:, 1])]); lib = lambda P, r: np.min([np.hypot(P[:, 0] - a, P[:, 1] - b) for a, b in BORNES], 0) > r; tz = lambda n: np.column_stack([np.zeros(n), np.zeros(n), rs.uniform(0, 6.283, n)])
    u = (B[1] - B[0]) / np.linalg.norm(B[1] - B[0]); v = np.array([-u[1], u[0]]); G = np.array([B[0] + u * i * 0.42 + v * j * 0.82 for i in range(-4, 95) for j in range(-4, 50)]); G += rs.normal(0, 0.05, G.shape); G = G[(dans(G, BORNES) > 1.45) & lib(G, 1.9)]; k = len(G); semer("champ", z(G), rs.uniform(0.86, 1.10, k), tz(k) + np.column_stack([rs.normal(0, 0.05, k), rs.normal(0, 0.05, k), np.zeros(k)]), rs.integers(0, 7, k), cm)     # le maïs : rangs de 82 cm
    P = rs.uniform((-26, -26), (61, 60), (36000, 2)); d = dans(P, BORNES); Q = P[(d < -0.95) & (d > -20) & (rs.random(len(P)) < np.clip(0.16 + 0.55 * np.exp((d + 0.95) / 2.6), 0, 0.66)) & lib(P, 1.35)]; k = len(Q); semer("foret", z(Q), rs.uniform(0.75, 1.18, k), tz(k), rs.integers(0, 6, k), cg)
    P = rs.uniform((-34, -34), (69, 68), (2600, 2)); d = dans(P, BORNES); Q = P[(d < -1.25) & (d > -30) & lib(P, 1.6) & (rs.random(len(P)) < 0.35 + 0.45 * (d > -6))]; k = len(Q); semer("troncs", z(Q), rs.uniform(0.8, 1.25, k), tz(k), rs.integers(0, 5, k), ct)
    P = rs.uniform((-14, -14), (48, 47), (30000, 2)); d = dans(P, BORNES); Q = P[(d < 1.7) & (d > -7) & lib(P, 0.62) & (rs.random(len(P)) < np.where((d > -0.55) & (d < 1.1), 0.09, 0.40))]; k = len(Q); semer("jeunes", z(Q), rs.uniform(0.6, 1.25, k), tz(k), rs.integers(0, 4, k), cp)
    def litiere(cx, cy, R, n, nom):
        a, r = rs.uniform(0, 6.283, n), R * np.sqrt(rs.random(n)); P = np.column_stack([cx + r * np.cos(a), cy + r * np.sin(a)]); d = dans(P, BORNES); g = (d < 1.9) & lib(P, 0.34) & (rs.random(n) < np.where((d > -0.45) & (d < 0.95), 0.42, 1.0)) & (rs.random(n) < np.clip((np.min([np.hypot(P[:, 0] - a_, P[:, 1] - b_) for a_, b_ in BORNES], 0) - 0.25) / 0.6, 0.12, 1)); P = P[g]; k = len(P); q = z(P); q[:, 2] += rs.uniform(0.004, 0.030, k)
        semer(nom, q, rs.uniform(0.6, 1.25, k), np.column_stack([rs.normal(0, 0.30, k), rs.normal(0, 0.30, k), rs.uniform(0, 6.283, k)]), rs.integers(0, 16, k), cf)
    litiere(17, 16, 27, 90000, "litiere")
    for i, (x, y) in enumerate(BORNES):                                 # terre rouge remuée autour de chaque borne
        n = 5200; a, r = rs.uniform(0, 6.283, n), 0.11 + 0.44 * rs.random(n) ** 0.85; P = np.column_stack([x + r * np.cos(a), y + r * np.sin(a)]); q = z(P); e = 0.0022 + 0.0150 * rs.random(n) ** 5.0; q[:, 2] += e * 0.35 + 0.020 * np.clip(1 - (r - 0.12) / 0.26, 0, 1); semer(f"mottes{i}", q, e, rs.uniform(0, 6.283, (n, 3)), rs.integers(0, 5, n), cc)
    if proche: litiere(*proche, int(4200 * proche[2] ** 2), "litiere-proche")
    return obj


def lumiere(hdri="farmland_overcast", force=1.5, soleil=5.0, haut=44, azimut=150, chaleur=(1.0, 0.90, 0.76), rot=0.0):
    sc = bpy.context.scene; w = bpy.data.worlds.new("ciel"); sc.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; e = N.new("ShaderNodeTexEnvironment"); e.image = M.image(PH + hdri + ".hdr", False); e.image.colorspace_settings.name = "Linear Rec.709"; m = N.new("ShaderNodeMapping"); m.inputs["Rotation"].default_value = (0, 0, rot); c = N.new("ShaderNodeTexCoord"); L.new(c.outputs["Generated"], m.inputs[0]); L.new(m.outputs[0], e.inputs[0]); L.new(e.outputs[0], N["Background"].inputs[0]); N["Background"].inputs[1].default_value = force
    s = bpy.data.lights.new("soleil", "SUN"); s.energy = soleil; s.angle = math.radians(2.2); s.color = chaleur; o = bpy.data.objects.new("soleil", s); sc.collection.objects.link(o); o.rotation_euler = (math.radians(90 - haut), 0, math.radians(azimut)); return o
