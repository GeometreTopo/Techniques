"""020 · passe photographique : les images clés de Blender (début, fin, milieu de chaque plan) deviennent des photographies, sans que rien ne bouge (Qwen-Image-Edit 2511, local et gratuit, 27 min par image sur
4 cœurs). Elles servent ensuite d'images de début et de fin aux outils de vidéo (Wan 2.2, LTX), qui font le mouvement entre les deux.

  bash ../../moteur/installer-images-ia.sh --retouche
  python3 photo.py DOSSIER_BLENDER DOSSIER_SORTIE [3_0 3_73 …]          « 3_73 » : plan 3, image 73 ; une image déjà faite est gardée
  python3 photo.py --consigne 3                                         la consigne du plan 3 (ou d'une image : 4_64)

Leçon : décrire les MATIÈRES et leurs couleurs, sans jamais parler du matériel : « il tient un mât » en ajoute un second, « one single pole » efface le récepteur GNSS. Sans couleur précise, la casquette devient beige. Ne pas citer ce qui est
hors du cadre : au plan 8, parler de casquette a fait reculer le cadre jusqu'au visage ; au plan 7, parler de jean a ajouté une jambe."""
import os, sys
sys.dont_write_bytecode = True; P = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [P, os.path.join(P, "..", "..", "moteur")]
C = "Turn this 3D render into a real photograph taken outdoors with a full-frame camera. Keep exactly the same composition, camera angle, framing, pose, positions, objects and colours."
H = "The man has natural dark brown skin, very short black hair, a real plain black cotton cap with a small brass buckle, a pale lavender cotton shirt, a real fluorescent yellow-green polyester safety vest with natural creases, real worn medium blue denim jeans, real scuffed grey-brown leather work boots."
M = "Real rough grey-white cast concrete with small pores, real rusty iron, real freshly dug red laterite soil, real worn medium blue denim jeans, real scuffed grey-brown leather work boots."
L = "Real tropical forest leaves, real dry leaves on red laterite soil. Natural morning daylight, realistic texture, subtle film grain. No text."
T = {1: (C, M, L), 2: (C, H, L), 3: (C, H, "Real maize leaves.", L), 4: (C, L), "4_64": (C, M, L), 6: (C, H, "Real maize leaves in the foreground.", L), 
     7: (C, "Real rough grey-white cast concrete with small pores, real rusty iron rod, real brushed steel point, real black plastic ring. Strongly blurred green and brown background.", "Natural morning daylight, realistic texture, subtle film grain. No text."),
     8: (C, "Same tight crop on the hands, the knee and the concrete marker.", "Real dark brown hands and forearms with fine skin texture, real pale lavender cotton shirt, real fluorescent yellow-green polyester safety vest.", M, "Blurred background.", L),
     5: (C, "Real dark brown hands with fine skin texture and fingernails, real rugged grey plastic, real glass screen showing the same map.", L),
     9: (C, "A real aerial drone photograph looking straight down: real maize rows, real red laterite path, real dense tropical forest canopy.", "Natural morning daylight. No text."),
     "9_10": (C, "Aerial photograph looking straight down. Real dry fallen brown leaves scattered on bare red laterite soil, real young tropical plants, exactly where they are.", "Natural morning daylight, realistic texture. No text.")}
consigne = lambda k: " ".join(T.get(k) or T[int(k.split("_")[0])])          # une image peut avoir sa propre consigne
CLES = "3_0 3_73 2_0 2_64 8_0 8_61 1_0 1_81 6_0 6_66 4_0 4_66 5_0 5_57 7_0 7_37 9_0 9_138 1_43 4_24 8_20 6_33 9_60".split()

if __name__ == "__main__":
    if sys.argv[1] == "--consigne": print(consigne(sys.argv[2])); sys.exit()
    import cv2, images_ia, montage
    d, s = sys.argv[1:3]; os.makedirs(s, exist_ok=True)
    for k in sys.argv[3:] or CLES:
        p, f = map(int, k.split("_")); sortie = f"{s}/photo-{k}.jpg"; x = cv2.imread(f"{d}/p{p}_{f:04d}.png")
        if os.path.exists(sortie) or x is None: continue
        b = f"{s}/blender-{k}.png"; cv2.imwrite(b, cv2.resize(montage.etalonner(x[..., ::-1].copy())[..., ::-1], (576, 1024), interpolation=cv2.INTER_AREA)); images_ia.generer(consigne(k), sortie, image=b)
