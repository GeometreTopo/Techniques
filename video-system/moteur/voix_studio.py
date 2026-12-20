#!/usr/bin/env python3
"""Essai des moteurs de VoiceStudio dont les poids autorisent l'usage commercial : Qwen3-TTS et VoxCPM2 (Apache 2.0).

VoiceStudio (debpalash/VoiceStudio) est un logiciel libre (AGPL-3.0) qui regroupe une vingtaine de moteurs de voix. Son
moteur par défaut, OmniVoice, a des poids réservés à l'usage non commercial (CC-BY-NC) : on ne s'en sert pas. Ce script
appelle directement deux de ses moteurs, qui parlent français et dont les poids sont sous licence Apache 2.0 :
  qwen-design    Qwen3-TTS 1.7B VoiceDesign : voix créée d'après une description, qui n'appartient à personne
  qwen-clone     Qwen3-TTS 1.7B Base : voix copiée d'une référence autorisée (texte de la référence obligatoire)
  voxcpm-design  VoxCPM2 : voix créée d'après une description
  voxcpm-clone   VoxCPM2 : voix copiée d'une référence autorisée
Référence autorisée (docs/VOIX-LIBRE.md) : le propriétaire, une personne qui a donné son accord écrit, ou une voix de
synthèse qui n'appartient à personne (marque/voix-libre/reference-pere-age.flac).

    bash installer-voix-studio.sh      # environnement à part .venv-studio/ (environ 3 Go, plus 4,5 à 5 Go par modèle)
    .venv-studio/bin/python moteur/voix_studio.py DOSSIER --moteur qwen-design --description "…" [--graines 1,2]
    .venv-studio/bin/python moteur/voix_studio.py DOSSIER --moteur voxcpm-clone --reference marque/voix-libre/reference-pere-age.flac

Les prises (WAV) vont dans DOSSIER, hors dépôt. Le texte par défaut est l'extrait du catalogue des voix.
On contrôle ensuite les mots avec Whisper large-v3 (environnement .venv-voix), comme pour Chatterbox.

--serveur : mode utilisé par voix_libre.py (modèles du catalogue dont le « moteur » est voxcpm ou qwen). Le modèle se
charge une fois ; chaque ligne JSON lue sur l'entrée ({"texte", "graine", "sortie", "cfg"}) donne une prise WAV, et la
réponse ({"sortie", "sr", "duree"} ou {"erreur"}) part sur la sortie standard. Ainsi la voix d'une vidéo passe par le même
contrôle que Chatterbox (phrase réécoutée, reprise avec une autre graine, coupe du surplus, assemblage, alignement).
"""
import argparse, json, os, sys, time, warnings
warnings.filterwarnings("ignore")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")

ICI = os.path.dirname(os.path.abspath(__file__))
CATALOGUE = os.path.join(ICI, "..", "marque", "voix-libre", "catalogue.json")
MODELES = {"qwen-design": "Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", "qwen-clone": "Qwen/Qwen3-TTS-12Hz-1.7B-Base",
           "voxcpm-design": "openbmb/VoxCPM2", "voxcpm-clone": "openbmb/VoxCPM2"}


def charger(a):
    import torch
    torch.set_num_threads(a.fils)
    if a.moteur.startswith("qwen"):
        from qwen_tts import Qwen3TTSModel
        # bfloat16 : rapide sur un processeur qui a AMX ou AVX512-BF16 ; --float32 sinon.
        return Qwen3TTSModel.from_pretrained(MODELES[a.moteur], device_map="cpu",
                                             dtype=torch.float32 if a.float32 else torch.bfloat16)
    from voxcpm import VoxCPM
    return VoxCPM.from_pretrained(MODELES[a.moteur], load_denoiser=False, optimize=False, device="cpu")


def dire(m, texte, a):
    """Une prise : (forme d'onde, fréquence d'échantillonnage)."""
    if a.moteur == "qwen-design":
        w, sr = m.generate_voice_design(text=texte, instruct=a.description, language="French")
        return w[0], sr
    if a.moteur == "qwen-clone":
        w, sr = m.generate_voice_clone(text=texte, language="French", ref_audio=a.reference, ref_text=a.texte_reference)
        return w[0], sr
    sr = m.tts_model.sample_rate
    if a.moteur == "voxcpm-design":   # VoxCPM2 : la description se place entre parenthèses devant le texte
        return m.generate(text=f"({a.description}){texte}", cfg_value=a.cfg, inference_timesteps=a.pas), sr
    kw = {"reference_wav_path": a.reference}
    if a.texte_reference: kw.update(prompt_wav_path=a.reference, prompt_text=a.texte_reference)
    return m.generate(text=texte, cfg_value=a.cfg, inference_timesteps=a.pas, **kw), sr


