"""Tests de la sortie longue (05.1, 05.3, 05.12, 03.1) sur des cas calculés à la main.

Lancer : python -m unittest discover tests/calcul
"""

import json
import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parents[1] / "skill" / "coach" / "scripts"))

from commun import DonneeManquante  # noqa: E402
from decoupage import decouper  # noqa: E402
from sortie_longue import commande  # noqa: E402

LIGNE_DECOUPAGE = (
    "Calcul du découpage : Trail des Crêtes, 30/05/2027 · semaine 1 le 21/12/2026 · N 23, "
    "affûtage 3, W 20 · 6 blocs : 2+1, 2+1, 2+1, 3+1, 3+1, 3 (dernier sans semaine allégée) · "
    "base 4 blocs, spécifique 2 blocs · rythme 3+1.")
LIGNE_SORTIE_LONGUE = (
    "Calcul de la sortie longue : départ 1 h 48 (médiane des 4 semaines au 19/12/2026) · pic "
    "visé 4 h 00 (borne : plafond 05.3) · 15 semaines de charge, 5 allégées · + 9 min par "
    "semaine en moyenne, chaque hausse ≤ 1,10 ×.")


def cas(nom):
    return json.loads((ICI / "cas" / f"{nom}.json").read_text(encoding="utf-8"))


class Trail80KmEffort(unittest.TestCase):

    def setUp(self):
        self.r = commande(cas("trail-80-km-effort"))

    def test_depart_mediane_hors_course(self):
        # semaine de la course (30/11) sautée, semaine en cours (14/12) exclue :
        # 1 h 45 (09/11), 1 h 45, 1 h 55, 1 h 50 → (105 + 110) / 2 = 107,5 (05.12, QS19, QS20)
        self.assertEqual(self.r.donnees["depart"], 108)

    def test_pic_plafond_05_3(self):
        self.assertEqual((self.r.donnees["pic"], self.r.donnees["borne"]), (240, "plafond 05.3"))

    def test_ligne_reguliere(self):
        # 05.1, QS17 : 108 + 132 × j / 15, arrondi à 5 min
        charges = [s["minutes"] for s in self.r.donnees["serie"] if s["type"] == "charge"]
        self.assertEqual(charges, [115, 125, 135, 145, 150, 160, 170, 180, 185, 195, 205,
                                   215, 220, 230, 240])

    def test_lignes_attendues(self):
        # attendues lors du test du prototype sur claude.ai (#44)
        self.assertEqual(decouper(cas("trail-80-km-effort"))[1].ligne, LIGNE_DECOUPAGE)
        self.assertEqual(self.r.ligne, LIGNE_SORTIE_LONGUE)

    def test_aucune_note_du_prototype(self):
        self.assertFalse(any("prototype" in s for s in self.r.signaux))

    def test_course_au_dela_de_1_10(self):
        self.assertTrue(any("pic au-delà de 03.1" in s for s in self.r.signaux))

    def test_deux_passages_meme_texte(self):
        self.assertEqual(self.r.texte(), commande(cas("trail-80-km-effort")).texte())


class ApresCourseA(unittest.TestCase):
    """Le même athlète, trail du 06/12 couru en A : bloc 1 en R5 (06.1, QS22)."""

    def test_bloc_1_le_4_janvier(self):
        st, _ = decouper(cas("trail-apres-course-a"))
        self.assertEqual((st["s1"].isoformat(), st["N"], st["W"], len(st["blocs"])),
                         ("2027-01-04", 21, 18, 5))

    def test_depart_de_la_reprise(self):
        r = commande(cas("trail-apres-course-a"))
        self.assertEqual(r.donnees["depart"], 75)

    def test_semaines_au_plafond_au_verdict(self):
        # 05.1, QS27 : le rattrapage atteint le pic, et le signal compte les semaines
        r = commande(cas("trail-apres-course-a"))
        self.assertFalse(r.donnees["inatteignable"])
        self.assertTrue(any(s.startswith("8 semaine(s) de charge sur 14") for s in r.signaux))

    def test_depart_de_la_reprise_exige(self):
        e = cas("trail-apres-course-a")
        del e["depart_reprise_min"]
        with self.assertRaises(DonneeManquante):
            commande(e)


