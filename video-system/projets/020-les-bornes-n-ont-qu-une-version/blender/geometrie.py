"""020 · position exacte de l'homme, du GNSS et des bornes à chaque image (sommets et caméra), pour transporter la matière photographique d'une image clé aux autres (matiere.py).
blender -b --factory-startup -P geometrie.py -- PLAN SORTIE.npz"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import film as F

n, sortie = sys.argv[sys.argv.index("--") + 1:][:2]; sc, p, A, cam, N = F.scene(int(n), 720, 1)
def racine(o):
    while o.parent: o = o.parent
    return o.name
O = [(o, k) for o in sc.objects if o.type == "MESH" for k, d in ((1, ("Homme",)), (2, ("GNSS", "contrôleur")), (3, ("borne",))) if racine(o).startswith(d)]
O = [(o, 4 if o.name.startswith(("logo", "facade", "panneau", "fer")) else k) for o, k in O]          # 4 : gardés tels quels (inscriptions, écran, clavier, fer de la borne)
T, C, V, M, P = [], [], [], [], []          # P : 1 pour les chaussures, 2 pour le corps (chemise, bras)
for f in range(N):
    F.poser(sc, p, A, cam, f); g = bpy.context.evaluated_depsgraph_get(); L = []; base = 0
    for o, k in O:
        e = o.evaluated_get(g); m = e.to_mesh(); c = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get("co", c); c = c.reshape(-1, 3); w = np.array(e.matrix_world, np.float32); L.append(c @ w[:3, :3].T + w[:3, 3])
        if f == 0:
            m.calc_loop_triangles(); t = np.empty(len(m.loop_triangles) * 3, np.int32); m.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3)
            if o.name.startswith("borne"): h = min(F.B, key=lambda b: float(np.hypot(*(L[-1][:, :2].mean(0) - b[:2])))).z; t = t[L[-1][t][:, :, 2].min(1) > h + 0.04]          # la partie enterrée ne se voit pas
            q = np.full(len(t), k, np.uint8)
            if o.name == "corps":                                                 # 5 : les jambes (jean), pour ne pas mêler le jean au soleil et la chemise
                bas = {g.index for g in o.vertex_groups if any(x in g.name for x in ("Thigh", "Calf", "Foot", "Toe", "Pelvis"))}; j = np.array([max(v.groups, key=lambda g: g.weight).group in bas if v.groups else False for v in o.data.vertices]); q[j[t].all(1)] = 5
            elif o.name.startswith(("tige", "semelle", "lacet", "bout", "talon")) and not o.name.startswith("bouton"): q[:] = 5
            T.append(t + base); C.append(q); P.append(np.full(len(t), 2 if o.name == "corps" else k == 1 and o.name.startswith(("tige", "semelle", "lacet", "bout", "talon")) and not o.name.startswith("bouton"), np.uint8))
        base += len(c); e.to_mesh_clear()
    V.append(np.concatenate(L)); M.append(np.array(cam.calc_matrix_camera(g, x=720, y=1280) @ cam.matrix_world.inverted(), np.float64))
np.savez(sortie, V=np.stack(V), T=np.concatenate(T), C=np.concatenate(C), P=np.concatenate(P), M=np.stack(M)); print("v-géométrie", n, np.stack(V).shape, len(np.concatenate(T)), "triangles")
