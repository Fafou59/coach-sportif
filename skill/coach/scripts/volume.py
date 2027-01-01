"""Volume de course de chaque semaine du plan (03, règle 11 ; décisions Q220–Q231).

Sous-commande `volume`. Refait le découpage et la série des sorties longues (QS10). Tout se
calcule en minutes ; sur route, la ligne se construit en km, convertis à l'allure EF.
"""

import math
from datetime import timedelta

import sortie_longue
from commun import (NIVEAUX, NOMS_NIVEAUX, DonneeManquante, Resultat, allure_ef,
                    arret as lire_arret, arrondi1, fmt_date, fmt_duree, lire, lire_choix,
                    lire_date, lundi, mediane)
from decoupage import decouper
from garde_fous import SAUTEES
from realise import ecart_fort, lire_types, pct_ecart
from reprise import JOURS, lire_semaine_type

DUREE_REPERE = {"debutant": 40, "intermediaire": 50, "confirme": 60}   # min, hors sortie longue
HAUSSE, CUMUL = 1.10, 1.30
EF_MINI = 20                               # min, tous niveaux (Q296)
ALLEGEE = {"-25%": 0.70, "maintenue": 0.80}          # selon la sortie longue allégée
AFFUTAGE = {"A-3": 0.80, "A-2": 0.60, "A-1": 0.40}
# Course-marche, selon que l'athlète tient 12 min sans s'arrêter (Q243).
COURU_DEPART = {True: 18, False: 8}                  # min par séance (03, règles 10 et 11)
HAUSSE_COURU = {True: 1.10, False: 1.15}
PART_SIGNAL = 0.60


def pct(p):
    return f"{100 * p:.0f} %"


class Unite:
    """km (route) ou min (trail, course-marche) : conversions, arrondis, affichage."""

    def __init__(self, nom, ef=None):
        self.nom, self.ef = nom, ef

    def depuis_min(self, m):
        return m * 60 / self.ef if self.nom == "km" else m

    def en_min(self, v):
        return v * self.ef / 60 if self.nom == "km" else v

    def pas(self, v):
        """Pas d'arrondi, plus fin quand 10 % du volume ne ferait pas un pas entier."""
        if self.nom == "km":
            return 1 if v >= 10 else 0.5
        return 5 if v >= 50 else 1

    def arrondi(self, v):
        p = self.pas(v)
        return arrondi1(v / p) * p

    def plancher(self, v):
        p = self.pas(v)
        return math.floor(v / p + 1e-9) * p

    def fmt(self, v):
        if self.nom == "km":
            return f"{v:.1f}".rstrip("0").rstrip(".").replace(".", ",") + " km"
        return fmt_duree(v)


def ligne_reguliere(depart, pic, j, n, apres_a):
    """Valeur de la semaine de charge j sur n. Après une course A, la 1re est le départ (Q221)."""
    if apres_a:
        return depart if n == 1 else depart + (pic - depart) * (j - 1) / (n - 1)
    return depart + (pic - depart) * j / n


def repartir(reste, plafonds, mini):
    """EF à parts égales, par pas de 5 min, sous le plafond de chaque jour (Q228).

    `plafonds` : [(jour, plafond)]. Renvoie ([(jour, min)], jours retirés, minutes non placées).
    """
    jours, retires = list(plafonds), []
    reste = max(0, math.floor(reste / 5 + 1e-9) * 5)
    while jours and reste / len(jours) < mini:
        retire = min(jours, key=lambda x: (x[1], -x[0]))    # le plus contraint, sinon le dernier
        jours.remove(retire)
        retires.append(retire[0])
    parts = {j: 0 for j, _ in jours}
    while reste >= 5:
        libres = [j for j, p in jours if parts[j] + 5 <= p]
        if not libres:
            break
        parts[min(libres, key=lambda j: (parts[j], j))] += 5
        reste -= 5
    return sorted(parts.items()), sorted(retires), reste


