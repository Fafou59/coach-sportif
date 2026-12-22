"""Tests des zones FC et vélo (02, règles 5 à 7, tableau B), calculés à la main.

Lancer : python -m unittest discover tests/calcul
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skill" / "coach" / "scripts"))

from commun import DonneeManquante  # noqa: E402
from zones import commande  # noqa: E402

BASE = {"source": "10 km du 06/12/2026", "confiance": "elevee"}


class Zones(unittest.TestCase):

    def test_course(self):
        # LTHR 170 : 85 % = 144,5 ; 90 % = 153 ; 95 % = 161,5
        d = commande({**BASE, "sport": "course", "lthr_bpm": 170}).donnees
        self.assertEqual((d["facile_max"], d["seuil"], d["au_dessus"]), (152, [153, 169], 170))
        self.assertEqual(d["planchers"], [145, 153, 162, 170])

    def test_plafond_de_la_parole(self):
        d = commande({**BASE, "sport": "course", "lthr_bpm": 170,
                      "plafond_parole_bpm": 146}).donnees
        self.assertEqual((d["facile_max"], d["seuil"][0]), (146, 153))

    def test_velo_fc(self):
        # LTHR 160 : 69 % = 110,4 ; 84 % = 134,4 ; 95 % = 152 ; 105 % = 168
        d = commande({**BASE, "sport": "velo", "lthr_bpm": 160}).donnees
        self.assertEqual((d["facile_max"], d["seuil"], d["au_dessus"]), (134, [135, 168], 169))
        self.assertEqual(d["planchers"], [111, 135, 152, 169])

    def test_ftp_20_min(self):
        e = {**BASE, "sport": "velo", "puissance_20min_w": 211, "date": "2026-12-19",
             "date_effort": "2026-12-01"}
        d = commande(e).donnees
        self.assertEqual(d["ftp"], 200)
        self.assertEqual(d["zones"]["Z4"], [182, 211])
        with self.assertRaises(DonneeManquante):
            commande({**e, "date_effort": "2026-11-07"})

    def test_ftp_rampe(self):
        d = commande({**BASE, "sport": "velo", "puissance_1min_rampe_w": 300}).donnees
        self.assertEqual(d["ftp"], 225)

    def test_refus_sans_repere(self):
        with self.assertRaises(DonneeManquante):
            commande({**BASE, "sport": "course"})


if __name__ == "__main__":
    unittest.main()
