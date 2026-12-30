"""Outils communs du script de calcul du coach.

Bibliothèque standard seulement (QS6). Chaque règle appliquée cite son fichier et son
numéro dans le référentiel, qui fait foi (QS13).
"""

import math
from datetime import date, timedelta

NIVEAUX = ("debutant", "intermediaire", "confirme")
NOMS_NIVEAUX = {"debutant": "débutant", "intermediaire": "intermédiaire", "confirme": "confirmé"}


class DonneeManquante(Exception):
    """Entrée absente ou invalide : le script refuse au lieu d'inventer (QS8)."""


# --- lecture des entrées -------------------------------------------------

def lire(d, chemin, aide, type_=None, defaut=...):
    """Lit d["a"]["b"] pour chemin "a.b" ; refuse si absent (sauf défaut)."""
    v = d
    for cle in chemin.split("."):
        if not isinstance(v, dict) or cle not in v or v[cle] is None:
            if defaut is not ...:
                return defaut
            raise DonneeManquante(f"Donnée manquante : {chemin} ({aide}).")
        v = v[cle]
    if type_ is not None and not isinstance(v, type_):
        raise DonneeManquante(f"Donnée invalide : {chemin} ({aide}).")
    return v


def lire_date(d, chemin, aide, defaut=...):
    v = lire(d, chemin, aide + ", AAAA-MM-JJ", defaut=defaut)
    if v is None or isinstance(v, date):
        return v
    try:
        return date.fromisoformat(v)
    except (TypeError, ValueError):
        raise DonneeManquante(f"Date invalide : {chemin} = {v!r} (AAAA-MM-JJ).")


def lire_choix(d, chemin, aide, valeurs, defaut=...):
    v = lire(d, chemin, aide, defaut=defaut)
    if v not in valeurs:
        raise DonneeManquante(
            f"Valeur invalide : {chemin} = {v!r} ; attendu : {', '.join(map(str, valeurs))}.")
    return v


def lire_courses(e):
    """Courses récentes avec leur priorité (06, règle 1 ; QS22) : [{date, priorite}].

    Lues dans `courses_recentes` ([] = aucune) et dans les séances de `activites` dont le
    champ `course` vaut "A", "B" ou "C". L'une des deux listes est exigée : une course
    récente passée sous silence avancerait le bloc 1.
    """
    if e.get("courses_recentes") is None and e.get("activites") is None:
        raise DonneeManquante(
            "Donnée manquante : courses_recentes (courses A des 12 dernières semaines, B et C des 6 "
            "dernières, avec leur priorité ; [] s'il n'y en a pas).")
    courses = {}
    for n, c in enumerate(lire(e, "courses_recentes", "liste", list, defaut=[])):
        jj = lire_date(c, "date", f"courses_recentes[{n}].date")
        courses[jj] = lire_priorite(c, "priorite", jj)
    for n, a in enumerate(lire(e, "activites", "liste", list, defaut=[])):
        if a.get("course"):
            jj = lire_date(a, "date", f"activites[{n}].date")
            p = lire_priorite(a, "course", jj)
            if courses.get(jj, p) != p:
                raise DonneeManquante(f"Course du {fmt_date(jj)} : deux priorités différentes.")
            courses[jj] = p
    velo = {c.get("date") for c in e.get("courses_recentes") or [] if c.get("sport") == "velo"}
    return [{"date": jj, "priorite": p, "velo": jj.isoformat() in velo}
            for jj, p in sorted(courses.items())]


def lire_blocs_faits(e):
    """Blocs déjà faits, pour un nouveau découpage (04, règle 13, point 7)."""
    blocs = []
    for n, b in enumerate(lire(e, "blocs_faits", "liste", list, defaut=[])):
        nom = f"blocs_faits[{n}]"
        phase = lire_choix(b, "phase", nom, ("base", "specifique"))
        blocs.append({"phase": phase.replace("specifique", "spécifique"),
                      "palier": lire_choix(b, "palier", nom, (None, 1, 2, 3, 4), defaut=None),
                      "semaines": lire(b, "semaines", f"{nom}.semaines, nombre de semaines", int)})
    return blocs


