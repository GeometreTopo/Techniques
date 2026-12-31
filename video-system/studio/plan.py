"""Une image et un mot donnent un plan de cinéma.
python3 studio/plan.py image.jpg orbite --duree 3 -o plan.mp4 [--force 1] [--centre 0.5 0.5] [--planche planche.jpg]
Les mouvements et leurs valeurs sont dans mouvements.json ; --force les amplifie ou les calme ; --centre est le sujet.

La photo est mise en relief (relief.py), puis regardée par une caméra qui se déplace : le près grandit plus vite que le loin.
Ce qui se découvre derrière un objet est rempli par le reflet du fond juste à côté : rien n'est inventé par un modèle."""
import argparse, json, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter, ImageOps

L, H, IPS = 1080, 1920, 30
FOND = 0.3                                    # part du mouvement que garde le plus lointain
MOUVEMENTS = json.loads(Path(__file__).with_name("mouvements.json").read_text())

NUANCEUR = """#version 330
uniform sampler2D photo, prof, doux, floue; uniform vec2 centre, taille, glisse, pan; uniform float avance, ech, pivot, tour;
in vec2 uv0; out vec3 coul; vec2 uv; bool pres_d_un_bord;
const float FOND = 0.3;
const int PAS = 96;
const float LISERE = 10.0;                    // pixels
float d(vec2 p) { return texture(prof, p).r; }
// couleur du fond en un point caché : moyenne du fond franc tout autour, le plus proche comptant le plus
vec3 autour(vec2 p, float zf, float e) {
  vec3 somme = vec3(0); float poids = 1e-6;
  for (int a = 0; a < 16; a++) for (int k = 0; k < 4; k++) {
    float an = 0.3927 * float(a) + 0.19 * float(k), ray = 12.0 + e * (0.7 + 0.7 * float(k));
    vec2 q = p + ray * vec2(cos(an), sin(an)) / taille; float z = d(q);
    if (z > zf + 0.08 || abs(texture(doux, q).r - z) > 0.03 || any(lessThan(q, vec2(0))) || any(greaterThan(q, vec2(1)))) continue;
    float w = 1.0 / (ray * ray); somme += w * texture(floue, q).rgb; poids += w;
  }
  return poids > 1e-5 ? somme / poids : texture(floue, p).rgb;
}
// où la photo est lue si la matière vue par ce pixel est à la profondeur z (1 = près)
vec2 lu(float z) {
  float w = mix(FOND, 1.0, z); vec2 q = (uv - centre) * taille * (1.0 - avance * w) / ech;
  return centre + pan + vec2(cos(tour) * q.x - sin(tour) * q.y, sin(tour) * q.x + cos(tour) * q.y) / taille + glisse * (w - pivot);
}
vec3 voir(vec2 ou) {
  uv = ou;
  float haut = 1.0, bas = 0.0;                // on avance du plus près au plus loin jusqu'à toucher la matière
  if (d(lu(1.0)) >= 1.0) bas = 1.0;
  else for (int i = 1; i <= PAS; i++) {
    float z = 1.0 - float(i) / PAS;
    if (d(lu(z)) >= z) { bas = z; break; }
    haut = z;
  }
  for (int i = 0; i < 8; i++) { float m = (haut + bas) * 0.5; if (d(lu(m)) >= m) bas = m; else haut = m; }
  vec2 touche = lu(bas); vec3 fondu = vec3(0); float part = 0.0;
  // face cachée : la profondeur saute au point touché ; on y met le fond voisin, en reflet de l'autre côté du bord
  vec2 px = 1.0 / taille;
  vec2 g = vec2(texture(doux, touche + vec2(4, 0) * px).r - texture(doux, touche - vec2(4, 0) * px).r,
                texture(doux, touche + vec2(0, 4) * px).r - texture(doux, touche - vec2(0, 4) * px).r);
  if (length(g) > 0.01) {
    g = normalize(g);                         // vers l'objet, en pixels
    vec2 bord = touche; float zf = 0.0; bool cache = false;
    float z0 = d(touche - g * 4.0 * px), z1 = d(touche + g * 4.0 * px);
    if (z1 - z0 > 0.06 && bas > z0 + 0.02 && bas < z1 - 0.01) { cache = true; zf = z0; }
    else {                                    // ou bien : du fond, mais dans le liseré où traîne la couleur de l'objet
      zf = d(touche);
      for (float q = 1.0; q <= LISERE; q += 1.0) if (d(touche + g * q * px) - zf > 0.06) { cache = true; bord = touche + g * q * px; break; }
    }
    if (cache) {
      vec2 fond = bord == touche ? lu(zf) : touche;
      bord -= g * LISERE * px;
      float e = max(dot((fond - bord) * taille, g), 0.0);
      vec2 pied = fond - e * g * px;          // le point du bord en face
      // le reflet doit tomber sur du fond franc : ni un autre objet, ni son liseré ; sinon, plus près, ou au moins mauvais point
      float mieux = 1e9;
      for (float k = 1.0; k > -0.1; k -= 0.2) {
        vec2 r = pied + (vec2(-g.y, g.x) * 0.7 - g) * k * e * px;   // de biais : un miroir exact se remarque
        float ecart = max(abs(d(r) - zf) - 0.08, 0.0) + max(abs(texture(doux, r).r - d(r)) - 0.03, 0.0);
        if (ecart < mieux) { mieux = ecart; touche = r; }
        if (ecart == 0.0) break;
      }
      // trou étroit : le reflet tel quel ; trou large : le grain du reflet sur la couleur du fond d'alentour
      part = smoothstep(6.0, 24.0, e);
      if (part > 0.0) {
        float ecart = (d(touche) - zf) / 0.04;
        fondu = autour(fond, zf, e) + (texture(photo, touche).rgb - texture(floue, touche).rgb) * exp(-ecart * ecart);
      }
    }
  }
  pres_d_un_bord = abs(texture(doux, lu(bas)).r - d(lu(bas))) > 0.015;
  return mix(texture(photo, touche).rgb, clamp(fondu, 0.0, 1.0), part);
}
void main() {
  coul = voir(uv0);
  if (pres_d_un_bord) {                       // trois regards de plus, dans le même pixel : pas d'escalier sur les contours
    vec2 p = 1.0 / taille;
    coul = (coul + voir(uv0 + vec2(0.38, 0.12) * p) + voir(uv0 + vec2(-0.12, 0.38) * p) + voir(uv0 + vec2(-0.3, -0.3) * p)) / 4.0;
  }
}"""


