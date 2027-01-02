import copy, datetime as dt, json, sys, tempfile, unittest
from pathlib import Path

E = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(E / "outils"))
import commun, devis, rapport


def lire(p):
    return json.loads((E / p).read_text(encoding="utf-8"))


class Documents(unittest.TestCase):
    def test_en_lettres(self):
        cas = {1: "un", 21: "vingt et un", 71: "soixante et onze", 80: "quatre-vingts",
               81: "quatre-vingt-un", 91: "quatre-vingt-onze", 99: "quatre-vingt-dix-neuf", 100: "cent",
               200: "deux cents", 201: "deux cent un", 1000: "mille", 1001: "mille un",
               80000: "quatre-vingt mille", 200000: "deux cent mille", 400000: "quatre cent mille",
               1000000: "un million", 200000000: "deux cents millions",
               2500080: "deux millions cinq cent mille quatre-vingts"}
        for n, attendu in cas.items():
            self.assertEqual(commun.en_lettres(n), attendu, n)

    def test_echeancier(self):
        f = lire("exemples/clients/DOS-0000-001.json")
        self.assertEqual(devis.echeances(400000, f["echeancier"]), [200000, 100000, 100000])
        self.assertEqual(sum(devis.echeances(21001, f["echeancier"])), 21001)
        g = copy.deepcopy(f)
        g["echeancier"][0]["pourcent"] = 40
        self.assertTrue(devis.manques(g))

    def test_echeancier_sans_libelle(self):
        f = lire("exemples/clients/DOS-0000-001.json")
        f["echeancier"] = [{"pourcent": 100}]
        self.assertTrue(devis.manques(f))

    def test_acceptation_datee(self):
        f = dict(lire("exemples/clients/DOS-0000-001.json"), statut="accepte")
        chemin = E / "exemples/clients/DOS-0000-001.json"
        self.assertTrue(commun.controler(f, chemin))
        self.assertEqual(commun.controler(dict(f, date_acceptation="2027-01-03"), chemin), [])

    def test_modele_sans_montant_refuse(self):
        self.assertTrue(devis.manques(lire("modeles/proforma-morcellement.json")))

    def test_pdf(self):
        with tempfile.TemporaryDirectory() as d:
            f = lire("exemples/clients/DOS-0000-001.json")
            self.assertEqual(devis.produire(f, Path(d) / "a.pdf", dt.date(2027, 1, 2)), 21000)
            src = E / "exemples/rapports/RAP-0000-001.json"
            r = lire("exemples/rapports/RAP-0000-001.json")
            self.assertEqual(rapport.manques(r, src), [])
            rapport.produire(r, src, Path(d) / "b.pdf")
            self.assertTrue((Path(d) / "b.pdf").read_bytes().startswith(b"%PDF"))


if __name__ == "__main__":
    unittest.main()
