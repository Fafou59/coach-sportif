"""Série des sorties longues du plan (05, règles 1, 2, 3 et 12 ; 03, règles 1 et 6).

Sous-commande `sortie-longue`. Refait le découpage (QS10). Un cas que le référentiel ne
couvre pas est refusé, ou signalé « Question sur le référentiel » (tableau 05.3, ticket #60).
"""

import math
from datetime import timedelta

from commun import (NIVEAUX, NOMS_NIVEAUX, DonneeManquante, allure_ef as lire_allure_ef, arrondi1, arrondi5,
                    fmt_date, fmt_duree, lire, lire_choix, lire_date, lundi,
                    mediane, plancher5)
from decoupage import decouper

# Tableau 05.3, en minutes : (bas, haut) par niveau ; None = « — ».
TABLEAU_05_3 = {
    "10 km": [(60, 75), (75, 90), (90, 105)],
    "semi": [(90, 105), (105, 120), (120, 135)],
    "marathon": [(165, 180), (165, 180), (150, 180)],
    "marathon visé en plus de 4 h 30": [(210, 210), (210, 210), None],
    "trail < 30 km": [(120, 120), (150, 150), (180, 180)],
    "trail 40–80 km": [None, (240, 240), (240, 300)],
    "ultra > 80 km": [None, (300, 300), (300, 360)],
}


AFFUTAGE = {"A-3": 0.80, "A-2": 0.60}      # part de la dernière sortie longue de charge (Q227)
DEPART_DEBUTANT = 30                       # min, débutant qui ne court pas encore (Q221)


def ligne_05_3(o, duree_course):
    """Ligne du tableau 05.3 ; (ligne, signal ou None)."""
    if o["sport"] == "velo":
        raise DonneeManquante("Sortie longue vélo : pas de série calculée, le coach applique 05, règle 7.")
    d = o["distance_km"]
    if o["sport"] == "route":
        if d < 15:
            sig = None if 8 <= d <= 12 else (
                f"Question sur le référentiel : 05.3 n'a pas de ligne pour {d:g} km ; "
                "ligne 10 km appliquée.")
            return "10 km", sig
        if d <= 25:
            return "semi", None
        if duree_course > 270:
            return "marathon visé en plus de 4 h 30", None
        return "marathon", None
    if d < 30:
        return "trail < 30 km", None
    if d < 40:
        raise DonneeManquante(
            f"Question sur le référentiel : 05.3 n'a pas de ligne pour un trail de {d:g} km "
            "(trou entre 30 et 40 km). Le coach pose la question avant tout calcul.")
    if d <= 80:
        return "trail 40–80 km", None
    return "ultra > 80 km", None


def semaine_de(j, s1):
    return (lundi(j) - s1).days // 7 + 1


def en_km(minutes, allure_ef):
    return minutes * 60 / allure_ef


def serie(semaines, depart, pic, i_pic, allegee, histo, s1, allure_ef):
    """Construit la série semaine par semaine ; renvoie (lignes, semaines plafonnées).

    Semaine de charge j : valeur de la ligne régulière du départ au pic, arrondie à 5 min
    (05, règle 1). Une valeur au-delà de 1,10 × est ramenée au plafond, qui prime.
    `histo` : (jour, durée, km). `allure_ef` (s/km) : plafond contrôlé en distance (05,
    règle 2) ; None : en durée.
    """
    lignes, echecs = [], []
    derniere_charge = depart
    j = 0
    planifiees = []  # (dimanche, durée)
    mesure = (lambda du, km: km) if allure_ef else (lambda du, km: du)
    for s in semaines:
        if s["phase"] == "affûtage":
            if s["type"] in AFFUTAGE:
                lignes.append({"s": s, "val": arrondi5(derniere_charge * AFFUTAGE[s["type"]]),
                               "hausse": None, "ref": None, "plafond": None, "ok": True,
                               "prec": derniere_charge})
            continue
        dimanche = s["lundi"] + timedelta(days=6)
        debut_30 = dimanche - timedelta(days=30)
        refs = [mesure(du, km) for (jj, du, km) in histo if debut_30 <= jj < s["lundi"]]
        refs += [mesure(d, en_km(d, allure_ef) if allure_ef else None)
                 for (jj, d) in planifiees if jj >= debut_30]
        ref = max(refs) if refs else None
        if s["type"] == "charge":
            j += 1
            val = pic if j >= i_pic or pic <= depart else arrondi5(depart + (pic - depart) * j / i_pic)
            if pic > depart:
                val = max(val, derniere_charge)
        else:
            val = derniere_charge if allegee == "maintenue" else arrondi5(derniere_charge * 0.75)
            hausse = None
        if not ref:
            plafond = None
        elif allure_ef:
            plafond = math.floor(1.10 * ref * allure_ef / 60 + 1e-9)
        else:
            plafond = math.floor(1.10 * ref + 1e-9)
        ok = plafond is None or val <= plafond
        if not ok:
            echecs.append(s["num"])
            val = plafond
        if s["type"] == "charge":
            hausse = val - derniere_charge
        lignes.append({"s": s, "val": val, "hausse": hausse, "ref": ref,
                       "plafond": plafond, "ok": ok, "prec": derniere_charge})
        planifiees.append((dimanche, val))
        if s["type"] == "charge":
            derniere_charge = val
    return lignes, echecs


