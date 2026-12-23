#!/usr/bin/env python3
"""Détourage d'un sujet dans un plan filmé ou une photo (SAM 2.1, Apache 2.0, local) : un mot peut alors passer derrière lui.

    .venv-voix/bin/python moteur/detourage.py PLAN.mp4 MASQUE.mp4 --sujet "620,400;700,900" [--decor "120,300"] [--image 0]
    .venv-voix/bin/python moteur/detourage.py PHOTO.jpg MASQUE.png --sujet "x,y;…"

--sujet : points posés sur le sujet ; --decor : points à exclure (pixels de l'image, sur l'image n° --image). Le masque suit
le sujet image par image, puis ses bords se recalent sur les contours réels (filtre guidé). Blanc = devant le mot."""
import argparse, os, subprocess, sys
import numpy as np


def bord(g, m, r=14, eps=1e-3):
    """Filtre guidé (He et al.) : le masque m, trop mou, épouse les contours de l'image grise g."""
    import cv2
    b = lambda x: cv2.boxFilter(x, -1, (2 * r + 1, 2 * r + 1)); mg, mm = b(g), b(m); a = (b(g * m) - mg * mm) / (b(g * g) - mg * mg + eps)
    return np.clip(b(a) * g + b(mm - a * mg), 0, 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("entree"); ap.add_argument("sortie"); ap.add_argument("--sujet", required=True); ap.add_argument("--decor", default=""); ap.add_argument("--image", type=int, default=0)
    a = ap.parse_args(); import cv2, torch
    from transformers import Sam2VideoModel, Sam2VideoProcessor, logging; logging.set_verbosity_error(); logging.disable_progress_bar()
    cap = cv2.VideoCapture(a.entree); I = []
    while True:
        ok, f = cap.read()
        if not ok: break
        I.append(f)
    if not I: sys.exit("aucune image lue : " + a.entree)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30; h, w = I[0].shape[:2]; pts = lambda s: [[float(v) for v in p.split(",")] for p in s.split(";") if p.strip()]
    S, D = pts(a.sujet), pts(a.decor); nom = "facebook/sam2.1-hiera-small"; 
    def charger(classe):
        try: return classe.from_pretrained(nom, local_files_only=True)      # déjà en cache : aucune requête
        except OSError: return classe.from_pretrained(nom)
    pr, mo = charger(Sam2VideoProcessor), charger(Sam2VideoModel).eval()
    se = pr.init_video_session(video=[cv2.cvtColor(f, cv2.COLOR_BGR2RGB) for f in I], inference_device="cpu", dtype=torch.float32)
    pr.add_inputs_to_inference_session(inference_session=se, frame_idx=a.image, obj_ids=1, input_points=[[S + D]], input_labels=[[[1] * len(S) + [0] * len(D)]])
    M = [None] * len(I)
    with torch.inference_mode():
        mo(inference_session=se, frame_idx=a.image)
        for sens in ([False, True] if a.image else [False]):
            for o in mo.propagate_in_video_iterator(se, start_frame_idx=a.image, reverse=sens):
                m = pr.post_process_masks([o.pred_masks], original_sizes=[[h, w]], binarize=False)[0]; M[o.frame_idx] = torch.sigmoid(m[0, 0] * 1.6).numpy()
    R = []
    for f, m in zip(I, M):
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; R.append((np.clip((bord(g, m.astype(np.float32)) - 0.12) / 0.76, 0, 1) * 255).astype(np.uint8))
    if a.sortie.lower().endswith(".png"): cv2.imwrite(a.sortie, R[0])
    else:
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", a.sortie], stdin=subprocess.PIPE)
        for r in R: p.stdin.write(r.tobytes())
        p.stdin.close(); p.wait()
    print(f"{os.path.basename(a.sortie)} : {len(R)} image(s), sujet {np.mean([r.mean() for r in R]) / 2.55:.1f} % du cadre")


if __name__ == "__main__": main()
