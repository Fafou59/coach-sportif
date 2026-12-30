"""Tests du découpage (04.13) : le tableau d'exemples du référentiel.

Lancer : python -m unittest discover tests/calcul
"""

import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skill" / "coach" / "scripts"))

from commun import DonneeManquante  # noqa: E402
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
    return {"date_plan": DIMANCHE.isoformat(), "objectif_a": o, "rythme": rythme,
            "courses_recentes": []}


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

    def test_plan_fait_un_lundi(self):
        # QS20 : semaine 1 ce lundi-là, sans semaine 0
        e = entrees(10, "route", 5)
        e["date_plan"] = "2027-01-04"
        st, r = decouper(e)
        self.assertEqual((st["s1"], st["N"]), (date(2027, 1, 4), 10))
        self.assertFalse(any("Semaine 0" in c for c in r.calculs))

    def test_meme_entree_meme_sortie(self):
        e = entrees(20, "route", 42.195)
        self.assertEqual(decouper(e)[1].texte(), decouper(e)[1].texte())


class CoursesRecentes(unittest.TestCase):
    """06, règle 1 (QS22) : priorité exigée, et date du bloc 1 après une course A."""

    def entrees(self, **kw):
        e = entrees(20, "route", 42.195)
        e["date_plan"] = "2026-12-19"
        e.update(kw)
        return e

    def refus(self, mot, **kw):
        with self.assertRaises(DonneeManquante) as c:
            decouper(self.entrees(**kw))
        self.assertIn(mot, str(c.exception))

    def test_liste_exigee(self):
        self.refus("courses_recentes", courses_recentes=None)

    def test_priorite_exigee(self):
        self.refus("priorité", courses_recentes=[{"date": "2026-12-06"}])
        self.refus("priorité", activites=[{"date": "2026-12-06", "course": True}])

    def test_course_a_exige_le_bloc_1(self):
        self.refus("debut_bloc1", courses_recentes=[{"date": "2026-12-06", "priorite": "A"}])

    def test_course_a_bloc_1_en_r5(self):
        st, _ = decouper(self.entrees(
            courses_recentes=[{"date": "2026-12-06", "priorite": "A"}], debut_bloc1="2027-01-04"))
        self.assertEqual(st["s1"], date(2027, 1, 4))

    def test_bloc_1_deja_passe(self):
        # la semaine 1 ne recule pas dans le passé ; le plan part du réalisé (test_realise.py)
        course = dict(courses_recentes=[{"date": "2026-11-15", "priorite": "A"}],
                      debut_bloc1="2026-11-30")
        self.refus("activites", **course)
        st, _ = decouper(self.entrees(**course, activites=[
            {"date": f"2026-{j}", "duree_min": 120} for j in ("11-24", "12-01", "12-08", "12-15")]))
        self.assertEqual(st["s1"], date(2026, 12, 21))
        self.assertIsNotNone(st["realise"])

    def test_course_b_ne_deplace_rien(self):
        st, r = decouper(self.entrees(
            courses_recentes=[{"date": "2026-12-06", "priorite": "B"}]))
        self.assertEqual(st["s1"], date(2026, 12, 21))
        self.assertTrue(any("Course B" in s for s in r.signaux))


if __name__ == "__main__":
    unittest.main()
