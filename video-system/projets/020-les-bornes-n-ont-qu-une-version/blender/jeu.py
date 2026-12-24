"""020 · le jeu : marches Rocketbox enchaînées, main droite sur le mât, pointe posée sur le fer, regard vers le contrôleur. Tout est calculé image par image, à 24 i/s, sans clé d'animation."""
import bpy, math, os
import numpy as np
from mathutils import Matrix, Quaternion, Vector
import modeles as M

IPS = 24; AN = M.RB + "Animations/"; doux = lambda x: (lambda u: u * u * (3 - 2 * u))(min(1.0, max(0.0, x))); Z = Vector((0, 0, 1))
D, G = "Bip01 R ", "Bip01 L "


class Clip:
    """Un mouvement source, échantillonné à 30 i/s : rotation des os (par rapport au squelette de l'homme au repos) et placement du bassin."""
    cache = {}
    def __new__(c, nom, dossier="xy"):
        if nom in c.cache: return c.cache[nom]
        s = super().__new__(c); a, _ = M.fbx(f"{AN}all_animations_max_motextr_{dossier}/m_{nom}.max.fbx"); ac = a.animation_data.action; n0, n1 = (int(v) for v in ac.frame_range); sc = bpy.context.scene; h = bpy.data.objects["Homme"].data.bones; K = {b.name: ((b.parent.matrix_local.inverted() @ b.matrix_local) if b.parent else b.matrix_local).inverted() for b in h}; s.n = n1 - n0; s.q, s.m = [], []
        for f in range(n0, n1 + 1): sc.frame_set(f); s.q.append({b.name: (K[b.name] @ ((b.parent.matrix.inverted() @ b.matrix) if b.parent else b.matrix)).to_quaternion() if b.name in K else b.matrix_basis.to_quaternion() for b in a.pose.bones}); s.m.append((a.matrix_world.to_translation(), a.matrix_world.to_quaternion()))
        s.d = Vector((s.m[-1][0].x - s.m[0][0].x, s.m[-1][0].y - s.m[0][0].y, 0)); bpy.data.objects.remove(a); bpy.data.actions.remove(ac); c.cache[nom] = s; return s
    def a(s, t, boucle=False):
        """Pose à l'instant t (s)."""
        x = t * 30; k = int(x // s.n) if boucle else 0; x = x - k * s.n if boucle else min(max(x, 0), s.n - 1e-6); i = int(x); u = x - i; p0, q0 = s.m[i]; p1, q1 = s.m[i + 1]
        return {b: s.q[i][b].slerp(s.q[i + 1][b], u) for b in s.q[i]}, p0.lerp(p1, u) + s.d * k, q0.slerp(q1, u)
    @property
    def duree(s): return s.n / 30


def suite(*L, fondu=0.16):
    """Enchaîne des clips : [(clip, durée, boucle)…] -> fonction du temps donnant (rotations, position, orientation), position continue."""
    T = [0.0]; O = [Vector((0, 0, 0))]
    for c, d, b in L: p0, p1 = c.a(0, b)[1], c.a(d, b)[1]; T.append(T[-1] + d); O.append(O[-1] + Vector((p1.x - p0.x, p1.y - p0.y, 0)))
    def un(i, t): c, d, b = L[i]; q, p, r = c.a(t - T[i], b); p0 = c.a(0, b)[1]; return q, Vector((p.x - p0.x, p.y - p0.y, p.z)) + O[i], r
    def f(t):
        i = max(0, min(len(L) - 1, next((k for k in range(len(L)) if t < T[k + 1]), len(L) - 1))); q, p, r = un(i, t)
        if i and t - T[i] < fondu: u = doux((t - T[i]) / fondu); q0, p0, r0 = un(i - 1, T[i] - 1e-4); q = {b: q0[b].slerp(q[b], u) for b in q}; p = Vector((p.x, p.y, p0.z + (p.z - p0.z) * u)); r = r0.slerp(r, u)
        return q, p, r
    f.total, f.trajet = T[-1], O[-1]; return f


class Acteur:
    def __init__(s, arm, gnss):
        s.arm, s.g = arm, gnss; arm.rotation_mode = "QUATERNION"; s.ech = arm.scale.copy(); [setattr(b, "rotation_mode", "QUATERNION") for b in arm.pose.bones]; W = lambda n: arm.data.bones[n].matrix_local; s.repos = {b.name: b.matrix_local.copy() for b in arm.data.bones}; s.mains = {}
        for c in (D, G):
            h = W(c + "Hand").translation; d = (W(c + "Finger2").translation - h).normalized(); a = W(c + "Finger1").translation - W(c + "Finger4").translation; a = (a - d * a.dot(d)).normalized(); s.mains[c] = Matrix((d, a, a.cross(d) if c == D else d.cross(a))).transposed()              # doigts, petit doigt -> index, paume
    def mat(s, n): return s.arm.matrix_world @ s.arm.pose.bones[n].matrix
    def poser(s, n, m): b = s.arm.pose.bones[n]; b.matrix = s.arm.matrix_world.inverted() @ m; b.location, b.scale = (0, 0, 0), (1, 1, 1); bpy.context.view_layer.update()          # sans dérive d'une image à l'autre
    def tourner(s, n, q, c=None):
        m = s.mat(n); c = c or m.translation; s.poser(n, Matrix.Translation(c) @ q.to_matrix().to_4x4() @ Matrix.Translation(-c) @ m)
    def bras(s, c, cible, coude, w=1.0):
        """Deux os : le poignet va à « cible », le coude part vers « coude »."""
        S, E, P = (s.mat(c + n).translation for n in ("UpperArm", "Forearm", "Hand")); a, b = (E - S).length, (P - E).length; T = P.lerp(cible, w); v = T - S; l = min(v.length, (a + b) * 0.997); v.normalize(); x = (a * a - b * b + l * l) / (2 * l); h = math.sqrt(max(0.0, a * a - x * x)); k = coude - v * coude.dot(v); k.normalize()
        k0 = (E - S) - v * (E - S).dot(v); k = (k0.normalized().lerp(k, w)).normalized() if k0.length > 1e-4 else k; N = S + v * x + k * h; s.tourner(c + "UpperArm", (E - S).rotation_difference(N - S)); E = s.mat(c + "Forearm").translation; P = s.mat(c + "Hand").translation; s.tourner(c + "Forearm", (P - E).rotation_difference(S + v * l - E))
    def main(s, c, d, a, w=1.0):
        """Oriente la main : doigts vers d, index du côté de a."""
        d = d.normalized(); a = (a - d * a.dot(d)).normalized(); R = Matrix((d, a, a.cross(d) if c == D else d.cross(a))).transposed(); m = s.mat(c + "Hand"); q0 = m.to_quaternion(); q1 = (R @ s.mains[c].transposed() @ s.repos[c + "Hand"].to_3x3().normalized()).to_quaternion(); q = q0.slerp(q1, w); s.poser(c + "Hand", Matrix.LocRotScale(m.translation, q, m.to_scale()))
    def fermer(s, c, A, pouce=(18, 22, 20), sauf=()):
        """Plie les doigts vers la paume (degrés par phalange)."""
        F = lambda n: s.mat(c + n).translation; ax = (F("Finger1") - F("Finger4")).normalized() * (1 if c == D else -1)
        for f in (1, 2, 3, 4):
            if f in sauf: continue
            for k, n in enumerate((f"Finger{f}", f"Finger{f}1", f"Finger{f}2")): s.tourner(c + n, Quaternion(ax, math.radians(A[k] * (1 + 0.06 * (f - 1)))))
        d = (F("Finger2") - F("Hand")).normalized(); pa = ax.cross(d) if c == D else -ax.cross(d)
        for k, n in enumerate(("Finger0", "Finger01", "Finger02")): s.tourner(c + n, Quaternion((d if c == D else -d), math.radians(-pouce[k] * 0.6)) @ Quaternion(ax, math.radians(pouce[k])))
    def bout(s, c): m = s.mat(c + "Finger12"); e = m.translation; return e + (e - s.mat(c + "Finger11").translation).normalized() * 0.024          # pulpe de l'index
    def regard(s, cible, w):
        """Tourne cou et tête vers un point (le visage suit l'axe Y de l'os de la tête)."""
        if w <= 0: return
        for n, k in (("Bip01 Neck", 0.35), ("Bip01 Head", 0.75)):
            f = s.mat("Bip01 Head").to_3x3().col[1].normalized(); v = (cible - s.mat("Bip01 Head").translation).normalized(); q = f.rotation_difference(v); ax, an = q.to_axis_angle(); s.tourner(n, Quaternion(ax, min(an, 0.95) * k * w))
    def image(s, f, pose, racine, mat_gnss, prise=1.0, tape=0.0, reg=0.0, haut_main=1.01, appui=0.0, vise=(0.0, 0.03)):
        q, p, r = pose
        for b in s.arm.pose.bones: b.location, b.scale, b.rotation_quaternion = (0, 0, 0), (1, 1, 1), q.get(b.name, Quaternion())
        W = racine @ Matrix.LocRotScale(p, r, None); s.arm.location, s.arm.rotation_quaternion = W.to_translation(), W.to_quaternion(); s.arm.scale = s.ech; s.g.matrix_world = mat_gnss; bpy.context.view_layer.update(); R = racine.to_quaternion(); dr = R @ Vector((-1, 0, 0)); av = R @ Vector((0, -1, 0)); up = (mat_gnss.to_quaternion() @ Z).normalized(); C = mat_gnss @ Vector((0, 0, 1.14))
        s.regard(C + up * 0.02, reg); e = (s.mat(G + "Forearm").translation - s.mat(G + "UpperArm").translation).normalized(); k = max(0.0, -e.dot(dr) - 0.10); s.tourner(G + "UpperArm", e.rotation_difference((e + dr * k * 0.80).normalized())); e = (s.mat(G + "Hand").translation - s.mat(G + "Forearm").translation).normalized(); k = max(0.0, -e.dot(dr) - 0.06); s.tourner(G + "Forearm", e.rotation_difference((e + dr * k * 0.75).normalized()))          # bras gauche ramené le long du corps
        if prise > 0:
            d = (av * 0.86 - dr * 0.42 + up * 0.10).normalized(); d = (d - up * d.dot(up)).normalized(); n = up.cross(d); s.bras(D, mat_gnss @ Vector((0, 0, haut_main)) - d * 0.084 - n * 0.030, dr * 0.75 - av * 0.55 - Z * 0.9, prise); s.main(D, d, up, prise); s.fermer(D, (52, 62, 40), (26, 24, 18))
        if tape > 0:
            E = bpy.data.objects["contrôleur"].matrix_world; q = E.to_quaternion(); fa, h, x = q @ Vector((0, -1, 0)), q @ Z, q @ Vector((1, 0, 0)); but = E @ Vector((vise[0], -0.0125, vise[1])) + fa * 0.022 * (1 - appui); d = (-fa * 0.74 - x * 0.48 + h * 0.36).normalized(); d = d if d.dot(dr) > 0 else (-fa * 0.74 + x * 0.48 + h * 0.36).normalized()          # le doigt arrive de sa gauche, l'index sur le point visé
            for _ in range(2 if tape >= 1 else 1):
                P = but - d * 0.178 if _ == 0 else s.mat(G + "Hand").translation + (but - s.bout(G)); s.bras(G, P, -dr * 0.9 - av * 0.2 - Z * 0.9, tape); s.main(G, d, h * 0.6 - dr * 0.7, tape)
                if _ == 0: s.fermer(G, (48, 58, 40), sauf=(1,))
    def accroupi(s, f, pose, racine, L, t):
        """Accroupi devant la borne (repère L), comme sur sa photo : la main gauche posée sur l'arête, l'index droit qui montre le fer."""
        q, p, r = pose
        for b in s.arm.pose.bones: b.location, b.scale, b.rotation_quaternion = (0, 0, 0), (1, 1, 1), q.get(b.name, Quaternion())
        W = racine @ Matrix.LocRotScale(p, r, None); s.arm.location, s.arm.rotation_quaternion = W.to_translation(), W.to_quaternion(); s.arm.scale = s.ech; s.g.rotation_mode = "QUATERNION"; s.g.location = (0, 0, -50); bpy.context.view_layer.update(); R = L.to_quaternion(); v = lambda x, y, z: R @ Vector((x, y, z)); P = lambda x, y, z: L @ Vector((x, y, z))
        [s.tourner(n, Quaternion(v(1, 0, 0), math.radians(k))) for n, k in (("Bip01 Spine", 7), ("Bip01 Spine1", 7))]; u = doux((t - 0.10) / 0.60); w = doux((t - 0.75) / 0.45) * (1 - 0.35 * doux((t - 1.9) / 0.5)); toc = max(0.0, math.sin(math.pi * (t - 1.20) / 0.27)) ** 1.5 if 1.20 < t < 1.47 or 1.74 < t < 2.01 else 0.0; toc = (math.sin(math.pi * (t - 1.74) / 0.27) ** 1.5 if 1.74 < t < 2.01 else 0.0) if t >= 1.6 else toc; s.regard(P(0, 0, 0.33), 0.9)          # deux petites tapes : il touche le béton à 1,47 et 2,01 s
        d = v(-0.42, -0.76, -0.40); s.bras(G, P(0.090, 0.118, 0.386 + 0.11 * (1 - u) + 0.040 * toc), v(1.0, 0.5, -0.2)); s.main(G, d, v(-0.85, 0.40, 0.0)); s.fermer(G, (14, 34, 24), (12, 18, 16))
        d = v(0.50, -0.55, -0.42); s.bras(D, P(-0.185 - 0.05 * (1 - w), 0.150 + 0.06 * (1 - w), 0.425 + 0.02 * (1 - w)), v(-1.0, 0.5, -0.4)); s.main(D, d, v(0.55, 0.35, 0.60)); s.fermer(D, (58, 78, 50), sauf=(1,)); s.fermer(D, (6, 8, 6), (0, 0, 0), sauf=(2, 3, 4))


PLACE = Matrix.Translation((0.05, 0.52, 0)) @ Matrix.Rotation(math.radians(0), 4, "Z")          # où il s'accroupit, dans le repère de la borne


def cadre(x, y, cap):
    """Repère de l'homme : cap en degrés, 0 = il regarde vers -Y, 90 = vers +X."""
    return Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(cap), 4, "Z")


def mat(tip, lacet, penche=(0, 0)):
    """Placement du GNSS : pointe, lacet (l'écran regarde vers -Y à 0), inclinaisons en degrés."""
    return Matrix.Translation(tip) @ Matrix.Rotation(math.radians(penche[0]), 4, "X") @ Matrix.Rotation(math.radians(penche[1]), 4, "Y") @ Matrix.Rotation(math.radians(lacet), 4, "Z")
