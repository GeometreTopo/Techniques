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


def vert(nom, a, b, nervure, rug=0.45, transl=0.42, sec=0.0):
    """Feuille vivante : teinte variable d'une plante à l'autre, nervure claire, lumière qui traverse ; « sec » : pointes brûlées et taches brunes."""
    m = bpy.data.materials.new(nom); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; o = N.new("ShaderNodeObjectInfo"); x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.inputs["A"].default_value = (*a, 1); x.inputs["B"].default_value = (*b, 1)
    ge = N.new("ShaderNodeNewGeometry"); ad = N.new("ShaderNodeMath"); ad.operation = "ADD"; mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 0.55; mv = N.new("ShaderNodeMath"); mv.operation = "MULTIPLY"; mv.inputs[1].default_value = 0.45
    L.new(o.outputs["Random"], mu.inputs[0]); L.new(ge.outputs["Random Per Island"], mv.inputs[0]); L.new(mu.outputs[0], ad.inputs[0]); L.new(mv.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], x.inputs["Factor"])
    u = N.new("ShaderNodeUVMap"); s = N.new("ShaderNodeSeparateXYZ"); L.new(u.outputs[0], s.inputs[0]); d = N.new("ShaderNodeMath"); d.operation = "SUBTRACT"; d.inputs[1].default_value = 0.5; ab = N.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = 0.012; r.inputs["From Max"].default_value = 0.05; r.inputs["To Min"].default_value = 1; r.inputs["To Max"].default_value = 0
    L.new(s.outputs["Y"], d.inputs[0]); L.new(d.outputs[0], ab.inputs[0]); L.new(ab.outputs[0], r.inputs["Value"]); y = N.new("ShaderNodeMix"); y.data_type = "RGBA"; y.inputs["B"].default_value = (*nervure, 1); L.new(r.outputs[0], y.inputs["Factor"]); L.new(x.outputs["Result"], y.inputs["A"])
    w = N.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value = 9; w.inputs["Distortion"].default_value = 1.2; mp = N.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, 0.75); mp.inputs["Scale"].default_value = (2.2, 1, 1); L.new(u.outputs[0], mp.inputs[0]); L.new(mp.outputs[0], w.inputs[0]); bu = N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = 0.22; bu.inputs["Distance"].default_value = 0.002; L.new(w.outputs[0], bu.inputs["Height"]); L.new(bu.outputs[0], p.inputs["Normal"])
    if sec:
        ta = N.new("ShaderNodeTexNoise"); ta.inputs["Scale"].default_value = 16; ta.inputs["Detail"].default_value = 6; ta.inputs["Roughness"].default_value = 0.7; oc = N.new("ShaderNodeTexCoord"); L.new(oc.outputs["Object"], ta.inputs[0]); an = N.new("ShaderNodeMath"); an.operation = "MULTIPLY_ADD"; an.inputs[1].default_value = 0.16; L.new(ge.outputs["Random Per Island"], an.inputs[0]); L.new(ta.outputs[0], an.inputs[2]); tb = N.new("ShaderNodeMath"); tb.operation = "MULTIPLY_ADD"; tb.inputs[1].default_value = 0.20; pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 7.0; L.new(s.outputs["X"], pw.inputs[0]); L.new(pw.outputs[0], tb.inputs[0]); L.new(an.outputs[0], tb.inputs[2])
        rg = N.new("ShaderNodeMapRange"); rg.inputs["From Min"].default_value, rg.inputs["From Max"].default_value, rg.inputs["To Max"].default_value = 0.70, 0.84, sec; L.new(tb.outputs[0], rg.inputs["Value"]); z = N.new("ShaderNodeMix"); z.data_type = "RGBA"; z.inputs["B"].default_value = (0.32, 0.215, 0.075, 1); L.new(rg.outputs["Result"], z.inputs["Factor"]); L.new(y.outputs["Result"], z.inputs["A"]); y = z
    L.new(y.outputs["Result"], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = rug; p.inputs["Specular IOR Level"].default_value = 0.35; t = N.new("ShaderNodeBsdfTranslucent"); h = N.new("ShaderNodeHueSaturation"); h.inputs["Saturation"].default_value = 1.15; h.inputs["Value"].default_value = 1.5; L.new(y.outputs["Result"], h.inputs["Color"]); L.new(h.outputs[0], t.inputs["Color"])
    q = N.new("ShaderNodeMixShader"); q.inputs[0].default_value = transl; L.new(p.outputs[0], q.inputs[1]); L.new(t.outputs[0], q.inputs[2]); L.new(q.outputs[0], N["Material Output"].inputs["Surface"]); return m


def ecarter(P, r):
    """Retire les points trop proches d'un précédent (grille de pas r)."""
    vus = {}; G = []
    for i, (x, y) in enumerate(P):
        a, b = int(x // r), int(y // r)
        if all((x - u) ** 2 + (y - v) ** 2 > r * r for da in (-1, 0, 1) for db in (-1, 0, 1) for u, v in vus.get((a + da, b + db), ())): vus.setdefault((a, b), []).append((x, y)); G.append(i)
    return P[G]


def reserve(nom):
    c = bpy.data.collections.new(nom); return c                          # hors de la scène : ne sert qu'aux copies


def mais(k, c, mats):
    """Pied de maïs ; ses feuilles s'ouvrent surtout le long du rang, ce qui garde les rangs lisibles vus du ciel."""
    rs = np.random.default_rng(100 + k); p = Plante(); H = rs.uniform(1.75, 2.35); px, py = rs.uniform(-0.05, 0.05, 2); T = lambda z: (px * (z / H) ** 2, py * (z / H) ** 2, z); p.tige([T(z) for z in np.linspace(-0.05, H, 12)], 0.0150, 0.0060, 8); az = rs.normal(0, 0.30)
    for i in range(int(rs.integers(10, 13))):
        s = (i + 1.2) / 13; z = H * (0.10 + 0.86 * s); L = 0.60 + 0.40 * math.sin(math.pi * min(1, s * 1.05)); el = rs.uniform(1.00, 1.28) * (0.82 + 0.33 * s); p.limbe(feuille(L * rs.uniform(0.9, 1.1), rs.uniform(0.072, 0.095), rs.uniform(1.8, 2.6) * (1.1 - 0.45 * s), 0.30, 15, 0.28, rs, 0.28), T(z), az + math.pi * i + rs.normal(0, 0.30), el, rs.normal(0, 0.25))
    F0 = len(p.F)
    for i in range(11): a = rs.uniform(0, 6.28); e = rs.uniform(0.2, 0.8) * (i > 0); p.tige([np.float64(T(H)) + np.float64([math.cos(a) * e * q * 0.24, math.sin(a) * e * q * 0.24, 0.30 * q * (1 - 0.35 * e * q)]) for q in np.linspace(0, 1, 6)], 0.0050, 0.0030, 4)          # la fleur mâle
    p.M[F0:] = [2] * (len(p.F) - F0); return p.objet(f"mais{k}", mats, c)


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


def tronc(k, c, mats, H, r, base, R, touffes, n_=6):
    """Arbre : tronc, branches maîtresses, houppier en ellipsoïde garni de touffes de feuilles en étoile."""
    rs = np.random.default_rng(700 + k); T = lambda z: np.float64([0.22 * math.sin(z * 0.55 + k) * z / H, 0.22 * math.cos(z * 0.45 + 2 * k) * z / H, z]); p = Plante(); n = 16; Z = np.linspace(-0.15, H * 0.94, 30); V, F, uv = [], [], []
    for i, z in enumerate(Z):
        q = T(z); t = i / 29
        for j in range(n + 1): a = 2 * math.pi * j / n; w = r * (1 - 0.80 * t) * (1 + 0.45 * math.exp(-t * 45)) * (1 + 0.05 * math.sin(3 * a + i * 0.5) + 0.03 * math.sin(7 * a - i)); V.append((q[0] + w * math.cos(a), q[1] + w * math.sin(a), q[2]))
    for i in range(29):
        for j in range(n): F.append((i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j)); uv += [(jj / n, ii * H / 29 / 0.75) for ii, jj in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]
    p.V.append(np.float64(V)); p.F += F; p.U += uv; p.M += [1] * len(F); p.n += len(V); C = np.float64([0, 0, (base + H) / 2]); E = np.float64([R, R, (H - base) / 2]); axes = []
    for b in range(11):
        z0 = base * 0.92 + (H - base) * 0.72 * (b / 10); a = b * 2.4 + rs.normal(0, 0.3); d = np.float64([math.cos(a), math.sin(a), rs.uniform(0.25, 0.75)]); L = R * rs.uniform(0.75, 1.0) * (1 - 0.45 * b / 10); P = [T(z0) + d * L * q + np.float64([0, 0, 0.18 * L * q * q]) for q in np.linspace(0, 1, 7)]; p.tige(P, r * 0.34 * (1 - 0.6 * b / 10), 0.010, 6); axes += P[2:]
    axes = np.float64(axes)
    for i in range(touffes):
        u = rs.normal(0, 1, 3); u /= np.linalg.norm(u); q = C + E * u * rs.uniform(0.35, 1.0) ** 0.45 * (1 + 0.14 * math.sin(3.1 * u[0] + 2.3 * u[1] + k) + 0.10 * math.sin(6 * u[2] + 4 * u[0])); g = axes[np.argmin(((axes - q) ** 2).sum(1))]; (p.tige([g, (g + q) / 2 + np.float64([0, 0, 0.05]), q], 0.007, 0.003, 4) if i % 2 == 0 else None); m = int(rs.integers(5, 8)); f = rs.uniform(0, 6.28); L = rs.uniform(0.20, 0.31)
        for j in range(m): p.limbe(feuille(L * rs.uniform(0.85, 1.1), L * rs.uniform(0.25, 0.32), rs.uniform(0.7, 1.7), 0.22, n_, 0.05, rs, 0.42), q, f + 6.283 * j / m, rs.uniform(-0.45, 0.35), rs.normal(0, 0.25))
    return p.objet(f"tronc{k}", mats, c)


def motte(k, c, m):
    import bmesh; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=3, radius=1.0); rs = np.random.default_rng(900 + k); f = rs.normal(0, 1, (7, 3)) * 1.9; ph = rs.uniform(0, 6, 7); co = rs.normal(0, 1, (9, 3)); co /= np.linalg.norm(co, axis=1)[:, None]; ct = rs.uniform(0.45, 0.85, 9)
    for v in b.verts: d = sum(math.sin(float(np.dot(f[i], v.co)) + ph[i]) for i in range(7)) / 7; e = sum(math.sin(float(np.dot(f[i], v.co)) * 4.3 + ph[i]) for i in range(7)) / 7; q = np.float64(v.co); [q.__isub__(c_ * max(0.0, float(q @ c_) - t_)) for c_, t_ in zip(co, ct)]; v.co = Vector(q) * (1 + 0.30 * d + 0.13 * e + rs.normal(0, 0.025)); v.co.z *= 0.8
    me = bpy.data.meshes.new(f"motte{k}"); b.to_mesh(me); b.free(); me.materials.append(m); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); o = bpy.data.objects.new(me.name, me); c.objects.link(o); return o