def commande(e):
    st, r = decouper(e)
    r.commande = "sortie-longue"
    decoupage_ligne = r.ligne
    r.calculs, r.signaux = [], []
    o = st["objectif"]
    date_plan, s1 = st["date_plan"], st["s1"]

    niveau = lire_choix(e, "niveau", "debutant, intermediaire ou confirme", NIVEAUX)
    duree_course = float(lire(e, "objectif_a.duree_estimee_min",
                              "durée de course estimée au Verdict, en min", (int, float)))
    contrainte = lire(e, "contrainte_weekend_min",
                      "durée maximale du week-end, en min", (int, float), defaut=None)
    allegee = lire_choix(e, "allegee", "-25% ou maintenue", ("-25%", "maintenue"),
                         defaut="-25%")
    depart_reprise = lire(e, "depart_reprise_min",
                          "après une reprise : dernière sortie longue de la reprise",
                          (int, float), defaut=None)
    if any(not c["velo"] for c in st["courses_a"]) and depart_reprise is None:
        raise DonneeManquante(
            "Donnée manquante : depart_reprise_min (dernière sortie longue de la reprise après "
            f"la course A du {fmt_date(st['courses_a'][-1]['date'])}, en min) (05, règle 12).")
    allure_ef, source_ef = lire_allure_ef(e, date_plan)
    acts = lire(e, "activites", "séances de course Garmin : date, duree_min, distance_km, "
                "course", list)
    histo, longues, semaines_course = [], {}, set()
    for n, a in enumerate(acts):
        jj = lire_date(a, "date", f"activites[{n}].date")
        du = float(lire(a, "duree_min", f"activites[{n}].duree_min", (int, float)))
        km = lire(a, "distance_km", f"activites[{n}].distance_km", (int, float), defaut=None)
        if jj >= date_plan:
            continue
        histo.append((jj, du, km))
        lu = lundi(jj)
        if a.get("course"):
            semaines_course.add(lu)
        longues[lu] = max(longues.get(lu, 0), du)
    if o["sport"] != "route":
        allure_ef = None
        unite = "en durée (05, règle 2 : trail)"
    elif allure_ef and histo and all(km for _, _, km in histo):
        unite = (f"en distance, durées prévues converties à l'allure EF ({source_ef}) "
                 "(05, règle 2)")
    else:
        unite = ("en durée, faute de " + ("distance pour chaque séance" if allure_ef
                                          else "allure EF pour convertir les durées prévues")
                 + " (05, règle 2)")
        allure_ef = None

    # 1. Départ (05.12)
    if depart_reprise is not None:
        depart = arrondi1(depart_reprise)
        veille = s1 - timedelta(days=1)
        histo.append((veille, float(depart), en_km(depart, allure_ef) if allure_ef else None))
        src_depart = "dernière sortie longue de la reprise, 06, règle 1"
    else:
        lundi_plan = lundi(date_plan)
        semaines_ok = sorted([lu for lu in longues if lu < lundi_plan
                              and lu not in semaines_course], reverse=True)[:4]
        debute = niveau == "debutant" and not acts
        if not semaines_ok and not debute:
            raise DonneeManquante("Aucune sortie hors course avant la date du plan : "
                                  "départ incalculable (05.12).")
        vals = [longues[lu] for lu in sorted(semaines_ok)]
        depart = DEPART_DEBUTANT if debute else arrondi1(mediane(vals))
        src_depart = "débutant qui ne court pas encore, course-marche" if debute else (f"médiane des {len(vals)} dernières semaines courues sans course, "
                      f"au {fmt_date(date_plan)} : " + " / ".join(fmt_duree(v) for v in vals))
        sautees = [lu for lu in sorted(semaines_course) if not debute
                   and min(semaines_ok) < lu < lundi_plan]
        if sautees:
            src_depart += " ; semaine de course sautée : " + ", ".join(fmt_date(x) for x in sautees)
        if len(vals) < 4 and not debute:
            r.signaux.append(f"Départ sur {len(vals)} semaine(s) seulement : moins de 4 "
                             "semaines courues sans course dans les 6 semaines de données "
                             "(05, règle 12).")
    r.calculs.append(f"Départ : {fmt_duree(depart)} ({src_depart}) (05, règle 12).")

    # 2. Pic visé (05.3)
    ligne, sig = ligne_05_3(o, duree_course)
    if sig:
        r.signaux.append(sig)
    fourchette = TABLEAU_05_3[ligne][NIVEAUX.index(niveau)]
    if fourchette is None:
        raise DonneeManquante(
            f"Question sur le référentiel : 05.3 n'a pas de valeur pour « {ligne} », "
            f"niveau {niveau}.")
    bas, haut = fourchette
    detail = (f"{ligne}, {NOMS_NIVEAUX[niveau]}" if bas == haut else
              f"milieu de {fmt_duree(bas)}–{fmt_duree(haut)}, {ligne}, {NOMS_NIVEAUX[niveau]}, "
              "arrondi à 5 min inférieur")
    bornes = [(plancher5((bas + haut) / 2), "plafond 05.3", detail)]
    if duree_course < 300 and (o["sport"] != "route" or o["distance_km"] > 25):      # Q150, Q222
        bornes.append((plancher5(0.75 * duree_course), "75 % de la course",
                       f"0,75 × {fmt_duree(duree_course)}, arrondi à 5 min inférieur"))
    if contrainte is not None:
        bornes.append((int(contrainte), "contrainte", "durée maximale du week-end"))
    pic, borne, _ = min(bornes, key=lambda b: b[0])
    r.calculs.append("Pic visé : " + " ; ".join(f"{b[1]} {fmt_duree(b[0])} ({b[2]})"
                                              for b in bornes)
                     + f" → le plus petit : {fmt_duree(pic)} ({borne}) (05, règle 3).")

    # 3. Hausses
    semaines = st["semaines"]
    charges = [s for s in semaines if s["type"] == "charge"]
    if not charges:
        raise DonneeManquante("Aucune semaine de charge : pas de série de sorties longues.")
    marathon = o["sport"] == "route" and o["distance_km"] > 25
    au_pic = 2 if marathon else 1
    au_pic = min(au_pic, len(charges))
    i_pic = len(charges) - au_pic + 1          # rang de la semaine de charge du pic
    ecart = pic - depart
    x = arrondi1(ecart / i_pic) if ecart > 0 else 0      # hausse moyenne, pour la ligne
    if ecart > 0:
        r.calculs.append(
            f"Hausses : ({fmt_duree(pic)} − {fmt_duree(depart)}) = {ecart} min sur {i_pic} "
            f"semaine(s) de charge → {ecart / i_pic:.1f} min par semaine en moyenne ; ligne "
            "régulière du départ au pic, chaque semaine de charge arrondie à 5 min "
            "(05, règle 1).".replace(".", ",", 1))
    else:
        r.calculs.append(f"Hausses : aucune, départ {fmt_duree(depart)} ≥ pic visé "
                         f"{fmt_duree(pic)} ; sorties longues au pic visé (05, règle 3).")
        if ecart < 0:
            r.signaux.append(f"Départ {fmt_duree(depart)} au-dessus du pic visé {fmt_duree(pic)} : "
                             "les sorties longues redescendent au pic visé, à dire au verdict "
                             "(05, règle 3).")
    lignes, plafonnees = serie(semaines, depart, pic, i_pic, allegee, histo, s1, allure_ef)
    atteint = max(ln["val"] for ln in lignes)
    inatteignable = atteint < pic
    r.calculs.append(f"Plafond 1,10 × la plus longue séance des 30 derniers jours, contrôlé "
                     f"{unite} ; 03, règle 1.")

    for ln in lignes:
        s = ln["s"]
        tete = (f"Sem. {s['num']} (lun. {fmt_date(s['lundi'])}, "
                + (f"bloc {s['bloc']}, " if s["bloc"] else "affûtage ") + f"{s['type']}) : ")
        if s["type"] == "charge":
            h = ln["hausse"]
            pct = 100 * h / ln["prec"] if ln["prec"] else 0
            forte = h > 15 or pct > 10 + 1e-9
            corps = f"{fmt_duree(ln['val'])} ({h:+d} min, {pct:+.0f} %"
            corps += ", hausse forte)" if forte else ")"
            if forte:
                r.signaux.append(f"Sem. {s['num']} : hausse forte de sortie longue "
                                 f"(+{h} min, +{pct:.0f} %) : aucune autre hausse forte cette "
                                 "semaine-là (03, règle 6).")
        elif s["type"] in AFFUTAGE:
            corps = (f"{fmt_duree(ln['val'])} ({AFFUTAGE[s['type']]:.0%} de "
                     f"{fmt_duree(ln['prec'])}, arrondi à 5 min) (05, règle 1)").replace("%", " %")
        else:
            corps = (f"{fmt_duree(ln['val'])} (allégée : "
                     + ("maintenue" if allegee == "maintenue" else
                        f"−25 % de {fmt_duree(ln['prec'])}, arrondi à 5 min") + ")")
        if ln["ref"]:
            ref = f"{ln['ref']:.1f} km".replace(".", ",") if allure_ef else fmt_duree(ln["ref"])
            corps += f" ≤ 1,10 × {ref} = {fmt_duree(ln['plafond'])} ✅"
        if s["num"] in plafonnees:
            corps += " (plafonnée à 1,10 ×)"
        r.calculs.append(tete + corps)

    r.calculs.append("Semaine de la course (A-1) : aucune sortie longue (05, règle 1).")

    # Signaux
    if plafonnees:
        r.signaux.append(
            f"{len(plafonnees)} semaine(s) de charge sur {i_pic} au plafond 1,10 × (sem. "
            + ", ".join(map(str, plafonnees)) + ") : la ligne régulière monte plus vite que le "
            "plafond, qui prime ; à dire au verdict, des hausses de 10 % enchaînées peuvent "
            "devenir excessives (05, règle 1).")
    if marathon:
        r.signaux.append(f"Question sur le référentiel : 05.3 dit 2–3 sorties au pic ; {au_pic} "
                         "retenue(s), la dernière en dernière semaine de charge (J-21).")
    if allegee == "-25%":
        r.signaux.append("Choix de l'athlète : sortie longue des semaines allégées à −25 % "
                         "(milieu de −20 à −30 %) ou maintenue (05, règle 1).")
    if inatteignable:
        r.signaux.append(f"Pic inatteignable : pic visé {fmt_duree(pic)}, valeur atteinte "
                         f"{fmt_duree(atteint)} : signal du verdict (05, règle 1).")
    if duree_course > 1.10 * atteint:
        r.signaux.append(
            f"Course ({fmt_duree(duree_course)}) plus longue que 1,10 × la plus longue sortie "
            f"préparée ({fmt_duree(atteint)}) : pic au-delà de 03.1. Objectif A : l'expliquer une "
            "fois au verdict ; course B ou C : ❓ Pic de course (demarrage.md, point 7).")

    n_ch = sum(1 for ln in lignes if ln["s"]["type"] == "charge")
    n_al = sum(1 for ln in lignes if ln["s"]["type"] == "allégée")
    fin = f" (pic inatteignable : {fmt_duree(atteint)})" if inatteignable else ""
    r.ligne = (
        f"Calcul de la sortie longue : départ {fmt_duree(depart)} ("
        + ("dernière sortie longue de la reprise" if depart_reprise is not None
           else "débutant qui ne court pas encore" if not vals
           else f"médiane des {len(vals)} semaines au {fmt_date(date_plan)}")
        + f") · pic visé {fmt_duree(pic)} (borne : {borne}) · {n_ch} semaines de charge, "
        f"{n_al} allégées · + {x} min par semaine en moyenne, chaque hausse ≤ 1,10 ×{fin}."
    )
    r.entrees.insert(0, "découpage refait : " + decoupage_ligne)
    r.entrees += [
        f"niveau {NOMS_NIVEAUX[niveau]}",
        f"durée de course estimée {fmt_duree(duree_course)}",
        f"contrainte du week-end {fmt_duree(contrainte)}" if contrainte else "pas de contrainte de durée",
        f"{len(acts)} séance(s) de course" + (f", départ imposé {fmt_duree(depart_reprise)}"
                                              if depart_reprise is not None else ""),
    ]
    r.donnees = {"depart": depart, "pic": pic, "borne": borne, "hausse": x,
                 "atteint": atteint, "inatteignable": inatteignable,
                 "serie": [{"semaine": ln["s"]["num"], "type": ln["s"]["type"],
                            "minutes": ln["val"]} for ln in lignes]}
    return r
