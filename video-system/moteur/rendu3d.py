"""Rendu 3D de la vue drone (OpenGL hors écran : moderngl + EGL, llvmpipe sur CPU).

Lumière de plein soleil : soleil directionnel avec ombres portées (carte d'ombre, filtrage PCF), ciel bleu en lumière
d'ambiance, brume de distance, tonalité filmique. Le terrain est une grille dont la hauteur passe du terrain naturel
au terrain terrassé (k_terr) ; talus de remblai en couches compactées, déblai en strates ; courbes de niveau et
balayage du relevé dans le shader. Les objets (maisons, engins, piquets, bâtiment) sont des maillages low-poly
(moteur/maillage.py). La caméra est un drone : cible, cap, distance, altitude, zoom."""
import math
import numpy as np
import moderngl

VFOV = 58.0          # champ vertical du drone au zoom 1 (degrés)


# ------------------------------------------------------------------ matrices
def perspective(vfov, aspect, near, far, sx=0.0, sy=0.0):
    f = 1 / math.tan(math.radians(vfov) / 2)
    M = np.zeros((4, 4), np.float64)
    M[0, 0] = f / aspect; M[1, 1] = f; M[0, 2] = -sx; M[1, 2] = -sy
    M[2, 2] = (far + near) / (near - far); M[2, 3] = 2 * far * near / (near - far); M[3, 2] = -1
    return M


def regarde(eye, cible, haut=(0, 0, 1)):
    eye, cible = np.asarray(eye, np.float64), np.asarray(cible, np.float64)
    f = cible - eye; f /= np.linalg.norm(f)
    s = np.cross(f, haut); s /= np.linalg.norm(s); u = np.cross(s, f)
    M = np.eye(4); M[0, :3] = s; M[1, :3] = u; M[2, :3] = -f
    M[:3, 3] = -M[:3, :3] @ eye
    return M


def ortho(l, r, b, t, n, f):
    M = np.eye(4)
    M[0, 0] = 2 / (r - l); M[1, 1] = 2 / (t - b); M[2, 2] = -2 / (f - n)
    M[0, 3] = -(r + l) / (r - l); M[1, 3] = -(t + b) / (t - b); M[2, 3] = -(f + n) / (f - n)
    return M


class CameraDrone:
    """Drone qui regarde une cible. cap : direction cible -> drone (degrés, 0 = +x, 90 = +y) ; distance horizontale
    (m) ; altitude absolue du drone (m) ; zoom (1 = champ vertical 58°) ; ecran : décalage de la cible à l'écran,
    même convention que la ville (la cible apparaît en (540 − dx, 806 − dy))."""

    def __init__(self, cible, cap, distance, altitude, zoom=1.0, ecran=(0.0, 0.0), W=1080, H=1920, ref=0.0):
        self.cible = np.asarray(cible, np.float64); self.cap = cap; self.distance = distance
        self.zoom = zoom; self.W, self.H = W, H; self.ref = ref
        a = math.radians(cap)
        self.pos = np.array([self.cible[0] + distance * math.cos(a), self.cible[1] + distance * math.sin(a), altitude])
        self.vfov = 2 * math.degrees(math.atan(math.tan(math.radians(VFOV) / 2) / max(zoom, 0.05)))
        Xs, Ys = W / 2 - ecran[0], H * 0.42 - ecran[1]
        self.V = regarde(self.pos, self.cible)
        self.P = perspective(self.vfov, W / H, 0.4, 3000.0, 2 * Xs / W - 1, 1 - 2 * Ys / H)
        self.VP = self.P @ self.V

    @property
    def hauteur(self): return float(self.pos[2] - self.ref)

    def p(self, x, y, z=0.0):
        """Point du monde -> pixel (1080 × 1920), None derrière la caméra."""
        q = self.VP @ np.array([x, y, z, 1.0])
        if q[3] <= 0.05: return None
        return (float((q[0] / q[3] + 1) / 2 * self.W), float((1 - q[1] / q[3]) / 2 * self.H))

    def ps(self, pts):
        P = np.c_[np.asarray(pts, np.float64), np.ones(len(pts))] @ self.VP.T
        ok = P[:, 3] > 0.05; w = np.where(ok, P[:, 3], 1.0)
        return np.stack([(P[:, 0] / w + 1) / 2 * self.W, (1 - P[:, 1] / w) / 2 * self.H], 1), ok


