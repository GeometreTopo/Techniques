"""022 · l'image de la couverture : deux qui cherchent, une qui sait.

  ~/blender/blender-5.2.6-linux-x64/blender -b --factory-startup -P couverture.py -- IMAGE.png [largeur] [échantillons]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import film as F

img, larg, ech = (sys.argv[sys.argv.index("--") + 1:] + ["1080", "48"])[:3]; f = F.Film(); F.reglages(int(larg), int(ech)); f.image(60); Z = F.Z
f.gp.poser((-1.80, 1.15, Z), "pense", 0, 1.04, 0, 1, -9); f.pf.poser((-0.30, 1.05, Z), "demande", 0, 1.04, 0, 1, -9); f.ma.poser((-1.02, -0.62, Z), "sait", 0, 1.06, 0, 1, -9)
pos, vis = Vector((-1.02, -5.35, 3.75)), Vector((-1.02, 0.55, 1.42)); f.cam.location = pos; f.cam.rotation_euler = (vis - pos).to_track_quat("-Z", "Y").to_euler(); c = f.cam.data; c.lens = 45; c.dof.aperture_fstop = 0.6; c.dof.focus_distance = 5.6
s = bpy.context.scene; s.cycles.denoising_quality = "HIGH"; s.render.filepath = os.path.abspath(img); bpy.ops.render.render(write_still=True)
