"""Reprise après une course : calendrier, volumes, sorties longues, EF (06, règle 1).

Sous-commande `reprise`.
"""

import math
from datetime import timedelta

import doses
from commun import (NIVEAUX, NOMS_NIVEAUX, DonneeManquante, Resultat, allure_ef, arrondi1,
                    arrondi5, fmt_allure, fmt_date, fmt_duree, lire, lire_choix, lire_date,
                    lire_priorite, lundi, mediane, plancher5)
from realise import ECART, ecart_fort, pct_ecart

JOURS = ("lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche")
ROLES = ("principale", "a_la_carte", "ef", "sortie_longue")

# 06, règle 1. ef : J+ (défaut, haut). intensite : semaine R du retour. bloc1 : semaine R.
# volumes : % du volume de référence, R1 → dernière semaine de reprise. b : intensité après B.
COURSES = {
    "10 km": {"ef": (2, 2), "intensite": 1, "bloc1": 2, "volumes": (70,), "b": 5,
              "footings": None, "plafond": ()},
    "semi": {"ef": (3, 3), "intensite": 2, "bloc1": 3, "volumes": (60, 65), "b": 6,
             "footings": None, "plafond": ()},
    "marathon": {"ef": (6, 7), "intensite": 3, "bloc1": 5, "volumes": (30, 55, 60, 70), "b": 13,
                 "footings": 30, "plafond": (1,)},
    "ultra": {"ef": (12, 14), "intensite": 4, "bloc1": 6, "volumes": (10, 25, 55, 60, 70),
              "b": 18, "footings": 20, "plafond": (1,)},
}
ULTRA_HAUT = {"bloc1": 7, "volumes": (10, 10, 50, 55, 62, 70)}
PCT_BLOC1 = 75
SEANCE = "3 × 4 min au Seuil"


def categorie(c):
    """Ligne du tableau (06, règle 1) et km-effort (trail)."""
    sport, duree = c["sport"], c["duree"]
    if sport == "velo":
        return "cyclosportive", None
    if sport == "route":
        d = c["distance"]
        if d > 60 or duree > 480:
            return "ultra", None
        return "10 km" if d < 15 else "semi" if d <= 25 else "marathon", None
    ke = c["distance"] + c["d_plus"] / 100
    if ke > 60 or duree > 480:
        return "ultra", ke
    return "semi" if ke < 30 else "marathon", ke


def lire_course(e):
    c = {"date": lire_date(e, "course.date", "date de la course"),
         "nom": lire(e, "course.nom", "nom", str, defaut="course"),
         "sport": lire_choix(e, "course.sport", "route, trail ou velo", ("route", "trail", "velo"))}
    c["priorite"] = lire_priorite(e["course"], "priorite", c["date"])
    if c["sport"] != "velo":
        c["distance"] = float(lire(e, "course.distance_km", "distance officielle", (int, float)))
        c["duree"] = float(lire(e, "course.duree_min", "temps réalisé, en min", (int, float)))
        c["d_plus"] = float(lire(e, "course.d_plus_m", "D+ du Profil de course", (int, float))
                            ) if c["sport"] == "trail" else 0
    else:
        c["duree"] = 0
    return c


def lire_semaine_type(e, dure):
    brut = lire(e, "semaine_type", "jours de course de l'onglet Plan : {\"mardi\": "
                "\"principale\", …} ; rôles " + ", ".join(ROLES), dict)
    st = {}
    for jour, role in brut.items():
        if jour not in JOURS or role not in ROLES:
            raise DonneeManquante(f"Valeur invalide : semaine_type {jour!r} = {role!r}.")
        st[JOURS.index(jour)] = role
    for role, voulu in (("sortie_longue", True), ("principale", dure)):
        if voulu and list(st.values()).count(role) != 1:
            raise DonneeManquante(f"Donnée invalide : semaine_type doit avoir un jour « {role} », "
                                  "et un seul.")
    return dict(sorted(st.items()))


