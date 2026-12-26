"""Tests des allures (02, règles 2, 3, 9 et 10, tableau A bis), calculés à la main.

Lancer : python -m unittest discover tests/calcul
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skill" / "coach" / "scripts"))

from allures import commande, nom_distance, vitesse_critique  # noqa: E402
from commun import DonneeManquante  # noqa: E402

DIX = {"nom": "10 km", "date": "2026-12-06", "distance_km": 10, "duree_s": 2700, "d_plus_m": 20}


def cas(**plus):
    return {"date_plan": "2026-12-26", "objectif_a": {"sport": "route", "distance_km": 21.1},
            **plus}


class Cascade(unittest.TestCase):

    def test_10_km_en_45_min(self):
        # QS39 : 4:30/km = 100 % ; Seuil 270 / 0,95 = 284 ; VMA 270 / 1,14 = 237 ;
        # Semi 270 / 0,935 = 289 ; EF 270 / 0,80 = 337,5 → 338
        r = commande(cas(courses=[DIX]))
        self.assertEqual(r.donnees["allures"], {"EF": 338, "Seuil": 284, "Seuil haut": 270,
                                                "VMA": 237, "Semi": 289})
        self.assertIn("| Seuil | 4:44/km | 10 km du 06/12/2026, 10 km en 45 min 00 | élevée |",
                      r.ligne)
        self.assertIn("| Allure objectif @21K | 4:49/km |", r.ligne)
        # 270 / 0,97 = 278 et 270 / 0,93 = 290
        self.assertTrue(any("plage 4:38–4:50/km" in c for c in r.calculs))

    def test_allure_de_la_distance(self):
        self.assertEqual([nom_distance(d) for d in (5, 7.5, 8, 10, 21.1, 42.195)],
                         ["5 km", "5 km", "10 km", "10 km", "Semi", "Marathon"])

    def test_5_km(self):
        # 20 min = 240 s/km = 105,5 % → CS 253,2
        r = commande(cas(courses=[{**DIX, "distance_km": 5, "duree_s": 1200}]))
        self.assertEqual(r.donnees["cs_s_km"], 253)

    def test_fenetre_de_8_semaines(self):
        # 31/10 → 26/12 : 56 jours, trop vieille ; 12 semaines si entraînement continu
        vieille = {**DIX, "date": "2026-10-31"}
        with self.assertRaises(DonneeManquante):
            commande(cas(courses=[vieille]))
        self.assertEqual(commande(cas(courses=[vieille], entrainement_continu=True))
                         .donnees["confiance"], "élevée")

    def test_course_vallonnee_ecartee(self):
        # 10 m/km : contrôle seulement, l'estimation prend le relais
        r = commande(cas(courses=[{**DIX, "d_plus_m": 100}],
                         estimation={"allure": "Seuil", "s_km": 284, "source": "Garmin"}))
        self.assertEqual(r.donnees["confiance"], "faible")
        self.assertTrue(any("parcours non plat" in c for c in r.calculs))

    def test_vitesse_critique(self):
        # d = 200 + 4 t : CS 4 m/s = 4:10/km, D' 200 m
        efforts = [{"date": "2026-12-01", "duree_s": t, "distance_m": 200 + 4 * t}
                   for t in (240, 600, 1080)]
        self.assertEqual(tuple(round(x, 6) for x in vitesse_critique(
            [{"s": x["duree_s"], "m": x["distance_m"]} for x in efforts])), (4, 200))
        r = commande(cas(efforts=efforts))
        self.assertEqual((r.donnees["cs_s_km"], r.donnees["confiance"]), (250, "moyenne"))
        with self.assertRaises(DonneeManquante):        # le 3e effort dépasse 20 min
            commande(cas(efforts=efforts[:2] + [{**efforts[2], "duree_s": 1500}]))

    def test_test_avant_vitesse_critique(self):
        r = commande(cas(test={"allure": "VMA", "s_km": 237, "source": "demi-Cooper du 12/12"}))
        self.assertEqual(r.donnees["cs_s_km"], 270)     # 237 × 1,14 = 270,2

    def test_baisse_sans_donnee_recente(self):
        # CS 270 → 270 / 0,925 = 291,9
        r = commande(cas(estimation={"allure": "Seuil haut", "s_km": 270, "source": "carnet",
                                     "sans_donnee_recente": True}))
        self.assertEqual(r.donnees["cs_s_km"], 292)

    def test_refus_sans_donnee(self):
        with self.assertRaises(DonneeManquante):
            commande(cas())


class ObjectifEtCoherence(unittest.TestCase):

    def test_trail_sans_allure_objectif(self):
        r = commande({**cas(courses=[DIX]), "objectif_a": {"sport": "trail"}})
        self.assertNotIn("objectif", r.ligne)

    def test_chrono_vise(self):
        # Semi en 1 h 35 : 270,1 s/km = 100 % > 97 % ; en 1 h 42 : 290 s/km = 93 %
        e = cas(courses=[DIX])
        e["objectif_a"]["chrono_vise_min"] = 95
        self.assertTrue(any("plus rapide que les données" in s for s in commande(e).signaux))
        e["objectif_a"]["chrono_vise_min"] = 102
        self.assertEqual(commande(e).donnees["chrono_vise"], {"s_km": 290, "pct_cs": 93.1})
        self.assertEqual(commande(e).signaux, [])

    def test_ef_trop_rapide(self):
        # Allure marathon : 270 / 0,865 = 312 ; EF réelle 5:00 = 300
        a = [{"date": "2026-12-20", "duree_min": 50, "distance_km": 10, "facile": True}]
        r = commande(cas(courses=[DIX], activites=a))
        self.assertFalse(r.donnees["coherent"])
        a[0]["duree_min"] = 60
        r = commande(cas(courses=[DIX], activites=a))
        self.assertTrue(r.donnees["coherent"])
        self.assertEqual(r.donnees["allure_ef_s_km"], 360)

    def test_seance_tenue(self):
        # Seuil 284 ; tenue à 270 : 5 % plus rapide
        s = [{"date": "2026-12-15", "allure": "Seuil", "s_km": 270}]
        self.assertFalse(commande(cas(courses=[DIX], seances_tenues=s)).donnees["coherent"])
        s[0]["s_km"] = 282
        self.assertTrue(commande(cas(courses=[DIX], seances_tenues=s)).donnees["coherent"])

    def test_deux_courses(self):
        # 5 km en 21:35 et 10 km en 45:00 : ln(2700/1295)/ln 2 = 1,060
        cinq = {"nom": "5 km", "date": "2026-11-15", "distance_km": 5, "duree_s": 1295,
                "d_plus_m": 0}
        r = commande(cas(courses=[cinq, DIX]))
        self.assertEqual((r.donnees["riegel"], r.donnees["cs_s_km"]), (1.06, 270))
        self.assertTrue(any("la plus récente fixe" in c for c in r.calculs))


if __name__ == "__main__":
    unittest.main()
