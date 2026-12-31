"""Tests de la grille d'autocontrôle (Q245–Q256), calculés à la main.

Lancer : python -m unittest discover tests/calcul
"""

import copy
import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skill" / "coach" / "scripts"))

import doses  # noqa: E402
import reprise  # noqa: E402
import volume  # noqa: E402
from commun import DonneeManquante  # noqa: E402
from grille import NOMS, commande, pour_athlete  # noqa: E402
from test_reprise import cas as cas_reprise  # noqa: E402

LUNDI = date(2026, 11, 16)
# QS55 : renvoi à une règle, nom de champ, semaine de reprise codée
CODES = r"\b0\d(?:\.\d|, règle)|`|\b[a-z]+_[a-z_]+\b|\bR\d\b|\bQS?\d+"
OUVERT = {"mardi": None, "mercredi": None, "jeudi": None, "vendredi": None, "samedi": None,
          "dimanche": None}


def seance(jour, minutes, role="ef", dure=False, **plus):
    """À 6:00/km. `jour` : rang depuis le lundi 16/11/2026."""
    s = {"date": (LUNDI + timedelta(days=jour)).isoformat(), "duree_min": minutes,
         "distance_km": minutes / 6, "role": role, "dure": dure, **plus}
    if dure and role == "principale":
        s = {"qualite": "VMA", "format": "6 × 2 min", **s}
    return s


def passe(dures=(1,)):
    """Quatre semaines identiques : 50 / 50 / 50 / 90 min, soit 240 min = 40 km."""
    return [{**seance(j - 7 * n, m), "dure": j in dures}
            for n in (4, 3, 2, 1) for j, m in ((1, 50), (3, 50), (5, 50), (6, 90))]


def bilan(seances=None, dures_avant=(1,), **plus):
    """Une semaine seule, comme au bilan du dimanche : 240 min, une séance dure le mardi."""
    e = {"date": "2026-11-15", "niveau": "intermediaire", "terrain": "route", "course_a": None,
         "activites": passe(dures_avant), "renfo": [],
         "semaines": [{"lundi": LUNDI.isoformat(), "seances": seances or [
             seance(1, 50, "principale", True), seance(3, 50), seance(5, 50),
             seance(6, 90, "sortie_longue")]}],
         "contraintes": {"jours": OUVERT, "absences": []},
         "constats": {"G7": "1 h 30, comme au bloc", "G8": "40 km, comme au bloc",
                      "G9": "6 × 2 min, comme au bloc", "G11": "allures du carnet",
                      "G12": "aucun imprévu ouvert"}}
    e.update(plus)
    return e


def renfo(jour, contenu="lourd", **plus):
    return {"date": (LUNDI + timedelta(days=jour)).isoformat(), "contenu": contenu, **plus}


def statuts(r):
    return {x["id"]: x["statut"] for x in r.donnees["lignes"]}


def texte(r, k):
    return next(x["texte"] for x in r.donnees["lignes"] if x["id"] == k)


class Cas(unittest.TestCase):

    def ligne(self, k, attendu, e, contient=""):
        r = commande(e)
        self.assertEqual(statuts(r)[k], attendu, texte(r, k))
        self.assertIn(contient, texte(r, k))
        if r.message:
            self.assertNotRegex(r.message, CODES)
        return r