def references(e, course, trail):
    """Volume (km et min) et sortie longue de référence (06, règle 1 ; 05, règle 12 ; QS31).

    Trail : la distance est facultative, le volume compte en durée (Q220).
    """
    fin = lundi(course) - timedelta(days=14)     # les 3 dernières semaines, celle de course comprise
    volumes, durees, longues, avec_course, sans_km = {}, {}, {}, set(), False
    for n, a in enumerate(lire(e, "activites", "séances de course Garmin des 10 semaines avant "
                               "la course : date, duree_min, distance_km, course", list)):
        jj = lire_date(a, "date", f"activites[{n}].date")
        if jj >= fin:
            continue
        du = float(lire(a, "duree_min", f"activites[{n}].duree_min", (int, float)))
        km = lire(a, "distance_km", f"activites[{n}].distance_km", (int, float),
                  **({"defaut": None} if trail else {}))
        sans_km = sans_km or km is None
        lu = lundi(jj)
        volumes[lu] = volumes.get(lu, 0) + (km or 0)
        durees[lu] = durees.get(lu, 0) + du
        longues[lu] = max(longues.get(lu, 0), du)
        if a.get("course"):
            avec_course.add(lu)
    v = sorted(sorted(volumes, reverse=True)[:4])
    s = sorted(sorted(set(longues) - avec_course, reverse=True)[:4])
    if not v or not s:
        raise DonneeManquante(
            f"Donnée manquante : aucune semaine courue avant le {fmt_date(fin)} (3 dernières "
            "semaines avant la course exclues) ; volume de référence incalculable (06, règle 1).")
    return (fin, None if sans_km else [volumes[x] for x in v], [durees[x] for x in v],
            [longues[x] for x in s])


def km(x):
    return f"{x:g} km".replace(".", ",")


def comparer(e, c, r, semaines, ef, trail, date_plan, bloc1):
    """Théorie et réalisé, semaine finie par semaine finie (06, règle 1 ; Q280, Q281)."""
    volumes, longues = {}, {}
    for a in e["activites"]:
        jj = lire_date(a, "date", "activites.date")
        if jj <= c["date"] or jj > date_plan:
            continue
        lu, du = lundi(jj), float(a["duree_min"])
        val = du if trail else a["distance_km"] if a.get("distance_km") else du * 60 / ef
        volumes[lu] = volumes.get(lu, 0) + val
        longues[lu] = max(longues.get(lu, 0), du)
    finies = [(s, lire_date(s, "lundi", "lundi")) for s in semaines if not s["plafond"]]
    finies = [(s, lu) for s, lu in finies if lu + timedelta(days=7) <= date_plan]
    if not finies:
        return
    if not volumes:
        r.signaux.append("Aucune séance depuis la course dans `activites` : ajoute celles faites "
                         "depuis, ou dis à l'athlète que rien n'a été couru (06, règle 1).")
        return
    fmt = fmt_duree if trail else (lambda x: km(round(x, 1)))
    ecarts, retard = [], None
    for s, lu in finies:
        prevu = s["volume_min" if trail else "volume_km"]
        paires = [("volume", volumes.get(lu, 0), prevu, fmt)]
        if s["sortie_longue_min"]:
            paires.append(("sortie longue", longues.get(lu, 0), s["sortie_longue_min"], fmt_duree))
        r.calculs.append(f"{s['nom']}, théorie → réel : " + ", ".join(
            f"{nom} {f(p)} → {f(v)} ({pct_ecart(v, p)})" for nom, v, p, f in paires)
            + " (06, règle 1).")
        forts = [f"{nom} {pct_ecart(v, p)}" for nom, v, p, _ in paires if ecart_fort(v, p)]
        if forts:
            ecarts.append(f"{s['nom']} " + " et ".join(forts))
        sl = s["sortie_longue_min"]
        retard = longues.get(lu, 0) if sl and longues.get(lu, 0) < (1 - ECART) * sl else None
    if not ecarts:
        return
    texte = "Écart de plus de 10 % entre la reprise prévue et le réalisé : " + " ; ".join(ecarts)
    if lundi(date_plan) >= bloc1:
        texte += " ; le bloc 1 est passé, le plan part du réalisé"
    else:
        texte += " ; le tableau reste, demande la cause en une ❓"
        if retard:
            texte += (" ; sans douleur ni maladie, propose de limiter la prochaine sortie longue à "
                      f"{fmt_duree(plancher5(1.10 * retard))} (1,10 × la dernière, "
                      f"{fmt_duree(retard)}), l'athlète choisit")
    r.signaux.append(texte + " (06, règle 1).")


