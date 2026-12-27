"""Test de bout en bout : les 10 sous-commandes en ligne de commande, sur un même athlète.

Semi couru en A le 22/11/2026, puis un marathon : la sortie de `reprise` nourrit la suite, comme
le fait le coach.

Lancer : python -m unittest discover tests/calcul
"""

import json
import re
import subprocess
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor

from pathlib import Path

import test_grille
from test_reprise import cas

RACINE = Path(__file__).resolve().parents[2]
SCRIPT = RACINE / "skill" / "coach" / "scripts" / "calcul.py"
COMMANDES = {"allures", "decoupage", "doses", "garde-fous", "grille", "paliers", "reprise",
             "sortie-longue", "volume", "zones"}


def lancer(commande, e, *options):
    return subprocess.run([sys.executable, str(SCRIPT), commande, *options],
                          input=json.dumps(e).encode(), capture_output=True)


class BoutEnBout(unittest.TestCase):

    def donnees(self, commande, e):
        with ThreadPoolExecutor(2) as pool:         # les deux sorties en même temps
            p, t = pool.map(lambda options: lancer(commande, e, *options), (("--json",), ()))
        self.assertEqual(p.returncode, 0, p.stderr.decode())
        texte = t.stdout.decode()
        for titre in ("## Ligne carnet", "## Calculs", "## Signaux", "## Entrées"):
            self.assertIn(titre, texte)
        self.assertNotIn("None", texte)
        return json.loads(p.stdout)["donnees"]

    def test_parcours_complet(self):
        base = cas()
        reprise = self.donnees("reprise", base)
        self.assertEqual(reprise["debut_bloc1"], "2026-12-07")
        plan = {"date_plan": "2026-11-23", "niveau": "intermediaire", "allure_ef_s_km": 360,
                "objectif_a": {"nom": "Marathon", "date": "2027-04-11", "sport": "route",
                               "distance_km": 42.195, "d_plus_m": 100, "duree_estimee_min": 230},
                "courses_recentes": [{"date": "2026-11-22", "priorite": "A"}],
                "debut_bloc1": reprise["debut_bloc1"],
                "depart_reprise_min": reprise["depart_reprise_min"]}
        # 07/12 → 11/04 : N 18, affûtage 3, W 15 → 4 blocs
        self.assertEqual(self.donnees("decoupage", plan)["k"], 4)
        blocs = self.donnees("paliers", plan)["blocs"]
        self.assertEqual([b["palier"] for b in blocs], [1, 2, 3, 4])
        acts = [{**a, **({"course": "A"} if a["date"] == "2026-11-22" else {})}
                for a in base["activites"]]
        sl = self.donnees("sortie-longue", {**plan, "activites": acts})
        self.assertEqual(sl["depart"], reprise["depart_reprise_min"])
        volume = self.donnees("volume", {**plan, "activites": acts,
                                         "semaine_type": base["semaine_type"],
                                         "volume_reference_km": reprise["volume_reference_km"],
                                         "volume_bloc1_km": reprise["volume_bloc1_km"]})
        self.assertEqual(volume["serie"][0]["volume"], reprise["semaines"][-1]["volume_km"])
        self.assertEqual([s["sortie_longue_min"] for s in volume["serie"][:-1]],
                         [s["minutes"] for s in sl["serie"]])
        bloc4 = [s["num"] for s in self.donnees("decoupage", plan)["semaines"]
                 if s["bloc"] == 4 and s["type"] == "charge"]
        longues = [s["minutes"] for s in sl["serie"] if s["semaine"] in bloc4]
        doses = self.donnees("doses", {**plan, "bloc": 4, "sorties_longues_min": longues})
        self.assertEqual([a["semaine"] for a in doses["affutage"]], ["A-3", "A-2", "A-1"])
        self.donnees("allures", {**plan, "courses": [
            {"nom": "Semi", "date": "2026-11-22", "distance_km": 21.1, "duree_s": 6300,
             "d_plus_m": 50}]})
        # La reprise calculée passe ses propres garde-fous
        semaines = []
        for s in reprise["semaines"][:2]:
            seances = [{"date": x["date"], "duree_min": x["minutes"], "dure": False}
                       for x in s["ef"]]
            if s["seance_dure"]:
                next(x for x in seances if x["date"] == s["seance_dure"]["date"])["dure"] = True
            if s["sortie_longue_min"]:
                seances.append({"date": "2026-12-06", "duree_min": s["sortie_longue_min"],
                                "dure": False})
            semaines.append({"lundi": s["lundi"], "type": "reprise", "seances": seances})
        r = self.donnees("garde-fous", {"niveau": "intermediaire", "terrain": "route",
                                        "allure_ef_s_km": 360, "activites": acts,
                                        "types_semaines": {"2026-11-16": "course",
                                                           "2026-11-09": "affutage"},
                                        "semaines": semaines})
        self.assertTrue(r["respectes"], r)
        self.donnees("zones", {"sport": "course", "source": "semi", "confiance": "elevee",
                               "lthr_bpm": 170})

    def test_grille(self):
        r = self.donnees("grille", test_grille.Reprise().reprise())
        self.assertTrue(r["presentable"])
        self.assertIn("Écris « grille » pour le détail.", r["message"])

    def test_erreurs(self):
        p = lancer("decoupage", {})
        self.assertEqual(p.returncode, 1)
        self.assertIn("ÉCHEC : Donnée manquante", p.stderr.decode())

    def test_les_10_sous_commandes_sont_documentees(self):
        code = SCRIPT.read_text(encoding="utf-8")
        self.assertEqual(set(re.findall(r'^    "([a-z-]+)": ', code, re.M)), COMMANDES)
        doc = (RACINE / "skill" / "coach" / "references" / "calculs.md").read_text(encoding="utf-8")
        self.assertEqual(set(re.findall(r"^### `([a-z-]+)`", doc, re.M)), COMMANDES)


if __name__ == "__main__":
    unittest.main()
