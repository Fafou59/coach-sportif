"""Tests de la reprise après course (06, règle 1), calculés à la main.

Lancer : python -m unittest discover tests/calcul
"""

import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skill" / "coach" / "scripts"))

from commun import DonneeManquante  # noqa: E402
from reprise import commande  # noqa: E402

DIMANCHE = date(2026, 11, 22)
SEMAINE = {"mercredi": "principale", "vendredi": "ef", "dimanche": "sortie_longue"}


def cas(sport="route", km=21.1, jour=DIMANCHE, volume=40, longue=90, **plus):
    """Références voulues : `volume` km et `longue` min sur 4 semaines avant les 3 dernières.

    Les 3 dernières semaines (celle de course comprise) portent des valeurs aberrantes, qui
    doivent être ignorées.
    """
    lu = jour - timedelta(days=jour.weekday())
    acts = []
    for n in range(7):
        s = lu - timedelta(days=7 * n)
        v, sl = (volume, longue) if n >= 3 else (90, 300)
        sl_km = sl / 6
        acts += [{"date": (s + timedelta(days=1)).isoformat(),
                  "duree_min": (v - sl_km) * 6 if sport == "trail" else 30,
                  "distance_km": v - sl_km},
                 {"date": (s + timedelta(days=5)).isoformat(), "duree_min": sl,
                  "distance_km": sl_km}]
    e = {"date_plan": (jour + timedelta(days=1)).isoformat(), "niveau": "intermediaire",
         "allure_ef_s_km": 360, "semaine_type": SEMAINE, "activites": acts,
         "course": {"nom": "Course", "date": jour.isoformat(), "sport": sport,
                    "distance_km": km, "duree_min": 200, "d_plus_m": 0, "priorite": "A"}}
    for c, v in plus.items():
        if c in ("priorite", "rpe", "d_plus_m", "duree_min"):
            e["course"][c] = v
        else:
            e[c] = v
    return e


def volumes(r):
    return [s.get("volume_km", s.get("volume_min")) for s in r.donnees["semaines"]]


def longues(r):
    return [s["sortie_longue_min"] for s in r.donnees["semaines"]]


