"""Tests du volume par semaine (03, règle 11 ; Q220–Q231), calculés à la main.

Lancer : python -m unittest discover tests/calcul
"""

import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skill" / "coach" / "scripts"))

import garde_fous  # noqa: E402
import sortie_longue  # noqa: E402
from commun import DonneeManquante  # noqa: E402
from volume import Unite, commande, ligne_reguliere, repartir  # noqa: E402

LUNDI = date(2026, 12, 28)
SEMAINE = {"mardi": "principale", "jeudi": "ef", "samedi": "ef", "dimanche": "sortie_longue"}


def passe(seances, ef=360, couru=None, semaines=6):
    """`semaines` semaines identiques avant le plan : seances = [(jour, min)]."""
    acts = []
    for n in range(1, semaines + 1):
        for j, m in seances:
            a = {"date": (LUNDI + timedelta(days=j - 7 * n)).isoformat(), "duree_min": m,
                 "dure": False}
            if ef:
                a["distance_km"] = m * 60 / ef
            if couru:
                a["temps_couru_min"] = couru
            acts.append(a)
    return acts


def objectif(sport, km, semaines, duree, d_plus=0):
    return {"nom": "Objectif", "sport": sport, "distance_km": km, "d_plus_m": d_plus,
            "duree_estimee_min": duree,
            "date": (LUNDI + timedelta(days=7 * semaines - 1)).isoformat()}


def marathon(**kw):
    """190 min = 31,7 km par semaine à 6:00/km, 20 semaines, 4 sorties."""
    return {"date_plan": LUNDI.isoformat(), "niveau": "intermediaire", "allure_ef_s_km": 360,
            "objectif_a": objectif("route", 42.195, 20, 225), "semaine_type": SEMAINE,
            "activites": passe([(1, 40), (3, 35), (5, 35), (6, 80)]), **kw}


def debutant(**kw):
    """3 × 30 min de course-marche dont 20 courues, 10 km dans 12 semaines."""
    return {"date_plan": LUNDI.isoformat(), "niveau": "debutant",
            "objectif_a": objectif("route", 10, 12, 80),
            "semaine_type": {"mardi": "ef", "jeudi": "ef", "dimanche": "sortie_longue"},
            "activites": passe([(1, 30), (3, 30), (6, 30)], couru=20), **kw}


def trail(**kw):
    """345 min par semaine, 60 km et 3 000 m de D+ dans 24 semaines, 5 sorties."""
    return {"date_plan": LUNDI.isoformat(), "niveau": "confirme",
            "objectif_a": objectif("trail", 60, 24, 540, 3000),
            "semaine_type": {"mardi": "principale", "mercredi": "ef", "jeudi": "a_la_carte",
                             "samedi": "ef", "dimanche": "sortie_longue"},
            "activites": passe([(1, 60), (2, 60), (3, 60), (5, 45), (6, 120)], ef=None), **kw}


def serie(r, cle="volume"):
    return [s[cle] for s in r.donnees["serie"]]


def signal(r, texte):
    return any(texte in s for s in r.signaux)


def controle(e):
    """Construit chaque semaine du plan, sans séance dure, et la passe à `garde-fous`."""
    r = commande({**e, "seances_dures": {str(n): {} for n in range(1, len(serie(
        commande(e))) + 1)}})
    semaines = []
    for s in r.donnees["serie"]:
        lun = date.fromisoformat(s["lundi"])
        jours = ("lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche")
        seances = [{"date": (lun + timedelta(days=jours.index(x["jour"]))).isoformat(),
                    "duree_min": x["minutes"], "dure": False} for x in s["ef"]]
        if s["sortie_longue_min"]:
            seances.append({"date": (lun + timedelta(days=6)).isoformat(),
                            "duree_min": s["sortie_longue_min"], "dure": False})
        genre = {"charge": "pleine", "allégée": "allegee"}.get(s["type"], "affutage")
        if s["couru_min"] is not None:
            for x in seances:
                x["temps_couru_min"] = s["couru_min"] / len(seances)
        semaines.append({"lundi": s["lundi"], "type": genre, "seances": seances})
    g = {"niveau": e["niveau"], "terrain": e["objectif_a"]["sport"],
         "activites": e["activites"], "semaines": semaines}
    if g["terrain"] == "route":
        g["allure_ef_s_km"] = 360
    return garde_fous.commande(g)


