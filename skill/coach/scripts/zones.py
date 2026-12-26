"""Bandes FC, zones Z1–Z5 et zones de puissance (02, règles 5 à 7 et tableau B).

Sous-commande `zones`, un sport à la fois.
"""

import math

from commun import (DonneeManquante, Resultat, arrondi1, fmt_date, lire, lire_choix,
                    lire_date)

COGGAN = [("Z1", 0), ("Z2", 56), ("Z3", 76), ("Z4", 91), ("Z5", 106), ("Z6", 121)]


def seuil_bas(repere, pct):
    """Première valeur entière à pct % du repère ou plus."""
    return math.ceil(repere * pct / 100 - 1e-9)


def au_dessus(repere, pct):
    """Première valeur entière strictement au-dessus de pct % du repère."""
    return math.floor(repere * pct / 100 + 1e-9) + 1


def ftp(e, r):
    """02, règles 5 et 6 : FTP connue, 20 min × 0,95, ou rampe × 0,75."""
    if e.get("ftp_w") is not None:
        w = arrondi1(lire(e, "ftp_w", "FTP en W", (int, float)))
        r.calculs.append(f"FTP : {w} W, donnée.")
        return w
    if e.get("puissance_20min_w") is not None:
        p = lire(e, "puissance_20min_w", "meilleure puissance sur 20 min, en W", (int, float))
        jour = lire_date(e, "date", "date du jour")
        effort = lire_date(e, "date_effort", "date de l'effort de 20 min")
        if (jour - effort).days >= 42:
            raise DonneeManquante(f"Effort de 20 min du {fmt_date(effort)} : 6 semaines ou plus. "
                                  "Proposer un test de 20 min ou un test rampe (02, règle 6).")
        w = arrondi1(0.95 * p)
        r.calculs.append(f"FTP : 0,95 × {p:g} W (20 min, {fmt_date(effort)}) = {w} W "
                         "(02, règles 5 et 6).")
        return w
    if e.get("puissance_1min_rampe_w") is not None:
        p = lire(e, "puissance_1min_rampe_w", "meilleure minute du test rampe, en W",
                 (int, float))
        w = arrondi1(0.75 * p)
        r.calculs.append(f"FTP : 0,75 × {p:g} W (meilleure minute du test rampe) = {w} W "
                         "(02, règle 6).")
        return w
    return None


def commande(e):
    r = Resultat("zones")
    sport = lire_choix(e, "sport", "course ou velo", ("course", "velo"))
    source = lire(e, "source", "source précise du repère : course ou test, et date", str)
    confiance = lire_choix(e, "confiance", "elevee, moyenne ou faible",
                           ("elevee", "moyenne", "faible"))
    confiance = confiance.replace("elevee", "élevée")
    lthr = lire(e, "lthr_bpm", "FC au seuil, en bpm", (int, float), defaut=None)
    w = ftp(e, r) if sport == "velo" else None
    if lthr is None and w is None:
        raise DonneeManquante(
            "Donnée manquante : lthr_bpm (FC moyenne des 20 dernières min d'un effort solo de "
            "30 min à fond, ou d'un 10 km à fond)"
            + (", ou ftp_w, puissance_20min_w, puissance_1min_rampe_w" if sport == "velo" else "")
            + " (02, règles 6 et 7).")
    lignes = []
    if lthr is not None:
        lthr = arrondi1(lthr)
        if sport == "course":
            nom, bas, haut = "Course", seuil_bas(lthr, 90), seuil_bas(lthr, 100)
            planchers = [seuil_bas(lthr, p) for p in (85, 90, 95, 100)]
            r.calculs.append(f"Bandes : Facile < 90 % de {lthr}, Seuil 90–99 %, Au-dessus ≥ 100 % "
                             "(02, règle 7, Friel).")
        else:
            nom, bas, haut = "Vélo", seuil_bas(lthr, 84), au_dessus(lthr, 105)
            planchers = [seuil_bas(lthr, p) for p in (69, 84, 95)] + [haut]
            r.calculs.append(f"Bandes : Facile < 84 % de {lthr}, Seuil 84–105 %, Au-dessus > 105 % "
                             "(02, règle 7, Coggan).")
        parole = lire(e, "plafond_parole_bpm", "plafond Facile au test de la parole",
                      (int, float), defaut=None)
        plafond = bas - 1
        if parole is not None and parole < plafond:
            plafond = arrondi1(parole)
            r.calculs.append(f"Plafond Facile : {plafond} bpm au test de la parole, sous les "
                             f"{bas - 1} bpm calculés (02, règle 7).")
        elif parole is None:
            r.signaux.append("Plafond Facile non vérifié au test de la parole : le proposer "
                             "(02, règle 7).")
        r.calculs.append(f"Planchers Z2 à Z5 du compte Garmin (analyse) : "
                         + " / ".join(map(str, planchers))
                         + " bpm ; Z1 garde son plancher actuel (02, règle 7).")
        lignes.append(f"| {nom} | {lthr} | ≤ {plafond} | {bas}–{haut - 1} | ≥ {haut} | {source} "
                      f"| {confiance} |")
        r.donnees.update(lthr=lthr, facile_max=plafond, seuil=[bas, haut - 1], au_dessus=haut,
                         planchers=planchers)
    if w is not None:
        bornes = [seuil_bas(w, p) for _, p in COGGAN] + [au_dessus(w, 150)]
        zones = {z: [bornes[i], bornes[i + 1] - 1] for i, (z, _) in enumerate(COGGAN)}
        r.calculs.append("Zones de puissance : " + " · ".join(
            f"{z} {'≤ ' + str(b) if a == 0 else f'{a}–{b}'} W" for z, (a, b) in zones.items())
            + " (02, tableau B).")
        lignes.append(f"| FTP | {w} W | {source} | {confiance} | "
                      + (fmt_date(lire_date(e, "date", "date du jour")) if e.get("date") else "")
                      + " |")
        r.donnees.update(ftp=w, zones=zones)
    r.ligne = "\n".join(lignes)
    r.entrees += [f"sport {sport}", f"source : {source}", f"confiance {confiance}"]
    return r
