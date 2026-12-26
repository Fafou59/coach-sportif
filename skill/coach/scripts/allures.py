"""Allures de course depuis une course, un test, la vitesse critique ou une estimation
(02, règles 2, 3, 9 et 10, tableau A bis).

Sous-commande `allures`. Toutes les allures sortent de la vitesse critique (CS), qu'on tire de
la meilleure donnée disponible.
"""

import math
from datetime import timedelta

from commun import (DonneeManquante, Resultat, arrondi1, fmt_allure, fmt_date, lire, lire_choix,
                    lire_date, mediane)
from paliers import categorie

# Tableau A bis : % de la CS (bas, haut).
PCT_CS = {"Marathon": (80, 93), "Semi": (90, 97), "Seuil": (93, 97), "10 km": (97, 103),
          "Seuil haut": (100, 100), "5 km": (103, 108), "VMA": (110, 118)}
EF_MAX = 80
CODES = {"Marathon": "@42K", "Semi": "@21K", "10 km": "@10K", "5 km": "@5K"}
JOURS_COURSE, JOURS_COURSE_CONTINU, JOURS_CS = 56, 84, 112
BAISSE = 7.5            # milieu de 5–10 % (02, règles 9 et 10)


def milieu(nom):
    return sum(PCT_CS[nom]) / 2


def nom_distance(km):
    """Allure de course d'une distance (04, règle 12 ; QS39)."""
    if km <= 7.5:
        return "5 km"
    return "10 km" if km < 15 else "Semi" if km <= 25 else "Marathon"


def chrono(s):
    s = arrondi1(s)
    return f"{s // 3600} h {s % 3600 // 60:02d} min {s % 60:02d}" if s >= 3600 else (
        f"{s // 60} min {s % 60:02d}")


def virgule(x, n=1):
    return f"{x:.{n}f}".replace(".", ",")


def lire_courses(e, jour, limite):
    retenues, ecartees = [], []
    for n, c in enumerate(lire(e, "courses", "courses sur route : date, distance_km, duree_s, "
                               "d_plus_m", list, defaut=[])):
        x = {"nom": lire(c, "nom", f"courses[{n}].nom", str, defaut="course"),
             "date": lire_date(c, "date", f"courses[{n}].date"),
             "km": float(lire(c, "distance_km", f"courses[{n}].distance_km", (int, float))),
             "s": float(lire(c, "duree_s", f"courses[{n}].duree_s, en secondes", (int, float)))}
        d_plus = float(lire(c, "d_plus_m", f"courses[{n}].d_plus_m, 0 si plat", (int, float)))
        x["type"] = nom_distance(x["km"])
        x["cs"] = x["km"] * 1000 / x["s"] / (milieu(x["type"]) / 100)
        age = (jour - x["date"]).days
        if age < 0:
            raise DonneeManquante(f"Date invalide : courses[{n}] est après date_plan.")
        raison = ("parcours non plat" if categorie(d_plus / x["km"]) != "plat" else
                  "moins de 5 km" if x["km"] < 5 else
                  f"plus de {limite // 7} semaines" if age >= limite else None)
        (ecartees if raison else retenues).append({**x, "raison": raison})
    return sorted(retenues, key=lambda x: x["date"], reverse=True), ecartees


def vitesse_critique(efforts):
    """Pente (m/s) et ordonnée D' (m) de la droite distance–temps (02, règle 3)."""
    t = [x["s"] for x in efforts]
    d = [x["m"] for x in efforts]
    mt, md = sum(t) / len(t), sum(d) / len(d)
    sxx = sum((a - mt) ** 2 for a in t)
    if sxx == 0:
        raise DonneeManquante("efforts : durées identiques, vitesse critique incalculable "
                              "(02, règle 3).")
    cs = sum((a - mt) * (b - md) for a, b in zip(t, d)) / sxx
    return cs, md - cs * mt