class TroisAthletes(unittest.TestCase):
    """Les trois plans validés avec les questions Q220–Q230."""

    def test_marathon(self):
        # Pic : 170 + 3 × 50 = 320 min = 53,3 km ; 31,67 + 21,67 × j / 13 ;
        # allégée 70 % de 35 = 24,5 → 25 ; affûtage de 53 : 42,4, 31,8, 21,2
        r = commande(marathon())
        self.assertEqual(serie(r), [33, 35, 25, 37, 38, 27, 40, 42, 43, 30, 45, 47, 48, 34,
                                    50, 52, 53, 42, 32, 21])
        self.assertEqual(r.signaux, [])

    def test_debutant_course_marche(self):
        # Pic : 65 + 2 × 40 = 145 min ; 90 + 55 × j / 9 à 5 min près ; sem. 3 : 108 → 110
        r = commande(debutant())
        self.assertEqual(serie(r), [95, 100, 110, 75, 115, 120, 125, 90, 135, 140, 145, 60])
        # Temps couru : 60 × 1,10 = 66, 72, 79, puis 86… ; allégée 70 % de 79 = 55
        self.assertEqual(serie(r, "couru_min"),
                         [66, 72, 79, 55, 86, 94, 103, 72, 113, 124, 136, 54])

    def test_trail(self):
        # Pic : 270 + 4 × 60 = 510 min ; 345 + 165 × j / 16, à 5 min près
        r = commande(trail())
        v = serie(r)
        self.assertEqual(v[:6], [355, 365, 255, 375, 385, 270])
        self.assertEqual(v[-6:], [490, 500, 510, 410, 305, 205])


class GardeFous(unittest.TestCase):

    def test_les_plans_passent_les_garde_fous(self):
        for e in (marathon(), debutant(), trail(),
                  marathon(niveau="confirme", activites=passe([(1, 70), (3, 70), (5, 70),
                                                               (6, 120)])),
                  # Trail du trou des 30–40 km, et 48 km-effort borné à 75 % de la durée (Q232)
                  trail(niveau="intermediaire", objectif_a=objectif("trail", 35, 16, 330, 1500),
                        activites=passe([(1, 45), (3, 45), (5, 40), (6, 90)], ef=None),
                        semaine_type=SEMAINE),
                  trail(objectif_a=objectif("trail", 28, 16, 255, 2000),
                        activites=passe([(1, 60), (2, 50), (3, 60), (5, 50), (6, 110)], ef=None))):
            r = controle(e)
            self.assertTrue(r.donnees["respectes"], r.signaux)


