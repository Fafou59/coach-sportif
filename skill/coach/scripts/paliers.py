"""Qualité de chaque bloc : escalier de paliers (04, règles 11 à 13 ; 01, règle 8).

Sous-commande `paliers`. Refait le découpage (QS10).
"""

from commun import (NIVEAUX, NOMS_NIVEAUX, DonneeManquante, arrondi1, lire, lire_choix,
                    mediane)
from decoupage import decouper

COTE, VMA, SEUIL_HAUT, SEUIL = "Puissance en côte", "VMA", "Seuil haut", "Seuil"
SPE = "Effort spécifique"

# 04, règle 11 (trail, km-effort) et règle 12 (route) : paliers 1 à 4.
LIGNES = {
    "5–10 km": (COTE, VMA, SEUIL, SPE),
    "semi": (COTE, VMA, SEUIL_HAUT, SPE),
    "marathon": (COTE, VMA, SEUIL, SPE),
    "trail < 30 km-effort": (COTE, VMA, SEUIL_HAUT, SPE),
    "trail 30–60 km-effort": (COTE, VMA, SEUIL, SPE),
    "trail > 60 km-effort ou > 8 h": (COTE, VMA, SEUIL, SPE),
}
ULTRA = "trail > 60 km-effort ou > 8 h"


def ligne_paliers(o, duree):
    if o["sport"] == "route":
        d = o["distance_km"]
        return "5–10 km" if d < 15 else "semi" if d <= 25 else "marathon"
    ke = o["km_effort"]
    if ke > 60 or duree > 480:
        return ULTRA
    return "trail < 30 km-effort" if ke < 30 else "trail 30–60 km-effort"


def categorie(d_plus_km):
    """04, règle 8."""
    if d_plus_km < 5:
        return "plat"
    if d_plus_km < 15:
        return "vallonné"
    return "accidenté" if d_plus_km <= 30 else "montagne"


def terrain(qualite, cat):
    """04, règle 11, tableau des terrains."""
    if qualite == COTE:
        return "côte"
    relief = cat in ("accidenté", "montagne")
    if qualite == SPE:
        return {"plat": "plat", "vallonné": "parcours vallonné"}.get(
            cat, "côte, pente des montées de la course")
    if qualite == VMA:
        return "côte (≈ 6–10 %)" if relief else "plat"
    return "côte" if relief else "plat"


def fraction_trail(montees, km_effort):
    """Durée de fraction du palier 4 ; None = séance continue (04, règle 11)."""
    if montees == "inconnues":
        f = 4 if km_effort < 30 else 8
        return f, "montées inconnues"
    if not montees:
        return None, "aucune montée principale : séance continue sur parcours vallonné"
    m = mediane(montees)
    if m < 3:
        return None, (f"médiane de {len(montees)} montée(s) sous 3 min : séance continue sur "
                      "parcours vallonné")
    f = arrondi1(min(30, m))
    return f, (f"médiane de {len(montees)} montée(s)"
               + (", ramenée à 30 min" if m > 30 else ""))


