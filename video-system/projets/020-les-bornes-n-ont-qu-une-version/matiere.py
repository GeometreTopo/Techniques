"""020 · la matière photographique des images clés (photo.py) transportée sur toutes les images d'un plan : la géométrie, le geste et la caméra restent ceux de Blender, au pixel près.

  blender -b --factory-startup -P blender/geometrie.py -- 3 GEO/p3.npz
  python3 matiere.py --apprendre 3 --images RENDU --photos DOSSIER --geo GEO --sortie MATIERE          photos : e3_36.png… (plan 3, image 36) ; une ou plusieurs par plan

Pour chaque image : la photo de l'image clé est déplacée jusqu'ici, avec l'écart entre les deux images de Blender. L'homme, le GNSS et les bornes suivent leur position exacte (triangles de Blender), et ne prennent
de cet écart que la lumière, adoucie ; le reste suit le flux optique et garde l'écart entier, qui rattrape les erreurs du flux. Là où l'image clé ne montre pas ce qu'il y a (caché, hors champ), l'image de Blender passe par une table de couleurs « Blender -> photo » apprise sur l'image clé."""
import argparse, functools, glob, os, re, sys
import cv2
import numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import montage as M

W, H = 720, 1280; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); D.setFinestScale(1)
gris = lambda x: cv2.cvtColor(x, cv2.COLOR_RGB2GRAY); seuil = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1)
def echelle(F):
    """combien de pixels de la source pour un pixel de l'image : sous 0,3, l'endroit y était filmé de trop loin"""
    (a, x), (y, z) = (np.gradient(U + F[..., i]) for i, U in ((1, Y), (0, X))); return cv2.blur(np.abs(a * z - x * y).astype(np.float32), (7, 7))
def pris(im, F, mode=cv2.INTER_LINEAR, bord=cv2.BORDER_REFLECT): return cv2.remap(im, X + F[..., 0], Y + F[..., 1], mode, borderMode=bord)

SANS_FOND = {(4, 3)}                                                          # images clés dont l'IA a réinventé le décor : seuls l'homme et le matériel servent

MASQUES = {3: (45, 90)}                                                       # plans où une plante passe devant l'homme sans masque : on y rejette plus vite ce qui ne ressemble pas

FLOUS = {1: 38}                                                               # plans où l'homme commence hors de la mise au point : jusqu'à cette image, il reste celui de Blender (le flou de l'objectif y est juste, la matière ne se voit pas)
hors_net = lambda p, f: float(1 - seuil(f, FLOUS[p] - 6, FLOUS[p] + 6)) if p in FLOUS else 0.0


