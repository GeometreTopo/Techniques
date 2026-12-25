"""Second avis sur la fidélité : Gemini (offre gratuite) compare des images du film à l'image de référence. Seulement des images destinées au public.

  python3 juge.py gemini-3.5-flash REFERENCE.jpg IMAGE.jpg             notes sur 10 (une seule réponse : le bruit est d'environ un point)
  python3 juge.py gemini-3.5-flash REFERENCE.jpg A.jpg B.jpg           duel à l'aveugle, dans les deux ordres : la plus réelle, la plus fidèle
La clé est ajoutée par le proxy ; en cas de réponse 503, l'appel est répété."""
import base64, io, json, re, subprocess, sys, time
from PIL import Image


def b64(f, m=900): i = Image.open(f).convert("RGB"); i.thumbnail((m, m)); o = io.BytesIO(); i.save(o, "JPEG", quality=88); return "data:image/jpeg;base64," + base64.b64encode(o.getvalue()).decode()


def demander(modele, question, images):
    b = json.dumps({"model": modele, "messages": [{"role": "user", "content": [{"type": "text", "text": question}, *({"type": "image_url", "image_url": {"url": b64(f)}} for f in images)]}]})
    for k in range(5):
        r = subprocess.run(["curl", "-sS", "-m", "80", "-w", "\n%{http_code}", "-X", "POST", "-H", "Content-Type: application/json", "-d", "@-", "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"], capture_output=True, text=True, input=b).stdout; c, _, code = r.rpartition("\n")
        if code == "200": return json.loads(c)["choices"][0]["message"]["content"]
        time.sleep(8 * (k + 1))
    sys.exit(f"pas de réponse ({code}) : {c[:300]}")


modele, ref, *img = sys.argv[1:]
if len(img) == 1:
    print(demander(modele, "Image 1 : référence. Image 2 : image calculée d'un film. Note sur 10 la fidélité de l'image 2 à la référence pour : homme (casquette, gilet, jean, chaussures), récepteur GNSS et mât, borne en béton, lieu (forêt, sol), lumière, réalisme photographique. Puis les trois plus gros écarts, en une phrase courte chacun. Réponds en JSON : {\"notes\": {...}, \"ecarts\": [...]}.", [ref, *img]))
else:
    q = "Image 1 : référence. Images 2 et 3 : la même scène, deux rendus différents. Réponds en JSON seulement : {\"reel\": 2 ou 3 (celle qui ressemble le plus à une vraie photographie), \"fidele\": 2 ou 3 (celle dont l'homme, ses vêtements et le matériel sont les plus proches de la référence), \"raison\": \"une phrase\"}"
    for ordre in ((0, 1), (1, 0)): r = demander(modele, q, [ref, img[ordre[0]], img[ordre[1]]]); j = json.loads(re.search(r"\{.*\}", r, re.S).group(0)); print({k: "AB"[ordre[int(j[k]) - 2]] for k in ("reel", "fidele")}, "|", j["raison"])