class Semaine(Cas):
    """Une semaine, G1 à G6 et G10 par le script."""

    def test_sans_ecart(self):
        r = commande(bilan(renfo=[renfo(2), renfo(4)]))
        self.assertEqual(set(statuts(r).values()), {"✅"}, r.calculs)
        self.assertEqual(list(statuts(r)), [f"G{n}" for n in range(1, 13)])
        self.assertEqual(r.donnees["titre"],
                         "Grille d'autocontrôle : semaine, 16/11 → 22/11 · 12/12 ✅")
        self.assertTrue(r.ligne.startswith("Aucune : semaine sans écart"))
        # 90 min = 15 km ; plafond 1,10 × 15 = 16,5 km ; cumul 40 → 40 km
        self.assertIn("sortie la plus longue 15 km ≤ 16,5 km · cumul au plus +0 % · "
                      "aucune hausse forte", r.message)
        self.assertIn("renfo lourd mercredi et vendredi, jamais la veille", r.message)

    def test_g1(self):
        # 100 min = 16,7 km > 16,5 km
        s = bilan()["semaines"][0]["seances"]
        s[3] = seance(6, 100, "sortie_longue")
        self.ligne("G1", "❌", bilan(s), "ramener à 16,5 km")

    def test_g1_course_b(self):
        # Course B de 2 h = 20 km : pic de course dit, pas un ❌
        s = bilan()["semaines"][0]["seances"]
        s[3] = seance(6, 120, "course", True, course="B")
        s[0] = seance(1, 50)
        self.ligne("G1", "⚠️", bilan(s), "pic de course")

    def test_g2(self):
        # 240 → 330 min : 40 → 55 km = +38 %
        s = [seance(1, 80, "principale", True), seance(3, 80), seance(5, 80),
             seance(6, 90, "sortie_longue")]
        r = self.ligne("G2", "❌", bilan(s), "+38 %")
        self.assertEqual(statuts(r)["G3"], "✅")         # une seule hausse forte : le volume

    def test_g3(self):
        # D4 : 40 → 45 km (+12,5 %) et séances dures 0 → 1 : deux hausses fortes
        s = [seance(1, 60, "principale", True), seance(3, 60), seance(5, 60),
             seance(6, 90, "sortie_longue")]
        self.ligne("G3", "❌", bilan(s, dures_avant=()), "séances dures 0 → 1")

    def test_g3_premiere_descente(self):
        s = bilan()["semaines"][0]["seances"]
        s[3]["premiere_descente"] = True
        self.ligne("G3", "✅", bilan(s), "première descente")
        self.ligne("G3", "❌", bilan(s, dures_avant=()), "première descente")

    def test_g4_nombre(self):
        s = [seance(1, 50, "principale", True), seance(3, 50, "a_la_carte", True),
             seance(5, 50), seance(6, 90, "sortie_longue")]
        for niveau, plus, attendu in (
                ("intermediaire", {"acces_a_la_carte": True}, "✅"),
                ("intermediaire", {"acces_a_la_carte": False}, "❌"),
                ("intermediaire", {}, "❔"),
                ("debutant", {}, "❌"),
                # 01.3 : le vélo compte ; 2 + 1 = 3, permis ponctuellement au confirmé seulement
                ("confirme", {"acces_a_la_carte": True, "dures_autres": ["2026-11-21"]}, "⚠️"),
                ("intermediaire", {"acces_a_la_carte": True, "dures_autres": ["2026-11-21"]}, "❌")):
            self.ligne("G4", attendu, bilan(s, (1, 3), niveau=niveau, **plus))

    def test_g4_retour_de_l_intensite(self):
        # 06.1 : retour le 10/11 → la semaine du 16/11 est la suivante, une seule séance dure
        s = [seance(1, 50, "principale", True), seance(3, 50, "a_la_carte", True),
             seance(5, 50), seance(6, 90, "sortie_longue")]
        for retour, attendu in (("2026-11-10", "❌"), ("2026-11-03", "✅")):
            self.ligne("G4", attendu, bilan(s, (1, 3), acces_a_la_carte=True,
                                            retour_intensite=retour))

    def test_g4_allure_specifique_en_sortie_longue(self):
        s = [seance(1, 50), seance(3, 50, "a_la_carte", True), seance(5, 50),
             seance(6, 90, "sortie_longue", True, format="20 min en continu")]
        e = bilan(s, (1, 3), acces_a_la_carte=True)
        self.ligne("G4", "❌", e, "Aucune ou Légère")
        self.ligne("G4", "✅", {**e, "niveau": "confirme"})

    def deux_dures(self, jour, **plus):
        return [seance(1, 50, "principale", True), seance(jour, 50, "a_la_carte", True, **plus),
                seance(5, 50), seance(6, 90, "sortie_longue")]

    def test_g5_48_h(self):
        acces = {"dures_avant": (1, 3), "acces_a_la_carte": True}
        self.ligne("G5", "✅", bilan(self.deux_dures(3), **acces), "mardi et jeudi")
        self.ligne("G5", "❌", bilan(self.deux_dures(2), **acces), "mardi 17/11 → mercredi 18/11")

    def test_g5_24_h_du_confirme(self):
        e = {"dures_avant": (1, 3), "acces_a_la_carte": True, "niveau": "confirme"}
        seuil = self.deux_dures(2, qualite="Seuil")
        self.ligne("G5", "✅", bilan(seuil, derive_recuperation=False, **e), "24 h tolérées")
        self.ligne("G5", "❌", bilan(seuil, derive_recuperation=True, **e))
        self.ligne("G5", "❔", bilan(seuil, **e))
        self.ligne("G5", "❌", bilan(self.deux_dures(2, qualite="Seuil haut"),
                                    derive_recuperation=False, **e))

    def test_g5_72_h(self):
        # Mardi → jeudi = 48 h : trop court après une descente rapide et avant une course B
        s = self.deux_dures(3)
        s[0]["descente_rapide"] = True
        e = {"dures_avant": (1, 3), "acces_a_la_carte": True, "niveau": "confirme"}
        self.ligne("G5", "❌", bilan(s, **e), "descente rapide")
        for jour, attendu in ((3, "❌"), (4, "✅")):        # course B le vendredi puis samedi
            s = [seance(1, 50, "principale", True), seance(jour, 50, "course", True, course="B"),
                 seance(6, 90, "sortie_longue")]
            self.ligne("G5", attendu, bilan(s))

    def test_g5_semaine_d_avant(self):
        # Séance dure le dimanche 15/11, principale avancée au lundi 16/11
        s = bilan()["semaines"][0]["seances"]
        s[0] = seance(0, 50, "principale", True)
        self.ligne("G5", "❌", bilan(s, dures_avant=(6,)), "dimanche 15/11 → lundi 16/11")
        e = bilan(s)
        del e["activites"][-1]["dure"]
        self.ligne("G5", "❔", e, "15/11")

    def test_g5_premieres_fois(self):
        # Principale le mardi 17/11 : premier renfo ou première descente le 16 → 24 h
        s = bilan()["semaines"][0]["seances"]
        self.ligne("G5", "❌", bilan(renfo=[renfo(0, "apprentissage", premier=True)]), "toute première")
        self.ligne("G5", "✅", bilan(renfo=[renfo(0, "apprentissage")]))
        s[1] = seance(0, 50, premiere_descente=True)
        self.ligne("G5", "❌", bilan(s), "première descente")

    def test_g6_placement(self):
        # 07.6 : seuls le lourd et la pliométrie comptent (Q257) ; principale le mardi
        for r, attendu in ((renfo(0), "❌"), (renfo(0, "pliometrie"), "❌"),
                           (renfo(0, "apprentissage"), "✅"), (renfo(0, "haut"), "✅"),
                           (renfo(1, apres_seance=True), "✅"), (renfo(1, apres_seance=False), "❌"),
                           (renfo(1), "❔"), (renfo(2), "✅"), (renfo(6), "❔")):
            self.ligne("G6", attendu, bilan(renfo=[r]))
        self.ligne("G6", "✅", bilan(renfo=[renfo(6)], lundi_suivant_dur=False))
        self.ligne("G6", "❌", bilan(renfo=[renfo(6)], lundi_suivant_dur=True))
        r = commande(bilan())
        self.assertEqual(statuts(r)["G6"], "sans objet")
        self.assertIn("11/11 ✅ · 1 sans objet", r.donnees["titre"])

    def test_g6_affutage(self):
        # Renfo le mercredi 18/11 : course A à J-7, J-6, J-4, J-3
        for contenu, delai, attendu in (("lourd", 7, "✅"), ("lourd", 6, "❌"),
                                        ("apprentissage", 6, "❌"), ("activation", 4, "✅"),
                                        ("activation", 3, "❌"), ("haut", 3, "❌")):
            a = (LUNDI + timedelta(days=2 + delai)).isoformat()
            self.ligne("G6", attendu, bilan(renfo=[renfo(2, contenu)], course_a=a))

    def test_g6_descente(self):
        # Descente de 20 min le dimanche 22/11 : J-10 permis, J-9 non ; 15 min : pas « longue »
        for minutes, delai, attendu in ((20, 10, "✅"), (20, 9, "❌"), (15, 9, "sans objet")):
            s = bilan()["semaines"][0]["seances"]
            s[3].update(descente_min=minutes)
            e = bilan([{**x, "d_plus_m": 100} for x in s], terrain="trail",
                      course_a=(LUNDI + timedelta(days=6 + delai)).isoformat())
            e["activites"] = [{**a, "d_plus_m": 100} for a in e["activites"]]
            self.ligne("G6", attendu, e)

    def test_seance_dure_avant_la_course_a(self):
        # 01.9 : dernière séance dure à J-4 ; mardi 17/11
        for delai, attendu in ((4, "✅"), (3, "❌")):
            a = (LUNDI + timedelta(days=1 + delai)).isoformat()
            self.ligne("G5", attendu, bilan(course_a=a))

    def test_g10(self):
        jours = {"mardi": 50, "jeudi": 45, "samedi": None, "dimanche": None}
        self.ligne("G10", "❌", bilan(contraintes={"jours": jours, "absences": []}), "45 min au plus")
        del jours["jeudi"]
        self.ligne("G10", "❌", bilan(contraintes={"jours": jours, "absences": []}), "non disponible")
        self.ligne("G10", "❌", bilan(contraintes={"jours": OUVERT, "absences": ["2026-11-17"]}),
                   "absence")
        self.ligne("G10", "❔", bilan(contraintes=None))

    def test_constats(self):
        r = commande(bilan(constats={"G12": {"statut": "❌", "texte": "douleur orange ignorée"}}))
        s = statuts(r)
        self.assertEqual([s[k] for k in ("G7", "G8", "G9", "G11", "G12")], ["❔"] * 4 + ["❌"])
        self.assertFalse(r.donnees["presentable"])
        with self.assertRaisesRegex(DonneeManquante, "calculée par le script"):
            commande(bilan(constats={"G1": "vu"}))

    def test_rouge_jamais_presente(self):
        # Q252 : ni message ni ligne au carnet
        r = commande(bilan(renfo=[renfo(0)]))
        self.assertIsNone(r.message)
        self.assertTrue(r.ligne.startswith("Aucune : plan à corriger d'abord (G6)"))
        self.assertNotIn("## Message", r.texte())
        self.assertIn("G6 ❌", r.signaux[0])

    def test_maintenu(self):
        # Q253 : choix de l'athlète après challenge ; un ❔ ne se maintient pas
        r = commande(bilan(renfo=[renfo(0)], maintenus={"G6": "choix de l'athlète"}))
        self.assertEqual(statuts(r)["G6"], "⚠️")
        self.assertIn("G6 ⚠️", r.message)
        self.assertIn("gardé : choix de l'athlète", r.ligne)
        r = commande(bilan(renfo=[renfo(6)], maintenus={"G6": "choix"}))
        self.assertEqual(statuts(r)["G6"], "❔")

    def test_velo(self):
        # 03.7 : 1,10 × et cumul ne visent que la course ; le coach constate
        e = bilan(terrain="velo")
        self.assertEqual(statuts(commande(e))["G1"], "❔")
        e["constats"].update(G1="sans plafond à vélo", G2="sans plafond à vélo", G3="aucune")
        self.assertEqual(statuts(commande(e))["G3"], "✅")

    def test_refus(self):
        for change in (lambda e: e.pop("course_a"), lambda e: e.pop("renfo"),
                       lambda e: e["semaines"][0]["seances"][0].pop("dure"),
                       lambda e: e["semaines"][0]["seances"][0].pop("role"),
                       lambda e: e["semaines"][0]["seances"][0].pop("format"),
                       lambda e: e["semaines"].append(copy.deepcopy(e["semaines"][0])),
                       lambda e: e.update(renfo=[renfo(0, "jambes")])):
            e = bilan()
            change(e)
            with self.assertRaises(DonneeManquante):
                commande(e)