class Geometrie:
    """Quel triangle, et quel point de ce triangle, se voit à chaque pixel : d'une image à l'autre, le même point se retrouve exactement."""
    def __init__(s, fichier):
        import moderngl
        z = np.load(fichier); s.devant = os.path.join(os.path.dirname(fichier), "devant", os.path.basename(fichier)[:-4]); s.V, s.T, s.C, s.M, s.P = z["V"], z["T"], z["C"], z["M"], z["P"]; s.vus = {}; c = s.ctx = moderngl.create_standalone_context(backend="egl")
        s.p = c.program(vertex_shader="#version 330\nuniform mat4 m; in vec3 a; out vec2 b; void main(){int i=gl_VertexID%3; b=vec2(i==0,i==1); gl_Position=m*vec4(a,1.);}",
                        fragment_shader="#version 330\nin vec2 b; out vec4 o; void main(){o=vec4(float(gl_PrimitiveID+1),b,1./gl_FragCoord.w);}")
        s.b = c.buffer(reserve=len(s.T) * 36); s.v = c.vertex_array(s.p, s.b, "a"); s.t = c.texture((W, H), 4, dtype="f4"); s.f = c.framebuffer([s.t], c.depth_renderbuffer((W, H))); c.enable(moderngl.DEPTH_TEST)
    def image(s, f):
        if f not in s.vus:
            s.b.write(s.V[f][s.T].astype(np.float32).tobytes()); s.p["m"].write(s.M[f].T.astype(np.float32).tobytes()); s.f.use(); s.f.clear(); s.v.render(); s.vus[f] = np.frombuffer(s.t.read(), np.float32).reshape(H, W, 4)[::-1].copy()
            if len(s.vus) > 12: s.vus.pop(next(iter(s.vus)))
        return s.vus[f]
    @functools.lru_cache(8)
    def feuilles(s, f):
        """ce qui passe devant l'homme (le maïs du plan 6), d'après film.py --devant ; None si rien"""
        x = f"{s.devant}_{f:04d}.png"; x = cv2.imread(x, 0) if os.path.exists(x) else None; return None if x is None else cv2.GaussianBlur(cv2.resize(x, (W, H)), (0, 0), 0.8).astype(np.float32) / 255
    def classe(s, f): a = s.image(f)[..., 0].astype(int); x = s.feuilles(f); return np.where((a > 0) & (True if x is None else x < 0.5), s.C[np.maximum(a - 1, 0)], 0).astype(np.uint8)          # 0 décor, 1 homme, 2 matériel, 3 borne, 4 gardés tels quels (inscriptions, écran, fer de la borne), 5 jambes
    def corps(s, f): return (s.classe(f) == 1) & (s.P[np.maximum(s.image(f)[..., 0].astype(int) - 1, 0)] == 2)          # chemise et bras
    def bords(s, f):
        """là où un objet passe devant un autre, ou devant le décor, à 3 px près"""
        d = s.image(f)[..., 3]; d = np.where(d > 0, d, 1e3).astype(np.float32); a, b = cv2.dilate(d, np.ones((3, 3))), cv2.erode(d, np.ones((3, 3))); return cv2.dilate((a - b > np.maximum(0.025, 0.01 * b)).astype(np.float32), np.ones((7, 7)))
    def suivre(s, f, k, K=None):
        """déplacement de chaque pixel de l'image f vers l'image k (de ce plan, ou d'un autre : K), masque des objets suivis, visible dans k ou non"""
        K = K or s; a, b = s.image(f), K.image(k); m = s.classe(f) > 0; i = a[..., 0][m].astype(int) - 1; u, v = a[..., 1][m][:, None], a[..., 2][m][:, None]; q = K.V[k]; t = s.T[i]; w = q[t[:, 0]] * u + q[t[:, 1]] * v + q[t[:, 2]] * (1 - u - v)
        c = np.c_[w, np.ones(len(w))] @ K.M[k].T; x, y, z = (c[:, 0] / c[:, 3] * 0.5 + 0.5) * W - 0.5, (0.5 - c[:, 1] / c[:, 3] * 0.5) * H - 0.5, c[:, 3]; F = np.zeros((H, W, 2), np.float32); F[m] = np.c_[x - X[m], y - Y[m]]
        d = np.where(b[..., 0] > 0, b[..., 3], 1e6).astype(np.float32); d = cv2.dilate(np.where(d > 1e5, 0, d), np.ones((3, 3))); xi, yi = np.clip(np.rint(x), 0, W - 1).astype(int), np.clip(np.rint(y), 0, H - 1).astype(int); r = np.zeros((H, W), np.float32)
        r[m] = (c[:, 3] > 0) & (x > 0) & (x < W - 1) & (y > 0) & (y < H - 1) & (z < d[yi, xi] * 1.004 + 0.012); r = cv2.morphologyEx(r, cv2.MORPH_CLOSE, np.ones((5, 5))); x = K.feuilles(k); r = r if x is None else r * (1 - seuil(pris(cv2.dilate(x, np.ones((5, 5))), F), 0.02, 0.2)); return F, m, r * (1 - pris(K.bords(k), F) * (1 - s.bords(f)))          # le contour d'une main posée devant le jean ne reste pas dessiné sur le jean