# ------------------------------------------------------------------ shaders
COMMUN = """
uniform vec3 cam_pos;
uniform vec3 sun_dir;
uniform vec3 sun_col;
uniform vec3 sky_up;
uniform vec3 sky_down;
uniform vec3 haze_col;
uniform float haze_k;
uniform float haze_d0;
uniform float expo;
uniform sampler2DShadow ombre;
uniform float ombre_texel;

float ombrage(vec4 lp, float ndl) {
    vec3 p = lp.xyz / lp.w * 0.5 + 0.5;
    if (p.x <= 0.001 || p.x >= 0.999 || p.y <= 0.001 || p.y >= 0.999 || p.z >= 1.0) return 1.0;
    float b = 0.00035 + 0.0011 * (1.0 - ndl);
    float s = 0.0;
    for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++)
        s += texture(ombre, vec3(p.xy + vec2(i, j) * ombre_texel * 1.25, p.z - b));
    return s / 9.0;
}

vec3 eclaire(vec3 alb, vec3 n, vec3 pos, vec4 lp, float spec, float brill, float enveloppe) {
    vec3 V = normalize(cam_pos - pos);
    if (dot(n, V) < 0.0) n = -n;
    float ndl = dot(n, sun_dir);
    float diff = max((ndl + enveloppe) / (1.0 + enveloppe), 0.0);
    float sh = ombrage(lp, max(ndl, 0.0));
    vec3 amb = mix(sky_down, sky_up, n.z * 0.5 + 0.5);
    vec3 c = alb * (amb + sun_col * diff * sh);
    if (spec > 0.0) {
        vec3 Hh = normalize(sun_dir + V);
        c += sun_col * spec * pow(max(dot(n, Hh), 0.0), brill) * sh;
    }
    return c;
}

vec3 brume(vec3 c, vec3 pos) {
    float d = length(pos - cam_pos);
    float f = 1.0 - exp(-haze_k * max(d - haze_d0, 0.0));
    return mix(c, haze_col, clamp(f, 0.0, 0.9));
}

vec3 tonalite(vec3 x) {
    x *= expo;
    float L = dot(x, vec3(0.2126, 0.7152, 0.0722));
    float Lt = L <= 0.78 ? L : 0.78 + 0.22 * (1.0 - exp(-(L - 0.78) / 0.22));
    vec3 c = x * (Lt / max(L, 1e-5));
    float m = max(max(c.r, c.g), c.b);
    if (m > 1.0) c = mix(c / m, vec3(1.0), clamp((m - 1.0) * 0.6, 0.0, 1.0));
    float l2 = dot(c, vec3(0.2126, 0.7152, 0.0722));
    c = clamp(mix(vec3(l2), c, 1.10), 0.0, 1.0);
    return pow(c, vec3(1.0 / 2.2));
}
"""

VS_OBJ = """
#version 330
uniform mat4 vp;
uniform mat4 lvp;
in vec3 in_pos; in vec3 in_nrm; in vec3 in_col; in float in_mat;
out vec3 v_pos; out vec3 v_nrm; out vec3 v_col; flat out float v_mat; out vec4 v_lp;
void main() {
    v_pos = in_pos; v_nrm = in_nrm; v_col = in_col; v_mat = in_mat;
    v_lp = lvp * vec4(in_pos, 1.0);
    gl_Position = vp * vec4(in_pos, 1.0);
}
"""