class Semi(unittest.TestCase):

    def entrees(self, **kw):
        e = {"date_plan": "2027-01-03", "niveau": "intermediaire",
             "objectif_a": {"nom": "semi", "date": "2027-03-28", "sport": "route",
                            "distance_km": 21.1, "duree_estimee_min": 125},
             "allure_ef_s_km": 360,
             "activites": [{"date": "2026-12-13", "duree_min": 70},
                           {"date": "2026-12-20", "duree_min": 75},
                           {"date": "2026-12-27", "duree_min": 70},
                           {"date": "2027-01-02", "duree_min": 80}]}
        e.update(kw)
        return e

    def test_semi_et_10_km_tableau_seul(self):
        # 05.3, Q222 : semi, 110, sans les 75 % (93 min)
        r = commande(self.entrees())
        self.assertEqual((r.donnees["pic"], r.donnees["borne"]), (110, "plafond 05.3"))
        # 10 km en 45 min, confirmé : 95, pas 30
        e = self.entrees(niveau="confirme")
        e["objectif_a"].update(distance_km=10, duree_estimee_min=45)
        self.assertEqual(commande(e).donnees["pic"], 95)

    def test_borne_75_pourcent(self):
        # Q235, marathon : 31,65 km. Confirmé : à 4:45, 150,3 → 150 ; à 5:35, 176 → tableau 165 ;
        # à 3:50, 121 → 120, relevé au semi 125
        for ef, attendu in ((285, (150, "75 % de la distance")), (335, (165, "plafond 05.3")),
                            (230, (125, "75 % de la distance"))):
            e = self.entrees(niveau="confirme", allure_ef_s_km=ef)
            e["objectif_a"].update(distance_km=42.195, duree_estimee_min=165)
            r = commande(e)
            self.assertEqual((r.donnees["pic"], r.donnees["borne"]), attendu)
        # Route de 30 km : 22,5 km à 6:00 = 135
        e = self.entrees()
        e["objectif_a"].update(distance_km=30, duree_estimee_min=155)
        self.assertEqual(commande(e).donnees["pic"], 135)

    def test_marathon_sans_allure_ef_refuse(self):
        e = self.entrees()
        e["objectif_a"].update(distance_km=42.195, duree_estimee_min=225)
        del e["allure_ef_s_km"]
        with self.assertRaises(DonneeManquante):
            commande(e)

    def test_marathon_deux_sorties_au_pic(self):
        # Q241 : 170 les 2 dernières semaines de charge, pas 3
        e = self.entrees()
        e["objectif_a"].update(date="2027-05-23", distance_km=42.195, duree_estimee_min=225)
        charges = [s["minutes"] for s in commande(e).donnees["serie"] if s["type"] == "charge"]
        self.assertEqual(charges[-2:], [170, 170])
        self.assertLess(charges[-3], 170)

    def test_contrainte(self):
        r = commande(self.entrees(contrainte_weekend_min=85))
        self.assertEqual(r.donnees["pic"], 85)

    def test_depart_au_dessus_du_pic(self):
        # 05.3 est un plafond : la sortie longue redescend au pic visé
        r = commande(self.entrees(contrainte_weekend_min=60))
        self.assertEqual({s["minutes"] for s in r.donnees["serie"] if s["type"] == "charge"}, {60})

    def test_plafond_en_distance_sur_route(self):
        # 05.2, QS18 : 80 min courues à 13 km, EF à 6:00/km → plafond 14,3 km = 85 min
        e = self.entrees(allure_ef_s_km=360)
        for a in e["activites"]:
            a["distance_km"] = 13 if a["duree_min"] == 80 else 11
        r = commande(e)
        self.assertTrue(any("en distance" in c for c in r.calculs))
        self.assertTrue(any("1,10 × 13,0 km = 1 h 25" in c for c in r.calculs))

    def test_allure_ef_mediane_des_sorties_faciles(self):
        # 02.9, QS28 : 5:50, 6:00 et 6:10/km → 6:00/km
        e = self.entrees()
        del e["allure_ef_s_km"]
        for a, km in zip(e["activites"], (12, 12.5, 11.35, 13)):
            a["distance_km"] = km
        for a in e["activites"][:3]:
            a["facile"] = True
        r = commande(e)
        self.assertTrue(any("6:00/km, médiane de 3 sortie(s) facile(s)" in c for c in r.calculs))

    def test_plafond_en_duree_sans_distance(self):
        self.assertTrue(any("en durée, faute de" in c for c in commande(self.entrees()).calculs))

    def test_refus_sans_duree(self):
        e = self.entrees()
        del e["objectif_a"]["duree_estimee_min"]
        with self.assertRaises(DonneeManquante):
            commande(e)