def compter(b, p, c, n=24):
    """Pour chaque nature (0 à 5) et chaque couleur de Blender : combien de pixels, et quel écart avec la photo. Les bords, jamais superposés au pixel près, comptent peu."""
    g = gris(b).astype(np.float32); z = (1 / (1 + np.maximum(0, cv2.blur(g * g, (5, 5)) - cv2.blur(g, (5, 5)) ** 2) / 150)).ravel(); e = p.astype(float) - b; j = (b.reshape(-1, 3) / 255 * (n - 1) + 0.5).astype(int) @ (n * n, n, 1); o = np.zeros((6, 4, n, n, n), np.float32)
    for i in range(6): w = z * (c == i).ravel(); o[i] = [np.bincount(j, w * x, n ** 3).reshape(n, n, n) for x in (1, *(e[..., k].ravel() for k in range(3)))]
    return o


def tables(N):
    """Couleur de Blender -> couleur de la photo, une table lissée (du plus fin au plus large) par nature : la chemise blanche ne suit pas le béton blanc ; les inscriptions et l'écran (4) gardent leurs couleurs."""
    n = N.shape[-1]; a = np.arange(n); R = []
    for i, x in enumerate(N):
        o, r = np.zeros((n, n, n, 3)), np.ones((n, n, n))
        for s, assez in ((0.7, 25), (1.5, 12), (4, 1), (12, 1e-6)):
            if i == 4: break
            G = np.exp(-(a[:, None] - a) ** 2 / (2 * s * s)) / (s * 2.5066); L = [np.einsum("abc,ai,bj,ck->ijk", y, G, G, G, optimize=True) for y in x]; k = r * np.clip(L[0] / assez, 0, 1); o += np.stack(L[1:], -1) / (L[0][..., None] + 1e-12) * k[..., None]; r -= k
        R.append(o.astype(np.float32))
    return R


def passer(b, T, c=None, doux=0):
    if doux:                                                                  # homme flou : il garde ses couleurs de Blender, et la table du décor s'arrête aussi doucement que ses bords
        w = [cv2.GaussianBlur((c == i).astype(np.float32), (0, 0), doux)[..., None] for i in range(6)]; return sum((passer(b, T[i]) if i in (0, 3) else b) * w[i] for i in range(6) if w[i].any()) / sum(w)
    if c is not None:
        o = passer(b, T[0])
        for i in (1, 2, 3, 4, 5):
            m = c == i
            if m.any(): o[m] = passer(b[m][None], T[i])[0]
        return o
    n = len(T); x = b.astype(np.float32) / 255 * (n - 1); i = np.minimum(x.astype(int), n - 2); f = x - i; o = b.astype(np.float32)
    for q in range(8): d = [q >> k & 1 for k in range(3)]; o += (np.prod([f[..., k] if d[k] else 1 - f[..., k] for k in range(3)], axis=0))[..., None] * T[i[..., 0] + d[0], i[..., 1] + d[1], i[..., 2] + d[2]]
    return o


def nettete(P, S, c):
    """La photo reprend la profondeur de champ de Blender : ce que l'objectif rend flou le reste, objets et décor chacun de leur côté."""
    P = P.astype(np.float32); o = P.copy(); flou = np.zeros((H, W), np.float32)
    for m, k, u in ((c == 0, 1.3, 3), (c > 0, 3, 7)):                         # un vêtement de Blender est lisse sans être flou : tolérance plus large pour l'homme
        if m.sum() < 800: continue
        z = cv2.erode(m.astype(np.float32), np.ones((9, 9))); y = z; moy = lambda x: cv2.blur(x * y, (41, 41)) / (cv2.blur(y, (41, 41)) + 1e-3); e = lambda x: moy(np.hypot(*(cv2.Sobel(gris(np.clip(x, 0, 255).astype(np.uint8)), cv2.CV_32F, a, 1 - a) for a in (0, 1)))); ref = k * e(S) + u
        niveaux = [P] + [cv2.GaussianBlur(P * z[..., None], (0, 0), g) / (cv2.GaussianBlur(z, (0, 0), g)[..., None] + 1e-3) for g in (1.5, 3, 6, 11, 18)]; choisi = np.full((H, W), len(niveaux) - 1)
        for i in range(len(niveaux) - 2, -1, -1): choisi[e(niveaux[i]) <= ref] = i
        w = [cv2.GaussianBlur((choisi == i).astype(np.float32), (0, 0), 9)[..., None] for i in range(len(niveaux))]; x = sum(a * b for a, b in zip(w, niveaux)) / sum(w); o[m] = x[m]; flou = np.maximum(flou, (sum(w[3:]) / sum(w))[..., 0] * z)
    return np.clip(o, 0, 255).astype(np.uint8), flou


