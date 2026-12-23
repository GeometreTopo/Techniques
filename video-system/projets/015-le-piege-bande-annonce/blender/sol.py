"""Décor du film 015 : un sol de latérite où un mot s'effondre (piège) ou se dresse (nom). Blender 5.2, Cycles sur processeur.
   blender -b --factory-startup -P sol.py -- masque.npy sortie.png profondeur largeur hauteur echantillons [soleil_hauteur soleil_azimut]
   Série : masque.npy peut contenir plusieurs lettres (n, ny, nx) ; « sortie_{:02d}.png » rend une image par ligne de temps.csv
   masque.npy : hauteur relative (0 à 1) du mot, rééchantillonnée sur la grille du sol ; profondeur < 0 : trou, > 0 : relief."""
import bpy, sys, math, time, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; masque, sortie, prof, LX, HY, ech = a[0], a[1], float(a[2]), int(a[3]), int(a[4]), int(a[5])
sh, saz = (float(a[6]), float(a[7])) if len(a) > 7 else (24.0, 218.0)
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
TOUT = np.load(masque); TOUT = TOUT[None] if TOUT.ndim == 2 else TOUT; serie = a[8] if len(a) > 8 else None
M = TOUT.max(0); ny, nx = M.shape; L = 13.0; H = L * ny / nx                      # 13 m de large : le cadre n'en montre que 9
rng = np.random.default_rng(15)
def bruit(beta, lmin, lmax, graine):                                                  # relief naturel : spectre en 1/f^beta entre deux tailles (m)
    r = np.random.default_rng(graine); F = np.fft.rfft2(r.standard_normal((ny, nx))); fy, fx = np.fft.fftfreq(ny, H / ny)[:, None], np.fft.rfftfreq(nx, L / nx)[None]
    f = np.hypot(fy, fx); f[0, 0] = 1; F *= f ** (-beta / 2) * np.exp(-(f * lmin) ** 2) * (1 - np.exp(-(f * lmax) ** 2)); b = np.fft.irfft2(F, (ny, nx)); return b / b.std()
def echant(A, dx, dy):                                                                # lit A avec un décalage (px) : bords effrités
    yy, xx = np.mgrid[0:ny, 0:nx]; return A[np.clip((yy + dy).round().astype(int), 0, ny - 1), np.clip((xx + dx).round().astype(int), 0, nx - 1)]
DX, DY = 2.6 * bruit(1.6, 0.03, 0.5, 21), 2.6 * bruit(1.6, 0.03, 0.5, 22); TOUT = np.stack([echant(m, DX, DY) for m in TOUT]); M = TOUT.max(0)
z = 0.085 * bruit(3.2, 0.5, 9.0, 1) + 0.022 * bruit(2.4, 0.06, 0.9, 2) + 0.0085 * bruit(1.4, 0.018, 0.16, 3)
mottes = np.clip(bruit(2.0, 0.05, 0.22, 7) - 1.35, 0, 2.2) * 0.030 * np.clip(0.55 + 0.6 * bruit(3.0, 0.8, 5.0, 9), 0, 1.6); z += mottes
FOND = 0.045 * bruit(2.2, 0.05, 0.8, 10); z0 = z
def relief(k):                                                                        # k : avancement de chaque lettre, 0 (intact) à 1
    m = sum(q * v for q, v in zip(TOUT, k)); return (z0 * (1 - 0.55 * m) + prof * m + (FOND * m if prof < 0 else 0)).astype(np.float32)
