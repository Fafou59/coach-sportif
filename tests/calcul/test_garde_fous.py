"""Tests des garde-fous de volume (03, règles 1, 2, 6, 8 et 10), calculés à la main.

Lancer : python -m unittest discover tests/calcul
"""

import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skill" / "coach" / "scripts"))

from commun import DonneeManquante  # noqa: E402
from garde_fous import commande  # noqa: E402

LUNDI = date(2026, 11, 16)


def semaine(rang, courtes, longue, dures=1):
    """Semaine `rang` (0 = contrôlée) : deux sorties courtes (min) et une longue, à 6:00/km."""
    lu = LUNDI + timedelta(days=7 * rang)
    return [{"date": (lu + timedelta(days=j)).isoformat(), "duree_min": m, "distance_km": m / 6,
             "dure": n < dures}
            for n, (j, m) in enumerate(((1, courtes), (3, courtes), (6, longue)))]


def cas(controlee, passees, types=None, type_="pleine", **plus):
    return {"niveau": "intermediaire", "terrain": "route",
            "activites": [a for s in passees for a in s],
            "types_semaines": {(LUNDI + timedelta(days=7 * r)).isoformat(): t
                               for r, t in (types or {}).items()},
            "semaines": [{"lundi": LUNDI.isoformat(), "type": type_, "seances": controlee}], **plus}