def cle(p, f, d, photo, G, ailleurs=0):
    """la photo, recalée sur l'image de Blender ; la table ; l'image de Blender passée par la table"""
    b = M.etalonner(M.lire(d, p, f)); P = cv2.imread(photo)[..., ::-1]; P = cv2.resize(P, (W, H), interpolation=cv2.INTER_LANCZOS4 if P.shape[1] <= W else cv2.INTER_AREA).copy(); a = np.float32([[1, 0, 0], [0, 1, 0]])
    try: _, a = cv2.findTransformECC(gris(b), gris(P), a, cv2.MOTION_AFFINE, (3, 60, 1e-5), None, 5)
    except cv2.error: print("recalage impossible", p, f)
    P = cv2.warpAffine(P, a, (W, H), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT); c = G.classe(f); P, flou = nettete(P, b, c); apprend = lambda P: compter(b, P, c) * (np.arange(6) > ((p, f) in SANS_FOND) - 1)[:, None, None, None, None]; T = tables(apprend(P) + ailleurs); m = (c > 0).astype(np.uint8); z = cv2.distanceTransform(m, cv2.DIST_L2, 5) + cv2.distanceTransform(1 - m, cv2.DIST_L2, 5)
    for _ in range(2):                                                      # puis finement, le long des silhouettes seulement : les contours de la photo (jean, chaussures) reviennent sur ceux de Blender
        F = D.calc(gris(np.clip(passer(b, T, c), 0, 255).astype(np.uint8)), gris(P), None); F = cv2.GaussianBlur(F, (0, 0), 3); F *= np.minimum(1, 10 / (np.linalg.norm(F, axis=2, keepdims=True) + 1e-3)) * np.exp(-(z / 11) ** 2)[..., None]; P = pris(P, F, cv2.INTER_CUBIC); T = tables(apprend(P) + ailleurs)
    print(f"clé {p}_{f} : recalage {a[0, 2]:+.1f} {a[1, 2]:+.1f} px")
    if not np.ndim(ailleurs): os.makedirs(os.path.dirname(photo) + "/comptes", exist_ok=True); np.save(os.path.dirname(photo) + f"/comptes/{p}_{f}.npy", apprend(P))
    P = P.astype(np.float32); S = passer(b, T, c)
    x = seuil(np.abs(cv2.GaussianBlur(P - S, (0, 0), 5)).mean(2), 26, 40) * (c == 0); x = cv2.GaussianBlur(cv2.dilate(x.astype(np.float32), np.ones((9, 9))), (0, 0), 3)
    ab = lambda z: cv2.cvtColor(np.clip(z, 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB)[..., 1:].astype(np.float32); y = seuil(np.linalg.norm(cv2.GaussianBlur(ab(P) - ab(S), (0, 0), 1.5), axis=2), 14, 24) * np.isin(c, (2, 5)); y = cv2.GaussianBlur(cv2.dilate(y.astype(np.float32), np.ones((3, 3))), (0, 0), 1); x = np.where(np.isin(c, (2, 5)), y, x)
    m = G.corps(f); y = seuil(np.abs(cv2.GaussianBlur(P - S, (0, 0), 1.2)).mean(2), 26, 45) * m; x = np.where(m, cv2.GaussianBlur(cv2.dilate(y.astype(np.float32), np.ones((5, 5))), (0, 0), 1), np.where(c == 1, 0, x)).astype(np.float32)          # sur les jambes et le matériel : la photo y montre un bout de terre ou de feuillage
    return dict(f=f, b=b, G=G, flou=flou, T=T, P=P, S=S, inv=x)          # inv : ce qui n'est pas à sa place dans la photo (une feuille morte ajoutée par l'IA, un bout de terre sur la semelle) ne sert pas


def cles(p, d, photos, geo):
    """les images clés d'un plan ; leurs tables apprennent aussi, un peu, des autres plans : la forêt sombre ou la peau n'y sont pas toujours"""
    L = sorted((int(re.search(r"_(\d+)\.", x).group(1)), x) for x in glob.glob(f"{photos}/e{p}_*.png")); G = Geometrie(f"{geo}/p{p}.npz") if L else None; tout = {os.path.basename(x)[:-4]: np.load(x) for x in glob.glob(f"{photos}/comptes/*.npy")}
    return [cle(p, f, d, x, G, 0.03 * sum((v for k, v in tout.items() if k != f"{p}_{f}"), np.zeros((6, 4, 24, 24, 24), np.float32))) for f, x in L]


def terre(o, c):
    """La latérite est orangée, jamais mauve : dans le décor, un rouge ne garde pas plus de bleu que de vert."""
    r, g, b = (o[..., i].astype(np.float32) for i in range(3)); w = seuil(r - g, 8, 22) * (c == 0); o = o.copy(); g = g + w * np.maximum(0, 0.42 * r - g); o[..., 1] = g; o[..., 2] = b - w * np.maximum(0, b - 0.84 * g); return o


MODELE = dict(jean=(107, 134.5, 87), chaussures=(87, 130, 129), chemise=(215, 131, 118), verdure=(155, 107, 168))          # moyennes (Lab d'OpenCV) relevées sur ses photos, marque/personnages/homme-casquette


def fidele(p, sortie, geo):
    """Dernière étape : les couleurs du plan rejoignent celles de ses photos (bleu franc du jean, chaussures anthracite, chemise à peine lavande, verdure claire). Même réglage pour toutes les images du plan : rien ne clignote."""
    G = Geometrie(f"{geo}/p{p}.npz"); n = M.N[p - 1]; os.makedirs(f"{sortie}/final", exist_ok=True); lab = lambda x: cv2.cvtColor(x, cv2.COLOR_RGB2LAB).astype(np.float32); som = {k: np.zeros(4) for k in MODELE}
    def lire(f):
        c = G.classe(f); o = terre(cv2.imread(f"{sortie}/p{p}_{f:04d}.png")[..., ::-1].astype(np.float32), c).astype(np.uint8); l = lab(o); pied = G.P[np.maximum(G.image(f)[..., 0].astype(int) - 1, 0)] == 1
        z = dict(jean=(c == 5) & ~pied, chaussures=(c == 5) & pied, chemise=(c == 1) * seuil(l[..., 0], 120, 165) * (1 - seuil(np.abs(l[..., 1:] - np.float32([131, 118])).max(2), 14, 24)), verdure=(c == 0) * seuil(l[..., 2] - l[..., 1], 10, 35)); return l, z
    for f in np.linspace(0, n - 1, 9).astype(int):
        l, z = lire(f)
        for k, m in z.items():
            if k in ("jean", "chaussures") and hors_net(p, f): continue          # flou, il est encore aux couleurs de Blender, déjà réglées
            som[k] += [m.sum(), *(l * m[..., None]).sum((0, 1))]
    r = {}
    for k, x in som.items():
        if x[0] < 9 * 600: continue
        mu, t = x[1:] / x[0], np.array(MODELE[k]); d = (t - mu)[1:] * dict(verdure=0, jean=0.65).get(k, 0.9); g = {"jean": np.clip(1 + 0.7 * (t[0] / mu[0] - 1), 0.85, 1.45), "chaussures": np.clip(1 + 0.8 * (t[0] / mu[0] - 1), 0.6, 1.25)}.get(k, 1.0); r[k] = g, d, np.clip(1 + 0.5 * (np.log(t[0] / 255) / np.log(mu[0] / 255) - 1), 0.78, 1.0) if k == "verdure" else 1.0
        print(f"plan {p}, {k} : {np.round(mu).astype(int).tolist()} -> lumière x{g:.2f}, teinte {np.round(d, 1).tolist()}, gamma {r[k][2]:.2f}", flush=True)
    for f in range(n):
        l, z = lire(f)
        for k, (g, d, y) in r.items():
            w = cv2.GaussianBlur(z[k].astype(np.float32), (0, 0), 1 + 5 * hors_net(p, f))[..., None] * (1 - hors_net(p, f) if k in ("jean", "chaussures") else 1); x = l.copy(); x[..., 0] = np.clip(255 * (l[..., 0] / 255) ** y * g, 0, 255); x[..., 1:] += np.float32(d) * (np.dstack([seuil(130 - l[..., 2], 2, 16), np.ones((H, W))]) if k == "jean" else 1); l = l * (1 - w) + x * w
        cv2.imwrite(f"{sortie}/final/p{p}_{f:04d}.png", cv2.cvtColor(np.clip(l + 0.5, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR))


def plan(p, d, photos, geo, sortie, images=None):
    n = M.N[p - 1]; K = cles(p, d, photos, geo); assert K, f"aucune image clé pour le plan {p}"
    G = K[0]["G"]
    autres = [k for a in sorted({int(re.search(r"e(\d)_", x).group(1)) for x in glob.glob(f"{photos}/e*_*.png")} - {p}, key=lambda a: abs(a - p)) for k in cles(a, d, photos, geo) if np.isin(k["G"].classe(k["f"]), (1, 5)).mean() > 0.08][:5]          # le même homme, vu dans les autres plans
    os.makedirs(sortie, exist_ok=True); im = {}; B = lambda f: im[f] if f in im else im.setdefault(f, M.etalonner(M.lire(d, p, f))); F = {}
    for i, k in enumerate(K):                                                 # flux de proche en proche depuis la clé, puis affiné directement contre elle
        for sens in (1, -1):
            Q = np.zeros((H, W, 2), np.float32); f = k["f"] + sens
            while 0 <= f < n:
                if (sens > 0 and i + 1 < len(K) and f > K[i + 1]["f"]) or (sens < 0 and i and f < K[i - 1]["f"]): break
                sain = lambda x: np.clip(np.nan_to_num(x), -2500, 2500); e = sain(D.calc(gris(B(f)), gris(B(f - sens)), None)); Q = sain(D.calc(gris(B(f)), gris(k["b"]), sain(e + pris(Q, e)))); F[i, f] = Q.astype(np.float16); f += sens
    for f in range(n) if images is None else images:
        b = B(f); hn = hors_net(p, f); som, tot, base, vu = 0, 1e-6, 0, 0; voisins = [i for i in range(len(K)) if K[i]["f"] == f or (i, f) in F]
        if len(voisins) == 2: a, c = (K[i]["f"] for i in voisins); u = M.doux((f - a) / (c - a) * 1.6 - 0.3); poids = (1 - u, u)
        else: poids = (1.0,)
        for i, w in zip(voisins, poids):
            k = K[i]; q = np.zeros((H, W, 2), np.float32) if k["f"] == f else F[i, f].astype(np.float32); v = np.ones((H, W), np.float32); s = m = np.zeros((H, W), bool)
            if k["f"] != f:
                z = (G.classe(f) == 0).astype(np.float32); x = np.dstack([cv2.GaussianBlur(q[..., a] * z, (0, 0), 16) / (cv2.GaussianBlur(z, (0, 0), 16) + 1e-3) for a in (0, 1)]); q = q + (x - q) * pris(k["flou"], q)[..., None]          # fond flou : le flux y est mesuré de travers, on le lisse
                E, m, r = G.suivre(f, k["f"]); z, l = cv2.distanceTransformWithLabels((~m).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); t = np.zeros(l.max() + 1, np.float32); t[l[m]] = np.float32([0, 1.5, 1.5, 2, 0, 1.5])[G.classe(f)[m]]
                s = z <= t[l]; c = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2) + 1e-6; dehors = lambda x: cv2.GaussianBlur(x * m, (0, 0), 2) / c          # l'objet emmène un mince liseré : son bord adouci dans la photo
                q = np.dstack([np.where(m, E[..., a], np.where(s, dehors(E[..., a]), q[..., a])) for a in (0, 1)]).astype(np.float32); v = np.where(m, r, np.where(s, dehors(r), v))
                o = cv2.dilate((G.image(k["f"])[..., 0] > 0).astype(np.uint8), np.ones((17, 17))); x = pris(o.astype(np.float32), q, bord=cv2.BORDER_CONSTANT); v = np.where(s, v, v * (x < 0.5))
                x, y = X + q[..., 0], Y + q[..., 1]; v = v * np.clip(np.minimum(np.minimum(x, W - 1 - x), np.minimum(y, H - 1 - y)) / 70, 0, 1) * np.where(s, 1, seuil(cv2.blur(echelle(q), (31, 31)), 0.12, 0.35)); e = np.abs(cv2.GaussianBlur(b.astype(np.float32) - pris(k["b"], q).astype(np.float32), (0, 0), 1.5)).mean(2); v = (v * (1 - np.where(s, seuil(e, *MASQUES.get(p, (90, 150))), seuil(e, 14, 40)))).astype(np.float32); v = v * (1 - np.where(s, 0, seuil(cv2.blur(np.linalg.norm(q - cv2.blur(q, (15, 15)), axis=2), (9, 9)), 0.8, 2.0) * seuil(np.linalg.norm(q, axis=2), 40, 120))).astype(np.float32)          # très loin de l'image clé, un flux chahuté dessine des traces
                fond = lambda x: cv2.GaussianBlur(cv2.erode(x, np.ones((3, 3))), (0, 0), 1.0)          # lumière changée : normal sur un membre qui bouge ; ailleurs, le flux s'est trompé
                v = np.where(s, fond(np.where(s, v, 1.0)), fond(np.where(s, 1.0, v))).astype(np.float32)          # l'homme et le décor se fondent chacun de leur côté : pas de liseré mêlé
            v = v * (1 - np.where(np.isin(G.classe(f), (0, 2, 5)) | G.corps(f), pris(k["inv"], q), 0)).astype(np.float32)
            if (p, k["f"]) in SANS_FOND: v = v * cv2.GaussianBlur(cv2.erode((G.classe(f) > 0).astype(np.float32), np.ones((7, 7))), (0, 0), 1)
            v = v * (1 - cv2.GaussianBlur((G.classe(f) == 4).astype(np.float32), (0, 0), 0.7))          # la photo rend les inscriptions illisibles : celles de Blender restent
            S, Z, P = passer(b, k["T"], G.classe(f), 5 * hn), pris(k["S"], q), pris(k["P"], q, cv2.INTER_CUBIC); base = base + w * S; z = (v * m).astype(np.float32); L = lambda x: cv2.GaussianBlur(x.mean(2) * z, (0, 0), 9) + 0.5          # large et borné : la lumière change, sans faire briller le tissu
            o = np.where(s[..., None], P * np.clip(L(S) / L(Z), 0.75, 1.3)[..., None], P + S - Z); j = np.maximum(np.abs(np.diff(q, axis=0, append=q[-1:])).max(2), np.abs(np.diff(q, axis=1, append=q[:, -1:])).max(2)) > 1.0; j = cv2.GaussianBlur(cv2.dilate((j & (s | m)).astype(np.float32), np.ones((3, 3))), (0, 0), 0.7)[..., None]
            o = o * (1 - j) + cv2.GaussianBlur(o.astype(np.float32), (0, 0), 0.8) * j; v = v * np.where(G.classe(f) == 0, min(1, w / 0.1), 1).astype(np.float32); v = v * (1 - hn * cv2.GaussianBlur(cv2.dilate(np.isin(G.classe(f), (1, 2, 5)).astype(np.float32), np.ones((21, 21))), (0, 0), 5)) if hn else v; vu = np.maximum(vu, v); w = max(w, 0.02) * v; som = som + w[..., None] * o; tot = tot + w          # j : bords entre deux membres, sans crénelage
            if f % 12 == 0: print(f"p{p} {f} clé {k['f']} : {v.mean():.2f} suivi", flush=True)
        c = seuil(vu, 0, 0.6)[..., None]; x = som / tot[..., None] - base
        for m in (G.classe(f) == 0, G.classe(f) > 0): z = (c[..., 0] * m).astype(np.float32); g = cv2.GaussianBlur(z, (0, 0), 30)[..., None]; base = np.where(m[..., None], base + np.clip(cv2.GaussianBlur(x * z[..., None], (0, 0), 30) / (g + 0.02), -25, 25), base)          # la table rejoint le ton de ses voisins
        o = som / tot[..., None] * c + base * (1 - c); manque = (1 - c[..., 0]) * np.isin(G.classe(f), (1, 5)) * (1 - hn)
        for k in autres:                                                      # ce que les images clés du plan ne montrent pas de lui (une manche, une semelle) vient d'un autre plan
            if manque.mean() < 0.0005: break
            E, m, v = G.suivre(f, k["f"], k["G"]); v = v * (echelle(E) > 0.3)
            z, P = v * np.isin(G.classe(f), (1, 5)), pris(k["P"], E, cv2.INTER_CUBIC); e = np.abs(cv2.GaussianBlur(b.astype(np.float32) - pris(k["b"], E).astype(np.float32), (0, 0), 1.5)).mean(2); z = (z * (1 - seuil(e, *MASQUES.get(p, (90, 150))))).astype(np.float32); L = lambda x: cv2.GaussianBlur(x.mean(2) * z, (0, 0), 9) + 0.5
            v = cv2.GaussianBlur(cv2.erode(z, np.ones((3, 3))), (0, 0), 1.0); a = (manque * v)[..., None]; o = o * (1 - a) + P * np.clip(L(base) / L(pris(k["S"], E)), 0.75, 1.3)[..., None] * a; manque = manque * (1 - v)
        x = G.feuilles(f)
        if x is not None: x = (x * cv2.dilate((G.image(f)[..., 0] > 0).astype(np.float32), np.ones((5, 5))))[..., None]; o = o * (1 - x) + passer(b, K[voisins[0]]["T"][0]) * x          # les feuilles repassent devant lui
        cv2.imwrite(f"{sortie}/p{p}_{f:04d}.png", np.clip(o + 0.5, 0, 255).astype(np.uint8)[..., ::-1])


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("plans", type=int, nargs="*"); a.add_argument("--apprendre", action="store_true", help="d'abord, une fois pour toutes : les couleurs de chaque photo, pour tous les plans"); [a.add_argument("--" + x, required=True) for x in ("images", "photos", "geo", "sortie")]; a.add_argument("--choix"); a.add_argument("--fidele", action="store_true", help="seulement la dernière étape : les couleurs de ses photos (SORTIE/final)"); o = a.parse_args()
    if o.apprendre:
        for x in glob.glob(f"{o.photos}/e*_*.png"): p, f = map(int, re.search(r"e(\d)_(\d+)\.", x).groups()); cle(p, f, o.images, x, Geometrie(f"{o.geo}/p{p}.npz"))
    for p in o.plans:
        if not o.fidele: plan(p, o.images, o.photos, o.geo, o.sortie, [int(x) for x in o.choix.split(",")] if o.choix else None)
        if not o.choix: fidele(p, o.sortie, o.geo)