def allure_ef(e, jour):
    """Allure EF pour convertir minutes et km (02, règle 9 ; QS28) : (s/km ou None, source).

    Celle du carnet si elle est donnée, sinon la médiane des allures réelles des séances
    `facile` des 6 semaines avant `jour`.
    """
    v = lire(e, "allure_ef_s_km", "allure EF du carnet, en s/km", (int, float), defaut=None)
    if v:
        return float(v), f"{fmt_allure(v)}, carnet"
    al = []
    for a in e.get("activites") or []:
        if a.get("facile") and a.get("distance_km") and a.get("duree_min"):
            jj = lire_date(a, "date", "activites.date")
            if timedelta(0) < jour - jj <= timedelta(days=42):
                al.append(a["duree_min"] * 60 / a["distance_km"])
    if not al:
        return None, "inconnue"
    v = arrondi1(mediane(al))
    return float(v), f"{fmt_allure(v)}, médiane de {len(al)} sortie(s) facile(s) sur 6 semaines"


def lire_priorite(d, cle, jj):
    p = d.get(cle)
    if p not in ("A", "B", "C"):
        raise DonneeManquante(
            f"Donnée manquante : priorité de la course du {fmt_date(jj)} "
            f"({cle} : \"A\", \"B\" ou \"C\", à demander à l'athlète) (06, règle 1).")
    return p


# --- dates et durées -----------------------------------------------------

def lundi(j):
    return j - timedelta(days=j.weekday())


ARRETS = ((2, 0.75), (4, 0.50), (math.inf, 0.40))    # semaines sans course → part (03, règle 8)


def arret(lundis_courus, lundi_plan):
    """Semaines entières sans course juste avant le plan, et part à garder au départ."""
    n = (lundi_plan - max(lundis_courus)).days // 7 - 1
    return n, part_arret(n) if n else 1


def part_arret(n):
    """Part à garder après n semaines d'arrêt (03, règle 8)."""
    return next(p for borne, p in ARRETS if n <= borne)


def fmt_date(j):
    return j.strftime("%d/%m/%Y")


def fmt_duree(minutes):
    m = int(round(minutes))
    if m < 60:
        return f"{m} min"
    return f"{m // 60} h {m % 60:02d}"


def fmt_allure(s_km):
    """Allure en min:s par km."""
    s = arrondi1(s_km)
    return f"{s // 60}:{s % 60:02d}/km"


def arrondi5(minutes):
    """Arrondi à 5 min le plus proche (moitié vers le haut)."""
    return int(math.floor(minutes / 5 + 0.5)) * 5


def plancher5(minutes):
    """Arrondi d'un plafond : vers le bas, à 5 min."""
    return int(math.floor(minutes / 5 + 1e-9)) * 5


def arrondi1(x):
    """Arrondi à l'unité la plus proche (moitié vers le haut)."""
    return int(math.floor(x + 0.5 + 1e-9))


def mediane(valeurs):
    v = sorted(valeurs)
    n = len(v)
    if n % 2:
        return v[n // 2]
    return (v[n // 2 - 1] + v[n // 2]) / 2


# --- résultat ------------------------------------------------------------

class Resultat:
    """Les quatre parties de la sortie (QS9)."""

    def __init__(self, commande):
        self.commande = commande
        self.ligne = ""
        self.message = None         # `grille` : texte à recopier dans le message
        self.calculs = []
        self.signaux = []
        self.entrees = []
        self.donnees = {}

    def texte(self):
        parts = ["## Ligne carnet", self.ligne, ""]
        if self.message:
            parts += ["## Message", self.message, ""]
        parts += ["## Calculs"]
        parts += [f"- {c}" for c in self.calculs]
        parts += ["", "## Signaux"]
        parts += [f"- {s}" for s in self.signaux] or ["- Aucun."]
        parts += ["", "## Entrées"]
        parts += [f"- {e}" for e in self.entrees]
        return "\n".join(parts)

    def json(self):
        return {
            "commande": self.commande,
            "ligne": self.ligne,
            "calculs": self.calculs,
            "signaux": self.signaux,
            "entrees": self.entrees,
            "donnees": self.donnees,
        }
