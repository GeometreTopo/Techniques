"""Contrôle des livraisons de l'atelier : python3 moteur/test_atelier.py"""
import json, os, tempfile
from PIL import Image
from atelier import defauts, demandes, ecrire_programme

d = {"type": "images", "images": [{"nom": "1-mur"}, {"nom": "2-chute"}]}
with tempfile.TemporaryDirectory() as t:
    assert defauts(d, os.path.join(t, "absent")) == ([], ["1-mur", "2-chute"])          # rien de livré : tout manque, rien de faux
    Image.new("RGB", (1080, 1920)).save(os.path.join(t, "1-mur.jpg"))
    open(os.path.join(t, "REPONSE.md"), "w").write("la 2 n'est pas faite")
    assert "1-mur.jpg" in defauts(d, t)[0][0]                                           # une image sans son prompt
    fiche = lambda *n, note=19: json.dump([{"filename": x, "source_tool": "ImageGen", "prompt": "un mur", "fidelite": note} for x in n], open(os.path.join(t, "manifeste.json"), "w"))
    for note in (18.6, None, "20/20", 21):                                              # sous 19, sans note, ou une note qui n'en est pas une
        fiche("1-mur.jpg", note=note); assert "fidélité" in defauts(d, t)[0][0], note
    fiche("1-mur.jpg"); open(os.path.join(t, "README.md"), "w").write("lot 1")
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
soirs = {}
for cle, x in demandes().items():                                                       # chaque demande du dépôt se lit, et chaque image est décrite en entier
    assert x["statut"] in ("ouverte", "reçue", "à refaire", "en attente") and x["pour"] and x["titre"] and (x.get("images") or x.get("nombre")), cle
    assert sum(x.get("jours", {}).values()) in (0, x.get("nombre")), cle
    for i in x.get("images", []):
        assert all(i.get(k) for k in ("raconte", "camera", "cadre", "personnages", "lumiere", "mouvement")) and i["jour"] <= x["pour"], (cle, i["nom"])
        assert " m" in i["camera"] or "cm" in i["camera"], (cle, i["nom"], "caméra sans mesure")
        soirs[i["jour"]] = soirs.get(i["jour"], 0) + 1
assert max(soirs.values()) <= 4, soirs                                                  # pas plus de quatre images par soir
assert ecrire_programme(False), "PROGRAMME.md n'est plus à jour : python3 moteur/atelier.py programme"
print("atelier : bon")