class GardeFous(unittest.TestCase):

    def test_exemple_du_bilan(self):
        # SL 1 h 20 ≤ 1,10 × 1 h 15 = 1 h 22 ; trail en durée (Q220) : 228 → 276 min = +21 %
        r = commande(cas(semaine(0, 98, 80), [semaine(-2, 76.5, 75), semaine(-1, 87, 75)],
                         terrain="trail"))
        texte = "\n".join(r.calculs)
        self.assertIn("cumul sur 2 semaines : 3 h 48 (sem. du 02/11/2026) → 4 h 36 = +21 % ✅", texte)
        # la plus longue séance est celle de 1 h 38 : au-dessus de 1,10 × 1 h 27 = 1 h 35
        self.assertFalse(r.donnees["respectes"])
        r = commande(cas(semaine(0, 50, 80), [semaine(-2, 50, 75), semaine(-1, 50, 75)],
                         terrain="trail"))
        self.assertIn("1 h 20 ≤ 1,10 × 1 h 15 (sortie du 08/11/2026) = 1 h 22 ✅", r.calculs[1])
        self.assertTrue(r.donnees["respectes"])

    def test_plafond_depasse(self):
        # 10 km max sur 30 jours : 12 km > 11 km ; 14 km : alerte forte ; 21 km : plus du double
        passees = [semaine(-2, 40, 60), semaine(-1, 40, 60)]
        for longue, texte in ((72, "ramener à 11 km"), (84, "alerte forte"),
                              (126, "plus du double")):
            r = commande(cas(semaine(0, 40, longue), passees))
            self.assertTrue(any(texte in s for s in r.signaux), texte)

    def test_plafond_au_dela_de_30_jours(self):
        # La sortie de 2 h du 18/10 est à 35 jours du 22/11 : elle ne compte plus
        vieille = [{"date": "2026-10-18", "duree_min": 120, "distance_km": 20, "dure": False}]
        r = commande(cas(semaine(0, 40, 72), [vieille, semaine(-2, 40, 60), semaine(-1, 40, 60)]))
        self.assertFalse(r.donnees["respectes"])

    def test_semaine_allegee_jamais_reference(self):
        # N-1 et N-2 : allégée en N-1 → hausses face à N-2 ; allégée en N-2 → cumul face à N-3
        passees = [semaine(-3, 60, 90), semaine(-2, 60, 90), semaine(-1, 35, 70)]
        r = commande(cas(semaine(0, 60, 95), passees, {-1: "allegee"}))
        self.assertTrue(r.donnees["respectes"])
        self.assertIn("face à la semaine du 02/11/2026", r.calculs[3])
        passees = [semaine(-3, 60, 90), semaine(-2, 35, 70), semaine(-1, 60, 90)]
        r = commande(cas(semaine(0, 60, 95), passees, {-2: "allegee"}))
        self.assertIn("dernière semaine pleine d'avant", r.calculs[2])

    def test_cumul_depasse(self):
        # 20 km → 27 km = +35 %, plafond 26 km
        r = commande(cas(semaine(0, 52, 58), [semaine(-2, 30, 60), semaine(-1, 45, 60)]))
        self.assertTrue(any("+35 % ❌ : plafond 26 km" in s for s in r.signaux))

    def test_une_seule_hausse_forte(self):
        # volume 25 → 27,7 km (+11 %) et une séance dure de plus : 2 hausses fortes
        passees = [semaine(-2, 45, 60), semaine(-1, 45, 60)]
        r = commande(cas(semaine(0, 50, 66, dures=2), passees))
        self.assertEqual(len(r.donnees["semaines"][0]["hausses_fortes"]), 2)
        r = commande(cas(semaine(0, 50, 66), passees))
        self.assertEqual(len(r.donnees["semaines"][0]["hausses_fortes"]), 1)
        self.assertTrue(r.donnees["respectes"])

    def test_sortie_longue_de_plus_de_15_min(self):
        # 3 h 00 → 3 h 17 : +9 %, mais +17 min
        passees = [semaine(-2, 45, 180), semaine(-1, 45, 180)]
        r = commande(cas(semaine(0, 45, 197), passees))
        self.assertEqual(len(r.donnees["semaines"][0]["hausses_fortes"]), 1)

    def test_denivele(self):
        # QS48 : 3 × 200 = 600 m ; 690 m = +15 % ; 720 m = +20 %, hausse forte
        def avec(s, d):
            return [{**x, "d_plus_m": d} for x in s]
        passees = [avec(semaine(-2, 45, 60), 200), avec(semaine(-1, 45, 60), 200)]
        for d, n in ((230, 0), (240, 1)):
            r = commande(cas(avec(semaine(0, 45, 60), d), passees, terrain="trail"))
            self.assertEqual(len(r.donnees["semaines"][0]["hausses_fortes"]), n)
        # D+ et séance dure de plus : deux hausses fortes
        r = commande(cas(avec(semaine(0, 45, 60, dures=2), 240), passees, terrain="trail"))
        self.assertFalse(r.donnees["respectes"])

    def test_reprise(self):
        # 06.1 : semaine sans séance dure, montées non comptées, cumul fixé par le tableau
        passees = [semaine(-2, 30, 200), semaine(-1, 20, 30, dures=0)]
        r = commande(cas(semaine(0, 40, 60, dures=0), passees, {-2: "course", -1: "reprise"},
                         "reprise"))
        self.assertTrue(r.donnees["respectes"])
        self.assertEqual(r.donnees["semaines"][0]["hausses_fortes"], [])

    def test_une_seule_seance_dure_en_reprise(self):
        passees = [semaine(-2, 30, 200), semaine(-1, 40, 50, dures=0)]
        types = {-2: "course", -1: "reprise"}
        for dures, attendu in ((1, True), (2, False)):
            r = commande(cas(semaine(0, 40, 60, dures=dures), passees, types, "reprise"))
            self.assertEqual(r.donnees["respectes"], attendu)

    def test_imprevu(self):
        r = commande(cas(semaine(0, 40, 60), [semaine(-2, 10, 30), semaine(-1, 40, 60)],
                         {-2: "imprevu"}))
        self.assertTrue(any("03, règle 8" in s for s in r.signaux))

    def test_debutant(self):
        # 25 → 30 min : pas de plafond (03.10) ; 30 → 35 min : 33 min au plus
        passees = [semaine(-2, 25, 25, 0), semaine(-1, 25, 25, 0)]
        self.assertTrue(commande(cas(semaine(0, 25, 30, 0), passees, niveau="debutant"))
                        .donnees["respectes"])
        passees = [semaine(-2, 30, 30, 0), semaine(-1, 30, 30, 0)]
        r = commande(cas(semaine(0, 30, 35, 0), passees, niveau="debutant", terrain="trail"))
        self.assertTrue(any("ramener à 33 min" in s for s in r.signaux))

    def test_debutant_sous_30_min(self):
        # Q258 : 3 × 20 → 3 × 25 min, temps couru 3 × 10 = 30 → 33,6 min (+12 %) : une hausse
        # forte. 3 × 20 → 3 × 26 min : +6 min, la sortie longue compte aussi. 30 → 35 min : même
        # chose, au-delà de 30 min de séance.
        def couru(s, m):
            return [{**x, "temps_couru_min": m} for x in s]
        for avant, apres, attendu in ((20, 25, 1), (20, 26, 2), (30, 35, 2)):
            passees = [couru(semaine(r, avant, avant, 0), 10) for r in (-2, -1)]
            r = commande(cas(couru(semaine(0, apres, apres, 0), 11.2), passees, niveau="debutant"))
            fortes = r.donnees["semaines"][0]["hausses_fortes"]
            self.assertEqual(len(fortes), attendu, fortes)
            self.assertIn("temps couru +12 %", fortes)
        # Un intermédiaire n'a pas cette exception : 20 → 25 min = +25 %
        r = commande(cas(semaine(0, 20, 25), [semaine(-2, 20, 20), semaine(-1, 20, 20)]))
        self.assertTrue(any("sortie longue" in x for x in r.donnees["semaines"][0]["hausses_fortes"]))

    def test_dure_exige_sur_les_seances_prevues(self):
        controlee = semaine(0, 45, 60)
        del controlee[1]["dure"]
        with self.assertRaisesRegex(DonneeManquante, r"seances\[1\]\.dure"):
            commande(cas(controlee, [semaine(-2, 45, 60), semaine(-1, 45, 60)]))
        # Dans la semaine de référence : signalé, jamais compté comme « pas dure »
        passee = semaine(-1, 45, 60)
        del passee[1]["dure"]
        r = commande(cas(semaine(0, 45, 60), [semaine(-2, 45, 60), passee]))
        self.assertTrue(any("séances dures non comparées" in s for s in r.signaux))

    def test_premiere_descente(self):
        # 05.10 : première descente (1) + séances dures 1 → 2 = 2 hausses fortes
        passees = [semaine(-2, 45, 60), semaine(-1, 45, 60)]
        for dures, attendu in ((1, True), (2, False)):
            controlee = semaine(0, 45, 60, dures)
            controlee[2]["premiere_descente"] = True
            self.assertEqual(commande(cas(controlee, passees)).donnees["respectes"], attendu)

    def test_seance_dure_a_velo(self):
        # 01.6 : le vélo partage le budget ; 1 → 1 + 1 à vélo, et volume 25 → 27,7 km (+11 %)
        passees = [semaine(-2, 45, 60), semaine(-1, 45, 60)]
        r = commande(cas(semaine(0, 50, 66), passees, dures_autres=["2026-11-20"]))
        self.assertIn("séances dures 1 → 2", r.donnees["semaines"][0]["hausses_fortes"])

    def test_semaines_enchainees(self):
        # Le plafond de la 2e semaine part de la sortie prévue la 1re : 66 × 1,10 = 72,6
        e = cas(semaine(0, 45, 66), [semaine(-2, 45, 60), semaine(-1, 45, 60)], terrain="trail")
        e["semaines"].append({"lundi": "2026-11-23", "seances": semaine(1, 45, 72)})
        self.assertTrue(commande(e).donnees["respectes"])

    def test_refus(self):
        e = cas(semaine(0, 45, 60), [semaine(-1, 45, 60)])
        e["semaines"][0]["lundi"] = "2026-11-17"
        with self.assertRaises(DonneeManquante):
            commande(e)
        # semaine N-2 sans séance : signalé, jamais affiché comme respecté
        r = commande(cas(semaine(0, 45, 60), [semaine(-1, 45, 60)]))
        self.assertFalse(r.donnees["respectes"])


if __name__ == "__main__":
    unittest.main()