class Bloc(Cas):
    """Semi du 11/04/2027, bloc 2 : G7 à G9 face à `volume` et `doses`, refaits par le script.

    Valeurs du bloc : sorties longues 95 / 95 / 100 / 75 min, volume 40 / 40 / 41 / 29 km
    (allégée : 0,70 × 41 = 28,7).
    """

    @classmethod
    def setUpClass(cls):
        jours = {"mardi": 1, "jeudi": 3, "samedi": 5}
        acts = []
        for lu, sl in ((date(2026, 11, 16), 80), (date(2026, 11, 23), 85), (date(2026, 11, 30), 85),
                       (date(2026, 12, 7), 90), (date(2026, 12, 14), 90)):
            for j, m in ((1, 50), (3, 50), (5, 45), (6, sl)):
                acts.append({"date": (lu + timedelta(days=j)).isoformat(), "duree_min": m,
                             "distance_km": m / 6, "facile": j != 1, "dure": False})
        cls.plan = {
            "date_plan": "2026-12-21", "niveau": "intermediaire", "bloc": 2,
            "objectif_a": {"nom": "Semi", "date": "2027-04-11", "sport": "route",
                           "distance_km": 21.1, "d_plus_m": 0, "duree_estimee_min": 105},
            "activites": acts, "courses_recentes": [], "allure_ef_s_km": 360,
            "semaine_type": {"mardi": "principale", "jeudi": "ef", "samedi": "ef",
                             "dimanche": "sortie_longue"},
            "seances_dures": {"1": {}, "2": {}, "3": {}, "4": {"principale": 50},
                              "5": {"principale": 50}, "6": {"principale": 55},
                              "7": {"principale": 45}}}
        serie = volume.commande(copy.deepcopy(cls.plan)).donnees["serie"]
        formats = {4: "2 × 8 × 30/30", 5: "2 × 9 × 30/30", 6: "2 × 10 × 30/30", 7: "2 × 6 × 30/30"}

        def seances(s):
            lu = date.fromisoformat(s["lundi"])
            liste = [(jours[x["jour"]], x["minutes"], "ef", {}) for x in s["ef"]]
            liste.append((6, s["sortie_longue_min"], "sortie_longue", {}))
            if s["semaine"] in formats:
                liste.append((1, cls.plan["seances_dures"][str(s["semaine"])]["principale"],
                              "principale", {"qualite": "VMA", "format": formats[s["semaine"]]}))
            return [{"date": (lu + timedelta(days=j)).isoformat(), "duree_min": m,
                     "distance_km": m / 6, "role": role, "dure": role == "principale", **plus}
                    for j, m, role, plus in liste]
        cls.semaines = [{"lundi": s["lundi"], "seances": seances(s)} for s in serie
                        if s["bloc"] == 2]
        cls.faites = [a for a in acts if a["date"] >= "2026-11-30"] + [
            x for s in serie if s["bloc"] == 1 for x in seances(s)]

    def bloc(self, **plus):
        lundis = [date.fromisoformat(s["lundi"]) for s in self.semaines]
        e = {"date": "2027-01-10", "niveau": "intermediaire", "terrain": "route",
             "allure_ef_s_km": 360, "activites": self.faites,
             "types_semaines": {"2027-01-04": "allegee"}, "semaines": self.semaines,
             "plan": self.plan, "contraintes": {"jours": OUVERT, "absences": []},
             "renfo": [{"date": (lu + timedelta(days=j)).isoformat(), "contenu": "lourd"}
                       for lu in lundis for j in (2, 4)],
             "constats": {"G11": "allures de ton carnet", "G12": "aucun imprévu ouvert"}}
        return copy.deepcopy({**e, **plus})

    def test_sans_defaut(self):
        r = commande(self.bloc())
        self.assertEqual(set(statuts(r).values()), {"✅"}, r.calculs)
        self.assertEqual(r.donnees["titre"],
                         "Grille d'autocontrôle : bloc 2, 11/01 → 07/02 · 12/12 ✅")
        self.assertEqual(r.ligne, "Grille d'autocontrôle : bloc 2, le 10/01/2027 · 12/12 ✅.")
        self.assertIn("sorties longues 1 h 35 / 1 h 35 / 1 h 40 / 1 h 15 · volume 40 / 40 / 41 / "
                      "29 km", r.message)
        self.assertIn("hausse forte : séances dures 0 → 1, sem. 4", r.message)
        # Au téléphone : titre, 4 groupes, renvoi au détail
        self.assertEqual(len([x for x in r.message.splitlines() if x]), 6)

    def test_deux_defauts(self):
        # Sem. 4 : deux EF de 15 min de plus = +30 min = 45 km ; sem. 5 : sortie longue +5 min
        e = self.bloc()
        for x in e["semaines"][0]["seances"]:
            if x["role"] == "ef":
                x["duree_min"] += 15
                x["distance_km"] += 2.5
        longue = next(x for x in e["semaines"][1]["seances"] if x["role"] == "sortie_longue")
        longue["duree_min"] += 5
        longue["distance_km"] += 5 / 6
        r = commande(e)
        self.assertEqual([k for k, s in statuts(r).items() if s == "❌"], ["G3", "G7", "G8"])
        self.assertIn("sem. 5 : sortie longue 1 h 40, calcul 1 h 35", texte(r, "G7"))
        self.assertIn("sem. 4", texte(r, "G8"))
        self.assertNotIn("sem. 5", texte(r, "G8"))       # +5 min : dans la tolérance
        self.assertIsNone(r.message)
        # Second passage, corrigé
        r = commande(self.bloc(corriges=[
            {"lignes": ["G3", "G8"], "texte": "sem. 4, EF raccourcies, 45 → 40 km"},
            {"lignes": ["G7"], "texte": "sem. 5, sortie longue 1 h 40 → 1 h 35"}]))
        self.assertIn("**Corrigé avant de te le montrer :** sem. 4, EF raccourcies, 45 → 40 km "
                      "(G3, G8) · sem. 5", r.message)
        self.assertTrue(r.ligne.endswith("12/12 ✅ · corrigés : G3, G7, G8."))

    def test_qualite_et_dose(self):
        # D2 : bloc au Seuil alors que le calcul dit VMA ; D3 : format changé
        for change, contient in (({"qualite": "Seuil", "format": "2 × 8 min"}, "calcul VMA"),
                                 ({"format": "2 x 10 x 30/30"}, "calcul VMA 2 × 8 × 30/30")):
            e = self.bloc()
            next(x for x in e["semaines"][0]["seances"] if x["dure"]).update(change)
            self.ligne("G9", "❌", e, contient)
        e = self.bloc()                                 # « x » et « × » : même format
        next(x for x in e["semaines"][0]["seances"] if x["dure"])["format"] = "2 x 8 x 30/30"
        self.ligne("G9", "✅", e)

    def test_a_la_carte(self):
        # Même qualité que la principale : refusé (01.8) ; créneau pas encore choisi : rien à doser
        for plus, attendu in (({"qualite": "VMA", "format": "2 × 8 × 30/30"}, "❌"), ({}, "✅")):
            e = self.bloc(acces_a_la_carte=True)
            next(x for x in e["semaines"][1]["seances"] if x["date"] == "2027-01-21").update(
                role="a_la_carte", dure=True, **plus)
            self.ligne("G9", attendu, e)

    def test_tout_le_bloc(self):
        e = self.bloc()
        del e["semaines"][2]
        with self.assertRaisesRegex(DonneeManquante, r"sem\. 6"):
            commande(e)

    def test_type_contraire_au_calcul(self):
        # D4 : une semaine pleine typée « reprise » échapperait aux hausses fortes
        e = self.bloc()
        e["semaines"][0]["type"] = "reprise"
        with self.assertRaisesRegex(DonneeManquante, "le calcul dit 'pleine'"):
            commande(e)

    def test_volume_reduit_par_la_securite(self):
        # Q252 : G3 prime sur G8, l'écart reste dit
        e = self.bloc(maintenus={"G8": "réduit par G3"})
        for x in e["semaines"][0]["seances"]:
            if x["role"] == "ef":
                x["duree_min"] -= 10
                x["distance_km"] -= 10 / 6
        r = self.ligne("G8", "⚠️", e, "réduit par G3")
        self.assertIn("11/12 ✅ · 1 ⚠️", r.donnees["titre"])


