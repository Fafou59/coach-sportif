"""Démarrage après la reprise : le réalisé remplace la théorie (06, règle 1 ; Q273–Q286, QS53).

Athlète fictif du ticket #66 : trail A le 11/10/2026, bloc 1 théorique le 09/11, plan le 22/11.
Lancer : python -m unittest discover tests/calcul
"""

import copy
import json
import sys
import unittest
from datetime import date
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parents[1] / "skill" / "coach" / "scripts"))

import doses  # noqa: E402
import reprise  # noqa: E402
import sortie_longue  # noqa: E402
import volume  # noqa: E402
from commun import DonneeManquante  # noqa: E402
from decoupage import blocs, blocs_entames, decouper  # noqa: E402
from realise import deux_plus_hautes  # noqa: E402

COURSE = [{"date": "2026-10-11", "duree_min": 330, "course": "A"}]
REPRISE = [("2026-10-22", 50), ("2026-10-23", 45), ("2026-10-25", 55),                      # 2 h 30
           ("2026-10-27", 40), ("2026-10-29", 40), ("2026-10-30", 40), ("2026-11-01", 60),  # 3 h 00
           ("2026-11-03", 45), ("2026-11-05", 45), ("2026-11-06", 45), ("2026-11-08", 70)]  # 3 h 25
SEM_0911 = [("2026-11-10", 50), ("2026-11-12", 55), ("2026-11-13", 50), ("2026-11-15", 80)]  # 3 h 55
SEM_1611 = [("2026-11-17", 55), ("2026-11-19", 55), ("2026-11-20", 55), ("2026-11-21", 90)]  # 4 h 15
FAIBLES = [("2026-11-10", 45), ("2026-11-15", 45), ("2026-11-17", 45), ("2026-11-21", 45)]   # 2 × 1 h 30


def entrees(seances, **kw):
    e = {"date_plan": "2026-11-22", "niveau": "confirme", "rythme": "3+1",
         "objectif_a": {"nom": "Trail B", "date": "2027-05-02", "sport": "trail",
                        "distance_km": 42, "d_plus_m": 1000, "duree_estimee_min": 330,
                        "montees_min": [8, 8, 8]},
         "cote_accessible_min": 8, "debut_bloc1": "2026-11-09", "depart_reprise_min": 70,
         "volume_reference_min": 295, "volume_bloc1_min": 220, "bloc": 1,
         "premiere_seance_dure": "aucune", "retour_intensite": "2026-10-27",
         "semaine_type": {"mardi": "principale", "jeudi": "a_la_carte", "vendredi": "ef",
                          "dimanche": "sortie_longue"},
         "activites": COURSE + [{"date": d, "duree_min": m} for d, m in seances]}
    e.update(kw)
    return e


def longues(e):
    return [s["minutes"] for s in sortie_longue.commande(copy.deepcopy(e)).donnees["serie"]]


def volumes(e):
    return [s["volume"] for s in volume.commande(copy.deepcopy(e)).donnees["serie"]]


def types(e, n):
    return [s["type"] for s in decouper(copy.deepcopy(e))[0]["semaines"]][:n]


class Ticket66(unittest.TestCase):
    """Le réalisé dépasse la théorie : 1 h 30 et 4 h 15, contre 1 h 10 et 3 h 40."""

    def setUp(self):
        self.e = entrees(REPRISE + SEM_0911 + SEM_1611)

    def test_sortie_longue(self):
        # plus haute 90, deuxième 80 : min(90 ; 88) = 88 → 90 ; semaine 1 au plafond 1,10 × 90
        r = sortie_longue.commande(self.e)
        self.assertEqual(r.donnees["depart"], 90)
        self.assertEqual(longues(self.e)[:4], [99, 75, 108, 118])
        self.assertIn("réalisé au 22/11/2026, théorie 1 h 10", r.ligne)
        self.assertTrue(any("+29 %" in s for s in r.signaux))

    def test_volume(self):
        # min(255 ; 1,10 × 235) = 255 ; (420 − 255) / 15 = 11 par semaine : 266 → 265
        r = volume.commande(self.e)
        self.assertEqual(r.donnees["depart"], 255)
        self.assertEqual(volumes(self.e)[:3], [265, 185, 275])
        self.assertTrue(any("+16 %" in s for s in r.signaux))

    def test_bloc_entame_complete(self):
        # 09/11 et 16/11 faites : une charge, puis l'allégée le 30/11
        self.assertEqual(types(self.e, 3), ["charge", "allégée", "charge"])
        st, r = decouper(self.e)
        self.assertEqual(st["blocs"][0], (1, True))
        self.assertIn("après 2 semaine(s) de charge depuis la reprise", r.ligne)

    def test_premiere_seance_dure(self):
        # la date théorique (27/10) ne compte plus ; allégée : 60 % de 8 × 30 s
        r = doses.commande(self.e)
        self.assertIn("sem. 1 3 × 4 min au Seuil (retour de l'intensité) · allégée 4 × 30 s", r.ligne)
        self.assertIn("Aucune ou Légère", r.ligne)

    def test_seance_dure_deja_faite(self):
        self.e["premiere_seance_dure"] = "2026-11-10"
        r = doses.commande(self.e)
        self.assertIn("sem. 1 8 × 30 s", r.ligne)
        self.assertNotIn("Aucune ou Légère", r.ligne)       # deux semaines passées
        self.e["premiere_seance_dure"] = "2026-11-17"
        self.assertIn("Aucune ou Légère", doses.commande(self.e).ligne)

    def test_donnees_exigees(self):
        for cle, module in (("activites", sortie_longue), ("premiere_seance_dure", doses),
                            ("depart_reprise_min", sortie_longue), ("volume_bloc1_min", volume)):
            e = {k: v for k, v in self.e.items() if k != cle}
            if cle == "activites":
                e["courses_recentes"] = [{"date": "2026-10-11", "priorite": "A"}]
            with self.assertRaises(DonneeManquante) as c:
                module.commande(e)
            self.assertIn(cle, str(c.exception))