class Depart(unittest.TestCase):

    def test_mediane_sans_course_ni_semaine_en_cours(self):
        # 28, 34, 31, 33 km → 32 ; semaine de course (90 km) et semaine en cours exclues
        acts = []
        for n, km in enumerate((33, 31, 90, 34, 28, 10), start=1):
            a = {"date": (LUNDI + timedelta(days=6 - 7 * n)).isoformat(), "duree_min": 90,
                 "distance_km": km}
            if km == 90:
                a["course"] = "C"
            acts.append(a)
        acts.append({"date": "2026-12-29", "duree_min": 60, "distance_km": 50})
        r = commande(marathon(activites=acts, date_plan="2026-12-30",
                              semaine_type={"jeudi": "ef", "dimanche": "sortie_longue"}))
        self.assertEqual(r.donnees["depart"], 32)

    def test_apres_course_a(self):
        # Q221 : semaine 1 = bloc 1 exactement (36), puis la ligne ; +10 % au plus : 39, 42
        e = marathon(courses_recentes=[{"date": "2026-11-22", "priorite": "A"}],
                     debut_bloc1="2026-12-28", depart_reprise_min=75,
                     volume_bloc1_km=36, volume_reference_km=48)
        r = commande(e)
        # Ligne : 36 + 16,5 × (j − 1) / 12 : 36 ; 37,4 ; allégée 26 ; 38,75 ; 40,1
        self.assertEqual(serie(r)[:5], [36, 37, 26, 39, 40])
        del e["volume_reference_km"]
        with self.assertRaises(DonneeManquante):
            commande(e)

    def test_reprise_en_retard(self):
        # Q287 : marathon le 22/11, bloc 1 le 21/12, N-2 = semaine du 07/12. À 6:00/km :
        # 120 min = 20 km → 26 km au plus, au lieu de 36 ; 180 min = 30 km → 39, départ gardé
        def cas(minutes, course="2026-11-22", plan="2026-12-15"):
            acts = [{"date": course, "duree_min": 240, "distance_km": 42.2, "course": "A"}]
            if minutes:
                acts.append({"date": "2026-12-09", "duree_min": minutes, "distance_km": minutes / 6})
            return marathon(date_plan=plan, activites=acts, debut_bloc1="2026-12-21",
                            courses_recentes=[{"date": course, "priorite": "A"}],
                            depart_reprise_min=75, volume_bloc1_km=36, volume_reference_km=48)
        r = commande(cas(120))
        self.assertEqual((r.donnees["depart"], serie(r)[0]), (26, 26))
        self.assertLessEqual(serie(r)[1], 1.10 * 26)
        self.assertTrue(signal(r, "Sem. 1 ramenée de 36 km à 26 km"))
        self.assertIn("1,30 × 20 km courus la semaine du 07/12/2026", r.ligne)
        r = commande(cas(180))
        self.assertEqual(serie(r)[0], 36)
        self.assertFalse(signal(r, "ramenée"))
        # Rien couru en N-2 : pas de calcul, la question de l'arrêt
        r = commande(cas(0))
        self.assertEqual(serie(r)[0], 36)
        self.assertTrue(signal(r, "Aucune séance la semaine du 07/12/2026"))
        # Semaine N-2 pas encore finie au jour du plan : inconnue, rien de réduit ni signalé
        r = commande(cas(120, plan="2026-12-10"))
        self.assertEqual(serie(r)[0], 36)
        self.assertFalse(signal(r, "Aucune séance") or signal(r, "ramenée"))
        # Après un 10 km, N-2 est la semaine de la course : jamais une référence
        r = commande(cas(120, course="2026-12-13"))
        self.assertEqual(serie(r)[0], 36)
        self.assertFalse(signal(r, "Aucune séance") or signal(r, "ramenée"))

    def test_ligne_apres_course_a(self):
        self.assertEqual([ligne_reguliere(36, 48, j, 4, True) for j in (1, 2, 3, 4)],
                         [36, 40, 44, 48])
        self.assertEqual([ligne_reguliere(36, 48, j, 4, False) for j in (1, 2, 3, 4)],
                         [39, 42, 45, 48])

    def test_arrets(self):
        # 03.8 : 2 semaines → 75 %, 3 → 50 %, 5 → 40 % de 40 km
        for semaines, attendu in ((0, 40), (1, 30), (2, 30), (3, 20), (4, 20), (5, 16)):
            acts = [a for a in passe([(1, 60), (6, 180)], semaines=10)
                    if a["date"] < (LUNDI - timedelta(days=7 * semaines)).isoformat()]
            r = commande(marathon(activites=acts))
            self.assertAlmostEqual(r.donnees["depart"], attendu)
            self.assertFalse(signal(r, "Question sur le référentiel"))

    def test_plan_apres_arret_passe_les_garde_fous(self):
        # Q242 : 3 semaines d'arrêt ; sans la baisse, la sortie longue dépassait 1,30 ×
        acts = [a for a in passe([(1, 40), (3, 35), (5, 35), (6, 100)], semaines=7)
                if a["date"] < (LUNDI - timedelta(days=21)).isoformat()]
        e = marathon(activites=acts)
        self.assertEqual([x for x in controle(e).signaux if "❌" in x], [])

    def test_debutant_a_zero(self):
        # 3 × 30 = 90 min, 3 × 18 = 54 courues → 59
        r = commande(debutant(activites=[], tient_12_min=True))
        self.assertEqual((r.donnees["depart"], serie(r)[0], serie(r, "couru_min")[0]),
                         (90, 95, 59))
        with self.assertRaises(DonneeManquante):
            commande(marathon(activites=[]))
        with self.assertRaises(DonneeManquante):            # Q243 : à demander à l'athlète
            commande(debutant(activites=[]))

    def test_debutant_qui_ne_tient_pas_12_min(self):
        # Q243, 5 km : 3 × 8 = 24 ; +15 % à la minute inférieure : 27, 31, 35 ; allégée 70 % : 24 ;
        # 40 ; 46 → 45 (1,30 × 35) ; 51 ; 35 ; 58 ; 66 ; 75 ; A-1 40 % : 30
        e = debutant(activites=[], tient_12_min=False, objectif_a=objectif("route", 5, 12, 40))
        r = commande(e)
        self.assertEqual(serie(r, "couru_min"), [27, 31, 35, 24, 40, 45, 51, 35, 58, 66, 75, 30])
        self.assertEqual([s["sortie_longue_min"] for s in r.donnees["serie"]][-2], 45)
        self.assertTrue(signal(r, "25 min par séance"))
        self.assertEqual([x for x in controle(e).signaux if "❌" in x], [])

    def test_debutant_sous_30_min(self):
        # Q268, 3 × 20 min dont 8 courues : 25, 30, puis 30 + 15 / 7 = 32 → 30 ; allégée 25 ; 33…
        e = debutant(activites=passe([(1, 20), (3, 20), (6, 20)], couru=8), tient_12_min=False,
                     objectif_a=objectif("route", 5, 12, 40))
        r = commande(e)
        self.assertEqual([s["sortie_longue_min"] for s in r.donnees["serie"]][:5],
                         [25, 30, 30, 25, 33])
        self.assertEqual(serie(r)[:5], [75, 90, 90, 65, 95])        # 3 × 25, 3 × 30
        zero = commande({**e, "activites": []})
        self.assertEqual(serie(r, "couru_min"), serie(zero, "couru_min"))
        self.assertEqual((max(serie(r)), r.donnees["atteint"]), (125, zero.donnees["atteint"]))
        self.assertEqual([x for x in controle(e).signaux if "❌" in x], [])

    def test_debutant_sous_30_min_arret(self):
        # QS52, 6 semaines d'arrêt : séances de 20 → 25 min. Q272, temps couru de départ :
        def semaine_1(couru, **kw):
            acts = [{**a, "date": (date.fromisoformat(a["date"]) - timedelta(days=42)).isoformat()}
                    for a in passe([(1, 20), (3, 20), (6, 20)], couru=couru)]
            r = commande(debutant(activites=acts, objectif_a=objectif("route", 5, 12, 40), **kw))
            self.assertIn("6 semaine(s) d'arrêt)", r.ligne)
            self.assertEqual("temps couru tenu à" in r.ligne, bool(kw))
            self.assertEqual(bool(signal(r, "s'il tient 12 min")), not kw)
            s = r.donnees["serie"][0]
            self.assertEqual((s["sortie_longue_min"], s["volume"]), (25, 75))
            return s["couru_min"]
        # 24 × 40 % = 9,6, tenu à 3 × 8 = 24 ; +15 % → 27, comme celui qui part de zéro
        self.assertEqual(semaine_1(8, tient_12_min=False), 27)
        # Habituel 3 × 5 = 15, sous 24 : pas dépassé ; +15 % → 17
        self.assertEqual(semaine_1(5, tient_12_min=False), 17)
        # 60 × 40 % = 24 : tenu à 3 × 18 = 54 s'il tient 12 min ; +10 % → 59
        self.assertEqual(semaine_1(20, tient_12_min=True), 59)
        # Réponse inconnue : minimum 3 × 8 = 24, soit 60 × 40 % ; +10 % → 26
        self.assertEqual(semaine_1(20), 26)

    def test_debutant_sous_30_min_jour_limite(self):
        # Mardi 20 min au plus : 25 + 25 + 20 = 70
        e = debutant(activites=passe([(1, 20), (3, 20), (6, 20)], couru=12),
                     duree_max_min={"mardi": 20}, objectif_a=objectif("route", 5, 12, 40))
        self.assertEqual(serie(commande(e))[0], 70)
        self.assertEqual([x for x in controle(e).signaux if "❌" in x], [])

    def test_debutant_sous_30_min_sans_temps_couru(self):
        e = debutant(activites=passe([(1, 20), (3, 20), (6, 20)]), allure_ef_s_km=420)
        self.assertTrue(signal(sortie_longue.commande(e), "sans temps_couru_min"))


