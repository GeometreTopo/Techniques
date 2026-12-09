"""Maillages low-poly pour la vue drone 3D (numpy) : boîtes, cylindres, cônes, sphères, toits, tas, rubans.

Un maillage est un tableau (n, 10) float32, 3 sommets par triangle :
position (3), normale (3), couleur linéaire (3), matériau (1).
L'orientation des normales n'a pas d'importance : le shader les retourne vers la caméra.
Unités : mètres, z vers le haut."""
import math
import numpy as np

MAT, EMISSIF, VITRE, FEUILLE, METAL, HOLO = 0.0, 1.0, 2.0, 3.0, 4.0, 5.0
VIDE = np.zeros((0, 10), np.float32)


def lin(c):
    """'#RRGGBB' ou (r, g, b) sRGB 0..1 -> RGB linéaire."""
    if isinstance(c, str):
        h = c.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = np.asarray(c, np.float32)
    return np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92).astype(np.float32)


def nuance(col, k):
    """Couleur linéaire éclaircie (k > 1) ou assombrie (k < 1)."""
    return np.clip(np.asarray(col, np.float32) * k, 0, 1)


def _col(col, n):
    c = lin(col) if isinstance(col, str) else np.asarray(col, np.float32)
    return np.broadcast_to(c, (n, 3)) if c.ndim == 1 else c


def tris(P, col, mat=MAT):
    P = np.asarray(P, np.float32).reshape(-1, 3, 3)
    if len(P) == 0: return VIDE
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    V = np.empty((len(P), 3, 10), np.float32)
    V[..., :3] = P; V[..., 3:6] = n[:, None]; V[..., 6:9] = _col(col, len(P))[:, None]; V[..., 9] = mat
    return V.reshape(-1, 10)


def quads(Q, col, mat=MAT):
    Q = np.asarray(Q, np.float32).reshape(-1, 4, 3)
    T = np.stack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]], axis=1).reshape(-1, 3, 3)
    c = _col(col, len(Q)); c = np.repeat(c, 2, axis=0)
    return tris(T, c, mat)


def joindre(*ms):
    ms = [m for m in ms if m is not None and len(m)]
    return np.concatenate(ms, axis=0) if ms else VIDE


def place(V, x=0.0, y=0.0, z=0.0, ang=0.0, s=1.0):
    """Rotation autour de z (radians), échelle, puis translation."""
    if not len(V): return V
    V = V.copy(); c, sn = math.cos(ang), math.sin(ang)
    R = np.array([[c, -sn, 0], [sn, c, 0], [0, 0, 1]], np.float32)
    sc = np.asarray(s, np.float32)
    V[:, :3] = (V[:, :3] * sc) @ R.T + np.array([x, y, z], np.float32)
    V[:, 3:6] = V[:, 3:6] @ R.T
    return V


def rot(V, axe, ang, pivot=(0, 0, 0)):
    """Rotation autour de l'axe 'x', 'y' ou 'z' passant par pivot."""
    if not len(V): return V
    V = V.copy(); c, s = math.cos(ang), math.sin(ang)
    R = {"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]],
         "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axe]
    R = np.array(R, np.float32); p = np.array(pivot, np.float32)
    V[:, :3] = (V[:, :3] - p) @ R.T + p; V[:, 3:6] = V[:, 3:6] @ R.T
    return V


def teinte(V, col):
    if len(V): V = V.copy(); V[:, 6:9] = lin(col) if isinstance(col, str) else col
    return V


def boite(x0, y0, z0, x1, y1, z1, col, mat=MAT, dessus=None, fond=False):
    p = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
                  [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], np.float32)
    faces = [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)] + ([(0, 3, 2, 1)] if fond else [])
    cols = np.array(np.broadcast_to(lin(col) if isinstance(col, str) else np.asarray(col, np.float32),
                                    (len(faces), 3)))
    if dessus is not None: cols[0] = lin(dessus) if isinstance(dessus, str) else dessus
    return quads(p[np.array(faces)], cols, mat)


def boite_c(cx, cy, z0, lx, ly, h, col, mat=MAT, ang=0.0, dessus=None):
    """Boîte centrée en (cx, cy), posée en z0, tournée de ang autour de z."""
    return place(boite(-lx / 2, -ly / 2, 0, lx / 2, ly / 2, h, col, mat, dessus), cx, cy, z0, ang)