class BlocUnALaDatePrevue(unittest.TestCase):
    """Bloc 1 à sa date théorique, retour de l'intensité manqué (Q292)."""

    def setUp(self):
        cas = json.loads((ICI / "cas" / "semi-apres-marathon.json").read_text(encoding="utf-8"))
        self.e = cas["doses"]

    def test_aucune_seance_dure_faite(self):
        r = doses.commande(self.e)
        self.assertIn("sem. 1 3 × 4 min au Seuil (retour de l'intensité) · sem. 2 8 × 30 s (4 min) "
                      "· allégée 4 × 30 s", r.ligne)
        self.assertIn("Aucune ou Légère", r.ligne)

    def test_seance_dure_faite_pendant_la_reprise(self):
        self.e["premiere_seance_dure"] = "2026-12-22"
        r = doses.commande(self.e)
        self.assertIn("sem. 1 8 × 30 s (4 min) · sem. 2 9 × 30 s", r.ligne)
        self.assertNotIn("Aucune ou Légère", r.ligne)

    def test_seance_dure_la_derniere_semaine_de_reprise(self):
        self.e["premiere_seance_dure"] = "2026-12-30"       # la semaine 1 est la suivante
        r = doses.commande(self.e)
        self.assertIn("sem. 1 8 × 30 s", r.ligne)
        self.assertIn("Aucune ou Légère", r.ligne)

    def test_reponse_exigee(self):
        del self.e["premiere_seance_dure"]
        for plus in ({}, {"retour_intensite": "2026-12-22"}):   # la date du tableau ne suffit pas
            with self.assertRaises(DonneeManquante) as c:
                doses.commande({**self.e, **plus})
            self.assertIn("premiere_seance_dure", str(c.exception))

    def test_date_dans_le_bloc_refusee(self):
        self.e["premiere_seance_dure"] = "2027-01-05"
        with self.assertRaises(DonneeManquante) as c:
            doses.commande(self.e)
        self.assertIn("aucune", str(c.exception))

    def test_retour_dans_le_bloc_1(self):
        # Après un 10 km, la date de la reprise suffit : même ligne
        attendu = doses.commande(self.e).ligne
        del self.e["premiere_seance_dure"]
        self.e["retour_intensite"] = "2027-01-05"
        self.assertEqual(doses.commande(self.e).ligne, attendu)


