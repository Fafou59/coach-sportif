"""Série des sorties longues du plan (05, règles 1, 3 et 12 ; 03, règles 1 et 6).

PROTOTYPE (ticket #44) : sous-commande `sortie-longue`. Refait le découpage (QS10).
Les choix que le référentiel ne tranche pas sont marqués « Note du prototype ».
"""

import math
from datetime import timedelta

from commun import (DonneeManquante, arrondi5, fmt_date, fmt_duree, lire,
                    lire_choix, lire_date, lundi, mediane, plancher5)
from decoupage import decouper

NIVEAUX = ("debutant", "intermediaire", "confirme")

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


def ligne_05_3(o, duree_course):
    """Ligne du tableau 05.3 ; (ligne, signal ou None)."""
    if o["sport"] == "velo":
        raise DonneeManquante("Sortie longue vélo : hors du prototype (05, règle 7).")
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


def serie(semaines, depart, pic, x, i_pic, allegee, histo, s1):
    """Construit la série semaine par semaine ; renvoie (lignes, semaines plafonnées).

    Semaine de charge j : départ + j × x, la semaine du pic recevant le pic (l'arrondi de x
    ne crée pas de faux « pic inatteignable »). Une valeur au-delà de 1,10 × est ramenée au
    plafond (à la minute) : la suite part de là (05, règle 1, point « pic inatteignable »).
    """
    lignes, echecs = [], []
    derniere_charge = depart
    j = 0
    planifiees = []  # (dimanche, durée)
    for s in semaines:
        if s["phase"] == "affûtage":
            break
        dimanche = s["lundi"] + timedelta(days=6)
        debut_30 = dimanche - timedelta(days=30)
        refs = [d for (jj, d) in histo if debut_30 <= jj < s["lundi"]]
        refs += [d for (jj, d) in planifiees if jj >= debut_30]
        ref = max(refs) if refs else None
        if s["type"] == "charge":
            j += 1
            val = min(depart + j * x, pic) if j < i_pic else pic
            val = max(val, derniere_charge)
        else:
            val = derniere_charge if allegee == "maintenue" else arrondi5(derniere_charge * 0.75)
            hausse = None
        plafond = math.floor(1.10 * ref + 1e-9) if ref else None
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
    acts = lire(e, "activites", "séances de course Garmin : date, duree_min, course", list)
    histo, longues = [], {}
    for n, a in enumerate(acts):
        jj = lire_date(a, "date", f"activites[{n}].date")
        du = float(lire(a, "duree_min", f"activites[{n}].duree_min", (int, float)))
        course = bool(lire(a, "course", f"activites[{n}].course (true pour une course)",
                           defaut=False))
        if jj >= date_plan:
            continue
        histo.append((jj, du))
        if not course:
            lu = lundi(jj)
            longues[lu] = max(longues.get(lu, 0), du)

    # 1. Départ (05.12)
    if depart_reprise is not None:
        depart = round(float(depart_reprise))
        src_depart = "dernière sortie longue de la reprise (05.12, 06.1)"
    else:
        lundi_plan = lundi(date_plan)
        semaines_ok = sorted([lu for lu in longues if lu < lundi_plan], reverse=True)[:4]
        if not semaines_ok:
            raise DonneeManquante("Aucune sortie hors course avant la date du plan : "
                                  "départ incalculable (05.12).")
        vals = [longues[lu] for lu in sorted(semaines_ok)]
        depart = round(mediane(vals))
        src_depart = (f"médiane des {len(vals)} semaines au {fmt_date(date_plan)} : "
                      + " / ".join(fmt_duree(v) for v in vals))
        if len(vals) < 4:
            r.signaux.append(f"Départ sur {len(vals)} semaine(s) seulement : moins de 4 "
                             "semaines courues dans les données (05.12).")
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
    detail = (f"{ligne}, {niveau}" if bas == haut else
              f"milieu de {fmt_duree(bas)}–{fmt_duree(haut)}, {ligne}, {niveau}, "
              "arrondi à 5 min inférieur")
    bornes = [(plancher5((bas + haut) / 2), "plafond 05.3", detail)]
    if duree_course < 300:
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
    if ecart <= 0:
        x0 = 0
        r.signaux.append(f"Départ {fmt_duree(depart)} ≥ pic visé {fmt_duree(pic)} : aucune "
                         "hausse ; à signaler au verdict.")
        pic = depart if ecart == 0 else pic
    else:
        x0 = max(5, arrondi5(ecart / i_pic))
    x = x0
    lignes, plafonnees = serie(semaines, depart, max(pic, depart), x, i_pic, allegee, histo, s1)
    atteint = max(ln["val"] for ln in lignes)
    inatteignable = atteint < pic

    r.calculs.append(
        f"Hausses : écart {fmt_duree(pic)} − {fmt_duree(depart)} = {ecart} min sur {i_pic} "
        f"semaine(s) de charge jusqu'au pic → {ecart / i_pic:.1f} min, arrondi à 5 min → "
        f"+ {x0} min par semaine de charge (05, règle 1)."
        if ecart > 0 else "Hausses : aucune.")
    if lignes and ecart > 0:
        dern = [ln for ln in lignes if ln["s"]["type"] == "charge"][i_pic - 1]
        if dern["hausse"] != x and dern["s"]["num"] not in plafonnees:
            r.calculs.append(f"Arrondi de la hausse : la semaine du pic (sem. {dern['s']['num']}) "
                             f"prend + {dern['hausse']} min pour finir au pic visé.")

    for ln in lignes:
        s = ln["s"]
        tete = f"Sem. {s['num']} (lun. {fmt_date(s['lundi'])}, bloc {s['bloc']}, {s['type']}) : "
        if s["type"] == "charge":
            h = ln["hausse"]
            pct = 100 * h / ln["prec"] if ln["prec"] else 0
            forte = h > 15 or pct > 10 + 1e-9
            corps = f"{fmt_duree(ln['val'])} (+{h} min, +{pct:.0f} %"
            corps += ", hausse forte)" if forte else ")"
            if forte:
                r.signaux.append(f"Sem. {s['num']} : hausse forte de sortie longue "
                                 f"(+{h} min, +{pct:.0f} %) : aucune autre hausse forte cette "
                                 "semaine-là (03, règle 6).")
        else:
            corps = (f"{fmt_duree(ln['val'])} (allégée : "
                     + ("maintenue" if allegee == "maintenue" else
                        f"−25 % de {fmt_duree(ln['prec'])}, arrondi à 5 min") + ")")
        if ln["ref"]:
            corps += (f" ≤ 1,10 × {fmt_duree(ln['ref'])} = {fmt_duree(ln['plafond'])} "
                      + "✅")
        if s["num"] in plafonnees:
            corps += " (plafonnée à 1,10 ×)"
        r.calculs.append(tete + corps)

    # Signaux
    if plafonnees:
        r.signaux.append("Note du prototype : semaine(s) " + ", ".join(map(str, plafonnees))
                         + " ramenée(s) au plafond 1,10 × ; la suite part de cette valeur.")
    r.signaux.append("Note du prototype : la semaine du pic reçoit le pic ; sa hausse absorbe "
                     "l'arrondi à 5 min de la hausse.")
    if marathon:
        r.signaux.append("Note du prototype : marathon = 2 sorties au pic (05.3 dit 2–3), "
                         "la dernière en dernière semaine de charge (J-21).")
    if allegee == "-25%":
        r.signaux.append("Choix de l'athlète : sortie longue des semaines allégées à −25 % "
                         "(milieu de −20 à −30 %) ou maintenue (05, règle 1).")
    r.signaux.append("Note du prototype : plafond 1,10 × contrôlé en durée (procédures), "
                     "pas en distance (05.2 et 03.1 parlent de distance).")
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
           else f"médiane des 4 semaines au {fmt_date(date_plan)}")
        + f") · pic visé {fmt_duree(pic)} (borne : {borne}) · {n_ch} semaines de charge, "
        f"{n_al} allégées · + {x} min par semaine, chaque hausse ≤ 1,10 ×{fin}."
    )
    r.entrees.insert(0, "découpage refait : " + decoupage_ligne)
    r.entrees += [
        f"niveau {niveau}",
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
