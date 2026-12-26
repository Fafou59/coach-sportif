"""Tests des doses (01, règles 8 et 9) : exemples du référentiel et cas calculés à la main.

Lancer : python -m unittest discover tests/calcul
"""

import unittest

from test_paliers import cas  # ajoute aussi scripts/ au chemin
from commun import DonneeManquante, NIVEAUX
from doses import (COTE, SEUIL, SEUIL_HAUT, SPE_5, SPE_10, SPE_MARATHON, SPE_SEMI, SPE_TRAIL,
                   TABLEAU, VMA, Format, affuter, commande, depart, fmt_format, recuperation,
                   reduire, suivant, temps)


def serie(q, niveau, n=3, **kw):
    f, haut, echelle, _ = depart(q, niveau, **kw)
    sortie = [fmt_format(f)]
    for _ in range(n - 1):
        f = suivant(q, f, haut, echelle)[0]
        sortie.append(fmt_format(f))
    return sortie


def formats(r):
    return [s["minutes"] for s in r.donnees["semaines"]]


class Progression(unittest.TestCase):

    def test_exemples_du_referentiel(self):
        self.assertEqual(serie(SEUIL, "debutant", 2), ["2 × 8 min", "2 × 10 min"])
        self.assertEqual(serie(SEUIL_HAUT, "confirme", 2), ["5 × 5 min", "6 × 5 min"])
        # QS36 : haut atteint à 30 min, 2 × 12 perdrait 20 % → 2 × 15
        self.assertEqual(serie(SEUIL, "intermediaire"), ["3 × 8 min", "3 × 10 min", "2 × 15 min"])

    def test_autres_qualites(self):
        self.assertEqual(serie(VMA, "intermediaire"),
                         ["2 × 8 × 30/30", "2 × 9 × 30/30", "2 × 10 × 30/30"])
        self.assertEqual(serie(VMA, "confirme"), ["6 × 2 min", "7 × 2 min", "8 × 2 min"])
        self.assertEqual(serie(COTE, "debutant"), ["6 × 20 s", "7 × 20 s", "8 × 20 s"])
        self.assertEqual(serie(SPE_5, "intermediaire"), ["4 × 3 min", "5 × 3 min", "4 × 4 min"])
        # 30 → 36 (+20 %) → 40 (+11 %)
        self.assertEqual(serie(SPE_SEMI, "intermediaire"),
                         ["3 × 10 min", "3 × 12 min", "2 × 20 min"])
        self.assertEqual(serie(SPE_10, "intermediaire"), serie(SEUIL_HAUT, "intermediaire"))

    def test_jamais_plus_de_25_pct_ni_au_dela_du_haut(self):
        for q, (echelle, niveaux) in TABLEAU.items():
            for niveau, ligne in zip(NIVEAUX, niveaux):
                if ligne is None:
                    continue
                f, haut = ligne
                for _ in range(12):
                    g = suivant(q, f, haut, echelle)[0]
                    self.assertLessEqual(temps(g), 1.25 * temps(f) + 1e-6, (q, niveau))
                    self.assertGreaterEqual(temps(g), 0.9 * temps(f) - 1e-6, (q, niveau))
                    self.assertLessEqual(temps(g), haut, (q, niveau))
                    f = g

    def test_marathon_debutant(self):
        self.assertEqual(serie(SPE_MARATHON, "debutant", 4),
                         ["2 × 15 min", "2 × 20 min", "2 × 25 min", "2 × 25 min"])

    def test_trail(self):
        # ⌊20 / 6⌋ = 3 ; haut 30 ; fraction fixe
        self.assertEqual(serie(SPE_TRAIL, "intermediaire", fraction=6),
                         ["3 × 6 min", "4 × 6 min", "5 × 6 min"])
        # QS37 : 2 × 22 = 44 > 30 → 2 × 15
        self.assertEqual(serie(SPE_TRAIL, "intermediaire", 2, fraction=22),
                         ["2 × 15 min", "2 × 15 min"])
        self.assertEqual(serie(SPE_TRAIL, "intermediaire", 4, fraction=15, ultra=True),
                         ["2 × 15 min", "3 × 15 min", "4 × 15 min", "4 × 15 min"])
        # Séance continue : 30 → 37,5 → 35 ; 43,75 → 40 ; 45
        self.assertEqual(serie(SPE_TRAIL, "confirme", 4),
                         ["30 min en continu", "35 min en continu", "40 min en continu",
                          "45 min en continu"])

    def test_recuperations(self):
        for q, f, attendu in ((COTE, Format(6, 20), "2 min"), (COTE, Format(6, 45), "3 min"),
                              (SEUIL_HAUT, Format(4, 300), "1 min 15"),
                              (SEUIL_HAUT, Format(3, 240), "1 min"),
                              (SEUIL, Format(3, 480), "1 min 30"),      # 96 s → 90
                              (SEUIL, Format(3, 600), "2 min"),
                              (SPE_5, Format(4, 180), "3 min")):
            self.assertTrue(recuperation(q, f)[0].startswith(attendu), (q, f))