def terre():
    """Terre rouge émiettée : teinte variable d'une motte à l'autre, grain fin."""
    m = M.matiere("terre", (0.2, 0.07, 0.03), 0.98); N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; o = N.new("ShaderNodeObjectInfo"); c = N.new("ShaderNodeTexCoord"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 3.5; n.inputs["Detail"].default_value = 8; n.inputs["Roughness"].default_value = 0.75; L.new(c.outputs["Object"], n.inputs[0])
    a = N.new("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = 0.6; L.new(o.outputs["Random"], a.inputs[0]); b = N.new("ShaderNodeMath"); b.operation = "MULTIPLY"; b.inputs[1].default_value = 0.6; L.new(n.outputs[0], b.inputs[0]); L.new(b.outputs[0], a.inputs[2]); r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = (0.100, 0.034, 0.015, 1); r.color_ramp.elements[1].color = (0.420, 0.185, 0.085, 1)
    L.new(a.outputs[0], r.inputs[0]); L.new(r.outputs[0], p.inputs["Base Color"]); u = N.new("ShaderNodeBump"); u.inputs["Strength"].default_value = 0.8; u.inputs["Distance"].default_value = 0.25; L.new(n.outputs[0], u.inputs["Height"]); L.new(u.outputs[0], p.inputs["Normal"]); p.inputs["Specular IOR Level"].default_value = 0.15; return m


def semer(nom, P, ech, rot, ind, c, vent=0.0):
    """Copies d'une réserve posées sur des points, avec taille, rotation et choix du modèle. « vent » : balancement en radians, déphasé selon la position."""
    n = len(P); me = bpy.data.meshes.new(nom); me.vertices.add(n); me.vertices.foreach_set("co", np.float32(P).ravel()); a = me.attributes.new("ech", "FLOAT", "POINT"); a.data.foreach_set("value", np.float32(ech)); a = me.attributes.new("rot", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", np.float32(rot).ravel()); a = me.attributes.new("ind", "INT", "POINT"); a.data.foreach_set("value", np.int32(ind))
    o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); g = bpy.data.node_groups.new(nom, "GeometryNodeTree"); g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"); N, L = g.nodes, g.links
    i, s, ip, ci = N.new("NodeGroupInput"), N.new("NodeGroupOutput"), N.new("GeometryNodeInstanceOnPoints"), N.new("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = c; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True; ip.inputs["Pick Instance"].default_value = True
    def at(k, t): q = N.new("GeometryNodeInputNamedAttribute"); q.data_type = t; q.inputs["Name"].default_value = k; return q.outputs["Attribute"]
    L.new(i.outputs[0], ip.inputs["Points"]); L.new(ci.outputs[0], ip.inputs["Instance"]); L.new(at("ind", "INT"), ip.inputs["Instance Index"]); L.new(at("ech", "FLOAT"), ip.inputs["Scale"]); R = at("rot", "FLOAT_VECTOR")
    if vent:
        T = N.new("GeometryNodeInputSceneTime").outputs["Seconds"]; X = N.new("ShaderNodeSeparateXYZ"); L.new(N.new("GeometryNodeInputPosition").outputs[0], X.inputs[0]); ix = N.new("GeometryNodeInputIndex").outputs[0]
        def m(op, a, b, c_=None):
            q = N.new("ShaderNodeMath"); q.operation = op
            for i_, v in enumerate((a, b, c_)): (setattr(q.inputs[i_], "default_value", v) if isinstance(v, (int, float)) else L.new(v, q.inputs[i_])) if v is not None else None
            return q.outputs[0]
        def onde(w, kx, ky, ki): return m("SINE", m("ADD", m("ADD", m("MULTIPLY", T, w), m("MULTIPLY", X.outputs[0], kx)), m("ADD", m("MULTIPLY", X.outputs[1], ky), m("MULTIPLY", ix, ki))), None)
        bouffee = m("MULTIPLY_ADD", onde(0.9, -0.35, 0.22, 0.0), 0.4, 0.6); V = N.new("ShaderNodeCombineXYZ"); L.new(m("MULTIPLY", m("MULTIPLY", onde(3.1, 0.5, 0.3, 1.7), bouffee), vent), V.inputs[0]); L.new(m("MULTIPLY", m("MULTIPLY", onde(2.3, -0.3, 0.6, 2.9), bouffee), vent), V.inputs[1]); A = N.new("ShaderNodeVectorMath"); L.new(R, A.inputs[0]); L.new(V.outputs[0], A.inputs[1]); R = A.outputs[0]
    L.new(R, ip.inputs["Rotation"]); L.new(ip.outputs[0], s.inputs[0]); m = o.modifiers.new("semis", "NODES"); m.node_group = g; return o


def sol():
    """Terrain : litière brune sur terre rouge ; la terre rouge affleure sur le sentier et autour des bornes."""
    M.objet("sol-loin", [(-150, -170, -0.4), (190, -170, -0.4), (190, 190, -0.4), (-150, 190, -0.4)], [(0, 1, 2, 3)], M.matiere("sol-loin", (0.045, 0.050, 0.018), 1.0)); n = 760; x = np.linspace(-42, 77, n); y = np.linspace(-42, 76, n); X, Y = np.meshgrid(x, y); Z = relief(X, Y); V = np.stack([X, Y, Z], -1).reshape(-1, 3); I = np.arange(n * n).reshape(n, n); F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4)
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


def lieu(proche=None, graine=7, loin=True, vides=(), clair=False):
    """Tout le lieu. « proche » : (x, y, rayon) où la litière est dense (autour de la caméra) ; « vides » : cercles sans plantes (x, y, rayon) ;
    « clair » : houppiers clairsemés et sous-bois plus fourni, pour que la lumière descende jusqu'aux feuilles basses, comme sur ses photos."""
    rs = np.random.default_rng(graine); sol(); B = np.float64(BORNES); C = B.mean(0); obj = [M.borne(k + 1) for k in range(4)]
    for k, (o, (x, y)) in enumerate(zip(obj, BORNES)): o.location = (x, y, float(relief(x, y)) - 0.005); o.rotation_euler = (0, 0, [0.35, -0.5, 0.9, -0.15][k]); o.name = f"borne{k + 1}"
    tige = M.matiere("tige", (0.17, 0.24, 0.055), 0.6); bois = M.matiere("bois-vert", (0.12, 0.10, 0.045), 0.8); fm = [vert("mais", (0.050, 0.150, 0.014), (0.105, 0.230, 0.022), (0.34, 0.42, 0.14), 0.42, 0.52, 0.85), tige, M.matiere("panicule", (0.42, 0.33, 0.14), 0.8)]; fe = [vert("etoile", (0.055, 0.165, 0.016), (0.155, 0.300, 0.030), (0.36, 0.46, 0.13), 0.38, 0.48, 0.55), bois]
    ec = bpy.data.materials.new("ecorce");  ec.use_nodes = True; N, L = ec.node_tree.nodes, ec.node_tree.links; t = N.new("ShaderNodeTexImage"); t.image = M.image(PH + "bark_brown_02/Diffuse.jpg"); ec_ = N.new("ShaderNodeHueSaturation"); ec_.inputs["Value"].default_value = 1.55; ec_.inputs["Saturation"].default_value = 1.05; L.new(t.outputs[0], ec_.inputs["Color"]); L.new(ec_.outputs[0], N["Principled BSDF"].inputs["Base Color"]); d = N.new("ShaderNodeTexImage"); d.image = M.image(PH + "bark_brown_02/Displacement.jpg", False); b = N.new("ShaderNodeBump"); b.inputs["Distance"].default_value = 0.012; L.new(d.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], N["Principled BSDF"].inputs["Normal"]); N["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    mm = vert("morte", (0.150, 0.086, 0.046), (0.500, 0.355, 0.215), (0.44, 0.32, 0.19), 0.8, 0.22); mo = terre(); cm, cg, cp, cf, ct, cc = (reserve(n) for n in ("r-mais", "r-grands", "r-petits", "r-mortes", "r-troncs", "r-mottes"))
    [mais(k, cm, fm) for k in range(7)]; [etoile(k, cg, fe, (1.3, 1.7, 2.1, 2.5, 2.9, 1.0)[k]) for k in range(6)]; [etoile(20 + k, cp, fe, (0.16, 0.24, 0.32, 0.45)[k]) for k in range(4)]; [morte(k, cf, mm) for k in range(16)]; [tronc(k, ct, [fe[0], ec], *A[:4], int(A[4] * (0.22 if clair else 1))) for k, A in enumerate(((8.6, 0.105, 3.3, 1.9, 620), (7.4, 0.085, 2.9, 1.7, 520), (10.2, 0.140, 3.9, 2.4, 860), (9.3, 0.120, 3.6, 2.1, 720), (5.4, 0.040, 1.5, 1.15, 330), (4.4, 0.032, 1.2, 0.95, 260)))]; cl = reserve("r-loin"); fl = vert("houppier", (0.028, 0.092, 0.012), (0.130, 0.235, 0.028), (0.30, 0.38, 0.12), 0.40); loin and [tronc(20 + k, cl, [fl, ec], *A) for k, A in enumerate(((10.5, 0.14, 3.0, 3.3, 1500, 4), (12.0, 0.16, 3.6, 3.9, 1900, 4), (9.0, 0.12, 2.4, 2.8, 1200, 4), (13.0, 0.18, 4.2, 3.4, 1700, 4)))]; [motte(k, cc, mo) for k in range(5)]
    z = lambda P: np.column_stack([P, relief(P[:, 0], P[:, 1])]); lib = lambda P, r: (np.min([np.hypot(P[:, 0] - a, P[:, 1] - b) for a, b in BORNES], 0) > r) & np.all([np.hypot(P[:, 0] - a, P[:, 1] - b) > q for a, b, q in vides] or [np.full(len(P), True)], 0); tz = lambda n: np.column_stack([np.zeros(n), np.zeros(n), rs.uniform(0, 6.283, n)])
    u = (B[1] - B[0]) / np.linalg.norm(B[1] - B[0]); v = np.array([-u[1], u[0]]); G = np.array([B[0] + u * i * 0.33 + v * j * 0.90 for i in range(-4, 122) for j in range(-4, 46)]); G += rs.normal(0, 0.035, G.shape); G = G[(dans(G, BORNES) > 1.45) & lib(G, 2.6)]; k = len(G); semer("champ", z(G), rs.uniform(0.86, 1.10, k), np.column_stack([rs.normal(0, 0.05, k), rs.normal(0, 0.05, k), math.atan2(u[1], u[0]) + rs.integers(0, 2, k) * math.pi + rs.normal(0, 0.30, k)]), rs.integers(0, 7, k), cm, 0.030)     # le maïs : rangs de 90 cm
    P = rs.uniform((-26, -26), (61, 60), (36000, 2)); d = dans(P, BORNES); Q = P[(d < -0.95) & (d > -20) & (rs.random(len(P)) < np.clip((0.34 if clair else 0.16) + 0.55 * np.exp((d + 0.95) / 2.6), 0, 0.66)) & lib(P, 1.35)]; k = len(Q); semer("foret", z(Q), rs.uniform(0.75, 1.18, k), tz(k), rs.integers(0, 6, k), cg, 0.026)
    P = rs.uniform((-40, -40), (75, 74), (7000, 2)); d = dans(P, BORNES); Q = P[(d < -1.35) & (d > -36) & lib(P, 1.7) & (rs.random(len(P)) < np.where(d > -9, 0.62, 0.42))]; Q = ecarter(Q, 0.75); k = len(Q); i = rs.integers(0, 6, k); i = np.where((dans(Q, BORNES) > -2.6) & (i == 2), 0, i); semer("troncs", z(Q), rs.uniform(0.85, 1.20, k), tz(k), i, ct, 0.006)
    if loin: P = rs.uniform((-95, -110), (130, 125), (9000, 2)); d = dans(P, BORNES); Q = ecarter(P[(d < (-19 if clair else -5.5))], 2.9); k = len(Q); q = z(Q); q[:, 2] -= 0.3; semer("foret-loin", q, rs.uniform(0.75, 1.25, k), tz(k), rs.integers(0, 4, k), cl)
    P = rs.uniform((-14, -14), (48, 47), (30000, 2)); d = dans(P, BORNES); Q = P[(d < 1.7) & (d > -7) & lib(P, 0.62) & (rs.random(len(P)) < np.where((d > -0.55) & (d < 1.1), 0.10, 0.62))]; k = len(Q); semer("jeunes", z(Q), rs.uniform(0.6, 1.25, k), tz(k), rs.integers(0, 4, k), cp, 0.045)
    def litiere(cx, cy, R, n, nom):
        a, r = rs.uniform(0, 6.283, n), R * np.sqrt(rs.random(n)); P = np.column_stack([cx + r * np.cos(a), cy + r * np.sin(a)]); d = dans(P, BORNES); g = (d < 1.9) & lib(P, 0.34) & (rs.random(n) < np.where((d > -0.45) & (d < 0.95), 0.42, 1.0)) & (rs.random(n) < np.clip((np.min([np.hypot(P[:, 0] - a_, P[:, 1] - b_) for a_, b_ in BORNES], 0) - 0.42) / 0.75, 0.05, 1)); P = P[g]; k = len(P); q = z(P); q[:, 2] += rs.uniform(0.004, 0.030, k)
        semer(nom, q, rs.uniform(0.45, 1.05, k), np.column_stack([rs.normal(0, 0.30, k), rs.normal(0, 0.30, k), rs.uniform(0, 6.283, k)]), rs.integers(0, 16, k), cf)
    litiere(17, 16, 27, 90000, "litiere")
    for i, (x, y) in enumerate(BORNES):                                 # terre rouge remuée autour de chaque borne
        n = 9000; a, r = rs.uniform(0, 6.283, n), 0.11 + 0.44 * rs.random(n) ** 0.85; P = np.column_stack([x + r * np.cos(a), y + r * np.sin(a)]); q = z(P); e = 0.0020 + 0.0130 * rs.random(n) ** 7.0; q[:, 2] += e * 0.35 + 0.020 * np.clip(1 - (r - 0.12) / 0.26, 0, 1); e[:26] = rs.uniform(0.016, 0.034, 26); q[:26, 2] += 0.004; semer(f"mottes{i}", q, e, rs.uniform(0, 6.283, (n, 3)), rs.integers(0, 5, n), cc)
    if proche: litiere(*proche, int(1700 * proche[2] ** 2), "litiere-proche")
    return obj


def lumiere(hdri="farmland_overcast", force=1.45, soleil=8.5, haut=44, azimut=100, chaleur=(1.0, 0.90, 0.76), rot=0.0):
    sc = bpy.context.scene; w = bpy.data.worlds.new("ciel"); sc.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; e = N.new("ShaderNodeTexEnvironment"); e.image = M.image(PH + hdri + ".hdr", False); e.image.colorspace_settings.name = "Linear Rec.709"; m = N.new("ShaderNodeMapping"); m.inputs["Rotation"].default_value = (0, 0, rot); c = N.new("ShaderNodeTexCoord"); L.new(c.outputs["Generated"], m.inputs[0]); L.new(m.outputs[0], e.inputs[0]); L.new(e.outputs[0], N["Background"].inputs[0]); N["Background"].inputs[1].default_value = force
    s = bpy.data.lights.new("soleil", "SUN"); s.energy = soleil; s.angle = math.radians(3.0); s.color = chaleur; o = bpy.data.objects.new("soleil", s); sc.collection.objects.link(o); o.rotation_euler = (math.radians(90 - haut), 0, math.radians(azimut)); return o