def poutre(a, b, ep, col, mat=MAT):
    """Barre de section carrée ep entre deux points 3D (cordeaux, faisceaux, arêtes)."""
    a, b = np.asarray(a, np.float32), np.asarray(b, np.float32); d = b - a; L = float(np.linalg.norm(d))
    if L < 1e-6: return VIDE
    u = d / L; ref = np.array([0, 0, 1], np.float32) if abs(u[2]) < 0.9 else np.array([1, 0, 0], np.float32)
    v = np.cross(u, ref); v /= np.linalg.norm(v); w = np.cross(u, v)
    e = ep / 2; c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    A = [a + e * (i * v + j * w) for i, j in c]; B = [b + e * (i * v + j * w) for i, j in c]
    Q = [(A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k]) for k in range(4)]
    return quads(Q, col, mat)


def cylindre(r, z0, z1, col, n=10, mat=MAT, r1=None, haut=True, dessus=None):
    r1 = r if r1 is None else r1
    a = np.linspace(0, 2 * np.pi, n + 1)[:-1]; ca, sa = np.cos(a), np.sin(a)
    B = np.stack([r * ca, r * sa, np.full(n, z0)], 1); Hh = np.stack([r1 * ca, r1 * sa, np.full(n, z1)], 1)
    j = np.roll(np.arange(n), -1)
    parts = [quads(np.stack([B, B[j], Hh[j], Hh], 1), col, mat)]
    if haut and r1 > 0:
        Cc = np.tile([0, 0, z1], (n, 1))
        parts.append(tris(np.stack([Cc, Hh, Hh[j]], 1), dessus if dessus is not None else col, mat))
    return joindre(*parts)


def cylindre_entre(a, b, r, col, n=8, mat=MAT, r1=None):
    """Cylindre orienté entre deux points (fût, tube, rouleau)."""
    a, b = np.asarray(a, np.float32), np.asarray(b, np.float32); d = b - a; L = float(np.linalg.norm(d))
    if L < 1e-6: return VIDE
    V = cylindre(r, 0, L, col, n, mat, r1)
    u = d / L; z = np.array([0, 0, 1], np.float32)
    ax = np.cross(z, u); s = float(np.linalg.norm(ax)); c = float(np.dot(z, u))
    if s > 1e-6:
        ax /= s; K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]], np.float32)
        R = np.eye(3, dtype=np.float32) + s * K + (1 - c) * (K @ K)
    else:
        R = np.eye(3, dtype=np.float32) * (1 if c > 0 else -1)
    V = V.copy(); V[:, :3] = V[:, :3] @ R.T + a; V[:, 3:6] = V[:, 3:6] @ R.T
    return V


_ICO = None


def _icosphere(sub):
    t = (1 + 5 ** 0.5) / 2
    v = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
         (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6),
         (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10),
         (8, 6, 7), (9, 8, 1)]
    T = np.array([[v[i] for i in tri] for tri in f], np.float64)
    T /= np.linalg.norm(T, axis=2, keepdims=True)
    for _ in range(sub):
        a, b, c = T[:, 0], T[:, 1], T[:, 2]
        ab, bc, ca = (a + b), (b + c), (c + a)
        ab /= np.linalg.norm(ab, axis=1, keepdims=True); bc /= np.linalg.norm(bc, axis=1, keepdims=True)
        ca /= np.linalg.norm(ca, axis=1, keepdims=True)
        T = np.concatenate([np.stack([a, ab, ca], 1), np.stack([ab, b, bc], 1),
                            np.stack([ca, bc, c], 1), np.stack([ab, bc, ca], 1)], 0)
    return T.astype(np.float32)


_SPH = {}


def sphere(r, col, sub=1, mat=MAT, aplat=1.0, variation=0.0, rng=None, bruit=0.0):
    """Sphère facettée (icosphère). aplat : écrasement vertical ; variation : nuances par facette."""
    if sub not in _SPH: _SPH[sub] = _icosphere(sub)
    T = _SPH[sub].copy()
    if bruit and rng is not None:
        pts, inv = np.unique(T.reshape(-1, 3).round(5), axis=0, return_inverse=True)
        k = 1 + bruit * (rng.random(len(pts)) * 2 - 1)
        T = (pts * k[:, None])[inv.reshape(-1)].reshape(-1, 3, 3).astype(np.float32)
    T = T * np.array([r, r, r * aplat], np.float32)
    base = lin(col) if isinstance(col, str) else np.asarray(col, np.float32)
    if variation and rng is not None:
        cols = np.clip(base[None] * (1 + variation * (rng.random((len(T), 1)) * 2 - 1)), 0, 1)
    else:
        cols = base
    return tris(T, cols, mat)


