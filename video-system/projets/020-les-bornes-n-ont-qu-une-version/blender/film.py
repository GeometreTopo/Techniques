"""020 · le film dans Blender, 24 i/s.
blender -b --factory-startup -P film.py -- PLAN --sortie DOSSIER [--de A --a B --pas N] [--larg 720] [--ech 12] [--images 0,30,60] [--coins] [--profondeur 2.2,45] [--devant 2.15] [--fin HEURE_UNIX]
Les images déjà calculées sont gardées : relancer la même commande reprend là où elle s'est arrêtée.
Plans : 1 pointe sur la borne 1 ; 2 de dos en forêt ; 3 sentier ; 4 du récepteur à la borne 2 ; 5 l'écran ; 6 à travers le maïs ; 7 pointe sur la borne 3 ; 8 main sur la borne 4 ; 9 vue du ciel."""
import argparse, json, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Matrix, Vector
import decor as D, jeu as J, modeles as M

IPS = J.IPS; doux = J.doux; B = [Vector((x, y, float(D.relief(x, y)))) for x, y in D.BORNES]; FER = 0.325
def cap_de(i, j): v = B[j] - B[i]; return math.degrees(math.atan2(v.x, -v.y))
CAPS = [cap_de(3, 0), cap_de(0, 1), cap_de(1, 2), cap_de(2, 3)]                  # il arrive à chaque borne en longeant le côté précédent
def rep(k): return Matrix.Translation(B[k]) @ Matrix.Rotation(math.radians(CAPS[k]), 4, "Z")          # repère d'une borne : il regarde vers -Y, sa droite est -X
def sur(k): return (B[k] + Vector((0, 0, FER)))
def mel(a, b, u): return a + (b - a) * u
def tremble(t, g, a=1.0): return Vector((math.sin(t * 2.1 + g) + 0.5 * math.sin(t * 4.7 + 2 * g), math.sin(t * 1.7 + 3 * g) + 0.5 * math.sin(t * 5.3 + g), math.sin(t * 2.6 + 5 * g) + 0.4 * math.sin(t * 6.1 + g))) * 0.0045 * a


class Marche:
    """L'homme arrive en marchant, s'arrête devant la borne k et pose la pointe sur le fer à l'instant « contact »."""
    FIN = Vector((0.27, 0.45, 0))
    def __init__(s, k, contact, marche=1.2, attente=0.0):
        s.k, s.T, s.A = k, contact, attente; w, a, i = J.Clip("walk_neutral_01"), J.Clip("walk_stop"), J.Clip("idle_neutral_01", "static"); s.f = J.suite((w, marche, True), (a, a.duree * 0.92, False), (i, 30, True)); d = s.f(marche + a.duree * 0.92)[1]; s.t0 = contact - attente - 0.15 - (marche + a.duree * 0.92); s.R = rep(k) @ Matrix.Translation((s.FIN.x - d.x, s.FIN.y - d.y, 0))
    def pose(s, t): q, p, r = s.f(max(0, t - s.t0)); return q, p, r
    def lisse(s, t): P = [s.pose(t + d)[1] for d in np.linspace(-0.3, 0.3, 7)]; v = sum(P, Vector()) / 7; return Vector((v.x, v.y, 0))
    def gnss(s, t):
        L = s.R @ Matrix.Translation(s.lisse(t)); h = 0.115 + 0.012 * math.sin(t * 10.4); P = L @ Vector((-0.27, -0.45, h)); P.z += float(D.relief(P.x, P.y)) - B[s.k].z; F = sur(s.k); u = doux((t - s.T + s.A + 1.05) / 0.70); v = doux((t - s.T + 0.32) / 0.32) ** 1.4
        H = F + Vector((0.006 * math.sin(t * 7), 0.005 * math.cos(t * 6), 0.075)); P = Vector((mel(P.x, H.x, u), mel(P.y, H.y, u), mel(P.z, H.z, doux((t - s.T + s.A + 1.30) / 0.65)))).lerp(F, v); e = (1 - doux((t - s.T + 0.3) / 1.1)); g = e * (1.2 * math.sin(t * 3.1) + 0.6 * math.sin(t * 5.7)); return J.mat(P, CAPS[s.k] + 162, (0, 0)) @ Matrix.Rotation(math.radians(3.2 * e + g * 0.5), 4, "X") @ Matrix.Rotation(math.radians(g), 4, "Y")
    def image(s, A, f, t, tape=0.0, reg=None, leve=None, appui=0.0, vise=(0.024, -0.034)):          # vise : la touche jaune du contrôleur
        G = s.gnss(t)
        if leve is not None: G = Matrix.Translation((0, 0, 0.14 * doux(leve))) @ G
        P = s.pose(t); R = s.R.copy(); p = R @ P[1]; R.translation.z += float(D.relief(p.x, p.y)) - B[s.k].z + 0.0; A.image(f, P, R, G, tape=tape, appui=appui, vise=vise, reg=doux((t - s.T + s.A + 0.7) / 0.8) * 0.9 if reg is None else reg)


