"""ph.py TYPE:nom:resolution… : télécharge des modèles, textures et lumières Poly Haven (CC0) dans ph/."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
D = "/tmp/claude-0/s/735348525586/scratchpad/b3d/ph/"
def lire(u): return json.loads(subprocess.run(["curl", "-sL", "--max-time", "40", "-A", "Mozilla/5.0", u], capture_output=True, check=True).stdout)
def prendre(u, f):
    if os.path.exists(f) and os.path.getsize(f): return
    os.makedirs(os.path.dirname(f), exist_ok=True); subprocess.run(["curl", "-sL", "--retry", "3", "--max-time", "90", "-A", "Mozilla/5.0", "-o", f, u], check=True)
def un(a):
    t, n, r = a.split(":"); d = lire(f"https://api.polyhaven.com/files/{n}"); J = []
    if t == "hdri": J.append((d["hdri"][r]["hdr"]["url"], f"{D}{n}.hdr"))
    if t == "tex":
        for k, v in d.items():
            if k in ("Diffuse", "nor_gl", "Rough", "Displacement", "AO") and r in v: J.append(((v[r].get("jpg") or v[r].get("png"))["url"], f"{D}{n}/{k}.jpg"))
    if t == "mod":
        b = d["blend"][r]["blend"]; J.append((b["url"], f"{D}{n}/{n}.blend")); J += [(x["url"], f"{D}{n}/{k}") for k, x in b.get("include", {}).items()]
    return [(u, f) for u, f in J]
with ThreadPoolExecutor(8) as ex:
    J = [j for l in ex.map(un, sys.argv[1:]) for j in l]; list(ex.map(lambda j: prendre(*j), J))
print(len(J), "fichiers")
