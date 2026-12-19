"""Tests du découpage (04.13) : le tableau d'exemples du référentiel.

PROTOTYPE (ticket #44). Lancer : python -m unittest discover tests/calcul
"""

import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skill" / "coach" / "scripts"))

from decoupage import decouper  # noqa: E402

DIMANCHE = date(2027, 1, 3)          # date du plan ; semaine 1 = lundi 04/01/2027


def course_en_semaine(n):
    """Dimanche de la semaine n."""
    return DIMANCHE + timedelta(days=7 * n)


def entrees(n, sport, km, d_plus=None, rythme="3+1"):
    o = {"nom": "test", "date": course_en_semaine(n).isoformat(), "sport": sport,
         "distance_km": km}
    if d_plus is not None:
        o["d_plus_m"] = d_plus
    return {"date_plan": DIMANCHE.isoformat(), "objectif_a": o, "rythme": rythme}


class ExemplesDuReferentiel(unittest.TestCase):
    """04.13, tableau « Exemples » : N · T · W · k, base, spécifique, affûtage."""

    def verifier(self, e, N, T, W, formats, base, spec):
        st, r = decouper(e)
        self.assertEqual((st["N"], st["T"], st["W"]), (N, T, W))
        self.assertEqual(r.donnees["blocs"], formats)
        self.assertEqual((st["n_base"], st["n_spec"]), (base, spec))
        self.assertIn(f"N {N}, affûtage {T}, W {W}", r.ligne)

    def test_5_km(self):
        self.verifier(entrees(10, "route", 5), 10, 1, 9, ["2+1", "2+1", "3"], 1, 2)

    def test_marathon(self):
        self.verifier(entrees(20, "route", 42.195), 20, 3, 17,
                      ["2+1", "2+1", "3+1", "3+1", "3"], 3, 2)

    def test_trail_42_km_effort(self):
        # 30 km + 1 200 m D+ = 42 km-effort
        self.verifier(entrees(16, "trail", 30, 1200), 16, 3, 13,
                      ["2+1", "2+1", "3+1", "3"], 2, 2)

    def test_semi_apres_marathon(self):
        e = entrees(10, "route", 21.1)
        e["debut_bloc1"] = (DIMANCHE + timedelta(days=1)).isoformat()
        self.verifier(e, 10, 2, 8, ["2+1", "2+1", "2"], 1, 2)


class CasLimites(unittest.TestCase):

    def test_affutage_seul(self):
        st, r = decouper(entrees(3, "route", 42.195))
        self.assertEqual((st["W"], st["blocs"]), (0, []))

    def test_un_bloc_en_base(self):
        st, _ = decouper(entrees(4, "route", 21.1))   # W = 2
        self.assertEqual((st["n_base"], st["n_spec"]), (1, 0))

    def test_rythme_2_plus_1(self):
        st, r = decouper(entrees(10, "route", 5, rythme="2+1"))  # W = 9, k = 4
        self.assertEqual(r.donnees["blocs"], ["1+1", "1+1", "2+1", "2"])

    def test_semaine_0(self):
        e = entrees(10, "route", 5)
        e["date_plan"] = "2026-12-30"      # mercredi
        st, r = decouper(e)
        self.assertEqual(st["s1"], date(2027, 1, 4))
        self.assertTrue(any("Semaine 0" in c for c in r.calculs))

    def test_meme_entree_meme_sortie(self):
        e = entrees(20, "route", 42.195)
        self.assertEqual(decouper(e)[1].texte(), decouper(e)[1].texte())


if __name__ == "__main__":
    unittest.main()