class Chemin:
    """Il marche le long d'un côté, du sommet i vers le sommet j, à partir de la distance s0."""
    def __init__(s, i, j, s0, cote=0.40, phase=0.0):
        s.cap = cap_de(i, j); s.f = J.suite((J.Clip("walk_neutral_01"), 30, True)); u = (B[j] - B[i]); u.z = 0; u.normalize(); n = Vector((-u.y, u.x, 0)); s.u, s.n = u, n; P = B[i] + u * s0 + n * cote; s.R = Matrix.Translation((P.x, P.y, 0)) @ Matrix.Rotation(math.radians(s.cap), 4, "Z"); s.phase = phase
    def lieu(s, t): P = [s.f(max(0, t + s.phase + d))[1] for d in np.linspace(-0.3, 0.3, 7)]; v = sum(P, Vector()) / 7; w = s.R @ Vector((v.x, v.y, 0)); w.z = float(D.relief(w.x, w.y)); return w
    def image(s, A, f, t):
        P = s.f(t + s.phase); R = s.R.copy(); p = R @ P[1]; R.translation.z = float(D.relief(p.x, p.y)); L = Matrix.Translation(s.lieu(t)) @ Matrix.Rotation(math.radians(s.cap), 4, "Z"); Q = L @ Vector((-0.29, -0.40, 0.125 + 0.014 * math.sin((t + s.phase) * 10.4)))
        A.image(f, P, R, J.mat(Q, s.cap + 165) @ Matrix.Rotation(math.radians(4.0 + 0.8 * math.sin((t + s.phase) * 5.2)), 4, "X") @ Matrix.Rotation(math.radians(1.0 * math.sin((t + s.phase) * 5.2 + 1)), 4, "Y"), reg=0.0)


def cadrer(t, pos, vise, lens, f=None, net=None, g=1.0, a=1.0, roulis=0.0): return dict(pos=Vector(pos) + tremble(t, g, a), vise=Vector(vise) + tremble(t + 9, g, a * 0.8), lens=lens, f=f, net=Vector(net if net is not None else vise), roulis=roulis)


# ---------- les plans : durée (s), zones à garnir, zones à vider, jeu, caméra
def p1():
    m = Marche(0, 2.65, 0.70); L = rep(0)
    def cam(t): u = doux(t / 3.6); return cadrer(t, L @ Vector((0.20, -1.16 + 0.05 * u, 0.21 + 0.03 * u)), L @ Vector((0.085, 0.0, 0.225 + 0.03 * u)), 48, 2.8, L @ Vector((0, 0, 0.27)), 1.0, 0.45)
    return dict(duree=3.4, proche=(0, 0, 2.0), vides=[(L @ Vector((0.34, -1.12, 0))).to_2d().to_tuple() + (0.55,), (L @ Vector((0.2, -0.6, 0))).to_2d().to_tuple() + (0.5,)], jeu=lambda A, f, t: m.image(A, f, t), cam=cam, ev=0.55)
def p2():
    m = Marche(0, 2.65, 0.70); L = rep(0)
    def cam(t): u = t / 3.0; return cadrer(t, L @ Vector((-0.42 + 0.05 * u, 3.15 - 0.28 * u, 1.42)), L @ Vector((0.12, 0.1, 1.03)), 36, 1.8, L @ Vector((0.27, 0.45, 1.2)), 2.0, 0.6)
    return dict(duree=2.7, proche=(0, 0.8, 2.4), vides=[(L @ Vector((-0.42, y, 0))).to_2d().to_tuple() + (0.8,) for y in (3.3, 2.7, 2.1, 1.5)], jeu=lambda A, f, t: m.image(A, f, 3.4 + t, tape=doux((t - 0.10) / 0.4) * (1 - doux((t - 1.55) / 0.4)), appui=max(0, math.sin(t * 9)), leve=(t - 2.05) / 0.6 if t > 2.05 else None), cam=cam, ev=0.40, clair=True)
