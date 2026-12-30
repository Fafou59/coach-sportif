"""Démarrage après la reprise : le réalisé remplace la théorie (06, règle 1 ; Q273–Q286).

Sert quand la semaine 1 du plan tombe après la date théorique du bloc 1. Lu par `decoupage`,
`sortie-longue`, `volume` et `doses`, pour qu'ils partent tous du même état (QS53).
"""

from datetime import timedelta

from commun import DonneeManquante, fmt_date, lire, lire_date, lundi, part_arret
from garde_fous import TYPES

REDUITE = 0.80              # au plus 80 % de la dernière semaine pleine (03, règle 5 ; Q277)
EXCEPTION = 1.10            # la plus haute ne dépasse pas 1,10 × la deuxième (Q274)
ECART = 0.10                # écart théorie / réalisé signalé au-delà (Q280)
DECLAREES = ("allegee", "recuperation", "imprevu")


def lire_types(e):
    types = {}
    for jour, t in lire(e, "types_semaines", "type des semaines passées non pleines", dict,
                        defaut={}).items():
        if t not in TYPES:
            raise DonneeManquante(f"Valeur invalide : types_semaines {jour} = {t!r} ; attendu : "
                                  + ", ".join(TYPES) + ".")
        types[lundi(lire_date({"j": jour}, "j", "types_semaines"))] = t
    return types


def deux_plus_hautes(valeurs):
    """La plus haute valeur, sans dépasser 1,10 × la deuxième (Q274, Q275)."""
    v = sorted(valeurs, reverse=True)
    return min(v[0], EXCEPTION * v[1]) if len(v) > 1 else v[0]


def ecart_fort(reel, theorie):
    return abs(reel / theorie - 1) > ECART + 1e-9


def pct_ecart(reel, theorie):
    return f"{100 * (reel / theorie - 1):+.0f} %".replace("-", "−")


