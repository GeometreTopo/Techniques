"""Second avis sur la fidélité : Gemini (offre gratuite) compare une image du film à l'image de référence. Seulement des images destinées au public.

  python3 juge.py gemini-3.5-flash REFERENCE.jpg IMAGE.jpg        (la clé est ajoutée par le proxy ; en cas de réponse 503, changer de modèle ou réessayer)"""
import base64, io, json, subprocess, sys
from PIL import Image
def b64(f, m=900): i=Image.open(f).convert("RGB"); i.thumbnail((m,m)); o=io.BytesIO(); i.save(o,"JPEG",quality=88); return "data:image/jpeg;base64,"+base64.b64encode(o.getvalue()).decode()
modele, ref, img = sys.argv[1:4]
q="Image 1 : référence. Image 2 : image calculée d'un film. Note sur 10 la fidélité de l'image 2 à la référence pour : homme (casquette, gilet, jean, chaussures), récepteur GNSS et mât, borne en béton, lieu (forêt, sol), lumière, réalisme photographique. Puis cite les trois écarts les plus visibles, du plus gênant au moins gênant, en une phrase courte chacun. Réponds en français, en JSON : {\"notes\": {...}, \"ecarts\": [...]}. Sois sévère."
b={"model":modele,"messages":[{"role":"user","content":[{"type":"text","text":q},{"type":"image_url","image_url":{"url":b64(ref)}},{"type":"image_url","image_url":{"url":b64(img)}}]}]}
r=subprocess.run(["curl","-sS","-m","80","-w","\n%{http_code}","-X","POST","-H","Content-Type: application/json","-d","@-","https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"],capture_output=True,text=True,input=json.dumps(b)).stdout; c,code=r.rsplit("\n",1); print(modele,code); d=json.loads(c); print(d["choices"][0]["message"]["content"] if code=="200" else c[:500])