class Departs(unittest.TestCase):

    def test_deux_plus_hautes(self):
        self.assertEqual(deux_plus_hautes([60, 70, 80, 90]), 88)
        self.assertEqual(deux_plus_hautes([60, 70, 80, 135]), 88)
        self.assertEqual(deux_plus_hautes([70, 80, 90, 45]), 88)
        self.assertAlmostEqual(deux_plus_hautes([60, 70, 50, 45]), 66)
        self.assertEqual(deux_plus_hautes([60]), 60)

    def test_une_sortie_longue_manquee_ne_penalise_pas(self):
        # 70 / 80 / 90 puis la semaine du 16/11 sans sortie longue, volume tenu
        s = REPRISE + [("2026-11-10", 50), ("2026-11-12", 45), ("2026-11-15", 90),
                       ("2026-11-17", 60), ("2026-11-19", 60), ("2026-11-21", 65)]
        self.assertEqual(sortie_longue.commande(entrees(s)).donnees["depart"], 75)
        s = s[:-6] + [("2026-11-10", 50), ("2026-11-12", 60), ("2026-11-15", 80),
                      ("2026-11-17", 60), ("2026-11-19", 60), ("2026-11-21", 65)]
        self.assertEqual(sortie_longue.commande(entrees(s)).donnees["depart"], 75)

    def test_une_semaine_reduite_tient_lieu_d_allegee(self):
        # 3 h 55 puis 2 h 40 (68 %) : pas de seconde allégée, départ non réduit (Q277)
        e = entrees(REPRISE + SEM_0911 + [("2026-11-17", 50), ("2026-11-19", 50),
                                          ("2026-11-21", 60)],
                    types_semaines={"2026-11-16": "imprevu"})
        self.assertEqual(types(e, 3), ["charge", "charge", "allégée"])
        r = volume.commande(e)
        self.assertEqual(r.donnees["depart"], 225)          # min(235 ; 1,10 × 205)
        # garde-fou 1,30 × : la semaine réduite est sautée (Q285)
        self.assertEqual(volumes(e)[:2], [240, 250])
        self.assertFalse(any("1,30" in s for s in r.signaux))
        _, d = decouper(e)
        self.assertTrue(any("réduite : demande la cause" in s for s in d.signaux))

    def test_deux_semaines_reduites(self):
        # Q282 : 75 % de min(205 ; 1,10 × 180) = 148,5 → 2 h 30, au-dessus des 1 h 30 réels
        e = entrees(REPRISE + FAIBLES, types_semaines={"2026-11-16": "imprevu"})
        r = volume.commande(e)
        self.assertEqual(r.donnees["depart"], 150)
        self.assertIn("75 % après 2 semaine(s) réduites", r.ligne)
        self.assertEqual(sortie_longue.commande(e).donnees["depart"], 50)       # 75 % de 66
        self.assertEqual(types(e, 3), ["charge", "charge", "allégée"])

    def test_deux_semaines_reduites_jamais_sous_le_reel(self):
        # 2 × 2 h 40 : au-dessus de 75 %, le réel gagne
        s = REPRISE + [(d, 80) for d in ("2026-11-10", "2026-11-15", "2026-11-17", "2026-11-21")]
        e = entrees(s, types_semaines={"2026-11-16": "imprevu"})
        self.assertEqual(volume.commande(e).donnees["depart"], 160)

    def test_arret_complet(self):
        # rien depuis le 08/11 : arrêt, 75 %
        r = volume.commande(entrees(REPRISE))
        self.assertEqual(r.donnees["depart"], 150)
        self.assertIn("d'arrêt", r.ligne)

    def test_rien_couru_depuis_la_course(self):
        # 5 semaines finies sans courir : 40 % de la référence, jamais la référence entière
        e = entrees([])
        self.assertEqual(volume.commande(e).donnees["depart"], 115)     # 0,40 × 220 / 0,75 = 117
        self.assertEqual(sortie_longue.commande(e).donnees["depart"], 35)
        self.assertEqual(decouper(e)[1].donnees["charges_faites"], 0)


class SemaineEnCours(unittest.TestCase):
    """Q283 : elle relève le départ, ne l'abaisse pas."""

    def test_dimanche_avant_la_sortie_longue(self):
        e = entrees(REPRISE + SEM_0911 + SEM_1611[:3])      # 2 h 45, 70 % de 3 h 55
        st, r = decouper(e)
        self.assertEqual(r.donnees["charges_faites"], 2)
        self.assertTrue(any("70 %" in s and "comptée comme une semaine de charge" in s
                            for s in r.signaux))
        self.assertEqual(volume.commande(e).donnees["depart"], 225)

    def test_seance_du_jour_lue(self):
        s = REPRISE + SEM_0911 + SEM_1611[:3] + [("2026-11-22", 90)]
        self.assertEqual(sortie_longue.commande(entrees(s)).donnees["depart"], 90)

    def test_milieu_de_semaine_allegee_en_tete(self):
        # plan le mercredi 25/11 : 3 semaines de charge, semaine 1 (30/11) allégée (Q284)
        e = entrees(REPRISE + SEM_0911 + SEM_1611 + [("2026-11-24", 55)], date_plan="2026-11-25")
        st, r = decouper(e)
        self.assertEqual(st["s1"], date(2026, 11, 30))
        self.assertEqual(types(e, 4), ["allégée", "charge", "charge", "allégée"])
        self.assertEqual((longues(e)[0], volumes(e)[0]), (70, 180))
        self.assertIn("allégée 3 × 4 min au Seuil (retour de l'intensité) · sem. 1 8 × 30 s",
                      doses.commande(e).ligne)
        e["premiere_seance_dure"] = "2026-11-10"
        self.assertIn("allégée 4 × 30 s", doses.commande(e).ligne)


