"""Outils communs du script de calcul du coach.

PROTOTYPE (ticket #44, décisions QS6–QS15) : à reprendre avant la v0.5.
Bibliothèque standard seulement.
"""

import math
from datetime import date, timedelta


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


# --- dates et durées -----------------------------------------------------

def lundi(j):
    return j - timedelta(days=j.weekday())


def fmt_date(j):
    return j.strftime("%d/%m/%Y")


def fmt_duree(minutes):
    m = int(round(minutes))
    if m < 60:
        return f"{m} min"
    return f"{m // 60} h {m % 60:02d}"


def arrondi5(minutes):
    """Arrondi à 5 min le plus proche (moitié vers le haut)."""
    return int(math.floor(minutes / 5 + 0.5)) * 5


def plancher5(minutes):
    """Arrondi d'un plafond : vers le bas, à 5 min."""
    return int(math.floor(minutes / 5 + 1e-9)) * 5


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
        self.calculs = []
        self.signaux = []
        self.entrees = []
        self.donnees = {}

    def texte(self):
        parts = ["## Ligne carnet", self.ligne, "", "## Calculs"]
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