class Reprise(Cas):
    """Semi couru en A le 22/11/2026 : R1 et R2 comparées à `reprise`."""

    def reprise(self):
        base = cas_reprise()
        r = reprise.commande(copy.deepcopy(base))
        semaines = []
        for s in r.donnees["semaines"][:2]:
            seances = [{"date": x["date"], "duree_min": x["minutes"], "role": "ef", "dure": False}
                       for x in s["ef"]]
            if s["seance_dure"]:
                next(x for x in seances if x["date"] == s["seance_dure"]["date"]).update(
                    role="principale", dure=True, qualite="Seuil", format="3 × 4 min")
            if s["sortie_longue_min"]:
                seances.append({"date": "2026-12-06", "duree_min": s["sortie_longue_min"],
                                "role": "sortie_longue", "dure": False})
            semaines.append({"lundi": s["lundi"], "seances": seances})
        acts = [{**a, "dure": False, **({"course": "A"} if a["date"] == "2026-11-22" else {})}
                for a in base["activites"]]
        return {"date": "2026-11-23", "niveau": "intermediaire", "terrain": "route",
                "course_a": None, "allure_ef_s_km": 360, "activites": acts, "renfo": [],
                "types_semaines": {"2026-11-16": "course", "2026-11-09": "affutage"},
                "retour_intensite": r.donnees["retour_intensite"], "reprise": base,
                "semaines": semaines, "contraintes": {"jours": OUVERT, "absences": []},
                "constats": {"G11": "ok", "G12": "ok"}}

    def test_conforme(self):
        r = commande(self.reprise())
        self.assertEqual(set(statuts(r).values()), {"✅", "sans objet"}, r.calculs)
        self.assertIn("reprise, 23/11 → 06/12", r.donnees["titre"])

    def test_sortie_longue_hors_du_tableau(self):
        # D3 et D4 : 60 min au tableau, 90 min construites
        e = self.reprise()
        e["semaines"][1]["seances"][-1]["duree_min"] = 90
        self.ligne("G7", "❌", e, "R2 : sortie longue 1 h 30, calcul 1 h 00")

    def test_message_sans_code_interne(self):
        # QS55, défaut #42 : le détail garde les codes, le message non
        e = self.reprise()
        e["semaines"][1]["seances"][-1]["duree_min"] = 90
        e["maintenus"] = {k: "R2 : choix de l'athlète (03, règle 2)" for k in NOMS}
        r = self.ligne("G7", "⚠️", e, "R2 : sortie longue 1 h 30, calcul 1 h 00 (05, règle 1)")
        self.assertIn("G7 ⚠️ sem. du 30/11 : sortie longue 1 h 30, calcul 1 h 00, gardé : "
                      "sem. du 30/11 : choix de l'athlète", r.message)

    def test_pour_athlete(self):
        for brut, attendu in (
                ("3 séances (01, règles 3 et 8 ; 06, règle 1)", "3 séances"),
                ("non comparé (reprise après arrêt : 03, règle 8)",
                 "non comparé (reprise après arrêt)"),
                ("fin (03, règles 1, 2 et 10 ; Q258)", "fin"),
                ("`apres_seance` manque (07, règle 6)", "l'ordre dans la journée manque"),
                ("R4 : 2 h 45", "sem. du 28/12 : 2 h 45"),
                ("(G2, G3) · 1 h 05 (40 km), le 03/01", "(G2, G3) · 1 h 05 (40 km), le 03/01")):
            self.assertEqual(pour_athlete(brut, {"R4": "sem. du 28/12"}), attendu)

    def test_moins_que_le_plafond(self):
        # Une semaine « ≤ » de la reprise peut être plus légère
        r = reprise.commande(cas_reprise())
        e = self.reprise()
        e["semaines"][0]["seances"].pop()
        attendu = "✅" if r.donnees["semaines"][0]["plafond"] else "❌"
        self.ligne("G8", attendu, e)