class Pic(unittest.TestCase):

    def test_contrainte_du_jour(self):
        # Trail : 270 + 60 + 60 + 45 + 60 = 495
        r = commande(trail(duree_max_min={"jeudi": 45, "mardi": 90}))
        self.assertEqual(r.donnees["pic"], 495)
        with self.assertRaises(DonneeManquante):
            commande(trail(duree_max_min={"dimanche": 45}))

    def test_athlete_au_dessus(self):
        # Q224 : 5 × 66 + 110 = 440 min = 88 km à 5:00 ; semi confirmé : 125 + 300 = 425 min = 85 km
        e = marathon(niveau="confirme", allure_ef_s_km=300,
                     objectif_a=objectif("route", 21.1, 12, 90),
                     activites=passe([(0, 66), (1, 66), (2, 66), (3, 66), (4, 66), (6, 110)], 300),
                     semaine_type={"lundi": "ef", "mardi": "principale", "mercredi": "ef",
                                   "jeudi": "ef", "vendredi": "ef", "dimanche": "sortie_longue"})
        r = commande(e)
        self.assertAlmostEqual(r.donnees["pic_calcule"], 85)
        charges = {s["volume"] for s in r.donnees["serie"] if s["type"] == "charge"}
        self.assertEqual(charges, {88})
        # Demande de l'athlète : 70 km dès la semaine 1
        for limite in ({"km": 70}, {"min": 350}):
            r = commande({**e, "volume_max": limite})
            charges = {s["volume"] for s in r.donnees["serie"] if s["type"] == "charge"}
            self.assertEqual(charges, {70})
            self.assertTrue(signal(r, "à la demande de l'athlète"))
            self.assertTrue(signal(r, "−20 %"))

    def test_demande_sous_le_pic_calcule(self):
        r = commande(marathon(volume_max={"km": 40}))
        self.assertEqual((r.donnees["depart"] < 32, r.donnees["atteint"]), (True, 40))


