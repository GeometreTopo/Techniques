"""Une image et un mot donnent un plan de cinéma.
python3 studio/plan.py image.jpg avancee --duree 3 -o plan.mp4 [--force 0.15] [--centre 0.5 0.5] [--planche planche.jpg]

La photo est mise en relief (relief.py), puis regardée par une caméra qui se déplace : le près grandit plus vite que le loin.
Ce qui se découvre derrière un objet est rempli par le reflet du fond juste à côté : rien n'est inventé par un modèle."""
import argparse, subprocess
import numpy as np
from PIL import Image, ImageFilter, ImageOps

L, H, IPS = 1080, 1920, 30
MOUVEMENTS = ("avancee",)

NUANCEUR = """#version 330
uniform sampler2D photo, prof, doux; uniform vec2 centre, taille; uniform float avance;
in vec2 uv0; out vec3 coul; vec2 uv; bool pres_d_un_bord;
const float FOND = 0.3;                       // part du mouvement que garde le plus lointain
const int PAS = 96;
const float LISERE = 10.0;                    // pixels
float d(vec2 p) { return texture(prof, p).r; }
// où la photo est lue si la matière vue par ce pixel est à la profondeur z (1 = près)
vec2 lu(float z) { return centre + (uv - centre) * (1.0 - avance * mix(FOND, 1.0, z)); }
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
  vec2 touche = lu(bas);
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
        vec2 r = pied - k * e * g * px;
        float ecart = max(abs(d(r) - zf) - 0.08, 0.0) + max(abs(texture(doux, r).r - d(r)) - 0.03, 0.0);
        if (ecart < mieux) { mieux = ecart; touche = r; }
        if (ecart == 0.0) break;
      }
    }
  }
  pres_d_un_bord = abs(texture(doux, lu(bas)).r - d(lu(bas))) > 0.015;
  return texture(photo, touche).rgb;
}
void main() {
  coul = voir(uv0);
  if (pres_d_un_bord) {                       // trois regards de plus, dans le même pixel : pas d'escalier sur les contours
    vec2 p = 1.0 / taille;
    coul = (coul + voir(uv0 + vec2(0.38, 0.12) * p) + voir(uv0 + vec2(-0.12, 0.38) * p) + voir(uv0 + vec2(-0.3, -0.3) * p)) / 4.0;
  }
}"""


def cadrer(im):
    """La photo remplit 1080 × 1920, sans déformation."""
    return ImageOps.fit(ImageOps.exif_transpose(im).convert("RGB"), (L, H), Image.LANCZOS)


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


def images(photo, prof, mouvement="avancee", duree=3.0, force=0.15, centre=(0.5, 0.5), seulement=None):
    """Rend les images du plan, une par une (tableaux hauteur × largeur × 3)."""
    import moderngl
    if mouvement not in MOUVEMENTS:
        raise SystemExit(f"Mouvement inconnu : {mouvement}. Au choix : {', '.join(MOUVEMENTS)}")
    c = moderngl.create_context(standalone=True, backend="egl")
    prog = c.program(vertex_shader="""#version 330
in vec2 p; out vec2 uv0; void main() { uv0 = p * 0.5 + 0.5; gl_Position = vec4(p, 0, 1); }""", fragment_shader=NUANCEUR)
    t1 = c.texture((L, H), 3, np.asarray(photo).tobytes(), alignment=1)
    net = bords_francs(prof)
    flou = np.asarray(Image.fromarray((net * 255).round().astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)), np.float32) / 255
    t2, t3 = (c.texture((L, H), 1, x.astype(np.float32).tobytes(), dtype="f4") for x in (net, flou))
    for t in (t1, t2, t3):
        t.repeat_x = t.repeat_y = False
        t.filter = (moderngl.LINEAR, moderngl.LINEAR)
    t1.use(0); t2.use(1); t3.use(2)
    prog["photo"], prog["prof"], prog["doux"], prog["centre"], prog["taille"] = 0, 1, 2, tuple(centre), (L, H)
    carre = c.vertex_array(prog, c.buffer(np.float32([-1, -1, 1, -1, -1, 1, 1, 1]).tobytes()), "p")
    cible = c.framebuffer([c.texture((L, H), 3)]); cible.use()
    n = round(duree * IPS)
    for i in range(n) if seulement is None else seulement:
        x = i / max(n - 1, 1)
        prog["avance"] = force * (0.75 * x + 0.25 * x * x * (3 - 2 * x))   # part tout de suite, sans à-coup
        carre.render(moderngl.TRIANGLE_STRIP)
        yield np.frombuffer(cible.read(components=3, alignment=1), np.uint8).reshape(H, L, 3)
    c.release()


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("image"); p.add_argument("mouvement", choices=MOUVEMENTS)
    p.add_argument("--duree", type=float, default=3.0); p.add_argument("--force", type=float, default=0.15)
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
