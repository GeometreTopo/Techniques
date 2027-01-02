import datetime as dt, json, sys, tempfile, unittest
from pathlib import Path

E = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(E / "outils"))
import commun, gestion as g

J = dt.date(2027, 1, 5)


class Gestion(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        self.dem = g.nouvelle_demande(self.d, "whatsapp", "Commune d'exemple", "SRV-05", "Bornage", J)

    def tearDown(self):
        self.tmp.cleanup()

    def test_numeros_et_dossier(self):
        self.assertEqual(self.dem, "DEM-2027-001")
        self.assertEqual(g.nouvelle_demande(self.d, "appel", "C", "SRV-07", "Visite", J), "DEM-2027-002")
        dos = g.ouvrir_dossier(self.d, self.dem, J)
        p = self.d / "dossiers" / f"{dos}.json"
        f = json.loads(p.read_text(encoding="utf-8"))
        self.assertEqual(commun.controler(f, p), [])
        self.assertEqual(f["lignes"][0]["service_id"], "SRV-05")
        with self.assertRaises(g.Refus):
            g.ouvrir_dossier(self.d, self.dem, J)

    def test_creneaux(self):
        g.ajouter_creneau(self.d, J, "09:00", "10:00", "visite")
        with self.assertRaises(g.Refus):
            g.ajouter_creneau(self.d, J, "09:30", "11:00", "appel")
        g.ajouter_creneau(self.d, J, "10:00", "11:00", "appel")
        g.reserver(self.d, J, "09:00", self.dem)
        with self.assertRaises(g.Refus):
            g.reserver(self.d, J, "09:00", self.dem)
        self.assertEqual([x["debut"] for x in g.libres(self.d, J)], ["10:00"])

    def test_reservation_heure_courte_et_statut(self):
        g.ajouter_creneau(self.d, J, "09:00", "10:00", "visite")
        g.reserver(self.d, J, "9:00", self.dem)
        self.assertEqual(g.lire(self.d / "demandes" / f"{self.dem}.json")["statut"], "rdv_planifie")

    def test_limite_999(self):
        (self.d / "demandes" / "DEM-2027-999.json").write_text("{}", encoding="utf-8")
        with self.assertRaises(g.Refus):
            g.suivant(self.d, "demandes", "DEM", 2027)

    def test_bilan(self):
        dos = g.ouvrir_dossier(self.d, self.dem, J)
        p = self.d / "dossiers" / f"{dos}.json"
        f = json.loads(p.read_text(encoding="utf-8"))
        f["lignes"][0]["montant_fcfa"] = 1000
        f["date_envoi_devis"] = "2027-01-06"
        g.ecrire(p, f)
        b = g.bilan(self.d, "2027-01")
        self.assertEqual((b["demandes"], b["devis_envoyes"], b["montant_envoye"], b["devis_acceptes"]), (1, 1, 1000, 0))
        g.bilan_pdf(b, "2027-01", self.d / "b.pdf")
        self.assertTrue((self.d / "b.pdf").read_bytes().startswith(b"%PDF"))

    def test_depot_public_refuse(self):
        with self.assertRaises(SystemExit):
            g.main([str(E / "exemples"), "libres"])


if __name__ == "__main__":
    unittest.main()