def cadrer(im):
    """La photo remplit 1080 × 1920, sans déformation. Trop petite, elle est d'abord agrandie sans être repeinte (nettete.py, une minute)."""
    im = ImageOps.exif_transpose(im).convert("RGB")
    if max(L / im.width, H / im.height) > 1.2:
        from nettete import agrandir
        im = agrandir(im, (L, H))
    return ImageOps.fit(im, (L, H), Image.LANCZOS)


def bords_francs(prof, r=9, marge=3):
    """Le modèle fond les bords sur quelques pixels : chaque point rejoint le côté le plus proche, puis l'objet déborde
    un peu, pour que la coupure tombe dans le fond et jamais dans l'objet."""
    p = Image.fromarray((prof * 255).round().astype(np.uint8))
    haut, bas = (np.asarray(p.filter(f(r)), np.float32) / 255 for f in (ImageFilter.MaxFilter, ImageFilter.MinFilter))
    net = np.where(haut - bas > 0.08, np.where(haut - prof < prof - bas, haut, bas), prof).astype(np.float32)
    net = np.asarray(Image.fromarray((net * 255).round().astype(np.uint8)).filter(ImageFilter.MedianFilter(7)), np.float32) / 255
    # le débord ne touche que les coupures : ailleurs la profondeur fine est gardée
    gros = np.asarray(Image.fromarray((net * 255).round().astype(np.uint8)).filter(ImageFilter.MaxFilter(marge)), np.float32) / 255
    return np.where(gros - net > 0.08, gros, net).astype(np.float32)