z = relief([1.0] * len(TOUT))
X, Y = np.meshgrid(np.linspace(-L / 2, L / 2, nx), np.linspace(H / 2, -H / 2, ny)); co = np.stack([X, Y, z], -1).reshape(-1, 3).astype(np.float32)
i = np.arange(nx * ny).reshape(ny, nx); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4).astype(np.int32)
me = bpy.data.meshes.new("sol"); me.vertices.add(len(co)); me.vertices.foreach_set("co", co.ravel()); me.loops.add(q.size); me.loops.foreach_set("vertex_index", q.ravel())
me.polygons.add(len(q)); me.polygons.foreach_set("loop_start", np.arange(0, q.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(len(q), bool))
o = bpy.data.objects.new("sol", me); s.collection.objects.link(o)
m = bpy.data.materials.new("laterite"); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; bs = N["Principled BSDF"]; bs.inputs["Roughness"].default_value = 0.96; bs.inputs["Specular IOR Level"].default_value = 0.12
def noeud(t, **k):
    n = N.new(t)
    for c, v in k.items(): n.inputs[c].default_value = v
    return n
geo = N.new("ShaderNodeNewGeometry"); t1 = noeud("ShaderNodeTexNoise", Scale=0.55, Detail=6.0, Roughness=0.62); t2 = noeud("ShaderNodeTexNoise", Scale=17.0, Detail=8.0, Roughness=0.7)
for t in (t1, t2): K.new(geo.outputs["Position"], t.inputs["Vector"])
r1 = N.new("ShaderNodeValToRGB"); e = r1.color_ramp.elements; e[0].position, e[0].color = 0.30, (0.300, 0.082, 0.024, 1); e[1].position, e[1].color = 0.72, (0.660, 0.262, 0.095, 1); K.new(t1.outputs["Fac"], r1.inputs[0])
r2 = N.new("ShaderNodeValToRGB"); e = r2.color_ramp.elements; e[0].position, e[0].color = 0.32, (0.55, 0.50, 0.46, 1); e[1].position, e[1].color = 0.68, (1.12, 1.08, 1.02, 1); K.new(t2.outputs["Fac"], r2.inputs[0])
mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1.0; K.new(r1.outputs[0], mx.inputs["A"]); K.new(r2.outputs[0], mx.inputs["B"]); K.new(mx.outputs["Result"], bs.inputs["Base Color"])
bp = noeud("ShaderNodeBump", Strength=0.55, Distance=0.02); t3 = noeud("ShaderNodeTexNoise", Scale=60.0, Detail=6.0, Roughness=0.75); K.new(geo.outputs["Position"], t3.inputs["Vector"]); K.new(t3.outputs["Fac"], bp.inputs["Height"]); K.new(bp.outputs["Normal"], bs.inputs["Normal"]); me.materials.append(m)
# cailloux : une bibliothèque de 5 formes, dispersées hors du mot
P = bpy.data.materials.new("caillou"); P.use_nodes = True; b2 = P.node_tree.nodes["Principled BSDF"]; b2.inputs["Base Color"].default_value = (0.42, 0.24, 0.13, 1); b2.inputs["Roughness"].default_value = 0.9
formes = []
for k in range(5):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1); c = bpy.context.object; v = np.empty(len(c.data.vertices) * 3, np.float32); c.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3)
    v *= (1 + 0.30 * rng.random((len(v), 1)) - 0.15) * np.array([1, rng.uniform(0.6, 0.95), rng.uniform(0.45, 0.75)]); c.data.vertices.foreach_set("co", v.astype(np.float32).ravel()); c.data.materials.append(P); formes.append(c.data); bpy.data.objects.remove(c)
n = 0
while n < 900:
    u, w = rng.random(2); iy, ix = int(w * (ny - 1)), int(u * (nx - 1)); y0, x0 = max(0, iy - 9), max(0, ix - 9)
    if M[y0:iy + 9, x0:ix + 9].max() > 0.02: n += 1; continue
    r = 0.012 + 0.05 * rng.random() ** 5; c = bpy.data.objects.new("c", formes[rng.integers(5)]); c.location = (X[iy, ix], Y[iy, ix], z[iy, ix] + r * 0.25); c.scale = (r, r, r); c.rotation_euler = tuple(rng.random(3) * 6.28); s.collection.objects.link(c); n += 1
so = bpy.data.lights.new("soleil", "SUN"); so.energy = 6.6; so.angle = math.radians(0.9); so.color = (1.0, 0.86, 0.68); ob = bpy.data.objects.new("soleil", so); ob.rotation_euler = (math.radians(90 - sh), 0, math.radians(saz + 90)); s.collection.objects.link(ob)
w = bpy.data.worlds.new("ciel"); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.36, 0.52, 0.86, 1); bg.inputs[1].default_value = 0.70
ca = bpy.data.cameras.new("cam"); ca.lens = 46.5; ca.sensor_fit = "HORIZONTAL"; ca.sensor_width = 36; co_ = bpy.data.objects.new("cam", ca); s.collection.objects.link(co_); s.camera = co_
D = 11.4; tilt = math.radians(13); co_.location = (0, -D * math.sin(tilt) - 0.15, D * math.cos(tilt)); co_.rotation_euler = (tilt, 0, 0)
R = s.render; R.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = ech; s.cycles.use_denoising = True; s.cycles.denoiser = "OPENIMAGEDENOISE"; s.cycles.max_bounces = 3; s.cycles.diffuse_bounces = 2; s.cycles.use_adaptive_sampling = True
R.resolution_x, R.resolution_y = LX, HY; R.image_settings.file_format = "PNG"; R.image_settings.color_mode = "RGB"; s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"; s.view_settings.exposure = 0.55; R.filepath = sortie
lignes = [[float(v) for v in l.split(",")] for l in open(serie)] if serie else [None]
for n_, k in enumerate(lignes):
    if k is not None and __import__('os').path.exists(sortie.format(n_)): continue      # déjà rendue
    if k is not None: co[:, 2] = relief(k).ravel(); me.vertices.foreach_set("co", co.ravel()); me.update(); R.filepath = sortie.format(n_)
    t = time.time(); bpy.ops.render.render(write_still=True); print("RENDU", R.filepath, round(time.time() - t, 1), "s", flush=True)