class CourseA(unittest.TestCase):

    def test_semi_exemple_du_bilan(self):
        # bilan.md : 40 km → 24, 26, bloc 1 à 30 le 07/12 ; intensité le 02/12
        # SL de référence 90 → R2 : 58,5 → 60 ; EF de R2 : (26 − 10) / 2 = 8 km = 48 → 50 min
        r = commande(cas())
        self.assertEqual(volumes(r), [24, 26, 30])
        self.assertEqual(longues(r), [None, 60, 60])
        self.assertEqual(r.donnees["debut_bloc1"], "2026-12-07")
        self.assertEqual(r.donnees["retour_intensite"], "2026-12-02")
        self.assertEqual([x["minutes"] for x in r.donnees["semaines"][1]["ef"]], [50, 50])
        # R1 : mercredi (J+3), vendredi, dimanche ; 24 / 3 = 8 km → 50 min
        self.assertEqual([x["date"] for x in r.donnees["semaines"][0]["ef"]],
                         ["2026-11-25", "2026-11-27", "2026-11-29"])
        self.assertEqual(r.donnees["semaine_en_cours"], "R1")

    def test_10_km(self):
        # J+5 = vendredi 27/11 : la principale du mercredi tombe avant → R2 = bloc 1
        r = commande(cas(km=10))
        self.assertEqual((volumes(r), longues(r)), ([28, 30], [None, 70]))   # 67,5 → 70
        self.assertEqual(r.donnees["retour_intensite"], "2026-12-02")
        self.assertEqual(r.donnees["semaines"][1]["seance_dure"]["format"], "3 × 4 min au Seuil")
        # principale le samedi : R1
        st = {"samedi": "principale", "mercredi": "ef", "dimanche": "sortie_longue"}
        self.assertEqual(commande(cas(km=10, semaine_type=st)).donnees["retour_intensite"],
                         "2026-11-28")

    def test_marathon(self):
        # 50 km, SL 2 h 00 : ≤ 15, 27,5 → 28, 30, 35, bloc 1 37,5 → 38 ≤ 1,30 × 30 = 39
        # SL : 66 → 65 ; ⚡ 72 → 70 ≤ 71,5 ; R4 84, volume +17 % → 1,10 × 70 = 77 → 75
        r = commande(cas(km=42.195, volume=50, longue=120))
        self.assertEqual(volumes(r), [15, 28, 30, 35, 38])
        self.assertEqual(longues(r), [None, 65, 70, 75, 75])
        self.assertEqual(r.donnees["debut_bloc1"], "2026-12-21")
        self.assertEqual(r.donnees["retour_intensite"], "2026-12-09")
        self.assertTrue(any("footings" in s for s in r.signaux))
        # R4, après le retour de l'intensité : Seuil à la dose de départ (QS44)
        self.assertEqual(r.donnees["semaines"][3]["seance_dure"]["format"], "3 × 8 min au Seuil")
        # J+6 = samedi : il ne reste que le dimanche
        self.assertEqual([x["date"] for x in r.donnees["semaines"][0]["ef"]], ["2026-11-29"])

    def test_footings_du_marathon(self):
        # 3 × 30 min = 15 km = plafond ; J+2, J+4, J+6
        r = commande(cas(km=42.195, volume=50, longue=120, footings=True))
        self.assertTrue(any("3 footing(s) de 30 min : 24/11/2026, 26/11/2026, 28/11/2026" in c
                            for c in r.calculs))
        self.assertEqual(r.donnees["semaines"][0]["ef"], [])

    def test_ultra(self):
        # En durée (Q220) : 60 km à 6:00 = 360 min : ≤ 36 → 35, 90, 198 → 200, 216 → 215,
        # 252 → 250, bloc 1 270 ≤ 1,30 × 215
        # SL : 45, 99 → 60 (R3), ⚡ 108 → 66 → 65, R5 +17 % → 71,5 → 70
        r = commande(cas("trail", 70, volume=60, longue=180, duree_min=600, footings=False))
        self.assertEqual(volumes(r), [35, 90, 200, 215, 250, 270])
        self.assertIn("pour un plan en km : référence 60 km, bloc 1 45 km", r.ligne)
        self.assertEqual(longues(r), [None, 45, 60, 65, 70, 70])
        self.assertEqual(r.donnees["ef_des"], "2026-12-04")
        self.assertEqual(r.donnees["debut_bloc1"], "2026-12-28")

    def test_ultra_haut(self):
        r = commande(cas("trail", 70, volume=60, longue=180, haut_fourchettes=True,
                         footings=False))
        # ≤ 35, 36 → 35, 180, 198 → 195 (≤ 1,10 × 180 = 198), 223 → 225, 252 → 250, 270
        self.assertEqual(volumes(r), [35, 35, 180, 195, 225, 250, 270])
        self.assertEqual(r.donnees["ef_des"], "2026-12-06")
        self.assertEqual(r.donnees["debut_bloc1"], "2027-01-04")

    def test_trail_sans_distance(self):
        # Q220 : la durée suffit ; ni allure EF, ni distance des séances
        e = cas("trail", 24, d_plus_m=1000, volume=50, longue=120)
        del e["allure_ef_s_km"]
        for a in e["activites"]:
            del a["distance_km"]
        r = commande(e)
        self.assertEqual(volumes(r)[-1], 225)            # 75 % de 300 min
        self.assertNotIn("plan en km", r.ligne)

    def test_trail_en_km_effort(self):
        # 06.1 : 34 km-effort le 06/12/2026 → ligne marathon, bloc 1 le 04/01/2027
        r = commande(cas("trail", 24, jour=date(2026, 12, 6), d_plus_m=1000))
        self.assertEqual(r.donnees["categorie"], "marathon")
        self.assertEqual(r.donnees["debut_bloc1"], "2027-01-04")
        self.assertEqual(commande(cas("trail", 20, d_plus_m=900)).donnees["categorie"], "semi")
        self.assertEqual(commande(cas("trail", 40, d_plus_m=1000, duree_min=490))
                         .donnees["categorie"], "ultra")

    def test_debutant(self):
        with self.assertRaises(DonneeManquante):        # séances dures au plan ou non
            commande(cas(niveau="debutant"))
        r = commande(cas(niveau="debutant", seances_dures=False))
        self.assertIsNone(r.donnees["retour_intensite"])
        self.assertEqual(volumes(r), [24, 26, 30])

    def test_ef_ramenee_a_la_sortie_longue(self):
        # R1 : 60 % de 60 = 36 km sur 3 jours = 72 → 70 min > SL de R2 (58,5 → 60)
        r = commande(cas(volume=60))
        self.assertEqual({x["minutes"] for x in r.donnees["semaines"][0]["ef"]}, {60})
        self.assertTrue(any("volume du tableau n'est pas atteint" in s for s in r.signaux))

    def test_cyclosportive(self):
        # Dimanche : J+7 est un dimanche → lundi 30/11 ; lundi : J+7 est un lundi
        c = {"date": "2026-11-22", "sport": "velo", "priorite": "A"}
        d = commande({"date_plan": "2026-11-23", "niveau": "confirme", "course": c}).donnees
        self.assertEqual((d["retour_intensite"], d["debut_bloc1"]), ("2026-11-28", "2026-11-30"))
        c["date"] = "2026-11-23"
        d = commande({"date_plan": "2026-11-24", "niveau": "confirme", "course": c}).donnees
        self.assertEqual(d["debut_bloc1"], "2026-11-30")

    def test_refus(self):
        e = cas()
        del e["course"]["priorite"]
        with self.assertRaises(DonneeManquante):
            commande(e)
        e = cas()
        del e["allure_ef_s_km"]
        with self.assertRaises(DonneeManquante):
            commande(e)


