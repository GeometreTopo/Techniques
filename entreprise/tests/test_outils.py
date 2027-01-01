import copy, datetime as dt, json, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "outils"))
import commun, devis, relances

EX = Path(__file__).resolve().parents[1] / "exemples/clients/DOS-0000-001.json"


class Outils(unittest.TestCase):
    def setUp(self):
        self.f = json.loads(EX.read_text(encoding="utf-8"))

    def dues(self, jours, **maj):
        f = {**self.f, **maj}
        return relances.dues([(EX, f)], dt.date(2027, 1, 2) + dt.timedelta(jours))

    def test_paliers(self):
        self.assertEqual(self.dues(2), [])
        self.assertEqual(self.dues(3)[0][1], 3)
        self.assertEqual(self.dues(9)[0][1], 7)
        self.assertEqual(self.dues(9, relances_faites=[7]), [])
        self.assertEqual(self.dues(20, statut="accepte"), [])

    def test_exemple_valide(self):
        self.assertEqual(commun.controler(self.f, EX), [])
        self.assertEqual(devis.manques(self.f), [])

    def test_montant_absent_ou_faux(self):
        for m in (None, 0, -5, "1000", True):
            f = copy.deepcopy(self.f)
            f["lignes"][0]["montant_fcfa"] = m
            self.assertTrue(devis.manques(f), m)

    def test_fiche_reelle_refusee_dans_le_depot(self):
        self.assertTrue(commun.controler({**self.f, "fictif": False}, EX))

    def test_pdf(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "d.pdf"
            self.assertEqual(devis.produire(self.f, p, dt.date(2027, 1, 2)), 21000)
            self.assertTrue(p.read_bytes().startswith(b"%PDF"))


if __name__ == "__main__":
    unittest.main()