class PlansCalcules(unittest.TestCase):
    """Un bloc recopié de `volume` et `doses` passe G7 à G9, quel que soit le profil."""

    PROFILS = {
        "marathon": ("intermediaire", {"sport": "route", "distance_km": 42.195, "d_plus_m": 0,
                                       "duree_estimee_min": 240}),
        "10 km": ("confirme", {"sport": "route", "distance_km": 10, "d_plus_m": 0,
                               "duree_estimee_min": 42}),
        "trail": ("intermediaire", {"sport": "trail", "distance_km": 30, "d_plus_m": 1500,
                                    "duree_estimee_min": 270, "montees_min": [25, 30, 20]}),
        "ultra": ("confirme", {"sport": "trail", "distance_km": 80, "d_plus_m": 4000,
                               "duree_estimee_min": 780, "montees_min": [60, 50]}),
        "débutant": ("debutant", {"sport": "route", "distance_km": 10, "d_plus_m": 0,
                                  "duree_estimee_min": 70}),
        "débutant sous 30 min": ("debutant", {"sport": "route", "distance_km": 5, "d_plus_m": 0,
                                              "duree_estimee_min": 40})}

    def plan(self, niveau, objectif):
        deb = niveau == "debutant"
        court = deb and objectif["distance_km"] == 5                    # 3 × 20 min (Q268)
        acts = []
        for n in range(6):
            lu = date(2026, 11, 9) + timedelta(days=7 * n)
            for j, m in [(j, 20 if court else 30) for j in (1, 3, 6)] if deb else ((1, 60), (3, 60), (5, 60), (6, 100)):
                acts.append({"date": (lu + timedelta(days=j)).isoformat(), "duree_min": m,
                             "distance_km": m / 6, "dure": False, "facile": True, "d_plus_m": 100,
                             **({"temps_couru_min": 8 if court else 18} if deb else {})})
        st = {"mardi": "principale", "jeudi": "ef", "dimanche": "sortie_longue"}
        if not deb:
            st["samedi"] = "ef"
        return {"date_plan": "2026-12-21", "niveau": niveau, "allure_ef_s_km": 360,
                "objectif_a": {"nom": "Course", "date": "2027-05-23", **objectif},
                "activites": acts, "courses_recentes": [], "semaine_type": st}

    def test_profils(self):
        jours = {"mardi": 1, "jeudi": 3, "samedi": 5, "dimanche": 6}
        for nom, (niveau, objectif) in self.PROFILS.items():
            plan = self.plan(niveau, objectif)
            serie = volume.commande(copy.deepcopy(plan)).donnees["serie"]
            for bloc in sorted({s["bloc"] for s in serie if s["bloc"]}):
                semaines = [s for s in serie if s["bloc"] == bloc]
                p = {**plan, "bloc": bloc, "sorties_longues_min": [
                    s["sortie_longue_min"] for s in semaines if s["type"] == "charge"]}
                try:
                    d = doses.commande(copy.deepcopy(p)).donnees
                except DonneeManquante as err:
                    self.fail(f"{nom}, bloc {bloc} : {err}")
                dose = {s["semaine"]: s["format"] for s in d["semaines"]}
                aff = {s["semaine"]: s for s in d["affutage"]}
                if aff:
                    semaines += [s for s in serie if not s["bloc"]]
                en_sl = d["qualite"] in ("Effort spécifique, allure marathon",
                                         "Effort spécifique, trail") and nom in ("marathon", "ultra")
                p["seances_dures"] = {}
                for s in semaines:
                    f = dose.get(s["semaine"])
                    a = aff.get(s["type"], {}).get("principale")
                    p["seances_dures"][str(s["semaine"])] = {"principale": 50} if a or (
                        f and not en_sl) else {}
                detail = {s["semaine"]: s for s in volume.commande(copy.deepcopy(p)).donnees["serie"]}
                construites = []
                for s in semaines:
                    s, lu = detail[s["semaine"]], date.fromisoformat(s["lundi"])
                    f = dose.get(s["semaine"])
                    a = aff.get(s["type"], {}).get("principale")
                    ss = [(jours[x["jour"]], x["minutes"], "ef", {}) for x in s["ef"]]
                    porte = {"qualite": d["qualite"], "format": f} if f else {
                        "qualite": d["affutage_qualites"][0], "format": a}
                    if s["sortie_longue_min"]:
                        ss.append((6, s["sortie_longue_min"], "sortie_longue",
                                   porte if f and en_sl else {}))
                    if a or (f and not en_sl):
                        ss.append((1, 50, "principale", porte))
                    couru = {"temps_couru_min": s["couru_min"] / len(ss)} if s["couru_min"] else {}
                    construites.append({"lundi": s["lundi"], "seances": [
                        {"date": (lu + timedelta(days=j)).isoformat(), "duree_min": m,
                         "distance_km": m / 6, "role": role, "dure": "format" in plus,
                         "d_plus_m": 100, **couru, **plus} for j, m, role, plus in ss]})
                r = commande({"date": "2026-12-21", "niveau": niveau, "allure_ef_s_km": 360,
                              "terrain": objectif["sport"], "activites": plan["activites"],
                              "semaines": construites, "plan": p, "renfo": [],
                              "contraintes": {"jours": OUVERT, "absences": []}})
                premier = ("G1", "G2", "G3") if nom.endswith("30 min") and bloc == 1 else ()
                for k in premier + ("G7", "G8", "G9"):
                    self.assertEqual(statuts(r)[k], "✅", f"{nom}, bloc {bloc}, {texte(r, k)}")