def courbe(nom, x):
    if nom == "brusque":                      # un temps d'arrêt, un saut, puis une dérive très lente
        y = min(max((x - 0.12) / 0.3, 0), 1)
        return 0.94 * (1 - (1 - y) ** 4) + 0.06 * x
    if nom == "pose":                         # vite, puis de plus en plus lentement
        return 1 - (1 - min(x / 0.85, 1)) ** 3
    return 0.75 * x + 0.25 * x * x * (3 - 2 * x)   # part tout de suite, sans à-coup


def trajet(mouvement, duree=3.0, force=1.0, centre=(0.5, 0.5), sujet=0.6):
    """Les réglages de la caméra, image par image. sujet : profondeur du sujet, de 0 (loin) à 1 (près)."""
    if mouvement not in MOUVEMENTS:
        raise SystemExit(f"Mouvement inconnu : {mouvement}. Au choix : {', '.join(MOUVEMENTS)}")
    m, n, c = MOUVEMENTS[mouvement], round(duree * IPS), np.array(centre, float)
    ws, plan = FOND + (1 - FOND) * sujet, []
    for i in range(n):
        x = courbe(m.get("courbe"), i / max(n - 1, 1)); t = i / IPS
        entre = lambda cle, defaut: np.array(m.get(cle, [defaut, defaut])[0], float) * (1 - x) + np.array(m.get(cle, [defaut, defaut])[1], float) * x
        r = dict(avance=force * float(entre("avance", 0)), ech=1 + (float(entre("zoom", 1)) - 1) * (force if "regard" not in m else 1), pivot=0.0, tour=0.0,
                 glisse=force * entre("glisse", (0, 0)), pan=np.zeros(2), centre=c)
        if "tourne" in m:
            r["glisse"], r["pivot"] = force * entre("tourne", (0, 0)), ws
        if "vertige" in m:                    # reculer en zoomant d'autant : le sujet ne change pas de taille
            r["avance"] = -force * float(entre("vertige", 0)); r["ech"] = 1 - r["avance"] * ws
        if "tremble" in m:
            f = force * m["tremble"]; o = lambda a, b, p: np.sin(2 * np.pi * a * t + p) + 0.3 * np.sin(2 * np.pi * b * t + 2.1 * p)
            r["pan"] = f * np.array([0.0035 * o(0.7, 1.9, 0.4), 0.0024 * o(0.9, 2.3, 1.7)])
            r["glisse"], r["tour"] = f * np.array([0.006 * o(0.5, 1.3, 2.6), 0.003 * o(0.6, 1.6, 0.9)]), f * 0.0025 * o(0.4, 1.1, 1.2)
        if "regard" in m:                     # l'arrivée : le sujet au plus près du milieu ; le départ : à l'opposé
            demi = 0.5 / r["ech"]; but = np.clip(c, demi, 1 - demi); sens = np.where(c > 0.5, -1.0, 1.0); sens[1] *= 0.6
            loin = np.clip(but + force * m["regard"] * sens, demi, 1 - demi); ecart = (loin - but) * (1 - x)
            r["centre"], r["pan"], r["glisse"], r["pivot"] = np.array([0.5, 0.5]), but + ecart - 0.5, 0.35 * ecart, ws
        plan.append(r)
    # marge : le plus petit agrandissement constant qui empêche de lire hors de la photo
    coins, Z = np.array([[0, 0], [1, 0], [0, 1], [1, 1]], float), np.linspace(FOND, 1, 5)
    def dehors(marge):
        for r in plan[::3] + plan[-1:]:
            for w in Z:
                q = (coins - r["centre"]) * (L, H) * (1 - r["avance"] * w) / (r["ech"] * marge); k, s = np.cos(r["tour"]), np.sin(r["tour"])
                p = r["centre"] + r["pan"] + np.stack([k * q[:, 0] - s * q[:, 1], s * q[:, 0] + k * q[:, 1]], 1) / (L, H) + r["glisse"] * (w - r["pivot"])
                if p.min() < -1e-6 or p.max() > 1 + 1e-6: return True
        return False
    marge = 1.0
    while dehors(marge) and marge < 2: marge += 0.004
    for r in plan: r["ech"] *= marge
    return plan


