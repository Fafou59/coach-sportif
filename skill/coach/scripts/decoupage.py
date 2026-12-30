"""Découpage du plan macro en phases et en blocs (référentiel 04, règles 4 et 13).

Sous-commande `decoupage`.
"""

import math
from datetime import timedelta

from commun import (DonneeManquante, Resultat, fmt_date, lire, lire_blocs_faits,
                    lire_choix, lire_courses, lire_date, lundi)
from realise import Realise

SPORTS = ("route", "trail", "velo")


def lire_objectif(e):
    o = {
        "nom": lire(e, "objectif_a.nom", "nom de l'objectif A", str),
        "date": lire_date(e, "objectif_a.date", "date de l'objectif A"),
        "sport": lire_choix(e, "objectif_a.sport", "route, trail ou velo", SPORTS),
    }
    if o["sport"] != "velo":
        o["distance_km"] = float(lire(e, "objectif_a.distance_km",
                                      "distance officielle en km", (int, float)))
    if o["sport"] == "trail":
        o["d_plus_m"] = float(lire(e, "objectif_a.d_plus_m",
                                   "D+ du Profil de course, en m", (int, float)))
        o["km_effort"] = o["distance_km"] + o["d_plus_m"] / 100
    return o


def ligne_affutage(o):
    """T et le libellé de la ligne (04, règle 4 ; 06, règle 1 pour le km-effort)."""
    if o["sport"] == "velo":
        return 1, "cyclosportive"
    if o["sport"] == "route":
        d = o["distance_km"]
        if d < 15:
            return 1, "route < 15 km"
        if d <= 25:
            return 2, "semi"
        return 3, "marathon"
    ke = o["km_effort"]
    if ke < 30:
        return 2, f"trail {ke:.0f} km-effort (< 30)"
    return 3, f"trail {ke:.0f} km-effort (30 ou plus)"


def blocs(W, rythme):
    """Liste des blocs [(semaines de charge, allégée ?)] (04.13, point 3)."""
    if W <= 0:
        return []
    taille = 4 if rythme == "3+1" else 3
    charge = taille - 1
    k = math.ceil((W + 1) / taille)
    deficit = taille * k - W - 1
    charges = [charge] * k
    i = 0
    while deficit > 0:
        if charges[i % k] > 1 or (i % k == k - 1 and charges[i % k] > 0):
            charges[i % k] -= 1
            deficit -= 1
        i += 1
        if i > 10 * k:
            raise DonneeManquante("Découpage impossible : W trop petit pour le rythme.")
    return [(c, n < k - 1) for n, c in enumerate(charges)]


def blocs_entames(W, rythme, faites):
    """Blocs quand `faites` semaines de charge du premier sont déjà courues (04.13, point 8).

    Renvoie (semaine allégée en tête ?, blocs). Le bloc entamé se complète ; les semaines de
    charge en trop se retirent à partir du bloc suivant.
    """
    taille = 4 if rythme == "3+1" else 3
    charge = taille - 1
    faites = min(faites, charge)
    total = W + faites
    k = math.ceil((total + 1) / taille)
    if W <= 0 or not faites:
        return False, blocs(W, rythme)
    if k < 2:
        return False, [(W, False)]
    deficit = taille * k - total - 1
    charges = [charge] * k
    i = 0
    while deficit > 0 and any(c > 1 for c in charges[1:]):
        n = 1 + i % (k - 1)
        if charges[n] > 1:
            charges[n] -= 1
            deficit -= 1
        i += 1
    if deficit:                     # trop peu de semaines pour un second bloc
        return False, [(W, False)]
    charges[0] -= faites
    tete = charges[0] == 0
    if tete:                        # bloc entamé complet : sa semaine allégée ouvre le plan
        charges = charges[1:]
    return tete, [(c, n < len(charges) - 1) for n, c in enumerate(charges)]