def toit_4pans(x0, y0, x1, y1, z0, h, col, deb=0.45, mat=METAL):
    """Toit à quatre pans (tôle) au-dessus du rectangle, avec débord."""
    x0, y0, x1, y1 = x0 - deb, y0 - deb, x1 + deb, y1 + deb
    lx, ly = x1 - x0, y1 - y0; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; zt = z0 + h
    if lx >= ly:
        a, b = (cx - (lx - ly) / 2, cy, zt), (cx + (lx - ly) / 2, cy, zt)
        Q = [((x0, y0, z0), (x1, y0, z0), b, a), ((x1, y1, z0), (x0, y1, z0), a, b)]
        T = [((x0, y0, z0), a, (x0, y1, z0)), ((x1, y0, z0), (x1, y1, z0), b)]
    else:
        a, b = (cx, cy - (ly - lx) / 2, zt), (cx, cy + (ly - lx) / 2, zt)
        Q = [((x1, y0, z0), (x1, y1, z0), b, a), ((x0, y1, z0), (x0, y0, z0), a, b)]
        T = [((x0, y0, z0), (x1, y0, z0), a), ((x1, y1, z0), (x0, y1, z0), b)]
    base = lin(col) if isinstance(col, str) else np.asarray(col, np.float32)
    return joindre(quads(Q, base, mat), tris(T, nuance(base, 0.93), mat))


def toit_2pans(x0, y0, x1, y1, z0, h, col, mur, deb=0.45, mat=METAL):
    """Toit à deux pans, faîtage sur le grand côté, pignons de la couleur des murs."""
    lx, ly = x1 - x0, y1 - y0; zt = z0 + h
    if lx >= ly:
        cy = (y0 + y1) / 2; X0, X1 = x0 - deb, x1 + deb
        Q = [((X0, y0 - deb, z0), (X1, y0 - deb, z0), (X1, cy, zt), (X0, cy, zt)),
             ((X1, y1 + deb, z0), (X0, y1 + deb, z0), (X0, cy, zt), (X1, cy, zt))]
        T = [((x0, y0, z0), (x0, y1, z0), (x0, cy, zt)), ((x1, y0, z0), (x1, y1, z0), (x1, cy, zt))]
    else:
        cx = (x0 + x1) / 2; Y0, Y1 = y0 - deb, y1 + deb
        Q = [((x0 - deb, Y0, z0), (x0 - deb, Y1, z0), (cx, Y1, zt), (cx, Y0, zt)),
             ((x1 + deb, Y1, z0), (x1 + deb, Y0, z0), (cx, Y0, zt), (cx, Y1, zt))]
        T = [((x0, y0, z0), (x1, y0, z0), (cx, y0, zt)), ((x0, y1, z0), (x1, y1, z0), (cx, y1, zt))]
    return joindre(quads(Q, col, mat), tris(T, mur))


def tas(r, h, col, rng, n=14, mat=MAT, allonge=1.0):
    """Tas de matériau (terre, sable, gravier) : cône irrégulier à trois anneaux."""
    a = np.linspace(0, 2 * np.pi, n + 1)[:-1] + rng.random() * 0.5
    anneaux = []
    for zr, rr in ((0.0, 1.0), (0.42, 0.74), (0.78, 0.38)):
        k = 1 + 0.16 * (rng.random(n) * 2 - 1)
        anneaux.append(np.stack([rr * r * k * np.cos(a) * allonge, rr * r * k * np.sin(a), np.full(n, zr * h)], 1))
    j = np.roll(np.arange(n), -1); parts = []
    base = lin(col) if isinstance(col, str) else np.asarray(col, np.float32)
    for i in range(2):
        A, B = anneaux[i], anneaux[i + 1]
        cols = np.clip(base[None] * (1 + 0.07 * (rng.random((n, 1)) * 2 - 1)), 0, 1)
        parts.append(quads(np.stack([A, A[j], B[j], B], 1), cols, mat))
    top = np.tile([0.0, 0.0, h], (n, 1)); Bt = anneaux[2]
    parts.append(tris(np.stack([Bt, Bt[j], top], 1), nuance(base, 1.06), mat))
    return joindre(*parts)


def ruban(points, larg, col, mat=MAT, dz=0.03):
    """Bande plate posée au sol le long d'une polyligne (points 3D)."""
    P = np.asarray(points, np.float32); parts = []
    for a, b in zip(P[:-1], P[1:]):
        d = b[:2] - a[:2]; L = float(np.linalg.norm(d))
        if L < 1e-6: continue
        nx, ny = -d[1] / L * larg / 2, d[0] / L * larg / 2
        parts.append(quads([((a[0] + nx, a[1] + ny, a[2] + dz), (a[0] - nx, a[1] - ny, a[2] + dz),
                             (b[0] - nx, b[1] - ny, b[2] + dz), (b[0] + nx, b[1] + ny, b[2] + dz))], col, mat))
    return joindre(*parts)