class ReductionEtAffutage(unittest.TestCase):

    def test_semi_du_referentiel(self):
        # Référence 40 min : A-2 24 min → 2 × 10 ; A-1 16 min → 2 × 8
        ref = Format(4, 600)
        self.assertEqual(fmt_format(affuter(ref, 0.6)), "2 × 10 min")
        self.assertEqual(fmt_format(affuter(ref, 0.4)), "2 × 8 min")

    def test_trail_au_moins_3_min(self):
        self.assertEqual(affuter(Format(3, 240), 0.4, True), Format(2, 180))   # 4,8 / 2 = 2,4

    def test_moyenne(self):
        self.assertEqual(fmt_format(reduire(Format(3, 480), 2 / 3)), "2 × 8 min")
        self.assertEqual(fmt_format(reduire(Format(6, 120), 2 / 3)), "4 × 2 min")

    def test_semaine_allegee(self):
        self.assertEqual(reduire(Format(6, 300), 0.6), Format(3, 300))      # 3,6 → 3
        self.assertEqual(reduire(Format(2, 900), 0.6), Format(2, 900))      # au moins 2


class Blocs(unittest.TestCase):

    def test_semi_18_semaines(self):
        # Blocs 4 (P3 Seuil haut) et 5 (P4 allure semi) ; à la carte VMA puis Seuil haut
        r = commande(cas(18, "route", 21.1, bloc=4))
        self.assertEqual(formats(r), [20, 24, 24, 16])
        self.assertEqual(r.donnees["a_la_carte"], {
            "qualite": VMA, "soutenue": "2 × 8 × 30/30", "moyenne": "2 × 5 × 30/30"})
        self.assertEqual(r.donnees["affutage"], [])
        r = commande(cas(18, "route", 21.1, bloc=5))
        self.assertEqual(formats(r), [30, 36, 40])
        # A-2 : 24 min → 1 × 20 → 2 × 12 ; Soutenue 4 × 5 × 60 % → 2 × 5 ; A-1 : 16 → 2 × 8
        self.assertEqual(r.donnees["affutage"], [
            {"semaine": "A-2", "principale": "2 × 12 min", "a_la_carte": "2 × 5 min"},
            {"semaine": "A-1", "principale": "2 × 8 min", "a_la_carte": None}])

    def test_semaine_non_tenue(self):
        r = commande(cas(18, "route", 21.1, bloc=4, non_tenues=[1]))
        self.assertEqual(formats(r), [20, 20, 24, 12])      # 4 × 6 ; 60 % : 2,4 → 2 × 6
        self.assertIn("reconduite", r.calculs[1])

    def test_10_km_vma_en_a_2(self):
        # QS38 : dernière semaine de charge, principale entière, VMA à 60 % : 2 × 4 × 30/30
        r = commande(cas(10, "route", 10, bloc=3))
        self.assertEqual(r.donnees["affutage"][0],
                         {"semaine": "A-2", "principale": None, "a_la_carte": "2 × 4 × 30/30"})
        self.assertEqual(len(r.donnees["affutage"]), 2)

    def test_marathon(self):
        # 20 % de 120 = 24 → 25 ; 30 % de 130 = 39 → 40 ; 40 % de 140 = 56 → 55
        r = commande(cas(20, "route", 42.195, bloc=5, sorties_longues_min=[120, 130, 140]))
        self.assertEqual(formats(r), [25, 40, 55])
        # 44 → 45, 33 → 35, 22 → 20, en continu
        self.assertEqual([a["principale"] for a in r.donnees["affutage"]],
                         ["45 min en continu", "35 min en continu", "20 min en continu"])
        self.assertIn("Aucune ou Légère", r.ligne)
        with self.assertRaises(DonneeManquante):
            commande(cas(20, "route", 42.195, bloc=5))

    def test_bloc_suivant_de_meme_qualite(self):
        # Confirmé, 22 semaines avant un 10 km : deux blocs P2 VMA à la suite
        e = cas(22, "route", 10, niveau="confirme", bloc=1)
        from paliers import calculer
        p = [b["palier"] for b in calculer(e)[0]["blocs_paliers"]]
        n = next(i for i in range(1, len(p)) if p[i] == p[i - 1]) + 1
        r = commande({**e, "bloc": n})
        premier = commande({**e, "bloc": n - 1})
        self.assertEqual(formats(r)[0], formats(premier)[1])
        self.assertIn(f"semaine 2 du bloc {n - 1}", r.ligne)
        # Semaine 2 réellement tenue, donnée par le coach
        r = commande({**e, "bloc": n, "depart": {"repetitions": 6, "fraction_min": 2}})
        self.assertEqual(formats(r)[0], 12)

    def test_sprints_du_bloc_1(self):
        self.assertIn("aucune séance dure à doser", commande(cas(18, "route", 21.1, bloc=1)).ligne)

    def test_allegee_avec_deux_fractions(self):
        # QS46 : 10 km, bloc 4 au Seuil : 24, 30, 2 × 15 ; allégée 18 min = 2 × 9
        r = commande(cas(18, "route", 10, bloc=4))
        self.assertEqual(formats(r), [24, 30, 30, 18])
        self.assertIn("allégée 2 × 9 min", r.ligne)

    def test_affutage_sans_palier_4(self):
        # QS47 : semi, 5 semaines : W 3, un bloc de base en sprints ; référence 3 × 10 = 30 min
        # A-2 : 18 min → 2 × 9 ; A-1 : 12 min → 2 × 6 ; pas d'à la carte sans séance dure avant
        r = commande(cas(5, "route", 21.1, bloc=1))
        self.assertEqual(r.donnees["affutage"], [
            {"semaine": "A-2", "principale": "2 × 9 min", "a_la_carte": None},
            {"semaine": "A-1", "principale": "2 × 6 min", "a_la_carte": None}])
        # Affûtage seul, sans bloc
        r = commande(cas(2, "route", 21.1, bloc=1))
        self.assertEqual([a["principale"] for a in r.donnees["affutage"]],
                         ["2 × 9 min", "2 × 6 min"])
        # Marathon : 20 % de la dernière sortie longue, 150 → 30 min ; 80 % = 24 → 25
        e = cas(6, "route", 42.195, bloc=1)
        with self.assertRaises(DonneeManquante):
            commande(e)
        r = commande({**e, "sorties_longues_min": [130, 140, 150]})
        self.assertEqual(r.donnees["affutage"][0]["principale"], "25 min en continu")
        # Débutant encore dans ses premières semaines : aucune séance dure (01.3)
        r = commande(cas(5, "route", 21.1, niveau="debutant", bloc=1))
        self.assertEqual(r.donnees["affutage"], [])

    def test_debutant_trail_long(self):
        r = commande(cas(16, "trail", 30, 1200, niveau="debutant", bloc=4))
        self.assertTrue(any("seule la sortie longue baisse" in c for c in r.calculs))

    def test_choix_de_l_athlete(self):
        r = commande(cas(18, "route", 21.1, bloc=4, principale=SEUIL, a_la_carte=COTE))
        self.assertEqual(r.donnees["qualite"], SEUIL)
        with self.assertRaises(DonneeManquante):
            commande(cas(18, "route", 21.1, bloc=4, principale=VMA, a_la_carte=VMA))
        with self.assertRaises(DonneeManquante):        # confirmé seulement
            commande(cas(18, "route", 21.1, bloc=4, principale="Endurance de vitesse"))

    def test_velo(self):
        e = cas(10, "velo", 100, bloc=3, a_la_carte=VMA)
        with self.assertRaises(DonneeManquante):
            commande(e)
        r = commande({**e, "principale": SEUIL})
        self.assertEqual(formats(r)[:2], [24, 30])
        self.assertEqual([a["semaine"] for a in r.donnees["affutage"]], ["A-1"])
        self.assertTrue(any("91–100 % FTP" in c for c in r.calculs))

    def test_course_un_mardi(self):
        # J-4 = vendredi de la semaine d'avant : aucune séance dure en A-1
        e = cas(18, "route", 21.1, bloc=5)
        from datetime import date, timedelta
        d = date.fromisoformat(e["objectif_a"]["date"])
        e["objectif_a"]["date"] = (d - timedelta(days=d.weekday() - 1)).isoformat()
        self.assertIsNone(commande(e).donnees["affutage"][-1]["principale"])


if __name__ == "__main__":
    unittest.main()
