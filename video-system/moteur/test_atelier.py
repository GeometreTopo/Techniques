"""Contrôle des livraisons de l'atelier : python3 moteur/test_atelier.py"""
import json, os, tempfile
from PIL import Image
from atelier import defauts, demandes

d = {"type": "images", "images": [{"nom": "1-mur"}, {"nom": "2-chute"}]}
with tempfile.TemporaryDirectory() as t:
    assert defauts(d, os.path.join(t, "absent")) == ([], ["1-mur", "2-chute"])          # rien de livré : tout manque, rien de faux
    Image.new("RGB", (1080, 1920)).save(os.path.join(t, "1-mur.jpg"))
    open(os.path.join(t, "REPONSE.md"), "w").write("la 2 n'est pas faite")
    assert "1-mur.jpg" in defauts(d, t)[0][0]                                           # une image sans son prompt
    fiche = lambda *n: json.dump([{"filename": x, "source_tool": "ImageGen", "prompt": "un mur"} for x in n], open(os.path.join(t, "manifeste.json"), "w"))
    fiche("1-mur.jpg")
    assert defauts(d, t) == ([], ["2-chute"])
    gps = Image.Exif(); gps.get_ifd(0x8825)[1] = "N"
    Image.new("RGB", (1024, 1536)).save(os.path.join(t, "2-chute.jpg"), exif=gps)       # position GPS
    Image.new("RGB", (1536, 1024)).save(os.path.join(t, "3-couchee.png"))               # image couchée
    Image.new("RGB", (1080, 1920)).save(os.path.join(t, "Nom Prénom.jpg"))              # nom de fichier refusé
    open(os.path.join(t, "4-fausse.png"), "w").write("<script>")                        # ce n'est pas une image
    fiche("1-mur.jpg", "2-chute.jpg", "3-couchee.png", "Nom Prénom.jpg", "4-fausse.png")
    mal, manque = defauts(d, t)
    assert manque == [] and len(mal) == 4 and [m.split(" :")[0] for m in mal] == ["2-chute.jpg", "3-couchee.png", "4-fausse.png", "Nom Prénom.jpg"], mal
    assert defauts({"type": "idees", "nombre": 2}, t)[1] == ["2 idées"]                 # REPONSE.md n'est pas une idée
for cle, x in demandes().items():                                                       # chaque demande du dépôt se lit
    assert x["statut"] in ("ouverte", "reçue", "à refaire") and x["pour"] and x["titre"] and (x.get("images") or x.get("nombre")), cle
print("atelier : bon")