def images(photo, prof, mouvement="avancee", duree=3.0, force=1.0, centre=(0.5, 0.5), seulement=None):
    """Rend les images du plan, une par une (tableaux hauteur × largeur × 3)."""
    import moderngl
    x, y = (int(round(v * (t - 1))) for v, t in zip(centre, (L, H)))
    sujet = float(np.median(prof[max(0, y - 40):y + 41, max(0, x - 40):x + 41]))
    plan = trajet(mouvement, duree, force, centre, sujet)
    c = moderngl.create_context(standalone=True, backend="egl")
    prog = c.program(vertex_shader="""#version 330
in vec2 p; out vec2 uv0; void main() { uv0 = p * 0.5 + 0.5; gl_Position = vec4(p, 0, 1); }""", fragment_shader=NUANCEUR)
    t1 = c.texture((L, H), 3, np.asarray(photo).tobytes(), alignment=1)
    net = bords_francs(prof)
    flou = np.asarray(Image.fromarray((net * 255).round().astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)), np.float32) / 255
    t2, t3 = (c.texture((L, H), 1, x.astype(np.float32).tobytes(), dtype="f4") for x in (net, flou))
    t4 = c.texture((L, H), 3, photo.filter(ImageFilter.GaussianBlur(7)).tobytes(), alignment=1)
    for t in (t1, t2, t3, t4):
        t.repeat_x = t.repeat_y = False
        t.filter = (moderngl.LINEAR, moderngl.LINEAR)
    t1.use(0); t2.use(1); t3.use(2); t4.use(3)
    prog["photo"], prog["prof"], prog["doux"], prog["floue"], prog["taille"] = 0, 1, 2, 3, (L, H)
    carre = c.vertex_array(prog, c.buffer(np.float32([-1, -1, 1, -1, -1, 1, 1, 1]).tobytes()), "p")
    cible = c.framebuffer([c.texture((L, H), 3)]); cible.use()
    for i in range(len(plan)) if seulement is None else seulement:
        for cle, v in plan[i].items():
            prog[cle] = tuple(v) if isinstance(v, np.ndarray) else v
        carre.render(moderngl.TRIANGLE_STRIP)
        yield np.frombuffer(cible.read(components=3, alignment=1), np.uint8).reshape(H, L, 3)
    c.release()


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("image"); p.add_argument("mouvement", choices=MOUVEMENTS)
    p.add_argument("--duree", type=float, default=3.0); p.add_argument("--force", type=float, default=1.0)
    p.add_argument("--centre", type=float, nargs=2, default=(0.5, 0.5), help="point visé, de 0 à 1, depuis le coin haut gauche")
    p.add_argument("-o", "--sortie", required=True); p.add_argument("--planche")
    a = p.parse_args()
    from relief import relief
    photo = cadrer(Image.open(a.image))
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{L}x{H}", "-r", str(IPS), "-i", "-",
                           "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", a.sortie],
                          stdin=subprocess.PIPE)
    n, garde = round(a.duree * IPS), []
    for i, im in enumerate(images(photo, relief(photo), a.mouvement, a.duree, a.force, a.centre)):
        ff.stdin.write(im.tobytes())
        if i in (0, n // 2, n - 1): garde.append(im)
    ff.stdin.close()
    if ff.wait(): raise SystemExit("ffmpeg a échoué")
    if a.planche: Image.fromarray(np.hstack(garde)).save(a.planche, quality=90)
    print(f"{a.sortie} : {n} images")


if __name__ == "__main__":
    main()