class Realise:
    """Ce que l'athlète a couru depuis la course, vu de la date du plan."""

    def __init__(self, e, date_plan, s1, bloc1, course):
        self.date_plan, self.bloc1 = date_plan, bloc1
        self.en_cours = lundi(date_plan) if s1 > lundi(date_plan) else None
        debut = lundi(course) + timedelta(days=7)
        types = lire_types(e)
        durees, longues, avec_course = {}, {}, set()
        for n, a in enumerate(lire(e, "activites", "séances de course faites depuis la course A : "
                                   "le bloc 1 théorique est passé, le plan part du réalisé", list)):
            jj = lire_date(a, "date", f"activites[{n}].date")
            if not debut <= jj <= date_plan or jj >= s1:    # séances du jour comprises (Q283)
                continue
            du = float(lire(a, "duree_min", f"activites[{n}].duree_min", (int, float)))
            lu = lundi(jj)
            durees[lu] = durees.get(lu, 0) + du
            longues[lu] = max(longues.get(lu, 0), du)
            if a.get("course"):
                avec_course.add(lu)
        self.durees, self.longues = durees, longues

        # Semaines finies, dans l'ordre : pleine, réduite ou sans course (Q277)
        self.reduites, pleine, suite = [], None, []
        self.charges_faites = 0
        fin = self.en_cours or s1
        lu = debut
        while lu < fin:
            if pleine is None and not durees.get(lu):   # rien couru encore depuis la course
                suite.append(lu)
            elif lu not in avec_course and self._basse(lu, types, pleine):
                suite.append(lu)
                self.reduites.append(lu)
                self.charges_faites = 0
            else:
                if lu not in avec_course:
                    pleine = durees[lu]
                suite = []
                if lu >= bloc1:
                    self.charges_faites += 1
            lu += timedelta(days=7)

        # Semaine en cours : relève le départ, ne l'abaisse pas (Q283)
        self.question, self.en_cours_pleine = None, False
        if self.en_cours:
            du = durees.get(self.en_cours, 0)
            if types.get(self.en_cours) in DECLAREES:
                suite.append(self.en_cours)
                self.reduites.append(self.en_cours)
                self.charges_faites = 0
            elif (pleine and du > REDUITE * pleine) \
                    or self.en_cours in avec_course:
                suite = []
                self.charges_faites += 1
                self.en_cours_pleine = True
            else:
                if not suite:
                    self.charges_faites += 1            # comptée comme une semaine de charge
                if pleine and date_plan.weekday() >= 5:
                    self.question = (
                        f"Semaine en cours du {fmt_date(self.en_cours)} : {100 * du / pleine:.0f} % "
                        "de la dernière semaine pleine, "
                        + ("comptée comme une semaine de charge" if not suite else
                           "pas encore comptée")
                        + ". Demande si elle est finie ; oui : relance avec types_semaines, "
                        + ("imprevu" if suite else "allegee") + " (04, règle 13).")

        # Semaines du départ : les 4 dernières courues, courses sautées
        courues = sorted(lu for lu in durees if lu not in avec_course)
        # Une seule semaine réduite tient lieu d'allégée (Q277) ; sans course, ou à partir de
        # deux de suite, c'est un arrêt (Q282)
        arret = len(suite) if len(suite) > 1 or (suite and not durees.get(suite[0])) else 0
        self.basses = [x for x in courues if arret and x >= suite[0]]
        self.avant = [x for x in courues if x not in self.basses][-4:]
        self.arret, self.part = arret, part_arret(arret) if arret else 1
        self.sans_course = arret and not self.basses
        self.allegee_faite = suite[0] if len(suite) == 1 and not arret else None
        # La règle vaut tant qu'une semaine de reprise compte dans les 4 lues (Q273)
        self.actif = not self.avant or any(lu < bloc1 for lu in self.avant)

    def _basse(self, lu, types, pleine):
        du = self.durees.get(lu, 0)
        if types.get(lu) in DECLAREES:
            return True
        if types.get(lu) == "pleine":
            return False
        return pleine is not None and du <= REDUITE * pleine + 1e-9

    def niveau(self, valeurs, theorie=None, reduire=True):
        """Départ réalisé pour une mesure par semaine (minutes, km, sortie longue).

        `theorie` : départ prévu, 75 % de la référence, seule base si rien n'est couru depuis la
        course. `reduire` : False pour un débutant sous 30 min (03, règle 10).
        """
        if not self.avant and theorie is None:
            return None
        habituel = (deux_plus_hautes([valeurs[lu] for lu in self.avant]) if self.avant
                    else theorie / 0.75)
        if not self.arret or (self.avant and not reduire):
            return habituel
        reel = deux_plus_hautes([valeurs[lu] for lu in self.basses]) if self.basses else 0
        return min(habituel, max(reel, self.part * habituel))

    def explique(self, valeurs, fmt):
        """Le calcul du départ, en toutes lettres."""
        if not self.avant:
            return (f"aucune semaine finie courue depuis la course, {self.arret} semaine(s) → "
                    f"{100 * self.part:.0f} % de la référence d'avant la course (03, règle 8)")
        texte = (f"la plus haute des {len(self.avant)} semaines courues "
                 + ("avant l'arrêt" if self.arret else f"au {fmt_date(self.date_plan)}")
                 + ", au plus 1,10 × la deuxième : " + " / ".join(fmt(valeurs[lu])
                                                                 for lu in self.avant))
        if self.arret:
            texte += (f" ; {self.arret} semaine(s) "
                      + ("sans course" if self.sans_course else "réduites ou sans course")
                      + f" de suite → {100 * self.part:.0f} %"
                      + ("" if self.sans_course else ", jamais sous le réel de ces semaines")
                      + " (03, règle 8)")
        return texte

    def source(self):
        """Mention courte, pour la Ligne carnet."""
        return f"réalisé au {fmt_date(self.date_plan)}" + (
            f", {100 * self.part:.0f} % après {self.arret} semaine(s) "
            + ("d'arrêt" if self.sans_course else "réduites") if self.arret else "")