class Hausses(unittest.TestCase):

    def test_dix_pour_cent_et_pic_non_atteint(self):
        # Semi, 25 km, 10 semaines : pic 110 + 150 = 260 min = 43,3 km
        # 28,1 → 27 (27,5) ; 31,1 → 29 ; 20 ; 34,2 → 31 ; 37,2 → 34 ; 24 ; 40,3 → 37 ; 43,3 → 40
        r = commande(marathon(objectif_a=objectif("route", 21.1, 10, 110),
                              activites=passe([(1, 30), (3, 30), (5, 30), (6, 60)])))
        self.assertEqual(serie(r), [27, 29, 20, 31, 34, 24, 37, 40, 24, 16])
        self.assertTrue(signal(r, "Pic de volume non atteint : visé 43 km, atteint 40 km"))

    def test_garde_fou_30_prime(self):
        # Médiane 40 km, mais 20 et 24 km les 2 dernières semaines : sem. 1 ≤ 1,30 × 20 = 26,
        # sem. 2 ≤ 1,10 × 26 = 28,6
        acts = []
        for n, km in enumerate((24, 20, 56, 56, 56, 56), start=1):
            acts.append({"date": (LUNDI + timedelta(days=6 - 7 * n)).isoformat(),
                         "duree_min": 100, "distance_km": km})
        r = commande(marathon(activites=acts))
        self.assertEqual(r.donnees["depart"], 40)
        self.assertEqual(serie(r)[:2], [26, 28])
        self.assertTrue(signal(r, "sous 1,30 ×"))

    def test_hausse_forte_en_semaine_1(self):
        acts = passe([(1, 40), (3, 35), (5, 35), (6, 80)])
        recente = (LUNDI - timedelta(days=7)).isoformat()
        r = commande(marathon(activites=[a for a in acts if a["date"] < recente
                                         or a["duree_min"] != 40]))
        self.assertTrue(signal(r, "c'est la hausse forte de la semaine"))

    def test_petits_volumes_jamais_bloques(self):
        # 10 % de 9 km = 0,9 km : au demi-km, pas de surplace
        u = Unite("km", 360)
        self.assertEqual((u.plancher(9.9), u.plancher(10.9), u.arrondi(30.5)), (9.5, 10, 31))
        self.assertEqual((Unite("min").plancher(44), Unite("min").plancher(109)), (44, 105))


