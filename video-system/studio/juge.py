"""Un juge indépendant regarde l'image et dit ce qui est faux : la relecture que Nano Banana et Muse font avant de rendre leur image.
python3 studio/juge.py image.jpg --consigne consigne.txt            une note sur 20, chaque exigence vérifiée, une seule correction à faire
python3 studio/juge.py image.jpg --contre autre.jpg --consigne …    duel à l'aveugle, dans les deux ordres : sans accord entre les deux, égalité
python3 studio/juge.py plan.mp4                                     un plan animé : ce qui se déforme, apparaît ou disparaît d'une image à l'autre

Juge : Gemini, par la clé gratuite du propriétaire (ajoutée par le proxy ; elle ne marche que sur cette adresse). Google garde et fait relire ce qu'il reçoit en gratuit : n'envoyer que
des images créées ou déjà publiques, jamais un client, un plan ni un document. Une note varie d'environ un point : elle classe, elle ne remplace pas l'œil."""
import argparse, base64, io, json, re, subprocess, tempfile, time
from pathlib import Path
from PIL import Image

ADRESSE = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
MODELES = ("gemini-3.5-flash-lite", "gemini-3.6-flash")      # gratuits, 7 s et 50 s ; le second prend la suite quand le premier a épuisé sa minute
NOTER = """You are a strict photo editor checking a picture against its brief. Look at the picture before reading the brief again; trust your eyes, not the brief.
Answer in JSON only: {"exigences": [{"quoi": "…", "ok": true|false, "vu": "…"}], "fidelite": 0-10, "realisme": 0-5, "corps_et_objets": 0-5, "texte_visible": true|false, "correction": "…"}
- exigences: every checkable requirement of the brief (people, clothes, each object, its shape, count, size, position, colours, background), at most 16, and what you actually see. "ok" is false as soon as a shape, a count, a size or a contact is wrong.
- fidelite: share of the brief respected; a wrong size or shape of a main object costs 3 points. realisme: 5 = could pass for a real photograph. corps_et_objets: hands, limbs, straight lines, contacts, duplicated or floating parts; 5 = no flaw.
- correction: the single most useful change, one sentence, positive wording. Write "quoi", "vu" and "correction" in French.
BRIEF:
"""
DUEL = """Two pictures were made for the same brief. Which one follows it better and looks more like a real photograph? Answer in JSON only: {"meilleure": 1 or 2, "raison": "one sentence in French"}
BRIEF:
"""


SUIVRE = """These pictures are frames of one generated shot, in order; the first one is the reference. Camera movement, wind in leaves and clothes, clouds, dust, gestures and changing expressions are expected.
Things that leave the frame, enter it or get hidden because the camera or a person moves are normal: never list them. Compare each picture with the first one, and list a flaw only if you could point at it.
List only what should not happen: a body, a hand, a face, a tool or a building that changes shape, size or colour; a straight object that bends; a contact that breaks; anything that appears, vanishes or doubles.
Answer in JSON only: {"derives": [{"quoi": "… (in French)", "image": number}], "constance": 0-20} where 20 means nothing drifts."""


def _image(f, cote=1024):
    im = Image.open(f).convert("RGB"); im.thumbnail((cote, cote)); o = io.BytesIO(); im.save(o, "JPEG", quality=90)      # réécrite : ni métadonnées ni position GPS
    return {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(o.getvalue()).decode()}}


def demander(question, images):
    message = [{"role": "user", "content": [{"type": "text", "text": question}, *map(_image, images)]}]
    for k in range(5):
        corps = json.dumps({"model": MODELES[k % len(MODELES)], "temperature": 0, "messages": message})
        r = subprocess.run(["curl", "-sS", "-m", "75", "-w", "\n%{http_code}", "-H", "Content-Type: application/json", "-H", "Authorization: Bearer proxy", "-d", "@-", ADRESSE], capture_output=True, text=True, input=corps)
        texte, _, code = r.stdout.rpartition("\n")
        if code == "200":
            try: return json.loads(re.search(r"\{.*\}", json.loads(texte)["choices"][0]["message"]["content"], re.S).group(0))
            except (AttributeError, ValueError, LookupError): continue       # réponse mal formée : on redemande
        if code not in ("429", "500", "503", "000", ""): break
        time.sleep(4 * k)
    raise SystemExit(f"Le juge n'a pas répondu ({code or r.stderr[:100]}) : {re.sub(chr(10) + ' *', ' ', texte)[:200]}")


def juger(image, consigne):
    j = demander(NOTER + consigne, [image]); fautes = [e for e in j["exigences"] if not e["ok"]]
    note = float(j["fidelite"]) + float(j["realisme"]) + float(j["corps_et_objets"]) - (2 if j.get("texte_visible") else 0)
    return {"note": max(0, round(note, 1)), "sur": 20, "tenues": len(j["exigences"]) - len(fautes), "exigences": len(j["exigences"]), "fautes": [f"{e['quoi']} : {e['vu']}" for e in fautes],
            "texte_visible": bool(j.get("texte_visible")), "correction": j["correction"]}


def duel(a, b, consigne):
    """Les deux ordres : un juge qui préfère toujours la première image ne décide de rien."""
    r1, r2 = demander(DUEL + consigne, [a, b]), demander(DUEL + consigne, [b, a])
    g1, g2 = "ab"[int(r1["meilleure"]) - 1], "ba"[int(r2["meilleure"]) - 1]
    return {"meilleure": {"a": str(a), "b": str(b)}[g1] if g1 == g2 else None, "raisons": [r1["raison"], r2["raison"]]}


def suivre(video, n=5):
    """La constance d'un plan animé, sur n images prises du début à la fin."""
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)], capture_output=True, text=True, check=True).stdout)
    with tempfile.TemporaryDirectory() as t:
        vues = [f"{t}/{i}.jpg" for i in range(n)]
        for i, v in enumerate(vues): subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{(d - 0.1) * i / (n - 1):.3f}", "-i", str(video), "-frames:v", "1", "-q:v", "2", v], check=True)
        j = demander(SUIVRE, vues)
    return {"note": float(j["constance"]), "sur": 20, "derives": [f"image {x['image']} sur {n} : {x['quoi']}" for x in j["derives"]]}


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0]); p.add_argument("image"); p.add_argument("--consigne", help="fichier texte, ou la consigne"); p.add_argument("--contre")
    a = p.parse_args()
    if a.image.endswith(".mp4"): return print(json.dumps(suivre(a.image), ensure_ascii=False, indent=1))
    if not a.consigne: p.error("--consigne : ce que l'image devait montrer")
    c = Path(a.consigne).read_text() if len(a.consigne) < 250 and Path(a.consigne).is_file() else a.consigne
    print(json.dumps(duel(a.image, a.contre, c) if a.contre else juger(a.image, c), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
