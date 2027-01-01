"""Le coach lit les séances passées au carnet, pas au calendrier Garmin (#92).

Contrôle les consignes écrites, pas le comportement du coach en conversation.

Lancer : python -m unittest discover tests/calcul
"""

import re
import unittest
from pathlib import Path

COACH = Path(__file__).resolve().parents[2] / "skill" / "coach"
TITRE = "Séances prévues : carnet ou calendrier"


def lire(nom):
    return (COACH / nom).read_text(encoding="utf-8")


def section(texte, titre):
    """Texte d'une section, jusqu'au titre suivant de même niveau ou plus haut."""
    m = re.search(rf"^(#+) {re.escape(titre)}.*$", texte, re.M)
    if not m:
        raise AssertionError(f"section absente : {titre}")
    suite = texte[m.end():]
    fin = re.search(rf"^#{{1,{len(m.group(1))}}} ", suite, re.M)
    return suite[:fin.start()] if fin else suite


class SeancesPrevues(unittest.TestCase):

    def test_regle_a_un_seul_endroit(self):
        porteurs = [p.name for p in COACH.rglob("*.md") if f"## {TITRE}" in p.read_text(encoding="utf-8")]
        self.assertEqual(porteurs, ["garmin.md"])

    def test_chaque_periode_a_sa_source(self):
        lignes = [[c.strip() for c in li.strip("|").split("|")]
                  for li in section(lire("references/garmin.md"), TITRE).splitlines()
                  if li.startswith("|")]
        source = {li[0]: li[1].lower() for li in lignes}
        self.assertIn("carnet", source["Hier et avant"])
        self.assertNotIn("calendrier", source["Hier et avant"])
        for jour in ("Aujourd'hui", "Demain et après"):
            self.assertIn("calendrier", source[jour])
            self.assertIn("carnet", source[jour])

    def test_bilan_et_check_renvoient_a_la_regle(self):
        for nom, attendu in (("bilan.md", 1), ("check.md", 3)):
            self.assertGreaterEqual(lire(f"references/{nom}").count(f"§ {TITRE}"), attendu, nom)

    def test_bilan_ne_tire_pas_le_prevu_du_calendrier(self):
        temps1 = section(lire("references/bilan.md"), "Temps 1 : synthèse et questions")
        self.assertNotIn("`get_scheduled_workouts` (prévu)", temps1)
        self.assertNotIn("séance absente du calendrier", temps1)

    def test_menage_par_identifiant_du_carnet(self):
        menage = section(lire("references/garmin.md"), "Ménage de la bibliothèque")
        candidates = next(li for li in menage.splitlines() if li.startswith("2."))
        futures = next(li for li in menage.splitlines() if li.startswith("3."))
        self.assertIn("carnet", candidates)
        self.assertIn("ID", candidates)
        self.assertIn("calendrier", futures)
        self.assertIn("carnet", futures)

    def test_identifiant_note_a_la_creation(self):
        creation = section(lire("references/garmin.md"), "Déroulé de création")
        self.assertIn("ID de séance", next(li for li in creation.splitlines() if li.startswith("8.")))
        self.assertIn("que le calendrier relu ne montre pas s'écrit aussi", creation)
        self.assertIn("| Semaine | Jour | Séance (nom Garmin exact, ex. R \\| EF 45') | Statut | ID Garmin |",
                      lire("references/carnet.md"))

    def test_seance_disparue_seulement_a_venir(self):
        self.assertIn("séance à venir disparue du calendrier", lire("SKILL.md"))


if __name__ == "__main__":
    unittest.main()