def decouper(e):
    """Calcule le découpage ; renvoie (structure, Resultat)."""
    r = Resultat("decoupage")
    date_plan = lire_date(e, "date_plan", "date du plan macro")
    o = lire_objectif(e)
    rythme = lire_choix(e, "rythme", "3+1 par défaut, 2+1 sur critère observé",
                        ("3+1", "2+1"), defaut="3+1")
    courses = [c for c in lire_courses(e) if c["date"] < date_plan]
    bloc1 = lire_date(e, "debut_bloc1", "après une course A : lundi du bloc 1",
                      defaut=None)
    courses_a = [c for c in courses if c["priorite"] == "A"]
    if courses_a and bloc1 is None:
        raise DonneeManquante(
            f"Donnée manquante : debut_bloc1 (lundi du bloc 1 après la course A du "
            f"{fmt_date(courses_a[-1]['date'])}, donné par la Reprise après course, "
            "06, règle 1).")

    # 1. Compte (Q208)
    if date_plan.weekday() == 0:
        s1 = date_plan
        source_s1 = "la date du plan est un lundi"
    else:
        s1 = lundi(date_plan) + timedelta(days=7)
        source_s1 = "première semaine entière après le " + fmt_date(date_plan)
    en_reprise = bloc1 is not None and lundi(bloc1) >= s1
    if en_reprise:
        s1 = lundi(bloc1)
        source_s1 = "semaine du bloc 1 après la reprise (06, règle 1)"
    faits = lire_blocs_faits(e)
    # Bloc 1 théorique passé : le plan part du réalisé (06, règle 1 ; Q273)
    realise = None
    a_pied = [c for c in courses_a if not c["velo"]]
    if a_pied and not en_reprise and o["sport"] != "velo":
        realise = Realise(e, date_plan, s1, lundi(bloc1), a_pied[-1]["date"])
        if not realise.actif:
            realise = None
    faites = realise.charges_faites if realise and not faits else 0
    s_course = lundi(o["date"])
    if s_course < s1:
        raise DonneeManquante("L'objectif A tombe avant la semaine 1.")
    N = (s_course - s1).days // 7 + 1

    # 2. Affûtage
    T, ligne = ligne_affutage(o)
    T_eff = min(T, N)
    W = N - T_eff

    # 3. Blocs, 4. Phases
    tete, bl = blocs_entames(W, rythme, faites)
    k = len(bl)
    deja = len(faits)
    n_spec = min(2, k - 1) if k else 0
    retour = any(b["phase"] == "spécifique" for b in faits) and n_spec < k
    if k == 1 and faits:            # seul bloc restant : phase spécifique (QS51)
        n_spec = 1
    elif retour:                    # jamais de retour à une phase antérieure (QS35)
        n_spec = k
    n_base = k - n_spec

    semaines = []
    num = 1
    if tete:
        semaines.append({"num": 1, "bloc": deja + 1, "phase": "base" if n_base else "spécifique",
                         "type": "allégée"})
        num = 2
    for b, (c, allegee) in enumerate(bl, start=deja + 1):
        phase = "base" if b <= deja + n_base else "spécifique"
        for _ in range(c):
            semaines.append({"num": num, "bloc": b, "phase": phase, "type": "charge"})
            num += 1
        if allegee:
            semaines.append({"num": num, "bloc": b, "phase": phase, "type": "allégée"})
            num += 1
    for a in range(T_eff, 0, -1):
        semaines.append({"num": num, "bloc": None, "phase": "affûtage", "type": f"A-{a}"})
        num += 1
    for s in semaines:
        s["lundi"] = s1 + timedelta(days=7 * (s["num"] - 1))

    # Ligne carnet (carnet.md, onglet Plan)
    formats = [f"{c}+1" if a else f"{c}" for c, a in bl]
    if tete:
        formats[0] = "allégée puis " + formats[0]
    txt_blocs = ", ".join(formats) + (" (dernier sans semaine allégée)" if bl else "")
    r.ligne = (
        f"Calcul du découpage : {o['nom']}, {fmt_date(o['date'])} · semaine 1 le "
        f"{fmt_date(s1)} · N {N}, affûtage {T_eff}, W {W} · {k} blocs : "
        f"{txt_blocs or 'affûtage seul'} · base {n_base} blocs, spécifique {n_spec} blocs"
        f" · rythme {rythme}"
        + (f" · après {deja} bloc(s) fait(s)" if deja else "")
        + (f" · après {faites} semaine(s) de charge depuis la reprise" if faites else "") + "."
    )

    r.calculs += [
        f"Semaine 1 : lundi {fmt_date(s1)} ({source_s1}) (04.13, point 1).",
        f"Semaine de course : lundi {fmt_date(s_course)} ; N = {N} semaines, de la semaine 1 "
        f"à la semaine de course incluse (04.13, point 1).",
        f"Affûtage : ligne {ligne} → T = {T} semaine(s) (04, règle 4).",
        f"W = N − T = {N} − {T_eff} = {W} (04.13, point 3).",
    ]
    if realise:
        r.calculs.append(
            f"Démarrage après la reprise : bloc 1 théorique le {fmt_date(bloc1)}, passé ; le plan "
            "part du réalisé (06, règle 1).")
        if realise.allegee_faite:
            lu = realise.allegee_faite
            r.calculs.append(f"Semaine du {fmt_date(lu)} : 80 % ou moins de la dernière semaine "
                             "pleine, elle tient lieu de semaine allégée ; le plan repart en charge "
                             "(03, règle 5).")
            r.signaux.append(f"Semaine du {fmt_date(lu)} réduite : demande la cause en une ❓ ; "
                             "maladie ou douleur, 06 passe d'abord (03, règle 5).")
        if realise.arret:
            r.signaux.append(f"{realise.arret} semaine(s) "
                             + ("sans course" if realise.sans_course else "réduites ou sans course")
                             + " de suite juste avant le plan : traitées comme un arrêt ; demande la "
                             "cause en une ❓, maladie ou douleur : 06 passe d'abord (03, règle 8).")
        if realise.question:
            r.signaux.append(realise.question)
    if faites and W > 0:
        r.calculs.append(
            f"{faites} semaine(s) de charge déjà faite(s) : le bloc entamé se complète, les "
            f"semaines en trop se retirent à partir du bloc suivant → {', '.join(formats)} "
            "(04.13, point 8).")
    elif W > 0:
        taille = 4 if rythme == "3+1" else 3
        kk = math.ceil((W + 1) / taille)
        r.calculs.append(
            f"k = ⌈(W + 1)/{taille}⌉ = ⌈{W + 1}/{taille}⌉ = {kk} ; déficit = {taille}k − W − 1 = "
            f"{taille * kk - W - 1}, retiré une semaine de charge à la fois depuis le bloc 1 "
            f"→ {', '.join(formats)} (04.13, point 3).")
    r.calculs.append(
        f"Phases : phase spécifique déjà commencée, les {k} bloc(s) restant(s) y restent "
        "(04.13, point 7)." if retour else
        "Phases : un seul bloc restant après des blocs faits, en phase spécifique "
        "(04.13, point 7)." if k == 1 and faits else
        f"Phases : spécifique = min(2, k − 1) = {n_spec} dernier(s) bloc(s), base = {n_base} "
        f"(04.13, point 4).")
    for b in range(deja + 1, deja + k + 1):
        sb = [s for s in semaines if s["bloc"] == b]
        r.calculs.append(
            f"Bloc {b} ({formats[b - 1 - deja]}, {sb[0]['phase']}) : semaines {sb[0]['num']}–"
            f"{sb[-1]['num']}, du {fmt_date(sb[0]['lundi'])} au "
            f"{fmt_date(sb[-1]['lundi'] + timedelta(days=6))}.")
    aff = [s for s in semaines if s["phase"] == "affûtage"]
    if aff:
        r.calculs.append(
            "Affûtage : " + ", ".join(f"{s['type']} sem. {s['num']} (lun. {fmt_date(s['lundi'])})"
                                      for s in aff) + ".")

    if en_reprise and s1 > date_plan:
        r.calculs.append(
            f"Du {fmt_date(date_plan)} au {fmt_date(s1 - timedelta(days=1))} : semaines de "
            "reprise, hors découpage (06, règle 1 ; 04.13, point 1).")
    elif s1 > date_plan:
        r.calculs.append(
            f"Semaine 0 : du {fmt_date(date_plan)} au {fmt_date(s1 - timedelta(days=1))}, "
            f"hors découpage, EF au volume habituel (04.13, point 1).")
    for c in courses:
        if c["priorite"] == "B":
            r.signaux.append(
                f"Course B du {fmt_date(c['date'])} : délais d'intensité et semaine(s) de "
                "récupération à appliquer, sans déplacer de bloc (06, règle 1 ; 04.13, point 6).")
    if T_eff < T:
        r.signaux.append(f"Plan plus court que l'affûtage ({N} < {T} semaines) : à signaler au verdict.")
    if W == 0:
        r.signaux.append("W = 0 : affûtage seul, aucun bloc (04.13, point 3).")
    if k == 1 and n_base:
        r.signaux.append("Un seul bloc : il est en base ; l'allure de course vient de l'affûtage (04.13, point 4).")

    r.entrees += [
        f"date_plan {fmt_date(date_plan)}",
        f"objectif A : {o['nom']}, {fmt_date(o['date'])}, {o['sport']}"
        + (f", {o['distance_km']:g} km" if "distance_km" in o else "")
        + (f", D+ {o['d_plus_m']:g} m" if "d_plus_m" in o else ""),
        f"rythme {rythme}" + ("" if "rythme" in e else " (par défaut)"),
        "courses récentes : " + (", ".join(f"{fmt_date(c['date'])} (priorité {c['priorite']})"
                                           for c in courses) or "aucune"),
    ]
    if bloc1:
        r.entrees.append(f"début du bloc 1 {fmt_date(bloc1)}")

    structure = {"date_plan": date_plan, "objectif": o, "s1": s1, "N": N, "T": T_eff,
                 "W": W, "blocs": bl, "n_base": n_base, "n_spec": n_spec,
                 "semaines": semaines, "ligne_affutage": ligne, "rythme": rythme,
                 "courses_a": courses_a, "apres_a": bool(a_pied) and en_reprise,
                 "realise": realise, "tete": tete, "en_reprise": en_reprise, "blocs_faits": faits}
    r.donnees = {"N": N, "T": T_eff, "W": W, "k": k, "blocs": formats,
                 "base": n_base, "specifique": n_spec,
                 "semaine1": s1.isoformat(), "charges_faites": faites,
                 "semaines": [{**s, "lundi": s["lundi"].isoformat()} for s in semaines]}
    return structure, r


def commande(e):
    return decouper(e)[1]