FS_OBJ = """
#version 330
""" + COMMUN + """
uniform float holo_a;
in vec3 v_pos; in vec3 v_nrm; in vec3 v_col; flat in float v_mat; in vec4 v_lp;
out vec4 frag;
void main() {
    vec3 n = normalize(v_nrm);
    vec3 c;
    if (v_mat > 0.5 && v_mat < 1.5) {                              // émissif (lasers, cordeaux lumineux)
        c = v_col * 1.15 / expo;
    } else if (v_mat > 1.5 && v_mat < 2.5) {                       // vitre : reflet du ciel
        vec3 V = normalize(cam_pos - v_pos); if (dot(n, V) < 0.0) n = -n;
        float fr = pow(1.0 - max(dot(n, V), 0.0), 3.0);
        c = eclaire(v_col, n, v_pos, v_lp, 1.2, 90.0, 0.0) + mix(sky_down, sky_up, 0.7) * (0.18 + 0.55 * fr);
    } else if (v_mat > 2.5 && v_mat < 3.5) {                       // feuillage : lumière enveloppante
        c = eclaire(v_col, n, v_pos, v_lp, 0.0, 1.0, 0.45);
    } else if (v_mat > 3.5 && v_mat < 4.5) {                       // tôle, métal peint : reflet du soleil
        c = eclaire(v_col, n, v_pos, v_lp, 0.30, 28.0, 0.0);
    } else {
        c = eclaire(v_col, n, v_pos, v_lp, 0.03, 12.0, 0.0);
    }
    frag = vec4(tonalite(brume(c, v_pos)), 1.0);
}
"""

FS_HOLO = """
#version 330
""" + COMMUN + """
uniform float holo_a;
in vec3 v_pos; in vec3 v_nrm; in vec3 v_col; flat in float v_mat; in vec4 v_lp;
out vec4 frag;
void main() {
    vec3 n = normalize(v_nrm); vec3 V = normalize(cam_pos - v_pos); if (dot(n, V) < 0.0) n = -n;
    float fr = pow(1.0 - max(dot(n, V), 0.0), 2.0);
    float a = (v_mat > 0.5 && v_mat < 1.5) ? 0.95 : (0.16 + 0.42 * fr);
    vec3 c = (v_mat > 0.5 && v_mat < 1.5) ? v_col : v_col * (0.8 + 0.6 * fr);
    frag = vec4(pow(clamp(c, 0.0, 1.0), vec3(1.0 / 2.2)), a * holo_a);
}
"""

VS_TER = """
#version 330
uniform mat4 vp;
uniform mat4 lvp;
uniform float k_terr;
in vec2 in_xy; in float in_hn; in float in_hf; in vec3 in_nn; in vec3 in_nf;
out vec3 v_pos; out vec3 v_nrm; out float v_hn; out float v_hf; out vec4 v_lp;
void main() {
    float h = mix(in_hn, in_hf, k_terr);
    vec3 p = vec3(in_xy, h);
    v_pos = p; v_nrm = normalize(mix(in_nn, in_nf, k_terr)); v_hn = in_hn; v_hf = in_hf;
    v_lp = lvp * vec4(p, 1.0);
    gl_Position = vp * vec4(p, 1.0);
}
"""