def p3():
    c = Chemin(0, 1, 9.0)
    def cam(t): P = c.lieu(t); r = 3.05 - 0.10 * t; return cadrer(t, P - c.u * r - c.n * 0.10 + Vector((0, 0, 1.52 - 0.02 * t)), P + c.u * 1.2 + c.n * 0.05 + Vector((0, 0, 1.02)), 33, 1.6, P + Vector((0, 0, 1.2)), 3.0, 2.2)
    return dict(duree=3.1, proche=(10.5, 1.4, 3.6), vides=[tuple((B[0] + c.u * x + c.n * 0.3).to_2d()) + (0.62,) for x in np.arange(5.0, 9.6, 0.4)], jeu=lambda A, f, t: c.image(A, f, t), cam=cam, ev=0.6)
def p4():
    m = Marche(1, 2.25, 0.6, 2.4); L = rep(1)
    def cam(t):
        u = doux((t - 0.30) / 1.75); z = mel(2.12, 0.36, u); w = doux((u - 0.22) / 0.78); d = mel(0.68, 1.08, w); a = math.radians(mel(124, 187, w)); Q = (m.gnss(t) @ Vector((0, 0, max(0.0, z - 0.40)))).lerp(L @ Vector((0.03, 0.05, z)), 0.10 + 0.90 * w)
        return cadrer(t, L @ Vector((math.cos(a) * d, math.sin(a) * d, mel(2.06, 0.52, u))), Q, 42, 2.8, Q, 4.0, 0.5)          # par-dessus son épaule droite : le mât, l'écran, la main, puis la borne ; jamais son visage
    return dict(duree=2.8, proche=(*B[1].to_2d(), 1.8), vides=[(L @ Vector((x, y, 0))).to_2d().to_tuple() + (0.7,) for x, y in ((-1.05, 0.1), (-0.8, 0.45), (-0.45, 0.6), (-0.5, 0.0))], jeu=lambda A, f, t: m.image(A, f, t), cam=cam, ev=0.62)
def p5():
    m = Marche(1, 2.35, 1.2); L = rep(1)
    def cam(t): u = t / 2.6; return cadrer(t, L @ Vector((-0.12 + 0.02 * u, 0.80 - 0.07 * u, 1.86 - 0.02 * u)), L @ Vector((0.0, 0.0, 1.452)), 86, 4.0, L @ Vector((0.0, 0.05, 1.46)), 5.0, 0.5)
    return dict(duree=2.4, proche=(*B[1].to_2d(), 1.6), vides=[], jeu=lambda A, f, t: m.image(A, f, 2.8 + t, tape=doux((t - 0.10) / 0.45) * (1 - doux((t - 1.80) / 0.5)), appui=doux((t - 0.72) / 0.14) * (1 - doux((t - 1.02) / 0.2))), cam=cam, ev=0.4, clair=True, ecran=1)
def p6():
    c = Chemin(1, 2, 12.0)
    def cam(t): P = c.lieu(t); return cadrer(t, P + c.n * 2.55 - c.u * (0.25 - 0.12 * t) + Vector((0, 0, 1.28)), P + Vector((0, 0, 1.15)), 34, 1.9, P + Vector((0, 0, 1.2)), 6.0, 1.4)
    return dict(duree=2.8, proche=(*(B[1] + c.u * 13.5).to_2d(), 2.6), vides=[tuple((B[1] + c.u * x + c.n * 2.98).to_2d()) + (0.62,) for x in np.arange(10.6, 16.8, 0.35)], jeu=lambda A, f, t: c.image(A, f, t), cam=cam, ev=0.75)
def p7():
    m = Marche(2, 0.95, 1.2); L = rep(2)
    def cam(t): return cadrer(t, L @ Vector((0.40, -0.44, 0.47)), L @ Vector((0.0, 0.0, 0.345)), 50, 2.0, L @ Vector((0, 0, 0.335)), 7.0, 0.35)
    return dict(duree=1.6, proche=(*B[2].to_2d(), 1.6), vides=[(L @ Vector((0.4, -0.44, 0))).to_2d().to_tuple() + (0.5,)], jeu=lambda A, f, t: m.image(A, f, t), cam=cam, ev=0.5, clair=True)