class Perimetre(unittest.TestCase):

    def test_plan_un_lundi(self):
        e = entrees(REPRISE + SEM_0911 + SEM_1611 + [("2026-11-23", 40)], date_plan="2026-11-23")
        st, _ = decouper(e)
        self.assertEqual((st["s1"], st["realise"].charges_faites), (date(2026, 11, 23), 2))
        self.assertEqual(volume.commande(e).donnees["depart"], 255)

    def test_bloc_1_pas_encore_passe(self):
        # Q168 inchangé : la théorie reste tant que le bloc 1 est à venir
        e = entrees(REPRISE[:7], date_plan="2026-11-01")
        r = sortie_longue.commande(e)
        self.assertIsNone(decouper(e)[0]["realise"])
        self.assertIn("départ 1 h 10 (dernière sortie longue de la reprise)", r.ligne)

    def test_reprise_sortie_des_quatre_semaines(self):
        # quatre semaines courues après le 09/11 : départ ordinaire, sans données de la reprise
        s = REPRISE + SEM_0911 + SEM_1611 + [
            (d, m) for lu in (("2026-11-24", "2026-11-26", "2026-11-29"),
                              ("2026-12-01", "2026-12-03", "2026-12-06"))
            for d, m in zip(lu, (80, 80, 95))]
        e = entrees(s, date_plan="2026-12-07")
        del e["depart_reprise_min"]
        self.assertIsNone(decouper(e)[0]["realise"])
        self.assertIn("médiane des 4 semaines", sortie_longue.commande(e).ligne)

    def test_nouveau_decoupage(self):
        # 04.13, point 7 : les blocs faits ne se comptent pas deux fois
        e = entrees(REPRISE + SEM_0911 + SEM_1611,
                    blocs_faits=[{"phase": "base", "palier": 1, "semaines": 2}])
        self.assertEqual(decouper(e)[1].donnees["charges_faites"], 0)


class Blocs(unittest.TestCase):

    def test_aucune_semaine_perdue(self):
        for rythme, charge in (("3+1", 3), ("2+1", 2)):
            for W in range(1, 31):
                self.assertEqual(blocs_entames(W, rythme, 0), (False, blocs(W, rythme)))
                for faites in range(1, 6):
                    tete, bl = blocs_entames(W, rythme, faites)
                    cas = (rythme, W, faites)
                    self.assertEqual(tete + sum(c + a for c, a in bl), W, cas)
                    self.assertFalse(bl[-1][1], cas)                # jamais d'allégée avant l'affûtage
                    self.assertTrue(all(1 <= c <= charge + 1 for c, _ in bl), cas)
                    if len(bl) > 1:
                        premier = 0 if tete else bl[0][0]
                        self.assertEqual(premier + min(faites, charge), charge, cas)

    def test_exemples(self):
        self.assertEqual([c for c, _ in blocs_entames(20, "3+1", 1)[1]], [2, 2, 2, 3, 3, 3])
        self.assertEqual([c for c, _ in blocs_entames(20, "3+1", 2)[1]], [1, 2, 3, 3, 3, 3])
        self.assertEqual(blocs_entames(20, "3+1", 3)[0], True)


class Signal(unittest.TestCase):
    """Q280, Q281 : plus de 10 % d'écart, dans `reprise`."""

    def setUp(self):
        self.cas = json.loads((ICI / "cas" / "semi-apres-marathon.json").read_text(
            encoding="utf-8"))["reprise"]

    def ecarts(self, e):
        return [s for s in reprise.commande(e).signaux if "Écart" in s]

    def test_retard_pendant_la_reprise(self):
        s, = self.ecarts(self.cas)
        for mot in ("R2 volume −55 % et sortie longue −40 %", "R3 volume −20 % et sortie longue −25 %",
                    "le tableau reste", "1 h 05 (1,10 × la dernière, 1 h 00)"):
            self.assertIn(mot, s)

    def test_reprise_suivie(self):
        # R2 à 30 km et 1 h 15, à moins de 10 % près : aucun signal
        e = copy.deepcopy(self.cas)
        e["date_plan"] = "2026-12-21"
        e["activites"] = [a for a in e["activites"] if a["date"] <= "2026-12-06"] + [
            {"date": "2026-12-19", "duree_min": 80, "distance_km": 15},
            {"date": "2026-12-20", "duree_min": 70, "distance_km": 13}]
        self.assertEqual(self.ecarts(e), [])

    def test_seances_absentes(self):
        e = copy.deepcopy(self.cas)
        e["activites"] = [a for a in e["activites"] if a["date"] <= "2026-12-06"]
        self.assertTrue(any("Aucune séance depuis la course" in s
                            for s in reprise.commande(e).signaux))


if __name__ == "__main__":
    unittest.main()
