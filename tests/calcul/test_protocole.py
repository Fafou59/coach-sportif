"""Le protocole de test manuel annonce les lignes que le script donne vraiment.

Lancer : python -m unittest discover tests/calcul
"""

import copy
import json
import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parents[1] / "skill" / "coach" / "scripts"))

import allures  # noqa: E402
import decoupage  # noqa: E402
import doses  # noqa: E402
import grille  # noqa: E402
import paliers  # noqa: E402
import reprise  # noqa: E402
import sortie_longue  # noqa: E402
import volume  # noqa: E402

MODULES = {"allures": allures, "reprise": reprise, "decoupage": decoupage, "paliers": paliers,
           "sortie-longue": sortie_longue, "volume": volume, "doses": doses}


class Protocole(unittest.TestCase):

    def setUp(self):
        self.cas = json.loads((ICI / "cas" / "semi-apres-marathon.json").read_text(encoding="utf-8"))
        self.texte = (ICI / "protocole-claude-ai.md").read_text(encoding="utf-8")

    def lignes(self, jour):
        return {nom: MODULES[nom].commande({**copy.deepcopy(e), "date_plan": jour}).ligne
                for nom, e in self.cas.items()}

    def test_lignes_du_protocole(self):
        self.assertEqual(set(self.cas), set(MODULES))
        for nom, ligne in self.lignes("2026-12-28").items():
            self.assertIn(ligne, self.texte, nom)

    def test_meme_resultat_toute_la_semaine(self):
        lundi, dimanche = self.lignes("2026-12-28"), self.lignes("2027-01-03")
        dimanche["allures"] = dimanche["allures"].replace("03/01/2027", "28/12/2026")
        self.assertEqual(lundi, dimanche)

    def test_correction_du_jeudi(self):
        # 1 h 15 puis 1 h le jeudi : la ligne ne bouge pas
        e = copy.deepcopy(self.cas["volume"])
        e["duree_max_min"]["jeudi"] = 75
        self.assertEqual(volume.commande(e).ligne, self.lignes("2026-12-28")["volume"])

    def test_grille_sans_defaut_chaque_jour_du_test(self):
        # Séances données dans le message ; faites ou prévues selon le jour du test
        semaine = [{"date": j, "duree_min": m, "distance_km": m / 5.5, "dure": False}
                   for j, m in (("2026-12-29", 40), ("2026-12-31", 40), ("2027-01-02", 40),
                                ("2027-01-03", 85))]
        plan = {**copy.deepcopy(self.cas["doses"]), **copy.deepcopy(self.cas["volume"]), "bloc": 1,
                "seances_dures": {n: {"principale": 50} for n in "123"}}
        dure = {1: ("Seuil", "3 × 4 min"), 2: ("Puissance en côte", "8 × 30 s"),
                3: ("Puissance en côte", "4 × 30 s")}
        rang = {"jeudi": 3, "samedi": 5}
        semaines = []
        for s in volume.commande(copy.deepcopy(plan)).donnees["serie"]:
            if s["bloc"] != 1:
                continue
            lundi = date.fromisoformat(s["lundi"])
            qualite, format_ = dure[s["semaine"]]
            seances = [(1, 50, "principale", {"qualite": qualite, "format": format_})]
            seances += [(rang[x["jour"]], x["minutes"], "ef", {}) for x in s["ef"]]
            seances.append((6, s["sortie_longue_min"], "sortie_longue", {}))
            semaines.append({"lundi": s["lundi"], "seances": [
                {"date": (lundi + timedelta(days=j)).isoformat(), "duree_min": m,
                 "distance_km": m / 5.5, "role": role, "dure": role == "principale", **plus}
                for j, m, role, plus in seances]})
        self.assertEqual(len(semaines), 3)
        faites = [{**a, "dure": False} for a in self.cas["volume"]["activites"]]
        for n in range(7):
            jour = (date(2026, 12, 28) + timedelta(days=n)).isoformat()
            r = grille.commande(copy.deepcopy({
                "date": jour, "niveau": "confirme", "terrain": "route", "allure_ef_s_km": 330,
                "activites": faites + [a for a in semaine if a["date"] < jour],
                "semaine_en_cours": [a for a in semaine if a["date"] >= jour],
                "types_semaines": {"2026-11-30": "course", "2026-12-07": "reprise",
                                   "2026-12-14": "reprise", "2026-12-21": "reprise",
                                   "2026-12-28": "reprise"},
                "semaines": semaines, "plan": plan, "renfo": [],
                "contraintes": {"jours": {"mardi": 75, "jeudi": 60, "samedi": None,
                                          "dimanche": None}, "absences": []},
                "constats": {"G11": "allures du carnet", "G12": "aucun imprévu ouvert"}}))
            for x in r.donnees["lignes"]:
                self.assertIn(x["statut"], ("✅", "sans objet"), f"{jour}, {x}")


if __name__ == "__main__":
    unittest.main()