def servir(a):
    """Mode serveur (voir l'en-tête) : une ligne JSON par prise, sur l'entrée et sur la sortie standard. Les messages des
    bibliothèques (chargement, avertissements) sont renvoyés sur la sortie d'erreur pour ne pas gêner l'échange."""
    import numpy as np, soundfile as sf, torch
    echange = os.fdopen(os.dup(1), "w", buffering=1, encoding="utf-8")
    os.dup2(2, 1); sys.stdout = sys.stderr
    m = charger(a)
    torch.manual_seed(1)
    _, sr = dire(m, "Bonjour.", a)                       # mise en route, et fréquence d'échantillonnage du moteur
    echange.write(json.dumps({"pret": True, "sr": sr}) + "\n")
    for ligne in sys.stdin:
        if not ligne.strip(): continue
        try:
            q = json.loads(ligne)
            g = int(q.get("graine", 1)); torch.manual_seed(g); np.random.seed(g % 2 ** 32)
            if q.get("cfg") is not None: a.cfg = float(q["cfg"])
            x, sr = dire(m, q["texte"], a)
            x = np.asarray(x, dtype=np.float32).squeeze()
            sf.write(q["sortie"], x, sr)
            echange.write(json.dumps({"sortie": q["sortie"], "sr": sr, "duree": round(len(x) / sr, 3)}) + "\n")
        except Exception as e:
            echange.write(json.dumps({"erreur": f"{type(e).__name__} : {e}"}, ensure_ascii=False) + "\n")


def main():
    ap = argparse.ArgumentParser(description="Moteurs de VoiceStudio sous licence Apache 2.0 (Qwen3-TTS, VoxCPM2)")
    ap.add_argument("dossier", nargs="?", help="dossier des prises (hors dépôt, par exemple le scratchpad)")
    ap.add_argument("--serveur", action="store_true", help="mode serveur pour voix_libre.py (une ligne JSON par prise)")
    ap.add_argument("--moteur", choices=sorted(MODELES), required=True)
    ap.add_argument("--description", help="voix décrite par un texte, sans nom de personne (moteurs « design »)")
    ap.add_argument("--reference", help="voix de référence autorisée (moteurs « clone »)")
    ap.add_argument("--texte-reference", help="texte dit dans la référence (obligatoire pour qwen-clone)")
    ap.add_argument("--texte", help="texte à dire (défaut : l'extrait du catalogue des voix)")
    ap.add_argument("--graines", default="1", help="graines du tirage, une prise par graine (défaut 1)")
    ap.add_argument("--nom", help="préfixe des fichiers (défaut : le nom du moteur)")
    ap.add_argument("--cfg", type=float, default=2.0, help="VoxCPM2 : guidage (défaut 2,0)")
    ap.add_argument("--pas", type=int, default=10, help="VoxCPM2 : pas de diffusion (défaut 10)")
    ap.add_argument("--float32", action="store_true", help="Qwen3-TTS : calcul en float32 au lieu de bfloat16")
    ap.add_argument("--fils", type=int, default=os.cpu_count() or 2, help="fils de calcul (défaut : tous les cœurs)")
    a = ap.parse_args()
    if a.moteur.endswith("design") and not a.description: ap.error("--description est obligatoire avec un moteur « design »")
    if a.moteur.endswith("clone") and not a.reference: ap.error("--reference est obligatoire avec un moteur « clone »")
    if a.moteur == "qwen-clone" and not a.texte_reference: ap.error("qwen-clone demande --texte-reference")
    if a.serveur: servir(a); return
    if not a.dossier: ap.error("indiquer le dossier des prises (ou --serveur)")
    texte = a.texte or json.load(open(CATALOGUE, encoding="utf-8"))["extrait"]
    texte = " ".join(texte.replace("\u202f", " ").replace("\xa0", " ").replace("*", "").split())
    import numpy as np, soundfile as sf, torch
    os.makedirs(a.dossier, exist_ok=True)
    t0 = time.time()
    m = charger(a)
    print(f"{a.moteur} : modèle chargé en {time.time() - t0:.0f} s", flush=True)
    for g in (int(n) for n in a.graines.split(",")):
        torch.manual_seed(g); np.random.seed(g)
        t1 = time.time()
        x, sr = dire(m, texte, a)
        x = np.asarray(x, dtype=np.float32).squeeze()
        f = os.path.join(a.dossier, f"{a.nom or a.moteur}-g{g}.wav")
        sf.write(f, x, sr)
        print(f"-> {f} : {len(x) / sr:.1f} s de voix, calculées en {time.time() - t1:.0f} s", flush=True)


if __name__ == "__main__":
    main()