def p8():
    L = rep(3); c = J.Clip("crouch_idle", "static"); R = L @ J.PLACE
    def jeu(A, f, t):
        q, p, r = c.a(t, True); A.accroupi(f, (q, Vector((0, 0, p.z)), r), R, L, t)
    def cam(t): u = t / 2.8; return cadrer(t, L @ Vector((-0.80 + 0.06 * u, -0.52 + 0.04 * u, 0.52)), L @ Vector((0.02, 0.10, 0.27)), 38, 2.5, L @ Vector((0, 0, 0.30)), 8.0, 0.7)
    return dict(duree=2.6, proche=(*B[3].to_2d(), 1.8), vides=[(L @ Vector((-0.7, -0.45, 0))).to_2d().to_tuple() + (0.6,)], jeu=jeu, cam=cam, ev=0.75)
def p9():
    m = Marche(3, 0.0, 1.2); C = sum(B, Vector()) / 4; a = B[3] + Vector((0.35, -0.35, 4.8)); b = Vector((C.x, C.y - 8.7, 47.0))
    def cam(t):
        u = doux(t / 3.9) ** 1.15; z = 4.8 * (47.0 / 4.8) ** u; w = (z - 4.8) / 42.2; P = Vector((mel(a.x, b.x, w), mel(a.y, b.y, w), z + 0.5 * max(0, t - 3.9))); return dict(pos=P + tremble(t, 9, 2.0), vise=None, cap=math.radians(-24 * (1 - doux(t / 4.4))), lens=24, f=None, net=None, roulis=0)
    return dict(duree=5.8, proche=(*B[3].to_2d(), 3.0), vides=[], jeu=lambda A, f, t: m.image(A, f, 1.2 + t, tape=0), cam=cam, ev=0.1)
PLANS = dict(zip(range(1, 10), (p1, p2, p3, p4, p5, p6, p7, p8, p9)))


def scene(n, larg, ech, ecrans=None):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; arm, _ = M.homme(); p = PLANS[n](); D.lieu(p["proche"], vides=p["vides"], clair=p.get("clair", False)); D.lumiere(); arm.scale = (arm.scale[0] * 1.05, arm.scale[1] * 1.05, arm.scale[2]); A = J.Acteur(arm, M.gnss())
    if p.get("ecran") and ecrans:                                       # l'écran s'anime : une image par image du plan
        for q in bpy.data.materials["ecran"].node_tree.nodes:
            if q.type == "TEX_IMAGE": i = bpy.data.images.load(ecrans + "/e_0000.png"); i.source = "SEQUENCE"; q.image = i; q.image_user.frame_duration = 400; q.image_user.frame_start = 0; q.image_user.frame_offset = -1; q.image_user.use_auto_refresh = True
    sc.render.fps = IPS; N = round(p["duree"] * IPS); c = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", c); sc.collection.objects.link(cam); sc.camera = cam; c.clip_end = 400; c.clip_start = 0.02
    y = sc.cycles; sc.render.engine = "CYCLES"; y.samples = ech; y.use_adaptive_sampling = False; y.use_denoising = True; y.max_bounces = 3; y.diffuse_bounces = 2; y.glossy_bounces = 1; y.transmission_bounces = 2; y.transparent_max_bounces = 4; y.sample_clamp_indirect = 4; y.caustics_reflective = y.caustics_refractive = False
    y.use_fast_gi = True; y.fast_gi_method = "REPLACE"; y.ao_bounces_render = 1; sc.world.light_settings.distance = 1.6; sc.world.light_settings.ao_factor = 0.72; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = p["ev"]; sc.render.use_persistent_data = True; sc.render.resolution_x, sc.render.resolution_y = larg, larg * 16 // 9
    return sc, p, A, cam, N


def profondeur(sc, pres, loin):
    """Remplace toutes les matières par la distance à la caméra (proche = blanc), pour les outils d'IA qui suivent une profondeur."""
    m = bpy.data.materials.new("profondeur"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); c, e, o = N.new("ShaderNodeCameraData"), N.new("ShaderNodeEmission"), N.new("ShaderNodeOutputMaterial"); d = N.new("ShaderNodeMath"); d.operation = "DIVIDE"; d.inputs[0].default_value = 1.0; L.new(c.outputs["View Z Depth"], d.inputs[1])
    r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 1 / loin, 1 / pres; L.new(d.outputs[0], r.inputs["Value"]); L.new(r.outputs[0], e.inputs["Color"]); L.new(e.outputs[0], o.inputs["Surface"]); sc.view_layers[0].material_override = m; sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.0
    y = sc.cycles; y.samples = 4; y.use_denoising = y.use_fast_gi = False; y.max_bounces = 0; sc.view_settings.view_transform = "Raw"; sc.view_settings.look = "None"; sc.view_settings.exposure = 0.0


