"""Tests des paliers (04, règles 11 à 13) : exemples du tableau de 04.13 et cas limites.

Lancer : python -m unittest discover tests/calcul
"""

import unittest

from test_decoupage import DIMANCHE, entrees  # ajoute aussi scripts/ au chemin
from datetime import timedelta

from commun import DonneeManquante
from paliers import calculer, categorie, fraction_trail


def cas(n, sport, km, d_plus=0, niveau="intermediaire", **kw):
    e = entrees(n, sport, km, d_plus)
    e["niveau"] = niveau
    if sport == "trail":
        e["objectif_a"].update(duree_estimee_min=300, montees_min=[10, 14, 12])
    e["objectif_a"].update(kw.pop("objectif", {}))
    e.update(kw)
    return e


def qualites(e):
    return [b["qualite"] for b in calculer(e)[0]["blocs_paliers"]]


class ExemplesDuReferentiel(unittest.TestCase):

    def test_5_km(self):
        self.assertEqual(qualites(cas(10, "route", 5)), [None, "Seuil", "Effort spécifique"])

    def test_5_km_confirme(self):
        self.assertEqual(qualites(cas(10, "route", 5, niveau="confirme")),
                         ["VMA", "Seuil", "Effort spécifique"])

    def test_marathon(self):
        e = cas(20, "route", 42.195)
        self.assertEqual(qualites(e), [None, "Puissance en côte", "VMA", "Seuil",
                                       "Effort spécifique"])
        self.assertIn("en fin de sortie longue", calculer(e)[1].ligne)

    def test_trail_42_km_effort(self):
        e = cas(16, "trail", 30, 1200)
        st, r = calculer(e)
        self.assertEqual(qualites(e), [None, "VMA", "Seuil", "Effort spécifique"])
        self.assertEqual(st["blocs_paliers"][1]["principale"], "VMA, côte (≈ 6–10 %)")
        self.assertEqual(st["fraction"], 12)

    def test_semi_apres_marathon(self):
        e = cas(10, "route", 21.1, debut_bloc1=(DIMANCHE + timedelta(days=1)).isoformat(),
                courses_recentes=[{"date": "2026-12-06", "priorite": "A"}])
        self.assertEqual(qualites(e), ["VMA", "Seuil haut", "Effort spécifique"])


class Regles(unittest.TestCase):

    def test_a_la_carte_palier_precedent_meme_retire(self):
        b = calculer(cas(10, "route", 5, niveau="confirme"))[0]["blocs_paliers"]
        self.assertEqual([x["a_la_carte"] for x in b],
                         ["Puissance en côte, côte", "VMA, plat", "Seuil, plat"])

    def test_a_la_carte_limitee_au_palier_4_du_marathon(self):
        b = calculer(cas(20, "route", 42.195))[0]["blocs_paliers"]
        self.assertEqual(b[-1]["a_la_carte"], "Aucune ou Légère")

    def test_fraction(self):
        self.assertEqual(fraction_trail([45, 50], 80)[0], 30)
        self.assertIsNone(fraction_trail([2, 2.5], 25)[0])
        self.assertIsNone(fraction_trail([], 25)[0])
        self.assertEqual(fraction_trail("inconnues", 25)[0], 4)
        self.assertEqual(fraction_trail("inconnues", 42)[0], 8)

    def test_categories(self):
        self.assertEqual([categorie(x) for x in (4, 5, 15, 30, 31)],
                         ["plat", "vallonné", "accidenté", "accidenté", "montagne"])

    def test_cote_accessible_trop_courte(self):
        _, r = calculer(cas(16, "trail", 30, 1200, cote_accessible_min=5))
        self.assertTrue(any("montées enchaînées" in s for s in r.signaux))

    def test_debutant_trail_long_sans_seance_dure(self):
        b = calculer(cas(16, "trail", 30, 1200, niveau="debutant"))[0]["blocs_paliers"]
        self.assertEqual([x["palier"] for x in b], [None] * 4)
        self.assertEqual(b[-1]["principale"], "sortie longue avec D+")

    def test_ligne_carnet(self):
        self.assertEqual(
            calculer(cas(16, "trail", 30, 1200))[1].ligne,
            "Calcul des paliers : 42 km-effort, montagne, intermédiaire · base 2 blocs : bloc 1 "
            "sprints en côte, bloc 2 P2 VMA · spécifique 2 blocs : bloc 3 P3 Seuil, bloc 4 P4 "
            "Effort spécifique (12 min (médiane de 3 montée(s))) · à la carte : palier précédent "
            "· affûtage : effort spécifique + Seuil.")

    def test_allure_objectif_5_ou_10_km(self):
        # 04.12, QS39 : 5 km jusqu'à 7,5 km, 10 km au-delà
        self.assertIn("allure 5 km", calculer(cas(10, "route", 7.5))[1].ligne)
        self.assertIn("allure 10 km", calculer(cas(10, "route", 8))[1].ligne)

    def test_debutant_six_semaines_sans_seance_dure(self):
        # 01.3, QS34 : semi en 16 semaines, W 14 = 2+1, 3+1, 3+1, 3 ; bloc 2 en sem. 4, 3 en sem. 8
        b = calculer(cas(16, "route", 21.1, niveau="debutant"))[0]["blocs_paliers"]
        self.assertEqual([x["palier"] for x in b], [None, None, 3, 4])
        self.assertEqual({x["a_la_carte"] for x in b}, {None})

    def test_nouveau_decoupage(self):
        # 04.13, point 7 : 2 blocs de base faits (P1 au bloc 2), il en reste 3 (W 11)
        faits = [{"phase": "base", "palier": None, "semaines": 3},
                 {"phase": "base", "palier": 1, "semaines": 3}]
        st, r = calculer(cas(14, "route", 42.195, blocs_faits=faits))
        self.assertEqual([(x["bloc"], x["palier"]) for x in st["blocs_paliers"]],
                         [(3, 2), (4, 3), (5, 4)])
        self.assertIn("bloc 3 P2 VMA", r.ligne)

    def test_dernier_bloc_apres_la_base_est_specifique(self):
        # QS51 : 6 semaines avant un marathon, W 3 = un bloc, après un bloc de base
        faits = [{"phase": "base", "palier": 2, "semaines": 4}]
        st, _ = calculer(cas(6, "route", 42.195, blocs_faits=faits))
        self.assertEqual([(x["bloc"], x["phase"], x["palier"]) for x in st["blocs_paliers"]],
                         [(2, "spécifique", 4)])

    def test_jamais_de_retour_en_base(self):
        # QS35 : un seul bloc restant après un bloc spécifique fait
        faits = [{"phase": "base", "palier": 2, "semaines": 4},
                 {"phase": "specifique", "palier": 3, "semaines": 4}]
        st, _ = calculer(cas(6, "route", 42.195, blocs_faits=faits))
        self.assertEqual([(x["phase"], x["palier"]) for x in st["blocs_paliers"]],
                         [("spécifique", 4)])

    def test_refus(self):
        with self.assertRaises(DonneeManquante):      # montées ni données ni « inconnues »
            calculer(cas(16, "trail", 30, 1200, objectif={"montees_min": None}))


if __name__ == "__main__":
    unittest.main()
