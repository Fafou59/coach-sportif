"""Tests de la sortie longue (05.1, 05.3, 05.12, 03.1) sur des cas calculés à la main.

PROTOTYPE (ticket #44). Lancer : python -m unittest discover tests/calcul
"""

import json
import sys
import unittest
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parents[1] / "skill" / "coach" / "scripts"))

from commun import DonneeManquante  # noqa: E402
from sortie_longue import commande  # noqa: E402


def cas(nom):
    return json.loads((ICI / "cas" / f"{nom}.json").read_text(encoding="utf-8"))


class Trail80KmEffort(unittest.TestCase):

    def setUp(self):
        self.r = commande(cas("trail-80-km-effort"))

    def test_depart_mediane_hors_course(self):
        # semaines : 1 h 45, 1 h 55, 1 h 00 (course de 2 h 30 exclue), 1 h 50 → (105 + 110) / 2
        self.assertEqual(self.r.donnees["depart"], 108)

    def test_pic_plafond_05_3(self):
        self.assertEqual((self.r.donnees["pic"], self.r.donnees["borne"]), (240, "plafond 05.3"))

    def test_course_au_dela_de_1_10(self):
        self.assertTrue(any("pic au-delà de 03.1" in s for s in self.r.signaux))

    def test_deux_passages_meme_texte(self):
        self.assertEqual(self.r.texte(), commande(cas("trail-80-km-effort")).texte())


class Semi(unittest.TestCase):

    def entrees(self, **kw):
        e = {"date_plan": "2027-01-03", "niveau": "intermediaire",
             "objectif_a": {"nom": "semi", "date": "2027-03-28", "sport": "route",
                            "distance_km": 21.1, "duree_estimee_min": 125},
             "activites": [{"date": "2026-12-13", "duree_min": 70},
                           {"date": "2026-12-20", "duree_min": 75},
                           {"date": "2026-12-27", "duree_min": 70},
                           {"date": "2027-01-02", "duree_min": 80}]}
        e.update(kw)
        return e

    def test_borne_75_pourcent(self):
        # 05.3 : milieu 1 h 45–2 h = 112,5 → 110 ; 75 % × 125 = 93,75 → 90 : 90 l'emporte
        r = commande(self.entrees())
        self.assertEqual((r.donnees["pic"], r.donnees["borne"]), (90, "75 % de la course"))

    def test_contrainte(self):
        r = commande(self.entrees(contrainte_weekend_min=85))
        self.assertEqual(r.donnees["pic"], 85)

    def test_refus_sans_duree(self):
        e = self.entrees()
        del e["objectif_a"]["duree_estimee_min"]
        with self.assertRaises(DonneeManquante):
            commande(e)


class TrouDuTableau(unittest.TestCase):

    def test_trail_35_km_refuse(self):
        e = cas("trail-80-km-effort")
        e["objectif_a"]["distance_km"] = 35
        with self.assertRaises(DonneeManquante):
            commande(e)


if __name__ == "__main__":
    unittest.main()