def commande(e):
    if lire(e, "objectif_a.sport", "route ou trail") == "velo":
        raise DonneeManquante("Volume à vélo : pas de série calculée, le coach applique 05, règle 7 "
                              "et 03, règle 7.")
    st, _ = decouper(e)
    sl = sortie_longue.commande(e)
    r = Resultat("volume")
    o, s1 = st["objectif"], st["s1"]
    date_plan = st["date_plan"]
    niveau = lire_choix(e, "niveau", "debutant, intermediaire ou confirme", NIVEAUX)
    acts = lire(e, "activites", "séances de course : date, duree_min, distance_km, course", list)
    allegee = lire_choix(e, "allegee", "-25% ou maintenue", tuple(ALLEGEE), defaut="-25%")
    apres_a, realise = st["apres_a"], st["realise"]
    a_zero = niveau == "debutant" and not acts and not apres_a and not realise

    # Jours de course et contraintes
    semaine_type = lire_semaine_type(e, False)
    j_sl = next(j for j, role in semaine_type.items() if role == "sortie_longue")
    autres = [j for j in semaine_type if j != j_sl]
    maxi = {}
    for jour, m in lire(e, "duree_max_min", "durée maximale par jour, en min", dict,
                        defaut={}).items():
        if jour not in JOURS or JOURS.index(jour) not in autres:
            raise DonneeManquante(f"Donnée invalide : duree_max_min {jour!r} n'est pas un jour de "
                                  "course de semaine_type hors sortie longue (celle-ci : "
                                  "contrainte_weekend_min).")
        maxi[JOURS.index(jour)] = float(lire({"m": m}, "m", f"duree_max_min.{jour}", (int, float)))

    # Unité (Q220)
    couru = a_zero or (niveau == "debutant" and bool(acts)
                       and all(a.get("temps_couru_min") is not None for a in acts))
    tient_12 = True
    if couru:
        tient_12 = lire(e, "tient_12_min", "l'athlète court-il 12 min sans s'arrêter ? true ou "
                        "false, à lui demander (03, règle 10)", bool,
                        defaut=... if a_zero else True)
        r.calculs.append(f"Temps couru : {'tient' if tient_12 else 'ne tient pas encore'} 12 min "
                         f"sans s'arrêter, +{100 * (HAUSSE_COURU[tient_12] - 1):.0f} % au plus par "
                         "semaine de charge (03, règle 11).")
    if o["sport"] == "trail" or couru:
        u = Unite("min")
        r.calculs.append("Unité : durée (" + ("course-marche, marche comprise ; temps couru suivi à "
                         "part" if couru else "trail") + ") (03, règle 11).")
    else:
        ef, source = allure_ef(e, date_plan)
        if ef is None:
            raise DonneeManquante("Donnée manquante : allure_ef_s_km (allure EF du carnet), ou "
                                  "`facile` sur les sorties faciles d'`activites` (02, règle 9).")
        u = Unite("km", ef)
        r.calculs.append(f"Unité : km, durées converties à l'allure EF ({source}) (03, règle 11).")

    # Semaines passées, dans l'unité du plan
    lundi_plan = lundi(date_plan)
    reel, reel_couru, semaines_course = {}, {}, set()
    for n, a in enumerate(acts):
        jj = lire_date(a, "date", f"activites[{n}].date")
        lu = lundi(jj)
        if lu >= lundi_plan and not (realise and lu == realise.en_cours and jj <= date_plan):
            continue
        du = float(lire(a, "duree_min", f"activites[{n}].duree_min", (int, float)))
        km = a.get("distance_km") if u.nom == "km" else None
        reel[lu] = reel.get(lu, 0) + (km if km is not None else u.depuis_min(du))
        if couru:
            reel_couru[lu] = reel_couru.get(lu, 0) + a["temps_couru_min"]
        if a.get("course"):
            semaines_course.add(lu)
    types = lire_types(e)
    if realise:                         # semaine réduite : jamais la référence des 30 % (Q285)
        for lu in realise.reduites + ([realise.en_cours] if realise.en_cours else []):
            if (lu in realise.reduites or not realise.en_cours_pleine) \
                    and types.get(lu) not in SAUTEES:
                types[lu] = "allegee"
    debut = sl.donnees["debut"]                         # semaines à +5 min par séance (Q268)

    # 1. Départ (Q221)
    reference, arret = None, 0
    if apres_a:
        lundi_course = lundi(max(c["date"] for c in st["courses_a"] if not c["velo"]))
        cle = u.nom
        aide = f"ligne « Calcul de la reprise », en {cle}"
        depart = float(lire(e, f"volume_bloc1_{cle}", "bloc 1, " + aide, (int, float)))
        reference = float(lire(e, f"volume_reference_{cle}", "volume de référence, " + aide,
                               (int, float)))
        src = f"bloc 1 de la reprise, 75 % de {u.fmt(reference)}"
        depart_couru = float(lire(e, "temps_couru_depart_min", "temps couru de la dernière semaine "
                                  "de reprise", (int, float))) if couru else None
        # Reprise en retard : la semaine 1 aussi reste sous 1,30 × la semaine N-2 réelle (Q287)
        n2 = s1 - timedelta(days=14)
        connue = lundi_course < n2 < lundi_plan and types.get(n2) not in SAUTEES
        plafond = u.plancher(CUMUL * reel[n2]) if connue and n2 in reel else None
        if plafond is not None and depart > plafond + 1e-9 and st["semaines"][0]["num"] not in debut:
            prevu, depart = depart, plafond
            src = (f"1,30 × {u.fmt(reel[n2])} courus la semaine du {fmt_date(n2)}, au lieu de "
                   f"{u.fmt(prevu)}, bloc 1 de la reprise")
            r.signaux.append(f"Sem. 1 ramenée de {u.fmt(prevu)} à {u.fmt(depart)} : reprise en "
                             f"retard sur le tableau, {u.fmt(reel[n2])} courus la semaine du "
                             f"{fmt_date(n2)}, et le garde-fou des 30 % sur 2 semaines prime ; à "
                             "dire au verdict (03, règles 2 et 11).")
        elif connue and n2 not in reel:
            r.signaux.append(f"Aucune séance la semaine du {fmt_date(n2)}, en pleine reprise : 30 % "
                             "sur 2 semaines non comparés ; demande la cause, volume selon la durée "
                             "de l'arrêt (03, règle 8).")
        r.calculs.append(f"Départ : {u.fmt(depart)} ({src}), volume de la semaine 1 "
                         "(03, règle 11 ; 06, règle 1).")
    elif realise:
        cle = u.nom
        aide = f"ligne « Calcul de la reprise », en {cle}"
        theorie = float(lire(e, f"volume_bloc1_{cle}", "bloc 1, " + aide, (int, float)))
        reference = float(lire(e, f"volume_reference_{cle}", "volume de référence, " + aide,
                               (int, float)))
        depart = u.arrondi(realise.niveau(reel, theorie, reduire=not debut))
        src, arret = realise.source(), realise.arret
        depart_couru = None
        if couru:
            habituel = realise.niveau(reel_couru, reduire=False)
            if habituel is None:
                habituel = float(lire(e, "temps_couru_depart_min", "temps couru de la dernière "
                                      "semaine de reprise", (int, float)))
            depart_couru = habituel
            if arret:                   # au moins le départ de qui part de zéro (Q272)
                zero = len(semaine_type) * COURU_DEPART[bool(e.get("tient_12_min"))]
                depart_couru = max(realise.niveau(reel_couru) or habituel * realise.part,
                                   min(habituel, zero))
        r.calculs.append(f"Départ : {u.fmt(depart)} ({realise.explique(reel, u.fmt)}) ; la semaine 1 "
                         "fait la première hausse (03, règle 11 ; 06, règle 1).")
        r.calculs.append(f"Théorie → réel : volume {u.fmt(theorie)} → {u.fmt(depart)} "
                         f"({pct_ecart(depart, theorie)}) (06, règle 1).")
        if ecart_fort(depart, theorie):
            r.signaux.append(f"Volume de départ : {u.fmt(depart)} réalisé, {u.fmt(theorie)} prévu "
                             f"par la reprise ({pct_ecart(depart, theorie)}) ; le plan part du "
                             "réalisé, à dire au verdict (06, règle 1).")
        src += f", théorie {u.fmt(theorie)}"
        if arret > 4:
            r.signaux.append("Arrêt de plus de 4 semaines : sans intensité pendant 1–2 "
                             "semaines (03, règle 8).")
    elif a_zero:
        nb = len(semaine_type)
        depart = float(nb * sortie_longue.DEPART_DEBUTANT)
        depart_couru = float(nb * COURU_DEPART[tient_12])
        src = f"débutant qui ne court pas encore, {nb} × {sortie_longue.DEPART_DEBUTANT} min"
        r.calculs.append(f"Départ : {u.fmt(depart)} ({src}), dont {COURU_DEPART[tient_12]} min courues "
                         f"par séance ({'3 × 6 min' if tient_12 else '8 × 1 min'}) (03, règles 10 et 11).")
    else:
        ok = sorted((lu for lu in reel if lu not in semaines_course), reverse=True)[:4]
        if not ok:
            raise DonneeManquante("Donnée manquante : aucune semaine courue sans course avant le "
                                  f"{fmt_date(lundi_plan)}, départ incalculable (03, règle 11).")
        ok.sort()
        depart = mediane([reel[lu] for lu in ok])
        depart_couru = mediane([reel_couru[lu] for lu in ok]) if couru else None
        src = f"médiane des {len(ok)} semaines au {fmt_date(date_plan)}"
        texte = f"{src} : " + " / ".join(u.fmt(reel[lu]) for lu in ok)
        arret, part_arret = lire_arret(reel, lundi_plan)
        if arret:
            avant = depart
            plancher_couru = None
            if couru:
                # Q272 : au moins le départ de celui qui part de zéro, au plus l'habituel ;
                # réponse aux 12 min inconnue : le départ le plus bas
                zero = len(semaine_type) * COURU_DEPART[bool(e.get("tient_12_min"))]
                plancher_couru = min(depart_couru, zero)
                reduit = depart_couru * part_arret
                if reduit >= plancher_couru:
                    plancher_couru = None
                depart_couru = max(reduit, plancher_couru or 0)
            if not debut:
                depart *= part_arret
            morceaux = [] if debut else [f"{pct(part_arret)} de la médiane"]
            if plancher_couru is not None:
                morceaux.append(f"temps couru tenu à {fmt_duree(plancher_couru)}")
            elif debut:
                morceaux.append(f"{pct(part_arret)} du temps couru")
            src = ", ".join(morceaux + [f"{arret} semaine(s) d'arrêt"])
            texte += (f" ; {arret} semaine(s) sans course juste avant le plan → "
                      + (f"{pct(part_arret)} du temps couru ; sous 30 min, la durée des séances "
                         "reste (03, règles 8 et 10)" if debut else
                         f"{pct(part_arret)} de {u.fmt(avant)} (03, règle 8)"))
            if couru and "tient_12_min" not in e:
                r.signaux.append("Débutant après un arrêt : demande-lui s'il tient 12 min sans "
                                 "s'arrêter (tient_12_min) et relance (03, règle 10).")
            if plancher_couru is not None:
                texte += (f" ; temps couru tenu à {fmt_duree(plancher_couru)}, au moins le départ de "
                          "qui part de zéro, sans dépasser l'habituel (03, règle 10)")
            if arret > 4:
                r.signaux.append("Arrêt de plus de 4 semaines : sans intensité pendant 1–2 "
                                 "semaines (03, règle 8).")
        r.calculs.append(f"Départ : {u.fmt(depart)} ({texte}) (03, règle 11).")
        if len(ok) < 4:
            r.signaux.append(f"Départ sur {len(ok)} semaine(s) seulement : moins de 4 semaines "
                             "courues sans course dans les données (03, règle 11).")

    # 2. Pic (Q223, Q224)
    repere = DUREE_REPERE[niveau]
    durees = [min(repere, maxi.get(j, math.inf)) for j in autres]
    pic_min = sl.donnees["pic"] + sum(durees)
    calcule = pic = u.depuis_min(pic_min)
    formule = f"{fmt_duree(sl.donnees['pic'])} + " + (
        f"{len(autres)} × {repere} min" if set(durees) == {repere}
        else " + ".join(f"{d:g}" for d in durees) + " min")
    texte = (f"Pic : {formule} = {fmt_duree(pic_min)}"
             + (f" = {u.fmt(pic)}" if u.nom == "km" else "")
             + f" ({len(semaine_type)} sorties, {NOMS_NIVEAUX[niveau]})")
    plancher = max(depart, reference or 0)
    if plancher > pic:
        pic = plancher
        texte += (f" ; {'référence' if reference == plancher else 'départ'} {u.fmt(plancher)} "
                  "au-dessus : volume maintenu, pas réduit")
    r.calculs.append(texte + " (03, règle 11).")
    demande = lire(e, "volume_max", "volume maximal demandé par l'athlète : {\"min\": …} ou "
                   "{\"km\": …}", dict, defaut=None)
    if demande is not None:
        if set(demande) == {"min"}:
            limite = u.depuis_min(float(lire(demande, "min", "volume_max.min", (int, float))))
        elif set(demande) == {"km"} and u.nom == "km":
            limite = float(lire(demande, "km", "volume_max.km", (int, float)))
        else:
            raise DonneeManquante("Donnée invalide : volume_max = {\"min\": …}"
                                  + (" ou {\"km\": …}" if u.nom == "km" else "") + ".")
        if limite < pic:
            avant = max(depart, reference or 0)
            r.calculs.append(f"Pic ramené à {u.fmt(limite)}, volume maximal demandé par l'athlète "
                             "(03, règle 11).")
            r.signaux.append(
                f"Volume limité à {u.fmt(limite)} à la demande de l'athlète, au lieu de "
                f"{u.fmt(pic)} : moins de volume va avec un chrono plus lent (05, règle 3)"
                + (f" ; −{100 * (1 - limite / avant):.0f} % face à son volume actuel, la forme se "
                   "maintient jusqu'à −1/3 à −2/3 si l'intensité est gardée (03, règle 9)"
                   if limite < avant else "") + ". À dire au verdict.")
            pic = limite
            if depart > pic:
                depart = pic
                src += ", ramené au volume demandé"

    # 3. Semaines (Q225 à Q227)
    serie_sl = {s["semaine"]: s["minutes"] for s in sl.donnees["serie"]}
    n = sum(s["type"] == "charge" for s in st["semaines"])
    prevus, prevus_couru = {}, {}

    def cumul(lun, passe, plan):
        """Volume de la semaine N-2 du garde-fou (03, règle 2), None si elle est inconnue."""
        lu = lun - timedelta(days=14)
        genre = {s["lundi"]: s["type"] for s in st["semaines"]}
        while genre.get(lu, "charge") != "charge" or types.get(lu) in SAUTEES:
            lu -= timedelta(days=7)
        return plan.get(lu, passe.get(lu))

    lignes, j, prec, prec_couru = [], 0, depart, depart_couru
    base, j_base = depart, 0                            # la ligne repart de la fin du palier débutant
    au_plafond, cumules, tenues = [], [], []
    for s in st["semaines"]:
        num, longue = s["num"], serie_sl.get(s["num"])
        c = None
        if s["type"] == "charge":
            j += 1
            tient = u.depuis_min(longue + sum(min(longue, maxi.get(k, math.inf)) for k in autres))
            if num in debut:
                v = u.plancher(min(tient, pic, prec + sortie_longue.PAS_DEBUT * len(semaine_type)))
                note = "+5 min au plus par séance jusqu'à 30 min"
                base, j_base = v, j
            else:
                v = max(u.arrondi(ligne_reguliere(base, pic, j - j_base, n - j_base, apres_a)),
                        u.plancher(prec))
                note = "ligne régulière"
            if num not in debut and not (apres_a and j == 1):
                if v > HAUSSE * prec + 1e-9:
                    v, note = u.plancher(HAUSSE * prec), f"plafond 1,10 × {u.fmt(prec)}"
                    au_plafond.append(num)
                ref = cumul(s["lundi"], reel, prevus)
                if apres_a and s["lundi"] - timedelta(days=14) <= lundi_course:
                    ref = None                  # semaine de course ou d'avant : 06, règle 1
                if ref and v > CUMUL * ref + 1e-9:
                    v, note = u.plancher(CUMUL * ref), f"garde-fou 1,30 × {u.fmt(ref)}"
                    cumules.append(num)
            # Tient dans les jours : aucune autre sortie au-delà de la sortie longue (Q228)
            if v > tient + 1e-9:
                v, note = u.plancher(tient), "ce qui tient dans les jours"
                tenues.append(num)
            hausse = 100 * (v / prec - 1)
            note += f", {hausse:+.0f} %".replace("-", "−")
            if couru:
                c = min(v, max(math.floor(HAUSSE_COURU[tient_12] * prec_couru + 1e-9), math.floor(prec_couru)))
                ref = cumul(s["lundi"], reel_couru, prevus_couru)
                if ref:
                    c = min(c, math.floor(CUMUL * ref + 1e-9))
                prec_couru = c
            prec = v
        else:
            part = AFFUTAGE.get(s["type"], ALLEGEE[allegee])
            v = u.arrondi(part * prec)
            note = f"{pct(part)} de {u.fmt(prec)}" + (
                ", course non comprise" if s["type"] == "A-1" else "")
            if couru:
                c = min(v, math.floor(part * prec_couru + 1e-9))
        prevus[s["lundi"]] = v
        prevus_couru[s["lundi"]] = c
        lignes.append({"s": s, "v": v, "couru": c, "sl": longue, "note": note})

    repartition(e, r, u, lignes, semaine_type, j_sl, autres, maxi)

    # Signaux
    charges = [x for x in lignes if x["s"]["type"] == "charge"]
    atteint = max(x["v"] for x in charges)
    liste = ", ".join
    if atteint < u.arrondi(pic):
        r.signaux.append(f"Pic de volume non atteint : visé {u.fmt(u.arrondi(pic))}, atteint "
                         f"{u.fmt(atteint)} ; à dire au verdict, sans bloquer (03, règle 11).")
    if au_plafond:
        r.signaux.append(f"{len(au_plafond)} semaine(s) de charge sur {n} à +10 %, au plafond (sem. "
                         + liste(map(str, au_plafond)) + ") (03, règle 11).")
    if couru and not tient_12:
        r.signaux.append("Débutant qui ne tient pas encore 12 min : temps couru au pic "
                         f"{fmt_duree(max(x['couru'] for x in charges))} par semaine, soit "
                         f"{fmt_duree(max(x['couru'] for x in charges) / len(semaine_type))} par "
                         "séance ; si la course dure plus, elle se finit en course-marche, à dire "
                         "au verdict (03, règle 11).")
    if cumules:
        r.signaux.append("Semaine(s) " + liste(map(str, cumules)) + " ramenée(s) sous 1,30 × la "
                         "semaine N-2, qui prime (03, règles 2 et 11).")
    if tenues:
        r.signaux.append("Semaine(s) " + liste(map(str, tenues)) + " : le volume ne tient pas dans "
                         "les jours disponibles, ramené à ce qui tient ; aucun jour ajouté "
                         "(03, règle 11).")
    pleines = [lu for lu in sorted(reel) if types.get(lu) not in SAUTEES]
    if not apres_a and not arret and pleines:
        ref, v1 = reel[pleines[-1]], charges[0]["v"]
        if v1 > HAUSSE * ref + 1e-9 and charges[0]["s"]["num"] not in debut:
            r.signaux.append(f"Sem. 1 : {u.fmt(v1)}, +{100 * (v1 / ref - 1):.0f} % face à la dernière "
                             f"semaine courue ({u.fmt(ref)}) : c'est la hausse forte de la semaine "
                             "(03, règle 6).")
    haute = max(charges, key=lambda x: x["sl"] / u.en_min(x["v"]))
    part = haute["sl"] / u.en_min(haute["v"])
    if part > PART_SIGNAL + 1e-9:
        r.signaux.append(f"Sortie longue jusqu'à {pct(part)} du volume (sem. {haute['s']['num']}), "
                         "au-delà de 60 % : signal du verdict, une sortie de plus par semaine la "
                         "ferait baisser (05, règle 4).")
    if o["sport"] == "route" and o["distance_km"] > 25 and u.nom == "km" and atteint < 30:
        r.signaux.append(f"Marathon avec {u.fmt(atteint)} par semaine au plus, sous 30 km : signal "
                         "du verdict (05, règle 11).")

    # Ligne carnet : la série par bloc, que les bilans relisent
    segments = []
    for b in dict.fromkeys(x["s"]["bloc"] for x in lignes):
        bloc = [x for x in lignes if x["s"]["bloc"] == b]
        segments.append((f"bloc {b} : " if b else "affûtage, hors course : ") + " / ".join(
            u.fmt(x["v"]) + (f" (couru {fmt_duree(x['couru'])})" if couru else "")
            + (" (allégée)" if x["s"]["type"] == "allégée" else "") for x in bloc))
    r.ligne = (f"Calcul du volume (03, règle 11) : départ {u.fmt(depart)} ({src}) · pic visé "
               f"{u.fmt(u.arrondi(pic))}" + (f" ({formule})" if pic == calcule else "")
               + f" · {len(semaine_type)} sorties · " + " · ".join(segments) + ".")
    r.entrees = ["sortie longue refaite : " + sl.ligne] + sl.entrees + [
        "semaine-type : " + ", ".join(f"{JOURS[k]} {role}" for k, role in semaine_type.items()),
        "durée maximale par jour : " + (", ".join(f"{JOURS[k]} {m:g} min" for k, m in maxi.items())
                                        or "aucune")]
    r.donnees = {"unite": u.nom, "depart": depart, "pic": pic, "pic_calcule": calcule,
                 "atteint": atteint,
                 "serie": [{"semaine": x["s"]["num"], "lundi": x["s"]["lundi"].isoformat(),
                            "bloc": x["s"]["bloc"], "type": x["s"]["type"], "volume": x["v"],
                            "couru_min": x["couru"], "sortie_longue_min": x["sl"],
                            "ef": x.get("ef")} for x in lignes]}
    return r