FS_TER = """
#version 330
""" + COMMUN + """
uniform sampler2D tex_env;  uniform vec4 env_rect;
uniform sampler2D tex_pres; uniform vec4 pres_rect;
uniform sampler2D tex_site; uniform vec4 site_rect;
uniform sampler2D tex_ar;   uniform float ar_a;
uniform float k_terr;
uniform vec4 zone;
uniform float courbes_a;
uniform float scan_y;
uniform float scan_a;
uniform float travaux_a;
in vec3 v_pos; in vec3 v_nrm; in float v_hn; in float v_hf; in vec4 v_lp;
out vec4 frag;

float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float vbruit(vec2 p) {
    vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
vec3 srgb(vec3 c) { return pow(c, vec3(2.2)); }

void main() {
    vec3 n = normalize(v_nrm);
    vec2 p = v_pos.xy;
    vec3 alb;
    vec2 ue = (p - env_rect.xy) / env_rect.zw;
    float nz = vbruit(p * 0.07) * 0.55 + vbruit(p * 0.29) * 0.3 + vbruit(p * 1.3) * 0.15;
    vec3 loin = mix(srgb(vec3(0.36, 0.55, 0.20)), srgb(vec3(0.55, 0.62, 0.28)), nz);
    if (ue.x > 0.0 && ue.x < 1.0 && ue.y > 0.0 && ue.y < 1.0) {
        vec2 b = min(ue, 1.0 - ue);
        alb = mix(loin, texture(tex_env, ue).rgb, smoothstep(0.0, 0.04, min(b.x, b.y)));
    } else alb = loin;
    vec2 up = (p - pres_rect.xy) / pres_rect.zw;
    if (up.x > 0.0 && up.x < 1.0 && up.y > 0.0 && up.y < 1.0) {
        vec2 b = min(up, 1.0 - up);
        alb = mix(alb, texture(tex_pres, up).rgb, smoothstep(0.0, 0.05, min(b.x, b.y)));
    }
    vec2 us = (p - site_rect.xy) / site_rect.zw;
    if (us.x > 0.0 && us.x < 1.0 && us.y > 0.0 && us.y < 1.0) {
        vec4 d = texture(tex_site, us);
        alb = mix(alb, d.rgb, d.a);
    }
    // grain du sol (latérite, herbe) : petites variations
    alb *= (0.90 + 0.20 * vbruit(p * 2.3)) * (0.94 + 0.12 * vbruit(p * 9.7));

    // talus : remblai en couches compactées, déblai en strates
    float dz = (v_hf - v_hn) * k_terr;
    float raide = smoothstep(0.08, 0.26, 1.0 - n.z);
    if (abs(dz) > 0.04 && raide > 0.0) {
        vec3 m;
        if (dz > 0.0) {
            float c = fract(v_pos.z / 0.32 + 0.37 * vbruit(p * 0.6));
            float ligne = smoothstep(0.0, 0.10, c) * (1.0 - smoothstep(0.80, 1.0, c));
            m = mix(srgb(vec3(0.60, 0.33, 0.18)), srgb(vec3(0.80, 0.50, 0.30)), ligne);
            m *= 0.92 + 0.16 * vbruit(vec2(p.x + p.y, v_pos.z) * 4.0);
        } else {
            float prof = v_hn - v_pos.z;
            m = prof < 0.30 ? srgb(vec3(0.40, 0.27, 0.16))
                            : mix(srgb(vec3(0.72, 0.31, 0.15)), srgb(vec3(0.84, 0.50, 0.28)),
                                  smoothstep(0.35, 0.75, vbruit(vec2(p.x * 0.4 + p.y * 0.4, v_pos.z * 2.5))));
        }
        alb = mix(alb, m, raide * smoothstep(0.04, 0.18, abs(dz)));
    }

    vec3 c = eclaire(alb, n, v_pos, v_lp, 0.0, 1.0, 0.0);

    // réalité augmentée : décalque émissif, courbes de niveau et balayage du relevé
    vec3 em = vec3(0.0);
    if (ar_a > 0.0 && us.x > 0.0 && us.x < 1.0 && us.y > 0.0 && us.y < 1.0) {
        vec4 a = texture(tex_ar, us);
        em += a.rgb * ar_a * 2.1 / expo * 0.45;
        c = mix(c, c * 0.55, a.a * ar_a * 0.35);
    }
    float mz = smoothstep(0.0, 2.0, min(min(p.x - zone.x, zone.z - p.x), min(p.y - zone.y, zone.w - p.y)));
    if (courbes_a > 0.0 && mz > 0.0) {
        float z = v_pos.z; float fw = max(fwidth(z), 0.004);
        float d1 = abs(fract(z / 0.5 + 0.5) - 0.5) * 0.5;
        float d5 = abs(fract(z / 2.5 + 0.5) - 0.5) * 2.5;
        float l = max(0.6 * (1.0 - smoothstep(0.5 * fw, 1.5 * fw, d1)), 1.0 - smoothstep(1.0 * fw, 2.4 * fw, d5));
        float vu = smoothstep(scan_y - 0.6, scan_y + 0.6, p.y);
        em += vec3(0.20, 0.80, 1.0) * l * vu * mz * courbes_a * 1.25 / expo * 0.5;
        c = mix(c, c * 0.6, l * vu * mz * courbes_a * 0.5);
    }
    if (scan_a > 0.0 && mz > 0.0) {
        float bd = (p.y - scan_y);
        float bande = exp(-bd * bd / 0.35) * 0.45 + exp(-bd * bd / 0.008) * 1.6;
        float traine = smoothstep(0.0, 6.0, bd) * (1.0 - smoothstep(6.0, 9.0, bd)) * 0.10;
        em += vec3(0.45, 0.92, 1.0) * (bande + traine) * scan_a * mz / expo * 0.5;
    }
    c += em;
    frag = vec4(tonalite(brume(c, v_pos)), 1.0);
}
"""