def reprise_a(e, c, cat, ke, r):
    niveau = lire_choix(e, "niveau", "debutant, intermediaire ou confirme", NIVEAUX)
    haut = niveau == "debutant" or bool(lire(
        e, "haut_fourchettes", "true si récupération lente, blessures ou tendons sensibles "
        "observés", bool, defaut=False))
    r1 = lundi(c["date"]) + timedelta(days=7)
    tete = f"Calcul de la reprise : {c['nom']}, {fmt_date(c['date'])} · ligne {cat}" + (
        f" ({ke:g} km-effort)".replace(".", ",") if ke is not None else "")

    if cat == "cyclosportive":
        retour = c["date"] + timedelta(days=6)
        j7 = c["date"] + timedelta(days=7)
        bloc1 = lundi(j7 + timedelta(days=6))
        r.calculs.append(f"Sans course ni vélo J+1 et J+2 ; intensité dès J+6 "
                         f"({fmt_date(retour)}) (06, règle 1).")
        r.calculs.append(f"Bloc 1 : J+7 = {fmt_date(j7)}"
                         + (", un lundi" if j7 == bloc1 else
                            f", pas un lundi → lundi suivant, {fmt_date(bloc1)}")
                         + " (06, règle 1).")
        r.ligne = (f"{tete} · retour de l'intensité dès le {fmt_date(retour)} · bloc 1 le "
                   f"{fmt_date(bloc1)}.")
        r.donnees = {"categorie": cat, "debut_bloc1": bloc1.isoformat(),
                     "retour_intensite": retour.isoformat()}
        return

    regle = dict(COURSES[cat])
    if haut and cat == "ultra":
        regle.update(ULTRA_HAUT)
    dure = bool(lire(e, "seances_dures", "débutant : true si le plan contient des séances dures",
                     bool, **({} if niveau == "debutant" else {"defaut": True})))
    semaine_type = lire_semaine_type(e, dure)
    pas = [j for j, role in semaine_type.items() if role != "sortie_longue"]
    j_sl = next(j for j, role in semaine_type.items() if role == "sortie_longue")
    if not pas:
        raise DonneeManquante("semaine_type : il faut au moins une sortie en plus de la sortie "
                              "longue.")
    j_dur = next((j for j, role in semaine_type.items() if role == "principale"), None)
    date_plan = lire_date(e, "date_plan", "date du calcul")
    trail = c["sport"] == "trail"       # volumes en durée (Q220) ; route : en km
    ef, source_ef = (None, "") if trail else allure_ef(e, date_plan)
    if ef is None and not trail:
        raise DonneeManquante("Donnée manquante : allure_ef_s_km (allure EF du carnet), ou "
                              "`facile` sur les sorties faciles d'`activites` (02, règle 9).")
    fin, vols_km, vols_min, longs = references(e, c["date"], trail)
    vols = vols_min if trail else vols_km
    v_ref, sl_ref = mediane(vols), mediane(longs)

    def montre(u):
        return fmt_duree(u) if trail else km(round(u, 1))

    def en_unite(minutes):
        return minutes if trail else minutes * 60 / ef

    def plancher(u):
        return plancher5(u) if trail else math.floor(u + 1e-9)

    r.calculs.append(
        f"Volume de référence : {montre(v_ref)} (médiane de "
        + " / ".join(montre(x) for x in vols)
        + f", semaines courues avant le {fmt_date(fin)}) ; sortie longue de référence : "
        f"{fmt_duree(sl_ref)} (médiane de " + " / ".join(fmt_duree(x) for x in longs)
        + ", semaines de course sautées) (06, règle 1).")
    if min(len(vols), len(longs)) < 4:
        r.signaux.append(f"Références sur {min(len(vols), len(longs))} semaine(s) au lieu de 4 : "
                         "lire plus loin dans Garmin (06, règle 1).")
    r.calculs.append("Volumes en durée (trail) (03, règle 2)." if trail else
                     f"Conversion minutes ↔ km à l'allure EF ({source_ef}) (02, règle 9).")

    # Calendrier
    debut_ef = c["date"] + timedelta(days=regle["ef"][1 if haut else 0])
    rang_dur = regle["intensite"]
    if cat == "10 km" and dure and r1 + timedelta(days=j_dur) < c["date"] + timedelta(days=5):
        rang_dur = 2                # 1re principale de R1 avant J+5 : R2 = bloc 1
    lundi_dur = r1 + timedelta(days=7 * (rang_dur - 1))
    retour = lundi_dur + timedelta(days=j_dur) if dure else None
    bloc1 = r1 + timedelta(days=7 * (regle["bloc1"] - 1))
    r.calculs.append(
        f"Calendrier : R1 le {fmt_date(r1)} · EF dès J+{(debut_ef - c['date']).days} "
        f"({fmt_date(debut_ef)}" + (", haut de la fourchette" if haut and
                                    regle["ef"][0] != regle["ef"][1] else "") + ") · "
        + (f"retour de l'intensité {JOURS[j_dur]} {fmt_date(retour)}, "
           f"{'bloc 1' if rang_dur == regle['bloc1'] else 'R' + str(rang_dur)} · " if dure else
           "aucune séance dure au plan · ")
        + f"bloc 1 le {fmt_date(bloc1)} (06, règle 1).")

    # Sorties longues, de R2 à la dernière semaine de reprise
    pcts = list(regle["volumes"])
    longues, prec = [None], None
    for i in range(2, len(pcts) + 1):
        val = arrondi5(sl_ref * pcts[i - 1] / 100)
        note = f"{fmt_duree(sl_ref)} × {pcts[i - 1]} %"
        forte = i == rang_dur or (i > rang_dur and pcts[i - 1] > 1.10 * pcts[i - 2])
        if forte and prec:
            cap = plancher5(min(1.10 * prec, prec + 15))
            if val > cap:
                val, note = cap, note + f", petite hausse depuis {fmt_duree(prec)}"
        if cat == "ultra" and i <= 3 and val > 60:
            val, note = 60, note + ", 60 min au plus jusqu'à R3"
        longues.append((val, note))
        prec = val
    if prec is None:
        depart, src = arrondi5(sl_ref * PCT_BLOC1 / 100), f"{fmt_duree(sl_ref)} × {PCT_BLOC1} %"
    else:
        depart, src = prec, "dernière sortie longue de la reprise"

    # Footings en option
    footings = []
    choisis = lire(e, "footings", "footings en option choisis par l'athlète", bool, defaut=None)
    if regle["footings"]:
        ecarts = [c["date"] + timedelta(days=n) for n in (2, 4, 6)]
        if cat == "ultra":
            ecarts = [r1 + timedelta(days=n) for n in (1, 3, 5)]
        if choisis:
            footings = [d for d in ecarts if d >= r1]
        elif choisis is None:
            r.signaux.append(f"Choix de l'athlète : jusqu'à 3 footings de {regle['footings']} min "
                             "en R1, sans douleur seulement (06, règle 1) ; relancer avec "
                             "`footings`.")

    semaines, volumes = [], []
    for i, pct in enumerate(pcts + [PCT_BLOC1], start=1):
        lun = r1 + timedelta(days=7 * (i - 1))
        est_bloc1 = i == len(pcts) + 1
        nom = "bloc 1, sem. 1" if est_bloc1 else f"R{i}"
        plafond = i in regle["plafond"] and not est_bloc1
        vol, note = v_ref * pct / 100, ""
        if plafond:
            volume = plancher(vol)
        else:
            volume = arrondi5(vol) if trail else arrondi1(vol)
            borne = None
            if i == rang_dur and i > 1:
                borne = 1.10 * volumes[-1]
            elif est_bloc1 and i > 2:
                borne = 1.30 * volumes[-2]
            if borne and volume > borne + 1e-9:
                volume, note = plancher(borne), ", arrondi vers le bas (03, règle 2)"
        volumes.append(volume)
        s = {"nom": nom, "lundi": lun.isoformat(), "volume_min" if trail else "volume_km": volume, "pct": pct,
             "sortie_longue_min": None, "ef": [], "footings": [], "seance_dure": None,
             "plafond": plafond}
        texte = (f"{nom} (lun. {fmt_date(lun)}) : {'≤ ' if plafond else ''}{montre(volume)} "
                 f"({pct} % de {montre(v_ref)}{note})")
        if est_bloc1:
            r.calculs.append(texte + f" ; sortie longue : départ {fmt_duree(depart)} ({src}), "
                             "puis `sortie-longue` (05, règle 12).")
            s["sortie_longue_min"] = depart
            semaines.append(s)
            break
        reste = float(volume)
        if i > 1:
            val, note_sl = longues[i - 1]
            jour_sl = lun + timedelta(days=j_sl)
            if jour_sl >= debut_ef:
                s["sortie_longue_min"] = val
                reste -= en_unite(val)
                texte += f" ; sortie longue {fmt_duree(val)} ({note_sl})"
        if i == 1 and footings:
            total_f = en_unite(regle["footings"])
            n_f = min(len(footings), int(reste / total_f + 1e-9))
            footings = footings[:n_f]
            reste -= n_f * total_f
            s["footings"] = [{"date": d.isoformat(), "minutes": regle["footings"]} for d in footings]
            texte += (f" ; {n_f} footing(s) de {regle['footings']} min : "
                      + ", ".join(fmt_date(d) for d in footings))
        jours = pas if i > 1 else sorted(pas + [j_sl])
        dates = [lun + timedelta(days=j) for j in jours]
        dates = [d for d in dates if d >= debut_ef and not (i == 1 and d in footings)]
        if dates and reste > 0:
            borne_ef = longues[1][0] if i == 1 and len(longues) > 1 else (
                depart if i == 1 else longues[i - 1][0])
            part = arrondi5(reste / len(dates) / en_unite(1))
            if part > borne_ef:
                r.signaux.append(
                    f"{nom} : à parts égales, chaque EF ferait "
                    f"{fmt_duree(part)}, plus que la sortie longue "
                    f"({fmt_duree(borne_ef)}) ; ramenée à cette durée, le volume du tableau n'est "
                    "pas atteint, à dire à l'athlète (06, règle 1).")
                part = borne_ef
            if part:
                s["ef"] = [{"date": d.isoformat(), "minutes": part} for d in dates]
                texte += (f" ; {len(dates)} autre(s) sortie(s) de {fmt_duree(part)} : "
                          + ", ".join(f"{JOURS[d.weekday()]} {fmt_date(d)}" for d in dates))
        elif not dates:
            texte += " ; aucune EF permise un jour de la semaine-type"
        if i == rang_dur and dure:
            s["seance_dure"] = {"date": retour.isoformat(), "format": SEANCE}
            texte += (f" ; {JOURS[j_dur]} : {SEANCE} dans la sortie, seule séance dure et seule "
                      "hausse forte")
        elif i > rang_dur and dure:
            q, f = doses.SEUIL, doses.depart(doses.SEUIL, niveau)[0]
            jour = lun + timedelta(days=j_dur)
            s["seance_dure"] = {"date": jour.isoformat(), "format": f"{doses.fmt_format(f)} au Seuil"}
            texte += f" ; {JOURS[j_dur]} : {q} {doses.fmt_dose(f)}, dose de départ (01, règle 9)"
        r.calculs.append(texte + " (06, règle 1).")
        semaines.append(s)
    if dure and rang_dur == regle["bloc1"]:
        semaines[-1]["seance_dure"] = {"date": retour.isoformat(), "format": SEANCE}
        r.calculs.append(f"Bloc 1, sem. 1 : {SEANCE} le {fmt_date(retour)}, seule séance dure "
                         "(la principale de R1 tombait avant J+5) (06, règle 1).")
    if dure:
        r.calculs.append("Semaine du retour de l'intensité et la suivante : à la carte Aucune ou "
                         "Légère ; la suivante, principale à la dose de la règle 9 du fichier 01 (06, règle 1).")

    comparer(e, c, r, semaines, ef, trail, date_plan, bloc1)
    rang = (lundi(date_plan) - r1).days // 7 + 1
    cours = ""
    if 1 <= rang < regle["bloc1"]:
        cours = f"R{rang}"
        r.calculs.append(f"Au {fmt_date(date_plan)} : semaine {cours} en cours, repartir de cette "
                         "ligne (06, règle 1).")
    # L'objectif suivant peut changer d'unité (03, règle 11) : les deux sont au carnet
    autres = vols_km if trail else vols_min
    a_ref = mediane(autres) if autres else None
    a_bloc1 = None if a_ref is None else (arrondi1 if trail else arrondi5)(a_ref * PCT_BLOC1 / 100)
    autre = "" if a_ref is None else (
        f" · pour un plan en km : référence {km(round(a_ref, 1))}, bloc 1 {km(a_bloc1)}" if trail
        else f" · pour un plan en durée : référence {fmt_duree(a_ref)}, bloc 1 {fmt_duree(a_bloc1)}")
    r.ligne = (
        f"{tete} · volume de référence {montre(v_ref)} et sortie longue de référence "
        f"{fmt_duree(sl_ref)} (médianes des {len(vols)} semaines au "
        f"{fmt_date(fin - timedelta(days=1))}) · "
        + ", ".join(f"{s['nom']} {'≤ ' if n + 1 in regle['plafond'] else ''}{montre(volumes[n])}"
                    + (f" (sortie longue {fmt_duree(s['sortie_longue_min'])})"
                       if s["sortie_longue_min"] else "")
                    for n, s in enumerate(semaines[:-1]))
        + (f" · retour de l'intensité {fmt_date(retour)}, {SEANCE}" if dure else
           " · aucune séance dure")
        + f" · bloc 1 le {fmt_date(bloc1)} : {montre(volumes[-1])}, sortie longue : départ "
        f"{fmt_duree(depart)}{autre}.")
    r.entrees += [f"niveau {NOMS_NIVEAUX[niveau]}" + (", haut des fourchettes" if haut else ""),
                  "volumes en durée" if trail else f"allure EF {fmt_allure(ef)}",
                  "semaine-type : " + ", ".join(f"{JOURS[j]} {role}"
                                                for j, role in semaine_type.items()),
                  f"{len(e['activites'])} séance(s) de course"]
    r.donnees = {"categorie": cat, "volume_reference_km": a_ref if trail else v_ref,
                 "volume_reference_min": v_ref if trail else a_ref,
                 "volume_bloc1_km": a_bloc1 if trail else volumes[-1],
                 "volume_bloc1_min": volumes[-1] if trail else a_bloc1, "sortie_longue_reference_min": sl_ref,
                 "ef_des": debut_ef.isoformat(),
                 "retour_intensite": retour.isoformat() if retour else None,
                 "debut_bloc1": bloc1.isoformat(), "depart_reprise_min": depart,
                 "semaine_en_cours": cours or None, "semaines": semaines}