def repartition(e, r, u, lignes, semaine_type, j_sl, autres, maxi):
    """Une ligne de calcul par semaine ; EF au jour près si `seances_dures` la donne (Q228)."""
    dures = lire(e, "seances_dures", "durée totale des séances dures par semaine", dict, defaut={})
    connues = {str(x["s"]["num"]) for x in lignes}
    if set(dures) - connues:
        raise DonneeManquante("Donnée invalide : seances_dures, semaine(s) hors du plan : "
                              + ", ".join(sorted(set(dures) - connues)) + ".")
    for x in lignes:
        s, longue = x["s"], x["sl"]
        minutes = u.en_min(x["v"])
        genre = f"bloc {s['bloc']}, {s['type']}" if s["bloc"] else f"affûtage {s['type']}"
        texte = (f"Sem. {s['num']} (lun. {fmt_date(s['lundi'])}, {genre}) : {u.fmt(x['v'])} "
                 f"({x['note']})")
        if u.nom == "km":
            texte += f" = {fmt_duree(minutes)}"
        if x["couru"] is not None:
            texte += f", dont couru {fmt_duree(x['couru'])}"
        if longue:
            texte += f" ; sortie longue {fmt_duree(longue)} ({pct(longue / minutes)})"
        detail = dures.get(str(s["num"]))
        jours = autres if longue else sorted(autres + ([] if s["type"] == "A-1" else [j_sl]))
        if detail is None:
            if jours:
                texte += (f" ; {len(jours)} autre(s) sortie(s), "
                          f"{fmt_duree((minutes - (longue or 0)) / len(jours))} en moyenne")
        else:
            roles = {role: k for k, role in semaine_type.items() if role in ("principale",
                                                                              "a_la_carte")}
            total, places = 0, []
            for role, m in lire({"d": detail}, "d", f"seances_dures.{s['num']}", dict).items():
                if role == "sortie_longue":
                    continue
                if role not in roles:
                    raise DonneeManquante(f"Donnée invalide : seances_dures.{s['num']}, rôle "
                                          f"{role!r} absent de semaine_type.")
                m = float(lire({"m": m}, "m", f"seances_dures.{s['num']}.{role}", (int, float)))
                places.append(roles[role])
                total += m
                texte += f" ; {JOURS[roles[role]]} {role.replace('_', ' ')} {fmt_duree(m)}"
                if m > maxi.get(roles[role], math.inf):
                    r.signaux.append(f"Sem. {s['num']} : {role.replace('_', ' ')} de {fmt_duree(m)}, "
                                     f"plus que la durée maximale du {JOURS[roles[role]]} "
                                     f"({fmt_duree(maxi[roles[role]])}).")
            borne = longue or math.inf
            ef, retires, perdu = repartir(
                minutes - (longue or 0) - total,
                [(k, min(borne, maxi.get(k, math.inf))) for k in jours if k not in places], EF_MINI)
            x["ef"] = [{"jour": JOURS[k], "minutes": m} for k, m in ef]
            texte += " ; EF : " + (", ".join(f"{JOURS[k]} {fmt_duree(m)}" for k, m in ef) or "aucune")
            if retires:
                texte += (f" ; sans course : {', '.join(JOURS[k] for k in retires)} (EF de moins de "
                          f"{EF_MINI} min)")
            depasse = (longue or 0) + total - minutes
            if depasse > 2.5:
                r.signaux.append(f"Sem. {s['num']} : sortie longue et séances dures dépassent le "
                                 f"volume de {fmt_duree(depasse)} ; elles passent avant l'EF, à "
                                 "contrôler par `garde-fous` (03, règle 11).")
            elif perdu:
                raison = ("ne tiennent pas dans les jours disponibles" if ef or not retires
                          else f"font moins qu'une EF de {EF_MINI} min")
                r.signaux.append(f"Sem. {s['num']} : {fmt_duree(perdu)} d'EF {raison} ; volume "
                                 "réduit d'autant (03, règle 11).")
        r.calculs.append(texte + " (03, règle 11).")