class Repartition(unittest.TestCase):

    def test_ef_trop_courte(self):
        # Q228 : 180 − 100 − 48 = 32 min → une EF de 30, l'autre retirée
        self.assertEqual(repartir(32, [(3, 100), (5, 100)], 30), ([(3, 30)], [5], 0))

    def test_parts_egales_et_contraintes(self):
        self.assertEqual(repartir(100, [(1, 90), (3, 90), (5, 90)], 30)[0],
                         [(1, 35), (3, 35), (5, 30)])
        self.assertEqual(repartir(150, [(1, 40), (3, 90)], 30), ([(1, 40), (3, 90)], [], 20))

    def test_semaine_avec_seance_dure(self):
        # Sem. 4 : 37 km = 222 min − 104 (1,10 × 95) − 43 = 75 → 40 + 35
        r = commande(marathon(seances_dures={"4": {"principale": 43}}))
        self.assertEqual(r.donnees["serie"][3]["ef"], [{"jour": "jeudi", "minutes": 40},
                                                       {"jour": "samedi", "minutes": 35}])
        with self.assertRaises(DonneeManquante):
            commande(marathon(seances_dures={"4": {"a_la_carte": 43}}))

    def test_reste_trop_court_pour_une_ef(self):
        # Sem. 6 : 27 km = 162 min − 85 − 60 = 17 → 15 min, sous 20 : aucune EF
        r = commande(marathon(seances_dures={"6": {"principale": 60}}))
        self.assertEqual(r.donnees["serie"][5]["ef"], [])
        self.assertTrue(signal(r, "15 min d'EF font moins qu'une EF de 20 min"))

    def test_ef_de_20_min_gardee(self):
        # Q296 : sem. 6, 162 − 85 − 55 = 22 → une EF de 20 ; − 35 = 42 → 20 + 20
        for dure, attendu in ((55, [20]), (35, [20, 20])):
            r = commande(marathon(seances_dures={"6": {"principale": dure}}))
            self.assertEqual([x["minutes"] for x in r.donnees["serie"][5]["ef"]], attendu)
            self.assertFalse(signal(r, "font moins qu'une EF"))

    def test_ce_qui_tient_dans_les_jours(self):
        # 32 km sur 5 jours, puis 2 sorties : au plus 2 × la sortie longue
        r = commande(marathon(semaine_type={"jeudi": "ef", "dimanche": "sortie_longue"}))
        for s in r.donnees["serie"]:
            if s["type"] == "charge":
                self.assertLessEqual(s["volume"] * 6, 2 * s["sortie_longue_min"] + 1e-9)
        self.assertTrue(signal(r, "ne tient pas dans"))


class Options(unittest.TestCase):

    def test_allegee_maintenue(self):
        # Q226 : 80 % de 35 = 28
        self.assertEqual(serie(commande(marathon(allegee="maintenue")))[2], 28)

    def test_part_de_la_sortie_longue(self):
        # Q231 : débutant, marathon, 3 sorties, départ 20 km à 7:00
        e = marathon(niveau="debutant", allure_ef_s_km=420,
                     objectif_a=objectif("route", 42.195, 20, 285),
                     activites=passe([(1, 40), (3, 40), (6, 60)], 420),
                     semaine_type={"mardi": "ef", "jeudi": "ef", "dimanche": "sortie_longue"})
        r = commande(e)
        self.assertEqual(serie(r)[:3], [22, 23, 16])
        self.assertTrue(signal(r, "au-delà de 60 %"))

    def test_refus(self):
        e = marathon()
        e["objectif_a"]["sport"] = "velo"
        with self.assertRaises(DonneeManquante):
            commande(e)

    def test_deux_passages_meme_texte(self):
        self.assertEqual(commande(trail()).texte(), commande(trail()).texte())
        for e in (marathon(), debutant(), debutant(activites=[], tient_12_min=False), trail()):
            self.assertNotIn("None", commande(e).texte())


if __name__ == "__main__":
    unittest.main()