class Affutage(unittest.TestCase):

    def test_80_puis_60_puis_aucune(self):
        # Q227, trail, T = 3 : 240 → 192 → 190 ; 144 → 145 ; rien en A-1
        serie = commande(cas("trail-80-km-effort")).donnees["serie"]
        self.assertEqual([(s["semaine"], s["type"], s["minutes"]) for s in serie[-2:]],
                         [(21, "A-3", 190), (22, "A-2", 145)])

    def test_semi_deux_semaines(self):
        # T = 2 : A-2 seule, 60 % de la dernière sortie longue de charge
        serie = commande(Semi().entrees()).donnees["serie"]
        charge = [s["minutes"] for s in serie if s["type"] == "charge"][-1]
        self.assertEqual(charge, 110)
        self.assertEqual((serie[-1]["type"], serie[-1]["minutes"]), ("A-2", 65))    # 66 → 65


class ApresUnArret(unittest.TestCase):
    """05, règle 12 (Q242) : même baisse que le volume."""

    def calcul(self, semaines, minutes=100):
        # une sortie longue par dimanche, puis `semaines` semaines sans course
        acts = [{"date": str(date(2026, 12, 27) - timedelta(days=7 * n)), "duree_min": minutes}
                for n in range(semaines, semaines + 4)]
        return commande({"date_plan": "2026-12-28", "niveau": "intermediaire",
                         "objectif_a": {"nom": "X", "date": "2027-05-16", "sport": "trail",
                                        "distance_km": 35, "d_plus_m": 1500,
                                        "duree_estimee_min": 330},
                         "activites": acts})

    def test_part_gardee(self):
        for semaines, attendu in ((0, 100), (1, 75), (2, 75), (3, 50), (4, 50), (5, 40)):
            r = self.calcul(semaines)
            self.assertEqual(r.donnees["depart"], attendu, semaines)
            self.assertEqual("d'arrêt" in r.ligne, semaines > 0)

    def test_trente_minutes_au_moins(self):
        # 40 % de 60 = 24 → 30
        self.assertEqual(self.calcul(6, 60).donnees["depart"], 30)

    def test_plafond_sans_sortie_recente(self):
        # 6 semaines : 40 min, ligne 40 + 170 / 13 = 53 → 55, plafond 1,10 × 40 = 44
        r = self.calcul(6)
        self.assertEqual(r.donnees["serie"][0]["minutes"], 44)
        # 3 semaines : la sortie du 06/12 compte encore (110 min) ; 50 + 160 / 13 = 62 → 60
        self.assertEqual(self.calcul(3).donnees["serie"][0]["minutes"], 60)