class SemaineEnCours(Cas):
    """QS54 : plan fait en milieu de semaine, semaine 1 le lundi d'après."""

    def mercredi(self, **plus):
        """Mercredi 11/11 : une séance faite sur quatre dans la semaine du 09/11."""
        acts = [a for a in passe() if a["date"] <= "2026-11-10"]
        return bilan(date="2026-11-11", activites=acts, **plus)

    RESTE = [a for a in passe() if a["date"] >= "2026-11-12"]

    def test_completee(self):
        r = commande(self.mercredi(semaine_en_cours=self.RESTE))
        self.assertEqual(set(statuts(r).values()), {"✅", "sans objet"}, r.calculs)
        self.assertEqual([statuts(r)[k] for k in ("G1", "G2", "G3")], ["✅"] * 3)
        self.assertTrue(any("3 prévue(s) d'ici dimanche" in x for x in r.entrees))

    def test_exigee(self):
        with self.assertRaisesRegex(DonneeManquante, "semaine_en_cours"):
            commande(self.mercredi())

    def test_vide(self):
        # Rien d'autre d'ici dimanche : la semaine est vraiment réduite, la hausse se voit
        self.ligne("G3", "❌", self.mercredi(semaine_en_cours=[]), "volume")

    def test_inutile(self):
        commande(bilan())                                       # dimanche : semaine finie
        e = bilan(date="2026-11-16")                            # la semaine entamée est contrôlée
        commande(e)
        with self.assertRaisesRegex(DonneeManquante, "déjà dans `semaines`"):
            commande({**e, "semaine_en_cours": [{**seance(1, 50), "dure": False}]})

    def test_dates(self):
        for jour, erreur in (("2026-11-10", "à dimanche seulement"),
                             ("2026-11-17", "à dimanche seulement")):
            with self.assertRaisesRegex(DonneeManquante, erreur):
                commande(self.mercredi(semaine_en_cours=[{**self.RESTE[0], "date": jour}]))
        e = self.mercredi(semaine_en_cours=[{**self.RESTE[0], "date": "2026-11-11"}])
        e["activites"].append({**self.RESTE[0], "date": "2026-11-11"})
        with self.assertRaisesRegex(DonneeManquante, "déjà dans `activites`"):
            commande(e)

    def test_seance_dure_prevue(self):
        # Dure prévue le dimanche 15/11, principale le mardi 17/11 : 48 h ; le lundi : trop près
        reste = [{**a, "dure": a["date"] == "2026-11-15"} for a in self.RESTE]
        s = bilan()["semaines"][0]["seances"]
        s[0] = seance(0, 50, "principale", True)
        self.ligne("G5", "❌", self.mercredi(semaine_en_cours=reste, semaines=[
            {"lundi": LUNDI.isoformat(), "seances": s}]))


class Stabilite(unittest.TestCase):

    def test_identifiants(self):
        self.assertEqual(list(NOMS), [f"G{n}" for n in range(1, 13)])

    def test_grille_md_decrit_chaque_ligne(self):
        doc = (Path(__file__).resolve().parents[2] / "skill" / "coach" / "references"
               / "grille.md").read_text(encoding="utf-8")
        for k in NOMS:
            self.assertIn(f"| {k} |", doc)


if __name__ == "__main__":
    unittest.main()