def lire_repere(e, champ):
    """Test ou estimation donnés comme une allure nommée → (cs, libellé)."""
    d = lire(e, champ, "allure, s_km, source", dict, defaut=None)
    if d is None:
        return None
    nom = lire_choix(d, "allure", f"{champ}.allure", tuple(PCT_CS))
    s_km = float(lire(d, "s_km", f"{champ}.s_km, en secondes par km", (int, float)))
    source = lire(d, "source", f"{champ}.source, avec sa date", str)
    return {"cs": 1000 / s_km / (milieu(nom) / 100), "nom": nom, "s_km": s_km, "source": source}


def commande(e):
    r = Resultat("allures")
    jour = lire_date(e, "date_plan", "date du calcul")
    sport = lire_choix(e, "objectif_a.sport", "route, trail ou velo", ("route", "trail", "velo"))
    continu = lire(e, "entrainement_continu", "entraînement normal depuis la course", bool,
                   defaut=False)
    limite = JOURS_COURSE_CONTINU if continu else JOURS_COURSE
    courses, ecartees = lire_courses(e, jour, limite)
    test, estimation = lire_repere(e, "test"), lire_repere(e, "estimation")
    efforts, hors = [], 0
    for n, x in enumerate(lire(e, "efforts", "efforts quasi maximaux de 3 à 20 min", list,
                               defaut=[])):
        x = {"date": lire_date(x, "date", f"efforts[{n}].date"),
             "m": float(lire(x, "distance_m", f"efforts[{n}].distance_m", (int, float))),
             "s": float(lire(x, "duree_s", f"efforts[{n}].duree_s", (int, float)))}
        if 180 <= x["s"] <= 1200 and timedelta(0) <= jour - x["date"] <= timedelta(days=JOURS_CS):
            efforts.append(x)
        else:
            hors += 1
    if hors:
        r.signaux.append(f"{hors} effort(s) écarté(s) : hors de 3–20 min ou de plus de 16 "
                         "semaines (02, règle 3).")

    # Cascade : course > test > CS > estimation (02, règles 9 et 10)
    if courses:
        c = courses[0]
        cs, confiance = c["cs"], "élevée"
        source = (f"{c['nom']} du {fmt_date(c['date'])}, {virgule(c['km']).removesuffix(',0')} km "
                  f"en {chrono(c['s'])}")
        r.calculs.append(
            f"Donnée retenue : {source} = {fmt_allure(c['s'] / c['km'])}, allure {c['type']} "
            f"({virgule(milieu(c['type'])).removesuffix(',0')} % de la CS, milieu) → CS "
            f"{fmt_allure(1000 / cs)} (02, règle 9 et tableau A bis).")
        if len(courses) > 1:
            autre = next((x for x in courses[1:] if abs(x["km"] - c["km"]) > 0.5), None)
            r.signaux.append(
                "Question sur le référentiel : plusieurs courses récentes ; la plus récente fixe "
                "les allures, les autres servent de contrôle (QS49).")
            if autre:
                k = math.log(c["s"] / autre["s"]) / math.log(c["km"] / autre["km"])
                r.calculs.append(
                    f"Exposant de Riegel personnel : {virgule(k, 3)} (avec {autre['nom']} du "
                    f"{fmt_date(autre['date'])}), à titre de contrôle ; repère usuel 1,06 "
                    "(02, règle 9).")
                r.donnees["riegel"] = round(k, 3)
    elif test:
        cs, confiance = test["cs"], "moyenne"
        source = test["source"]
        r.calculs.append(f"Donnée retenue : {source}, {test['nom']} {fmt_allure(test['s_km'])} → CS "
                         f"{fmt_allure(1000 / cs)} (02, règle 10 et tableau A bis).")
    elif len(efforts) >= 3:
        cs, d_prime = vitesse_critique(efforts)
        if cs <= 0 or d_prime <= 0:
            raise DonneeManquante("efforts : droite distance–temps incohérente (ordonnée "
                                  f"{d_prime:.0f} m) ; efforts sans doute pas maximaux "
                                  "(02, règle 3).")
        confiance = "moyenne"
        source = "vitesse critique sur " + ", ".join(
            f"{chrono(x['s'])} le {fmt_date(x['date'])}" for x in sorted(
                efforts, key=lambda x: x["s"]))
        r.calculs.append(f"Donnée retenue : {source} ; pente distance–temps = {virgule(cs, 2)} m/s "
                         f"→ CS {fmt_allure(1000 / cs)}, ordonnée {d_prime:.0f} m (02, règle 3).")
        r.signaux.append("Vitesse critique : un plancher si les efforts n'étaient pas maximaux "
                         "(02, règle 3).")
    elif estimation:
        cs, confiance, source = estimation["cs"], "faible", estimation["source"]
        r.calculs.append(f"Donnée retenue : {source}, {estimation['nom']} "
                         f"{fmt_allure(estimation['s_km'])} → CS {fmt_allure(1000 / cs)} (02, "
                         "règle 9 et tableau A bis).")
        if lire(e, "estimation.sans_donnee_recente", "retour de blessure ou plus de 3 semaines "
                "d'arrêt", bool, defaut=False):
            cs *= 1 - BAISSE / 100
            source += ", baissé de 7,5 %"
            r.calculs.append(f"Sans donnée récente : vitesses −7,5 %, milieu de 5–10 % → CS "
                             f"{fmt_allure(1000 / cs)} (02, règles 9 et 10).")
        r.signaux.append("Confiance faible : proposer les tests adaptés, sauf garde-fou (moins de "
                         "3–4 semaines après un marathon, retour de blessure, moins de 3 mois de "
                         "pratique) (02, règles 4 et 9).")
    else:
        raise DonneeManquante(
            "Donnée manquante : courses, test, 3 efforts de 3 à 20 min ou estimation (02, règle 9) ; "
            "une allure se calcule toujours, au besoin depuis une estimation de confiance faible.")

    def allure(nom, pct=None):
        return 100000 / cs / (pct or milieu(nom))

    # Les allures de séance
    noms = ["Seuil", "Seuil haut", "VMA"]
    objectif, chrono_vise = None, None
    if sport == "route":
        km = float(lire(e, "objectif_a.distance_km", "distance officielle", (int, float)))
        objectif = nom_distance(km)
        noms.append(objectif)
        chrono_vise = lire(e, "objectif_a.chrono_vise_min", "chrono visé validé, en min",
                           (int, float), defaut=None)
    reperes = {"EF": arrondi1(allure(None, EF_MAX))}
    lignes = [f"| EF | plus lente que {fmt_allure(reperes['EF'])} | {source} | {confiance} | "
              f"{fmt_date(jour)} |"]
    r.calculs.append(f"EF : moins de {EF_MAX} % de la CS → plus lente que "
                     f"{fmt_allure(reperes['EF'])}, borne à vérifier au test de la parole (02, "
                     "règle 9).")
    for nom in noms:
        bas, haut = PCT_CS[nom]
        v = reperes[nom] = arrondi1(allure(nom))
        plage = "" if bas == haut else (f", plage {fmt_allure(allure(nom, haut))[:-3]}–"
                                        f"{fmt_allure(allure(nom, bas))}")
        pct = f"{bas} %" if bas == haut else f"{virgule(milieu(nom)).removesuffix(',0')} %"
        role = f"Allure objectif {CODES[nom]}" if nom == objectif else nom
        r.calculs.append(f"{role} : {pct} de la CS" + ("" if bas == haut else ", milieu de "
                         f"{bas}–{haut} %") + f" → {fmt_allure(v)}{plage} (02, tableau A bis).")
        lignes.append(f"| {role} | {fmt_allure(v)} | {source} | {confiance} | {fmt_date(jour)} |")
    if sport == "trail":
        r.calculs.append("Pas d'allure objectif en trail : effort et FC (02, tableau A bis).")
    if chrono_vise:
        vise = chrono_vise * 60 / km
        pct = 100000 / vise / cs
        bas, haut = PCT_CS[objectif]
        texte = (f"Chrono visé : {chrono(chrono_vise * 60)} = {fmt_allure(vise)}, "
                 f"{virgule(pct)} % de la CS, repère {bas}–{haut} %")
        r.calculs.append(texte + " (02, tableau A bis).")
        r.donnees["chrono_vise"] = {"s_km": arrondi1(vise), "pct_cs": round(pct, 1)}
        if pct > haut + 1e-9:
            r.signaux.append(texte + " : plus rapide que les données ne le permettent, à dire au "
                             "verdict (02, règle 9).")

    # Contrôle de cohérence (02, règle 9)
    marathon = arrondi1(allure("Marathon"))
    faciles = [a["duree_min"] * 60 / a["distance_km"] for a in lire(
        e, "activites", "séances", list, defaut=[]) if a.get("facile") and a.get("distance_km")
        and timedelta(0) <= jour - lire_date(a, "date", "activites.date") <= timedelta(days=42)]
    controles = []
    if faciles:
        m = arrondi1(mediane(faciles))
        ok = m > marathon
        controles.append((ok, f"EF réelle {fmt_allure(m)} (médiane de {len(faciles)} sortie(s) "
                          f"facile(s)) plus lente que l'allure marathon {fmt_allure(marathon)}"))
        r.donnees["allure_ef_s_km"] = m
        if m < reperes["EF"]:
            controles.append((False, f"EF réelle {fmt_allure(m)} plus lente que la borne "
                              f"{fmt_allure(reperes['EF'])}"))
        elif ok:
            controles.append((True, f"EF réelle plus lente que la borne {fmt_allure(reperes['EF'])}"))
    controles += [
        (reperes["Seuil"] < marathon, f"Seuil {fmt_allure(reperes['Seuil'])} plus rapide que "
         f"l'allure marathon {fmt_allure(marathon)}"),
        (reperes["VMA"] < arrondi1(allure("5 km")), f"VMA {fmt_allure(reperes['VMA'])} plus rapide "
         f"que l'allure 5 km {fmt_allure(allure('5 km'))}")]
    for n, s in enumerate(lire(e, "seances_tenues", "séances dures tenues : date, allure, s_km",
                               list, defaut=[])):
        nom = lire_choix(s, "allure", f"seances_tenues[{n}].allure", tuple(PCT_CS))
        v = float(lire(s, "s_km", f"seances_tenues[{n}].s_km", (int, float)))
        ecart = 100 * (allure(nom) / v - 1)
        bas, haut = PCT_CS[nom]
        marge = max((haut - bas) / 2, 3)
        controles.append((abs(ecart) <= marge + 1e-9, f"séance {nom} du "
                          f"{fmt_date(lire_date(s, 'date', f'seances_tenues[{n}].date'))} tenue à "
                          f"{fmt_allure(v)}, {virgule(abs(ecart))} % plus "
                          f"{'rapide' if ecart >= 0 else 'lente'} que {fmt_allure(allure(nom))}"))
    for x in ecartees + courses[1:]:
        ecart = 100 * (x["cs"] / cs - 1)
        controles.append((abs(ecart) <= 3 + 1e-9, f"{x['nom']} du {fmt_date(x['date'])}"
                          + (f" ({x['raison']})" if x["raison"] else "") + f" : CS "
                          f"{fmt_allure(1000 / x['cs'])}, {virgule(abs(ecart))} % plus "
                          f"{'rapide' if ecart >= 0 else 'lente'}"))
    for ok, texte in controles:
        r.calculs.append(f"Contrôle : {texte} {'✅' if ok else '❌'} (02, règle 9).")
        if not ok:
            r.signaux.append(f"Écart de cohérence : {texte} ; à expliquer (forme, course ancienne, "
                             "chaleur, relief) ou données à revoir (02, règle 9).")

    r.ligne = "\n".join(lignes)
    r.entrees += [f"date {fmt_date(jour)}", f"{len(courses)} course(s) retenue(s), "
                  f"{len(ecartees)} écartée(s), {len(efforts)} effort(s) de 3 à 20 min",
                  f"fenêtre des courses : {limite // 7} semaines"]
    r.donnees.update(cs_m_s=round(cs, 3), cs_s_km=arrondi1(1000 / cs), confiance=confiance,
                     allures=reperes, objectif=objectif,
                     coherent=all(ok for ok, _ in controles))
    return r
