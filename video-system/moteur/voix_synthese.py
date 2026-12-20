#!/usr/bin/env python3
"""Voix de synthèse qui n'appartient à personne, pour servir de référence à Chatterbox (catalogue des voix).

Parler-TTS mini multilingual v1.1 (Hugging Face, licence Apache 2.0, usage commercial permis) fabrique une voix d'après une
description en anglais (« An old man speaks slowly in a deep, warm voice… »). Aucun locuteur n'est nommé : la voix n'est
celle d'aucune personne réelle. On garde la meilleure prise comme référence Chatterbox (10 à 30 s). Vidéo 012 : « pere-age ».

    bash installer-voix-synthese.sh            # environnement à part .venv-synthese/ (environ 1 Go, plus le modèle : 3,6 Go)
    .venv-synthese/bin/python moteur/voix_synthese.py DOSSIER --description "…" [--graines 1,2] [--texte "…"]

Ensuite (docs/VOIX-LIBRE.md, « Voix de synthèse ») : juger les prises (hauteur, mots compris), puis normaliser la meilleure
en FLAC 24 kHz dans marque/voix-libre/reference-<modele>.flac et l'ajouter au catalogue.
"""
import argparse, os, sys, time, warnings
warnings.filterwarnings("ignore")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")

MODELE = "parler-tts/parler-tts-mini-multilingual-v1.1"
TEXTE = ("Quand on achète un terrain, il faut prendre son temps et bien se renseigner. "
         "Je vous le dis comme un père : vérifiez les limites, les bornes et les papiers avant de payer.")


def main():
    ap = argparse.ArgumentParser(description="Voix de synthèse décrite par un texte (Parler-TTS), référence pour Chatterbox")
    ap.add_argument("dossier", help="dossier des prises (hors dépôt, par exemple le scratchpad)")
    ap.add_argument("--description", required=True, help="description de la voix, en anglais, sans nom de personne")
    ap.add_argument("--texte", default=TEXTE, help="texte français lu (10 à 15 s)")
    ap.add_argument("--graines", default="1,2", help="graines du tirage, une prise par graine (défaut 1,2)")
    ap.add_argument("--nom", default="voix", help="préfixe des fichiers (défaut : voix)")
    a = ap.parse_args()
    import torch, soundfile as sf
    from parler_tts import ParlerTTSForConditionalGeneration
    from transformers import AutoTokenizer
    os.makedirs(a.dossier, exist_ok=True)
    t0 = time.time()
    m = ParlerTTSForConditionalGeneration.from_pretrained(MODELE).eval()
    tok = AutoTokenizer.from_pretrained(MODELE)
    dtok = AutoTokenizer.from_pretrained(m.config.text_encoder._name_or_path)
    print(f"modèle chargé en {time.time() - t0:.0f} s", flush=True)
    for g in (int(n) for n in a.graines.split(",")):
        t1 = time.time(); torch.manual_seed(g)
        with torch.no_grad():
            x = m.generate(input_ids=dtok(a.description, return_tensors="pt").input_ids,
                           prompt_input_ids=tok(a.texte, return_tensors="pt").input_ids).cpu().numpy().squeeze()
        f = os.path.join(a.dossier, f"{a.nom}-g{g}.wav")
        sf.write(f, x, m.config.sampling_rate)
        print(f"-> {f} : {len(x) / m.config.sampling_rate:.1f} s, en {time.time() - t1:.0f} s", flush=True)


if __name__ == "__main__":
    main()