VS_OMBRE_OBJ = """
#version 330
uniform mat4 lvp;
in vec3 in_pos;
void main() { gl_Position = lvp * vec4(in_pos, 1.0); }
"""

VS_OMBRE_TER = """
#version 330
uniform mat4 lvp;
uniform float k_terr;
in vec2 in_xy; in float in_hn; in float in_hf;
void main() { gl_Position = lvp * vec4(in_xy, mix(in_hn, in_hf, k_terr), 1.0); }
"""

FS_VIDE = """
#version 330
void main() {}
"""

VS_CIEL = """
#version 330
in vec2 in_xy;
out vec2 v_ndc;
void main() { v_ndc = in_xy; gl_Position = vec4(in_xy, 0.9999, 1.0); }
"""

FS_CIEL = """
#version 330
""" + COMMUN + """
uniform mat4 inv_vp;
uniform vec3 ciel_haut;
uniform vec3 ciel_bas;
in vec2 v_ndc;
out vec4 frag;
void main() {
    vec4 q = inv_vp * vec4(v_ndc, 1.0, 1.0);
    vec3 d = normalize(q.xyz / q.w - cam_pos);
    float e = clamp(d.z, -0.2, 1.0);
    vec3 c = mix(ciel_bas, ciel_haut, pow(clamp(e, 0.0, 1.0), 0.55));
    c = mix(c, haze_col, smoothstep(0.12, -0.05, e));
    c += sun_col * 0.08 * pow(max(dot(d, sun_dir), 0.0), 24.0);
    frag = vec4(tonalite(c), 1.0);
}
"""


def _m(M): return np.asarray(M, np.float32).T.copy().tobytes()