class DebutantAZero(unittest.TestCase):

    def entrees(self, niveau="debutant"):
        return {"date_plan": "2026-12-28", "niveau": niveau, "activites": [],
                "objectif_a": {"nom": "10 km", "date": "2027-03-21", "sport": "route",
                               "distance_km": 10, "duree_estimee_min": 80}}

    def test_depart_30_min(self):
        # Q221 : 30 → 65 en 9 semaines de charge ; 30 + 35 / 9 = 33,9 → 35
        r = commande(self.entrees())
        self.assertEqual((r.donnees["depart"], r.donnees["pic"]), (30, 65))
        self.assertEqual(r.donnees["serie"][0]["minutes"], 35)
        self.assertNotIn("None", r.texte())

    def test_autres_niveaux_refuses(self):
        with self.assertRaises(DonneeManquante):
            commande(self.entrees("intermediaire"))


class Tableau053(unittest.TestCase):
    """05, règle 3 (Q232–Q240) : une valeur par course et par niveau."""

    def pics(self, sport, km, duree, d_plus=0):
        valeurs = []
        for niveau in ("debutant", "intermediaire", "confirme"):
            r = commande({"date_plan": "2026-12-28", "niveau": niveau, "allure_ef_s_km": 420,
                          "objectif_a": {"nom": "X", "date": "2027-06-27", "sport": sport,
                                         "distance_km": km, "d_plus_m": d_plus,
                                         "duree_estimee_min": duree},
                          "activites": [{"date": "2026-12-20", "duree_min": 40}]})
            self.assertFalse(any("Question sur le référentiel" in s for s in r.signaux))
            self.assertEqual(any("déconseillé" in s for s in r.signaux),
                             niveau == "debutant" and (sport == "trail" or km > 42.2)
                             and km + d_plus / 100 >= 30)
            valeurs.append(r.donnees["pic"])
        return tuple(valeurs)

    def test_route(self):
        for km, duree, attendu in (
                (5, 30, (45, 65, 85)), (7.9, 50, (45, 65, 85)), (8, 50, (65, 80, 95)),
                (14.9, 90, (65, 80, 95)), (15, 90, (95, 110, 125)), (25, 150, (95, 110, 125)),
                (42.195, 270, (170, 170, 165)), (42.195, 271, (210, 210, 210))):
            self.assertEqual(self.pics("route", km, duree), attendu, km)

    def test_au_dela_du_marathon(self):
        # Q237 : lignes trail, km-effort = km + D+ / 100
        self.assertEqual(self.pics("route", 50, 330), (180, 210, 240))
        self.assertEqual(self.pics("route", 100, 700), (210, 240, 270))
        e = cas("trail-80-km-effort")
        e["objectif_a"].update(sport="route", distance_km=50)
        self.assertTrue(any("sort du référentiel" in s for s in commande(e).signaux))
        del e["objectif_a"]["d_plus_m"]
        with self.assertRaises(DonneeManquante):
            commande(e)

    def test_trail_bornes_en_km_effort(self):
        for km, d_plus, duree, attendu in (
                (12, 200, 80, (65, 80, 95)),            # 14 : sans les 75 % (60 min)
                (12, 300, 80, (120, 135, 150)),         # 15
                (24, 590, 200, (120, 135, 150)),        # 29,9
                (20, 1000, 300, (180, 210, 240)),       # 30, 5 h : tableau seul
                (35, 1500, 330, (180, 210, 240)),       # 50 : le trou des 30–40 km
                (40, 2000, 330, (180, 210, 240)),       # 60
                (40, 2010, 330, (210, 240, 270)),       # 60,1
                (35, 1500, 481, (210, 240, 270)),       # plus de 8 h
                (80, 3500, 900, (210, 240, 270)),       # 115
                (80, 3510, 900, (240, 300, 330))):      # 115,1
            self.assertEqual(self.pics("trail", km, duree, d_plus), attendu, (km, d_plus))

    def test_trail_75_pourcent(self):
        # Q234 : 48 km-effort en 4 h 15 → 191 → 190 ; 31 km-effort en 2 h 50 → 125, relevé à la
        # ligne 15–30 (120 / 135 / 150)
        self.assertEqual(self.pics("trail", 28, 255, 2000), (180, 190, 190))
        self.assertEqual(self.pics("trail", 25, 170, 600), (125, 135, 150))


if __name__ == "__main__":
    unittest.main()
