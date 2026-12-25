"""020 · passe photographique : les images clés de Blender (début, fin, milieu de chaque plan) deviennent des photographies, sans que rien ne bouge (Qwen-Image-Edit 2511, local et gratuit, 27 min par image sur
4 cœurs). Elles servent ensuite d'images de début et de fin aux outils de vidéo (Wan 2.2, LTX), qui font le mouvement entre les deux.

  bash ../../moteur/installer-images-ia.sh --retouche
  python3 photo.py DOSSIER_BLENDER DOSSIER_SORTIE [3_0 3_73 …]          « 3_73 » : plan 3, image 73 ; une image déjà faite est gardée
  python3 photo.py --consigne 3                                         la consigne du plan 3

Leçon : décrire les MATIÈRES, jamais « il tient un mât » : le modèle en ajoute un second. Sans couleur précise, il change la casquette et les chaussures."""
import os, sys
sys.dont_write_bytecode = True; P = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [P, os.path.join(P, "..", "..", "moteur")]
C = "Turn this 3D render into a real photograph taken outdoors with a full-frame camera. Keep exactly the same composition, camera angle, framing, pose, positions, objects and colours. Do not add, duplicate, move or remove any object: the survey equipment stays exactly as it is in the image, one single pole."
H = "Only the materials become real: natural dark brown skin, very short black hair, plain black cotton cap with a strap and a small brass buckle, pale lavender cotton shirt, fluorescent yellow-green polyester safety vest with grey reflective bands and thin black piping, medium blue denim jeans with natural folds, worn black-brown leather work boots."
M = "Only the materials become real: rough grey-white cast concrete with small pores, rusty iron rod, freshly dug red laterite soil, brushed steel, black carbon fibre, natural dark brown skin, medium blue denim, worn black-brown leather, fluorescent yellow-green polyester."
L = "Real leaves with natural defects, real dry brown leaves on red laterite soil, natural morning daylight. No text added."
T = {1: (C, M, L), 2: (C, H, L), 3: (C, H, L), 4: (C, M, L), 6: (C, H, L), 7: (C, M, L), 8: (C, H, M.replace("Only the materials become real: ", "Also: "), L),
     5: (C, "Only the materials become real: natural dark brown skin with fine texture and real fingernails, rugged grey plastic, glass screen showing the same map, black carbon fibre.", L),
     9: (C, "It becomes a real aerial drone photograph, looking straight down: real maize rows, real red laterite path, real dense tropical forest canopy.", "Natural morning daylight. No text added.")}
CLES = "3_0 3_73 2_0 2_64 8_0 8_61 1_0 1_81 6_0 6_66 4_0 4_66 5_0 5_57 7_0 7_37 9_0 9_138 1_43 4_24 8_20 6_33 9_60".split()

if __name__ == "__main__":
    if sys.argv[1] == "--consigne": print(" ".join(T[int(sys.argv[2])])); sys.exit()
    import cv2, images_ia, montage
    d, s = sys.argv[1:3]; os.makedirs(s, exist_ok=True)
    for k in sys.argv[3:] or CLES:
        p, f = map(int, k.split("_")); sortie = f"{s}/photo-{k}.jpg"; x = cv2.imread(f"{d}/p{p}_{f:04d}.png")
        if os.path.exists(sortie) or x is None: continue
        b = f"{s}/blender-{k}.png"; cv2.imwrite(b, cv2.resize(montage.etalonner(x[..., ::-1].copy())[..., ::-1], (576, 1024), interpolation=cv2.INTER_AREA)); images_ia.generer(" ".join(T[p]), sortie, image=b)