class CourseBouC(unittest.TestCase):

    def test_semi_b(self):
        # J+6 = samedi 28/11 → mercredi 02/12 ; 40 × 0,7 = 28
        d = commande(cas(priorite="B", volumes_prevus_km=[40])).donnees
        self.assertEqual(d["retour_intensite"], "2026-12-02")
        self.assertEqual(d["recuperation"], [{"lundi": "2026-11-23", "volume_km": 28}])

    def test_cyclosportive_b(self):
        # QS43 : J+5 = vendredi 27/11 → mercredi 02/12 ; une semaine à −30 %
        d = commande(cas("velo", priorite="B", volumes_prevus_km=[200])).donnees
        self.assertEqual(d["retour_intensite"], "2026-12-02")
        self.assertEqual(d["recuperation"], [{"lundi": "2026-11-23", "volume_km": 140}])

    def test_marathon_b(self):
        # J+13 = samedi 05/12 → mercredi 09/12 ; deux semaines
        e = dict(km=42.195, priorite="B", volumes_prevus_km=[50, 40])
        d = commande(cas(rpe=7, **e)).donnees
        self.assertEqual(d["retour_intensite"], "2026-12-09")
        self.assertEqual([x["volume_km"] for x in d["recuperation"]], [35, 28])
        with self.assertRaises(DonneeManquante):         # effort perçu exigé
            commande(cas(**e))

    def test_ultra_b_effort_9(self):
        # J+18 = jeudi 10/12 → mercredi 16/12 ; RPE 9 : R4 = lundi 14/12 → mercredi 16/12
        # principale le vendredi : 11/12 contre 18/12
        st = {"mercredi": "ef", "vendredi": "principale", "dimanche": "sortie_longue"}
        e = dict(sport="trail", km=70, priorite="B", volumes_prevus_min=[360, 300], semaine_type=st)
        self.assertEqual([x["volume_min"] for x in commande(cas(rpe=7, **e)).donnees["recuperation"]],
                         [250, 210])                     # 252 → 250
        self.assertEqual(commande(cas(rpe=7, **e)).donnees["retour_intensite"], "2026-12-11")
        self.assertEqual(commande(cas(rpe=9, **e)).donnees["retour_intensite"], "2026-12-18")

    def test_course_c(self):
        self.assertIn("aucune reprise", commande(cas(priorite="C")).ligne)


if __name__ == "__main__":
    unittest.main()