def repartir(blocs, premier, faits=()):
    """⌊n/2⌋ blocs au premier palier de la phase, ⌈n/2⌉ au second (04, règle 11).

    `faits` : paliers déjà faits de la phase ; ils comptent dans n, et un bloc restant ne
    redescend jamais sous le dernier (04, règle 13, point 7).
    """
    n, deja = len(blocs) + len(faits), len(faits)
    bas = faits[-1] if faits else 0
    return {b: max(bas, premier if deja + i < n // 2 else premier + 1)
            for i, b in enumerate(blocs)}


def premier_bloc_dur(st):
    """Débutant : premier bloc qui commence après 6 semaines (01, règle 3 ; QS34)."""
    faites = sum(b["semaines"] for b in st["blocs_faits"])
    for s in st["semaines"]:
        if s["bloc"] and faites + s["num"] > 6 and (
                s["num"] == 1 or st["semaines"][s["num"] - 2]["bloc"] != s["bloc"]):
            return s["bloc"]
    return len(st["blocs_faits"]) + len(st["blocs"]) + 1


def calculer(e):
    """Renvoie (structure, Resultat)."""
    st, r = decouper(e)
    decoupage_ligne = r.ligne
    r.commande, r.calculs = "paliers", []
    o = st["objectif"]
    if o["sport"] == "velo":
        raise DonneeManquante("Pas d'escalier de paliers à vélo : 04, règles 11 et 12, ne "
                              "couvrent que la course à pied.")
    trail = o["sport"] == "trail"
    niveau = lire_choix(e, "niveau", "debutant, intermediaire ou confirme", NIVEAUX)
    d_plus = float(lire(e, "objectif_a.d_plus_m", "D+ du Profil de course, en m ; 0 si plat",
                        (int, float)))
    duree = float(lire(e, "objectif_a.duree_estimee_min", "durée de course, en min",
                       (int, float))) if trail else 0
    ligne = ligne_paliers(o, duree)
    qualites = LIGNES[ligne]
    cat = categorie(d_plus / o["distance_km"])
    faits = st["blocs_faits"]
    deja = len(faits)
    k = deja + len(st["blocs"])             # numéro du dernier bloc
    n_base = deja + st["n_base"]            # numéro du dernier bloc de base
    debutant_long = niveau == "debutant" and trail and o["km_effort"] >= 30

    # Premier bloc avec une séance dure
    if niveau == "confirme":
        debut, pourquoi = 1, "confirmé : escalier dès le bloc 1"
    elif niveau == "intermediaire" and st["courses_a"]:
        debut, pourquoi = 1, ("intermédiaire après une Reprise après course A : escalier dès le "
                              "bloc 1")
    elif niveau == "intermediaire":
        debut, pourquoi = 2, "intermédiaire : bloc 1 en sprints en côte, escalier au bloc 2"
    elif debutant_long:
        debut, pourquoi = k + 1, ("débutant sur un trail de 30 km-effort ou plus : aucune séance "
                                  "dure, principale de la phase spécifique = sortie longue avec D+")
    else:
        debut = premier_bloc_dur(st)
        pourquoi = ("débutant : 6 semaines sans séance dure (milieu de 4–8, 01 règle 3), "
                    + (f"escalier au bloc {debut}" if debut <= k else
                       "le plan est trop court pour une séance dure"))
    base = [b for b in range(deja + 1, n_base + 1) if b >= debut]
    spec = [b for b in range(n_base + 1, k + 1) if b >= debut]
    paliers = {
        **repartir(base, 1, [b["palier"] for b in faits
                             if b["phase"] == "base" and b["palier"]]),
        **repartir(spec, 3, [b["palier"] for b in faits
                             if b["phase"] == "spécifique" and b["palier"]])}

    fraction, source_f = (fraction_trail(lire(
        e, "objectif_a.montees_min", "durées estimées des montées principales, en min ; [] = "
        "aucune ; \"inconnues\" si le profil se réduit à la distance et au D+"), o["km_effort"])
        if trail else (None, ""))

    def nom_spe():
        if not trail:
            allure = {"semi": "allure semi", "marathon": "allure marathon"}.get(
                ligne, "allure 5 km" if o["distance_km"] <= 7.5 else "allure 10 km")
            if ligne == "marathon":
                allure += (" en séance courte" if niveau == "debutant"
                           else " en fin de sortie longue")
            return f"{SPE}, {allure}"
        fr = f"{fraction} min ({source_f})" if fraction else source_f
        return f"{SPE}, {fr}" + (", en fin de sortie longue" if ligne == ULTRA else "")

    en_sl = (ligne == ULTRA or (ligne == "marathon" and niveau != "debutant"))
    blocs = []
    for b in range(deja + 1, k + 1):
        phase = "base" if b <= n_base else "spécifique"
        p = paliers.get(b)
        carte = None
        if p is None:
            if debutant_long and phase == "spécifique":
                principale = "sortie longue avec D+"
            elif niveau == "intermediaire":
                principale = "sprints en côte (hors budget)"
            else:
                principale = "aucune séance dure"
            q = None
        else:
            q = qualites[p - 1]
            principale = (nom_spe() if p == 4 else q) + f", {terrain(q, cat)}"
            if niveau != "debutant":
                if p == 4 and en_sl and niveau == "intermediaire":
                    carte = "Aucune ou Légère"
                else:
                    qc = qualites[1] if p == 1 else qualites[p - 2]
                    carte = f"{qc}, {terrain(qc, cat)}"
        blocs.append({"bloc": b, "phase": phase, "palier": p, "qualite": q,
                      "principale": principale, "a_la_carte": carte})
        r.calculs.append(f"Bloc {b} ({phase}) : " + (f"P{p} " if p else "") + principale
                         + (f" · à la carte : {carte}" if carte else "")
                         + (" (01, règle 8)" if carte == "Aucune ou Légère" else "") + ".")

    # Affûtage (04, règles 11 et 12)
    if debutant_long:
        affutage = "aucune séance dure, la sortie longue baisse (01, règle 9)"
        carte_aff = None
    else:
        carte_aff = VMA if ligne == "5–10 km" else qualites[2]
        affutage = "effort spécifique" + (" en séance courte" if en_sl else "")
        if niveau != "debutant":
            affutage += (" ; à la carte de la dernière semaine de charge (A-2) : VMA"
                         if ligne == "5–10 km" else f" + {carte_aff}")
        else:
            carte_aff = None

    tete = [
        (f"Ligne : {o['km_effort']:.0f} km-effort" if trail else
         f"Ligne : {o['distance_km']:g} km sur route") + f" → {ligne} : "
        + " → ".join(f"P{i} {q}" for i, q in enumerate(qualites, 1))
        + f" (04, règle {11 if trail else 12}).",
        f"Catégorie : {d_plus:g} m / {o['distance_km']:g} km = {d_plus / o['distance_km']:.0f} "
        f"m/km → {cat} (04, règle 8).",
        f"Début : {pourquoi} (04, règle 11).",
        f"Répartition : base {len(base)} bloc(s) avec séance dure, spécifique {len(spec)} ; par "
        "phase, ⌊n/2⌋ au premier palier, ⌈n/2⌉ au second (04, règle 11).",
    ]
    if trail and not debutant_long:
        tete.append(f"Palier 4 : {nom_spe()} (04, règle 11).")
    r.calculs = tete + r.calculs + [f"Affûtage : {affutage}, à la dose d'affûtage (04, règles 11 "
                                    "et 12 ; 01, règle 9)."]

    if trail and fraction and not debutant_long and 4 in paliers.values():
        cote = lire(e, "cote_accessible_min", "plus longue côte accessible, en min",
                    (int, float), defaut=None)
        if cote is None:
            r.signaux.append("Plus longue côte accessible inconnue : la demander (étape 3), la "
                             f"fraction du palier 4 est de {fraction} min (04, règle 11).")
        elif cote < fraction:
            r.signaux.append(
                f"Côte accessible de {cote:g} min, plus courte que la fraction de {fraction} min : "
                "montées enchaînées, la redescente servant de récupération, ou tapis incliné "
                "(04, règle 11).")
    if not trail and o["distance_km"] > 42.2:
        r.signaux.append("Course de plus de 42 km : ligne marathon appliquée, le dire, la course "
                         "sort du référentiel (04, règle 12).")
    if debutant_long:
        r.signaux.append("Débutant sur un trail de 30 km-effort ou plus : déconseillé, à dire au "
                         "verdict (04, règle 7).")
    r.signaux.append("Choix de l'athlète : les qualités de chaque bloc sont proposées en ❓ ; un "
                     "autre choix est une préférence notée au carnet (04, règle 11).")

    def court(nums, vide):
        return ", ".join(f"bloc {b} P{paliers[b]} {qualites[paliers[b] - 1]}" if b in paliers
                         else f"bloc {b} {vide}" for b in nums) or "aucun"
    vide = ("sprints en côte" if niveau == "intermediaire" else "sans séance dure")
    r.ligne = (
        f"Calcul des paliers : "
        + (f"{o['km_effort']:.0f} km-effort" if trail else f"ligne {ligne}")
        + f", {cat}, {NOMS_NIVEAUX[niveau]} · base {n_base - deja} blocs : "
        + court(range(deja + 1, n_base + 1), vide)
        + f" · spécifique {k - n_base} blocs : "
        + court(range(n_base + 1, k + 1), "sortie longue avec D+" if debutant_long else vide)
        + (f" ({nom_spe()[len(SPE) + 2:]})" if 4 in paliers.values() else "")
        + (" · à la carte : palier précédent" if niveau != "debutant" else "")
        + f" · affûtage : {affutage}.")
    r.entrees.insert(0, "découpage refait : " + decoupage_ligne)
    r.entrees += [f"niveau {NOMS_NIVEAUX[niveau]}", f"D+ {d_plus:g} m"]
    r.donnees = {"ligne": ligne, "categorie": cat, "blocs": blocs, "fraction": fraction,
                 "affutage_a_la_carte": carte_aff}
    st = {**st, "carte_affutage": carte_aff, "debutant_long": debutant_long, "en_sl": en_sl}
    return {**st, "niveau": niveau, "ligne": ligne, "categorie": cat, "blocs_paliers": blocs,
            "fraction": fraction}, r


def commande(e):
    return calculer(e)[1]