def reprise_b(e, c, cat, ke, r):
    velo = cat == "cyclosportive"
    regle = {"b": 5, "ef": None} if velo else COURSES[cat]
    longue = cat in ("marathon", "ultra")
    delai, note = regle["b"], "délai de la course A raccourci de 30 %"
    ef = None if velo else math.ceil(regle["ef"][0] * 0.7)
    r1 = lundi(c["date"]) + timedelta(days=7)
    debut = c["date"] + timedelta(days=delai)
    if longue and lire(e, "course.rpe", "effort perçu de la course, sur 10 (Garmin)",
                       (int, float)) >= 9:
        debut = r1 + timedelta(days=7 * (regle["intensite"] - 1))
        note = f"effort perçu ≥ 9/10 : délai de la course A, R{regle['intensite']}"
    st = lire_semaine_type(e, True)
    j_dur = next(j for j, role in st.items() if role == "principale")
    retour = debut + timedelta(days=(j_dur - debut.weekday()) % 7)
    n = 2 if longue else 1
    en_min = c["sport"] == "trail"      # volumes du plan en durée (Q220)
    cle = "volumes_prevus_min" if en_min else "volumes_prevus_km"
    prevus = lire(e, cle, "volumes prévus au plan pour les semaines de "
                  "récupération", list, defaut=[])[:n]
    if len(prevus) < n:
        raise DonneeManquante(f"Donnée manquante : {cle} ({n} semaine(s) après la "
                              "course, ligne « Calcul du volume » du Plan) (06, règle 1).")
    montre = fmt_duree if en_min else km
    arrondir = arrondi5 if en_min else arrondi1
    recup = [(r1 + timedelta(days=7 * i), arrondir(0.7 * v)) for i, v in enumerate(prevus)]
    r.calculs.append(("" if velo else f"EF dès J+{ef} ({fmt_date(c['date'] + timedelta(days=ef))}) ; ")
                     + "intensité dès "
                     f"le {fmt_date(debut)} ({note}) → première principale : {JOURS[j_dur]} "
                     f"{fmt_date(retour)} (06, règle 1).")
    for (lun, v), p in zip(recup, prevus):
        r.calculs.append(f"Semaine du {fmt_date(lun)} : {montre(v)} (−30 % de {montre(p)}) ; si le plan y "
                         "prévoit déjà une semaine allégée, elle suffit, sans baisse en plus "
                         "(06, règle 1).")
    r.calculs.append("Le plan reprend ensuite, sans bloc 1 ni bloc déplacé (04, règle 13).")
    r.ligne = (f"Calcul de la reprise : {c['nom']}, {fmt_date(c['date'])}, course B · ligne {cat}"
               + (f" ({ke:g} km-effort)".replace(".", ",") if ke is not None else "")
               + " · récupération : " + ", ".join(f"sem. du {fmt_date(lun)} {montre(v)}"
                                                  for lun, v in recup)
               + f" · retour de l'intensité {fmt_date(retour)} · le plan reprend sans bloc déplacé.")
    r.donnees = {"categorie": cat, "retour_intensite": retour.isoformat(),
                 "recuperation": [{"lundi": lun.isoformat(), "volume_min" if en_min else "volume_km": v}
                                  for lun, v in recup]}


def commande(e):
    r = Resultat("reprise")
    c = lire_course(e)
    cat, ke = categorie(c)
    if c["sport"] != "velo":
        r.calculs.append(
            f"Catégorie : ligne {cat} ("
            + (f"{c['distance']:g} + {c['d_plus']:g} / 100 = {ke:g} km-effort".replace(".", ",")
               if ke is not None else f"{c['distance']:g} km".replace(".", ","))
            + (", plus de 8 h de course" if c["duree"] > 480 else "") + ") (06, règle 1).")
    if c["priorite"] == "A":
        reprise_a(e, c, cat, ke, r)
    elif c["priorite"] == "B":
        reprise_b(e, c, cat, ke, r)
    else:
        r.ligne = (f"Calcul de la reprise : {c['nom']}, {fmt_date(c['date'])}, course C · aucune "
                   "reprise, séance dure ordinaire.")
        r.calculs.append("Course C : aucune reprise (06, règle 1).")
        r.donnees = {"categorie": cat}
    r.entrees.insert(0, f"{c['nom']}, {fmt_date(c['date'])}, {c['sport']}, priorité {c['priorite']}"
                     + (f", {fmt_duree(c['duree'])}" if c["duree"] else ""))
    return r