def devant(sc, seuil):
    """Blanc : ce qui passe entre la caméra et l'homme (plus près que « seuil » mètres), avec le flou de l'objectif ; pour matiere.py."""
    profondeur(sc, 1, 2); sc.cycles.samples = 12; m = bpy.data.materials["profondeur"]; N, L = m.node_tree.nodes, m.node_tree.links; q = N.new("ShaderNodeMath"); q.operation = "LESS_THAN"; q.inputs[1].default_value = seuil; L.new(N["Camera Data"].outputs["View Z Depth"], q.inputs[0]); L.new(q.outputs[0], N["Emission"].inputs["Color"])


def poser(sc, p, A, cam, f):
    sc.frame_set(f); t = f / IPS; p["jeu"](A, f, t); q = p["cam"](t); c = cam.data; cam.location = q["pos"]; c.lens = q["lens"]
    if q["vise"] is None: cam.rotation_euler = (0, 0, q["cap"])
    else: cam.rotation_euler = ((q["vise"] - q["pos"]).to_track_quat("-Z", "Y") @ Matrix.Rotation(q["roulis"], 3, "Z").to_quaternion()).to_euler()
    c.dof.use_dof = bool(q["f"])
    if q["f"]: c.dof.aperture_fstop = q["f"]; c.dof.focus_distance = max(0.05, (q["net"] - q["pos"]).dot((q["vise"] - q["pos"]).normalized()))
    bpy.context.view_layer.update(); return q


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("plan", type=int); a.add_argument("--sortie", required=True); a.add_argument("--de", type=int, default=0); a.add_argument("--a", type=int); a.add_argument("--pas", type=int, default=1); a.add_argument("--larg", type=int, default=720); a.add_argument("--ech", type=int, default=12); a.add_argument("--images"); a.add_argument("--ecrans"); a.add_argument("--coins", action="store_true"); a.add_argument("--exr", action="store_true"); a.add_argument("--fin", type=float, default=0); a.add_argument("--profondeur", help="PRES,LOIN en mètres : carte de profondeur au lieu de l'image"); a.add_argument("--devant", type=float, help="SEUIL en mètres : masque de ce qui passe plus près"); o = a.parse_args(sys.argv[sys.argv.index("--") + 1:])
    t0 = time.time(); sc, p, A, cam, N = scene(o.plan, o.larg, o.ech, o.ecrans); os.makedirs(o.sortie, exist_ok=True); print("v-scène", round(time.time() - t0, 1), "s", N, "images", flush=True); profondeur(sc, *map(float, o.profondeur.split(","))) if o.profondeur else devant(sc, o.devant) if o.devant else None; i = sc.render.image_settings; i.file_format = "OPEN_EXR" if o.exr else "PNG"; i.color_mode = "RGB"; i.color_depth = "16" if o.exr else "8"; (setattr(i, "exr_codec", "DWAA") if o.exr else None); L = [int(x) for x in o.images.split(",")] if o.images else range(o.de, min(N, o.a if o.a is not None else N), o.pas); coins = {}
    for f in L:
        x = f"{o.sortie}/p{o.plan}_{f:04d}." + ("exr" if o.exr else "png")
        if os.path.exists(x) and os.path.getsize(x) > 1000 and not o.images: continue
        if o.fin and time.time() > o.fin: print("v-pause à l'image", f); sys.exit(0)
        poser(sc, p, A, cam, f)
        if o.profondeur: cam.data.dof.use_dof = False
        if o.coins:
            from bpy_extras.object_utils import world_to_camera_view as wcv
            coins[f] = [list(wcv(sc, cam, b + Vector((0, 0, 0.1))))[:2] for b in B]; continue
        t1 = time.time(); k = x[:-4] + "_tmp" + x[-4:]; sc.render.filepath = k; bpy.ops.render.render(write_still=True); os.replace(k, x); print(f"v-p{o.plan} {f}", round(time.time() - t1, 1), "s", flush=True)
    if o.coins: json.dump(coins, open(f"{o.sortie}/coins-p{o.plan}.json", "w"))
