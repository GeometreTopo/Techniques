"""Relance l'étape 1 : ANALYSE.md tient en 60 lignes et ses pages sources répondent encore.
python3 video-system/studio/test_analyse.py"""
import re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

texte = (Path(__file__).parent / "ANALYSE.md").read_text()
higgs = texte.split("# Analyse d'ElevenLabs")[0]
lignes = len(higgs.splitlines())
pages = sorted({p for l in higgs.splitlines() if l.startswith("|")
                for p in re.findall(r"`([a-z0-9][a-z0-9/-]*)`", l.split("|")[1])} | {"pricing.md"})


def code(p):
    r = subprocess.run(["curl", "-sL", "-m", "25", "-o", "/dev/null", "-w", "%{http_code}",
                        f"https://higgsfield.ai/{p.rstrip('/')}"], capture_output=True, text=True)
    return p, r.stdout


with ThreadPoolExecutor(6) as ex:
    mortes = [(p, c) for p, c in ex.map(code, pages) if c != "200"]
print(f"{lignes} lignes ; {len(pages)} pages ; en panne : {mortes or 'aucune'}")
sys.exit(lignes > 60 or bool(mortes))