class Rendu3D:
    """Contexte OpenGL hors écran, programmes, cartes d'ombre ; rend une image RGBA (H, W, 4)."""

    def __init__(self, W, H, ombre_px=4096, msaa=4):
        self.W, self.H = W, H
        self.ctx = ctx = moderngl.create_standalone_context(backend="egl")
        ms = min(msaa, ctx.max_samples)
        self.fbo_ms = ctx.framebuffer(color_attachments=[ctx.renderbuffer((W, H), 4, samples=ms)],
                                      depth_attachment=ctx.depth_renderbuffer((W, H), samples=ms))
        self.fbo_res = ctx.framebuffer(color_attachments=[ctx.renderbuffer((W, H), 4)])
        self.tex_ombre = ctx.depth_texture((ombre_px, ombre_px))
        self.tex_ombre.compare_func = "<="
        self.tex_ombre.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self.tex_ombre.repeat_x = self.tex_ombre.repeat_y = False
        self.fbo_ombre = ctx.framebuffer(depth_attachment=self.tex_ombre)
        self.ombre_px = ombre_px
        self.p_obj = ctx.program(vertex_shader=VS_OBJ, fragment_shader=FS_OBJ)
        self.p_holo = ctx.program(vertex_shader=VS_OBJ, fragment_shader=FS_HOLO)
        self.p_ter = ctx.program(vertex_shader=VS_TER, fragment_shader=FS_TER)
        self.p_ombre_obj = ctx.program(vertex_shader=VS_OMBRE_OBJ, fragment_shader=FS_VIDE)
        self.p_ombre_ter = ctx.program(vertex_shader=VS_OMBRE_TER, fragment_shader=FS_VIDE)
        self.p_ciel = ctx.program(vertex_shader=VS_CIEL, fragment_shader=FS_CIEL)
        tri = np.array([-1, -1, 3, -1, -1, 3], np.float32)
        self.vao_ciel = ctx.vertex_array(self.p_ciel, [(ctx.buffer(tri.tobytes()), "2f", "in_xy")])
        self.statiques = []          # [(vbo, vao, vao_ombre, n)]
        self.dyn = {}                # nom -> [vbo, capacité]
        self.vao_ter = None
        self.textures = {}

    # ---------- données
    def terrain(self, xy, hn, hf, nn, nf, indices):
        ctx = self.ctx
        data = np.concatenate([xy, hn[:, None], hf[:, None], nn, nf], 1).astype(np.float32)
        vbo = ctx.buffer(data.tobytes()); ibo = ctx.buffer(indices.astype(np.uint32).tobytes())
        self.vao_ter = ctx.vertex_array(self.p_ter, [(vbo, "2f 1f 1f 3f 3f", "in_xy", "in_hn", "in_hf", "in_nn", "in_nf")],
                                        index_buffer=ibo, index_element_size=4)
        self.vao_ter_ombre = ctx.vertex_array(self.p_ombre_ter, [(vbo, "2f 1f 1f 24x", "in_xy", "in_hn", "in_hf")],
                                              index_buffer=ibo, index_element_size=4)

    def statique(self, V):
        if not len(V): return
        ctx = self.ctx; vbo = ctx.buffer(np.ascontiguousarray(V, np.float32).tobytes())
        vao = ctx.vertex_array(self.p_obj, [(vbo, "3f 3f 3f 1f", "in_pos", "in_nrm", "in_col", "in_mat")])
        vao_o = ctx.vertex_array(self.p_ombre_obj, [(vbo, "3f 28x", "in_pos")])
        self.statiques.append((vbo, vao, vao_o, len(V)))

    def _dyn(self, nom, V, prog):
        ctx = self.ctx; V = np.ascontiguousarray(V, np.float32); nb = max(V.nbytes, 40)
        e = self.dyn.get(nom)
        if e is None or e[1] < nb:
            cap = max(nb, 1 << 20)
            vbo = ctx.buffer(reserve=cap)
            vao = ctx.vertex_array(prog, [(vbo, "3f 3f 3f 1f", "in_pos", "in_nrm", "in_col", "in_mat")])
            vao_o = ctx.vertex_array(self.p_ombre_obj, [(vbo, "3f 28x", "in_pos")])
            e = self.dyn[nom] = [vbo, cap, vao, vao_o]
        if len(V): e[0].write(V.tobytes())
        return e[2], e[3], len(V)

    def texture(self, nom, img, srgb=True):
        """img : tableau (h, w, 4) uint8, ligne 0 = bas de la texture (y du monde croissant)."""
        ctx = self.ctx; h, w = img.shape[:2]; t = self.textures.get(nom)
        if t is None or t.size != (w, h):
            t = ctx.texture((w, h), 4, internal_format=0x8C43 if srgb else None)
            t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.anisotropy = 8.0
            t.repeat_x = t.repeat_y = False
            self.textures[nom] = t
        t.write(np.ascontiguousarray(img, np.uint8).tobytes()); t.build_mipmaps()
        return t

    # ---------- image
    def image(self, cam, lum, u, dynamiques=(), holo=None, holo_a=0.0, sans_ombre=(), ombre_seule=()):
        """cam : CameraDrone ; lum : dict lumière ; u : uniformes du terrain ; dynamiques : maillages de l'instant.
        sans_ombre : maillages visibles qui ne portent pas d'ombre ; ombre_seule : maillages invisibles qui en portent une."""
        ctx = self.ctx
        sd = np.asarray(lum["sun_dir"], np.float64); sd /= np.linalg.norm(sd)
        c0 = np.asarray(lum.get("centre_ombre", (0, 0, 0)), np.float64); R = lum.get("rayon_ombre", 70.0)
        LV = regarde(c0 + sd * 300, c0, haut=(0, 1, 0) if abs(sd[2]) > 0.99 else (0, 0, 1))
        LVP = ortho(-R, R, -R, R, 150, 450) @ LV
        dyn = []
        for i, V in enumerate(dynamiques):
            dyn.append(self._dyn("d%d" % i, V, self.p_obj))
        so = [self._dyn("s%d" % i, V, self.p_obj) for i, V in enumerate(sans_ombre)]
        os_ = [self._dyn("o%d" % i, V, self.p_obj) for i, V in enumerate(ombre_seule)]
        hv = self._dyn("holo", holo, self.p_holo) if holo is not None and len(holo) and holo_a > 0.01 else None

        # 1) ombres
        self.fbo_ombre.use(); self.fbo_ombre.clear(depth=1.0)
        ctx.enable(moderngl.DEPTH_TEST); ctx.disable(moderngl.CULL_FACE | moderngl.BLEND)
        ctx.polygon_offset = (1.6, 3.0)
        for p in (self.p_ombre_obj, self.p_ombre_ter): p["lvp"].write(_m(LVP))
        self.p_ombre_ter["k_terr"].value = float(u.get("k_terr", 0.0))
        if self.vao_ter: self.vao_ter_ombre.render(moderngl.TRIANGLES)
        for _, _, vao_o, n in self.statiques: vao_o.render(moderngl.TRIANGLES, vertices=n)
        for _, vao_o, n in dyn + os_:
            if n: vao_o.render(moderngl.TRIANGLES, vertices=n)
        ctx.polygon_offset = (0.0, 0.0)

        # 2) image
        self.fbo_ms.use(); self.fbo_ms.clear(0.8, 0.85, 0.9, 1.0, depth=1.0)
        self.tex_ombre.use(location=0)
        for p in (self.p_obj, self.p_holo, self.p_ter, self.p_ciel):
            for k, v in (("cam_pos", tuple(cam.pos)), ("sun_dir", tuple(sd)), ("sun_col", lum["sun_col"]),
                         ("sky_up", lum["sky_up"]), ("sky_down", lum["sky_down"]), ("haze_col", lum["haze_col"]),
                         ("haze_k", lum["haze_k"]), ("haze_d0", lum["haze_d0"]), ("expo", lum["expo"]),
                         ("ombre_texel", 1.0 / self.ombre_px)):
                if k in p: p[k].value = tuple(float(x) for x in v) if isinstance(v, (tuple, list)) else float(v)
            if "ombre" in p: p["ombre"].value = 0
            if "vp" in p: p["vp"].write(_m(cam.VP))
            if "lvp" in p: p["lvp"].write(_m(LVP))
        # ciel
        ctx.disable(moderngl.DEPTH_TEST)
        self.p_ciel["inv_vp"].write(_m(np.linalg.inv(cam.VP)))
        self.p_ciel["ciel_haut"].value = tuple(lum["ciel_haut"]); self.p_ciel["ciel_bas"].value = tuple(lum["ciel_bas"])
        self.vao_ciel.render(moderngl.TRIANGLES)
        ctx.enable(moderngl.DEPTH_TEST)
        # terrain
        if self.vao_ter:
            pt = self.p_ter
            for i, nom in enumerate(("tex_env", "tex_pres", "tex_site", "tex_ar")):
                if nom in self.textures: self.textures[nom].use(location=1 + i)
                if nom in pt: pt[nom].value = 1 + i
            for k in ("env_rect", "pres_rect", "site_rect", "zone"):
                if k in pt: pt[k].value = tuple(float(x) for x in u[k])
            for k in ("k_terr", "ar_a", "courbes_a", "scan_y", "scan_a", "travaux_a"):
                if k in pt: pt[k].value = float(u.get(k, 0.0))
            self.vao_ter.render(moderngl.TRIANGLES)
        for _, vao, _, n in self.statiques: vao.render(moderngl.TRIANGLES, vertices=n)
        for vao, _, n in dyn + so:
            if n: vao.render(moderngl.TRIANGLES, vertices=n)
        if hv is not None and hv[2]:
            ctx.enable(moderngl.BLEND); ctx.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA
            ctx.depth_mask = False
            self.p_holo["holo_a"].value = float(holo_a)
            hv[0].render(moderngl.TRIANGLES, vertices=hv[2])
            ctx.depth_mask = True; ctx.disable(moderngl.BLEND)
        ctx.copy_framebuffer(self.fbo_res, self.fbo_ms)
        buf = self.fbo_res.read(components=4, alignment=1)
        return np.frombuffer(buf, np.uint8).reshape(self.H, self.W, 4)[::-1]
