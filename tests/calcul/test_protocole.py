"""Le protocole de test manuel annonce les lignes que le script donne vraiment.

Lancer : python -m unittest discover tests/calcul
"""

import copy
import json
import sys
import unittest
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parents[1] / "skill" / "coach" / "scripts"))

import allures  # noqa: E402
import decoupage  # noqa: E402
import doses  # noqa: E402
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


if __name__ == "__main__":
    unittest.main()
