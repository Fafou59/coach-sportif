"""Dose des séances dures d'un bloc, à la carte et affûtage (01, règles 8 et 9).

Sous-commande `doses`. Refait le découpage et les paliers (QS10).
"""

import math
from collections import namedtuple
from datetime import timedelta

from commun import (NIVEAUX, NOMS_NIVEAUX, DonneeManquante, arrondi5, fmt_date, fmt_duree, lire,
                    lire_choix, lire_date, lundi, plancher5)
from decoupage import decouper
from paliers import COTE, SEUIL, SEUIL_HAUT, SPE, ULTRA, VMA
from paliers import calculer as calculer_paliers

# reps × fraction (s), par série ; continu = un seul bloc.
Format = namedtuple("Format", "reps frac series continu", defaults=(1, False))
VITESSE = "Endurance de vitesse"
SPE_5, SPE_10 = f"{SPE}, allure 5 km", f"{SPE}, allure 10 km"
SPE_SEMI, SPE_MARATHON = f"{SPE}, allure semi", f"{SPE}, allure marathon"
SPE_TRAIL = f"{SPE}, trail"
MIN = 60

# 01, règle 9 : échelle (s), puis par niveau (départ, haut en s) ; None = pas pour ce niveau.
TABLEAU = {
    COTE: ((20, 30, 45), ((Format(6, 20), 4 * MIN), (Format(6, 30), 6 * MIN),
                          (Format(8, 30), 7.5 * MIN))),
    VMA: ((30, 60, 120, 180), ((Format(6, 30, 2), 8 * MIN), (Format(8, 30, 2), 12 * MIN),
                               (Format(6, 120), 18 * MIN))),
    SEUIL_HAUT: ((240, 300, 360, 480, 600), (
        (Format(3, 240), 16 * MIN), (Format(4, 300), 24 * MIN), (Format(5, 300), 30 * MIN))),
    SEUIL: ((480, 600, 720, 900, 1200), (
        (Format(2, 480), 20 * MIN), (Format(3, 480), 30 * MIN), (Format(3, 600), 40 * MIN))),
    SPE_5: ((120, 180, 240), ((Format(5, 120), 12 * MIN), (Format(4, 180), 16 * MIN),
                              (Format(4, 240), 20 * MIN))),
    SPE_SEMI: ((600, 720, 900, 1200), (
        (Format(2, 600), 30 * MIN), (Format(3, 600), 40 * MIN), (Format(4, 600), 50 * MIN))),
    VITESSE: ((30,), (None, None, (Format(6, 30), 5 * MIN))),
}
TABLEAU[SPE_10] = TABLEAU[SEUIL_HAUT]
TRAIL = ((12, 20), (20, 30), (30, 45))      # min, par niveau
TRAIL_ULTRA = (30, 60)
VELO = {SEUIL: "Z4, 91–100 % FTP", SEUIL_HAUT: "haut de Z4, 100–105 % FTP", VMA: "Z5",
        VITESSE: "Z6"}
AFFUTAGE = {3: 0.80, 2: 0.60, 1: 0.40}


def temps(f):
    return f.reps * f.frac * f.series


def fmt_s(s):
    s = int(round(s))
    if s < 60:
        return f"{s} s"
    return f"{s // 60} min" + (f" {s % 60:02d}" if s % 60 else "")


def fmt_format(f):
    if f.continu:
        return f"{fmt_s(f.frac)} en continu"
    if f.series > 1:
        return f"{f.series} × {f.reps} × 30/30"
    return f"{f.reps} × {fmt_s(f.frac)}"


def fmt_dose(f):
    return fmt_format(f) if f.continu else f"{fmt_format(f)} ({fmt_s(temps(f))})"


def pas(f, echelle, haut):
    """Un pas de progression (01, règle 9) : (format, explication)."""
    t = temps(f)
    limite = min(1.25 * t, haut) + 1e-9
    plus = f._replace(reps=f.reps + 1)
    if temps(plus) <= limite:
        return plus, "+1 répétition" + (" par série" if f.series > 1 else "")
    crans = [c for c in echelle if c > f.frac]
    for c in crans:
        n = int(limite // c)
        if n >= 2 and n * c > t:
            return Format(n, c), f"fractions de {fmt_s(c)}"
    if t >= haut - 1e-9:
        # Haut atteint : fractions allongées, au plus 10 % de temps en moins (QS36)
        for c in crans:
            n = int((t + 1e-9) // c)
            if n >= 2 and n * c >= 0.90 * t - 1e-9:
                return Format(n, c), f"haut atteint, fractions de {fmt_s(c)}"
        return f, "haut atteint, dose gardée"
    return f, "aucun format ne convient, dose gardée"


def pas_trail(f, haut):
    if f.continu:
        neuf = plancher5(min(1.25 * f.frac, haut) / 60) * 60
        return (f._replace(frac=neuf), "+25 % au plus, à 5 min près") if neuf > f.frac else (
            f, "dose gardée")
    if temps(f) + f.frac <= haut:
        return f._replace(reps=f.reps + 1), "+1 répétition"
    return f, "haut atteint, dose gardée"


def reduire(f, part, mini=0):
    """Même fraction, `part` du temps cumulé, répétition inférieure, au moins 2."""
    if f.continu:
        return f._replace(frac=max(5, arrondi5(part * f.frac / 60)) * 60)
    n = int(part * f.reps + 1e-9)
    if f.series > 1:
        return f._replace(reps=max(1, n))
    return f._replace(reps=max(2, n))


def affuter(f, part, trail=False):
    """Dose d'affûtage (01, règle 9) : même fraction, sinon 2 fractions de la moitié."""
    if f.continu or f.series > 1:
        return reduire(f, part)
    cible = part * temps(f)
    n = int((cible + 1e-9) // f.frac)
    if n >= 2:
        return f._replace(reps=n)
    moitie = cible / 2
    moitie = moitie // 60 * 60 if moitie >= 60 else moitie // 5 * 5     # à la minute (QS40)
    return Format(2, int(max(moitie, 180 if trail else 0)))


def recuperation(q, f):
    """(texte, ratio) de la récupération (01, règle 9)."""
    def r15(s, mini=0):
        return max(mini, int(math.floor(s / 15 + 0.5)) * 15)
    if f.continu:
        return "", "aucune, bloc continu"
    if q == COTE:
        return f"{fmt_s(r15(4 * f.frac, 120))}, redescente marchée ou trottinée", "4 × la fraction"
    if q == VMA and f.series > 1:
        return "30 s trottinées, 3 min trottinées entre les séries", "1:1"
    if q in (VMA, SPE_5):
        return f"{fmt_s(r15(f.frac))} trottinées", "1:1"
    if q in (SEUIL_HAUT, SPE_10):
        return f"{fmt_s(r15(f.frac / 4, 60))} trottinées", "4:1"
    if q in (SEUIL, SPE_SEMI, SPE_MARATHON):
        return f"{fmt_s(r15(f.frac / 5, 60))} trottinées", "5:1"
    if q == VITESSE:
        return f"{fmt_s(7 * f.frac)}, marche ou trot", "1:7"
    return (f"redescente trottinée ou marchée, au moins {fmt_s(r15(f.frac / 2 + 7))}",
            "au moins la moitié de la fraction")


def depart_trail(niveau, fraction, ultra):
    """Dose de départ de l'effort spécifique en trail : (format, haut, note)."""
    bas, haut = TRAIL_ULTRA if ultra else TRAIL[NIVEAUX.index(niveau)]
    if fraction is None:
        return Format(1, bas * 60, 1, True), haut * 60, "séance continue"
    note = f"⌊{bas} / {fraction}⌋, au moins 2"
    if 2 * fraction > haut:             # QS37
        note = f"2 × {fraction} min dépasse le haut de {haut} min : 2 fractions de la moitié"
        fraction = haut // 2
    return Format(max(2, bas // fraction), fraction * 60), haut * 60, note


def depart(q, niveau, fraction=None, ultra=False):
    """(format de départ, haut en s, échelle ou None, note)."""
    if q == SPE_TRAIL:
        f, haut, note = depart_trail(niveau, fraction, ultra)
        return f, haut, None, note
    if q == SPE_MARATHON:
        return Format(2, 15 * MIN), 50 * MIN, None, "débutant, séance courte"
    echelle, niveaux = TABLEAU[q]
    if niveaux[NIVEAUX.index(niveau)] is None:
        raise DonneeManquante(f"{q} : réservée à un confirmé qui la demande (01, règles 8 et 9).")
    f, haut = niveaux[NIVEAUX.index(niveau)]
    return f, haut, echelle, "dose de départ"


def suivant(q, f, haut, echelle):
    if q == SPE_MARATHON:
        if temps(f) >= haut:
            return f, "haut atteint, dose gardée"
        return f._replace(frac=f.frac + 5 * MIN), "+5 min par fraction"
    return pas(f, echelle, haut) if echelle else pas_trail(f, haut)


def lire_depart(e):
    d = lire(e, "depart", "format de la semaine 2 du bloc précédent, même qualité", dict,
             defaut=None)
    if d is None:
        return None
    frac = lire(d, "fraction_min", "depart.fraction_min", (int, float))
    return Format(lire(d, "repetitions", "depart.repetitions", int), int(round(frac * 60)),
                  lire(d, "series", "depart.series", int, defaut=1))


def calculer_affutage(e, st, r, niveau, q, ref, semaines, palier_4):
    """Dose d'affûtage (01, règle 9) : (segment de la ligne, données).

    `ref` : dernière dose de charge, None si aucun bloc n'a eu de séance dure. `palier_4` faux :
    pas de référence, on part de la dose de départ de l'effort spécifique `q` (QS47).
    """
    trail = st["objectif"]["sport"] == "trail"
    en_sl = st.get("en_sl", False)
    course = st["objectif"]["date"]
    acces = ref is not None                 # à la carte : après des séances dures tolérées
    if not palier_4:
        if q == SPE_MARATHON and en_sl:
            longues = lire(e, "sorties_longues_min", "sorties longues du dernier bloc : l'affûtage "
                           "part de 20 % de la dernière", list)
            if not longues:
                raise DonneeManquante("Donnée manquante : sorties_longues_min (vide).")
            ref = Format(1, arrondi5(0.20 * longues[-1]) * 60, 1, True)
        else:
            ref = depart(q, niveau, st.get("fraction"), st.get("ligne") == ULTRA)[0]
        r.calculs.append(f"Référence de l'affûtage : aucun bloc au palier 4, dose de départ de "
                         f"{q}, {fmt_dose(ref)} (01, règle 9).")
    if en_sl and q in (SPE_MARATHON, SPE_TRAIL):
        ref = Format(1, temps(ref), 1, True)        # séance courte : EF puis bloc continu
    qa = st.get("carte_affutage") if niveau != "debutant" and acces else None
    fa = depart(qa, niveau)[0] if qa else None
    affutage = []
    j4 = course - timedelta(days=4)
    morceaux = []
    if st.get("ligne") == "5–10 km" and fa:
        g = affuter(fa, AFFUTAGE[2])
        derniere = [s for s in semaines if s["type"] == "charge"][-1]
        morceaux.append(f"A-2 (sem. {derniere['num']}) à la carte {qa} {fmt_format(g)}, "
                        "principale entière")
        r.calculs.append(
            f"A-2 = sem. {derniere['num']}, dernière semaine de charge : principale entière ; "
            f"à la carte {qa} {fmt_dose(g)}, 60 % de {fmt_s(temps(fa))}, à la place du palier "
            "précédent (04, règle 12).")
        affutage.append({"semaine": "A-2", "principale": None, "a_la_carte": fmt_format(g)})
    for s in [s for s in st["semaines"] if s["phase"] == "affûtage"]:
        a = int(s["type"][2:])
        tete = f"{s['type']} (sem. {s['num']}, lun. {fmt_date(s['lundi'])})"
        if a == 1 and j4 < s["lundi"]:
            r.calculs.append(f"{tete} : aucune séance dure, J-4 ({fmt_date(j4)}) tombe en A-2 "
                             "(01, règle 9).")
            morceaux.append("A-1 aucune séance dure (J-4 en A-2)")
            affutage.append({"semaine": "A-1", "principale": None, "a_la_carte": None})
            continue
        g = affuter(ref, AFFUTAGE[a], trail)
        c = affuter(fa, AFFUTAGE[a]) if fa and a > 1 else None
        r.calculs.append(
            f"{tete} : {q}, {fmt_dose(g)}, {100 * AFFUTAGE[a]:.0f} % de {fmt_s(temps(ref))}"
            + (" en séance courte" if en_sl else "")
            + (f", à J-4, le {fmt_date(j4)}, puis EF et lignes droites" if a == 1 else "")
            + (f" ; à la carte {qa} {fmt_dose(c)}, {100 * AFFUTAGE[a]:.0f} % de "
               f"{fmt_s(temps(fa))}" if c else "") + " (01, règle 9).")
        morceaux.append(f"{s['type']} " + ("principale J-4 " if a == 1 else "") + fmt_format(g)
                        + (f", à la carte {qa} {fmt_format(c)}" if c else ""))
        affutage.append({"semaine": s["type"], "principale": fmt_format(g),
                         "a_la_carte": fmt_format(c) if c else None})
    return (" · affûtage " + " · ".join(morceaux) if morceaux else ""), affutage


def commande(e):
    numero = lire(e, "bloc", "numéro du bloc à doser", int)
    niveau = lire_choix(e, "niveau", "debutant, intermediaire ou confirme", NIVEAUX)
    velo = lire(e, "objectif_a.sport", "route, trail ou velo") == "velo"
    st, r = decouper(e) if velo else calculer_paliers(e)
    decoupage_ligne = r.ligne
    r.commande, r.calculs, r.signaux, r.donnees = "doses", [], [], {}
    semaines = [s for s in st["semaines"] if s["bloc"] == numero]
    if not semaines and st["blocs"]:
        raise DonneeManquante(f"Bloc {numero} absent du découpage : {decoupage_ligne}")
    dernier = max(s["bloc"] or 0 for s in st["semaines"]) == numero or not st["blocs"]
    trail = st["objectif"]["sport"] == "trail"
    fraction, ultra = st.get("fraction"), st.get("ligne") == ULTRA
    en_sl = st.get("en_sl", False)
    choix = tuple(VELO) if velo else tuple(x for x in TABLEAU if not x.startswith(SPE)) + (SPE,)

    def spe():
        if trail:
            return SPE_TRAIL
        return {"semi": SPE_SEMI, "marathon": SPE_MARATHON}.get(
            st["ligne"], SPE_5 if st["objectif"]["distance_km"] <= 7.5 else SPE_10)

    # Qualités du bloc
    blocs = {b["bloc"]: b for b in st.get("blocs_paliers", [])}
    prevu = blocs.get(numero, {})
    voulue = lire_choix(e, "principale", "qualité principale choisie par l'athlète"
                        + (" (exigée à vélo)" if velo else ""), choix,
                        **({} if velo else {"defaut": None})) if (
        velo or e.get("principale") is not None) else None
    q = voulue or prevu.get("qualite")
    if q == SPE:
        q = spe()
    if q is None or not semaines:
        contenu = f"bloc {numero}, {prevu['principale']}" if semaines else "aucun bloc"
        r.calculs.append(f"{contenu[0].upper()}{contenu[1:]} : aucune séance dure à doser "
                         "(04, règles 11 et 13).")
        texte_aff, affutage = "", []
        if dernier and st.get("debutant_long"):
            r.calculs.append("Affûtage : aucune séance dure, seule la sortie longue baisse "
                             "(01, règle 9).")
        elif dernier and niveau == "debutant":
            r.calculs.append("Affûtage : aucune séance dure, le plan ne dépasse pas les premières "
                             "semaines sans séance dure du débutant (01, règle 3).")
        elif dernier:
            texte_aff, affutage = calculer_affutage(e, st, r, niveau, q or spe(), None, semaines,
                                                    False)
        r.ligne = (f"Calcul des doses (01, règle 9) : {contenu}, {NOMS_NIVEAUX[niveau]} · aucune "
                   f"séance dure à doser{texte_aff}.")
        r.entrees.insert(0, ("découpage refait : " if velo else "paliers refaits : ")
                         + decoupage_ligne)
        r.donnees = {"bloc": numero, "qualite": None, "semaines": [], "a_la_carte": None,
                     "affutage": affutage,
                     "affutage_qualites": [q or spe(), st.get("carte_affutage")]}
        return r
    pct_sl = q == SPE_MARATHON and en_sl

    # Départ : tableau, ou semaine 2 du bloc précédent de même qualité
    impose = lire_depart(e)
    avant, b = 0, numero - 1
    while voulue is None and not velo and blocs.get(b, {}).get("palier") == prevu["palier"]:
        avant, b = avant + 1, b - 1
    faits = st["blocs_faits"]
    if not avant and voulue is None and not velo and faits and numero == len(faits) + 1 \
            and faits[-1]["palier"] == prevu["palier"]:
        avant = 1
        if impose is None and not pct_sl:
            raise DonneeManquante("Donnée manquante : depart (format de la semaine 2 du dernier "
                                  "bloc fait, même qualité : repetitions, fraction_min) (01, "
                                  "règle 9).")
    if not pct_sl:
        f, haut, echelle, note = depart(q, niveau, fraction, ultra)
        origine = "dose de départ"
        if impose:
            f, origine = impose, "reprise de la semaine 2 du bloc précédent"
        elif avant:
            for n in range(numero - avant, numero):
                if sum(1 for s in st["semaines"] if s["bloc"] == n and s["type"] == "charge") > 1:
                    f = suivant(q, f, haut, echelle)[0]
            origine = f"reprise de la semaine 2 du bloc {numero - 1}"
        explication = origine + ("" if note == "dose de départ" or impose or avant
                                 else f", {note}")
    else:
        part, origine = (30, "reprise de la semaine 2 du bloc précédent") if avant else (
            20, "20 % de la sortie longue")
        explication = "reprise de la semaine 2" if avant else "départ"
        charges = sum(s["type"] == "charge" for s in semaines)
        longues = lire(e, "sorties_longues_min", f"sorties longues des {charges} semaines de "
                       "charge du bloc, ligne et tableau du Plan", list)
        if len(longues) != charges:
            raise DonneeManquante(f"Donnée invalide : sorties_longues_min, {charges} valeurs "
                                  f"attendues, {len(longues)} reçues.")
        f = Format(1, arrondi5(longues[0] * part / 100) * 60, 1, True)

    # Semaines du bloc
    non_tenues = set(lire(e, "non_tenues", "rangs des semaines de charge non tenues", list,
                          defaut=[]))
    retour = lire_date(e, "retour_intensite", "retour de l'intensité, ligne de la reprise",
                       defaut=None)
    # Bloc 1 après une course A : seule la vraie première séance dure compte, pas la date du tableau,
    # que le bloc 1 théorique soit passé (Q278) ou non (Q292)
    apres_a = numero == 1 and not faits and (st["realise"] or (
        e.get("debut_bloc1") and not (retour and retour >= semaines[0]["lundi"])))
    if apres_a:
        reelle = lire(e, "premiere_seance_dure", "bloc 1 après une course A : date de la première "
                      "séance dure depuis la course, faite ou encore prévue avant la semaine 1, "
                      "sinon \"aucune\"", str)
        retour = semaines[0]["lundi"] if reelle == "aucune" else lire_date(
            e, "premiere_seance_dure", "ou \"aucune\"")
        if reelle != "aucune" and retour >= semaines[0]["lundi"]:
            raise DonneeManquante("Donnée invalide : premiere_seance_dure tombe avant la semaine 1, "
                                  "sinon \"aucune\" (06, règle 1).")
    rang, formats, segments = 0, [], []
    dose, premiere = None, True
    for s in semaines:
        tete = f"Sem. {s['num']} (lun. {fmt_date(s['lundi'])}, {s['type']})"
        rang += s["type"] == "charge"
        if retour and lundi(retour) == s["lundi"] and (s["type"] == "charge" or apres_a):
            r.calculs.append(f"{tete} : 3 × 4 min au Seuil, retour de l'intensité, seule "
                             "séance dure (06, règle 1).")
            segments.append((f"sem. {rang}" if s["type"] == "charge" else "allégée")
                            + " 3 × 4 min au Seuil (retour de l'intensité)")
            formats.append({"semaine": s["num"], "lundi": s["lundi"].isoformat(),
                            "type": "retour", "format": "3 × 4 min", "minutes": 12})
            continue
        if s["type"] == "charge":
            if not premiere:
                if rang - 1 in non_tenues:
                    explication = f"dose reconduite, séance de la semaine {rang - 1} non tenue"
                elif pct_sl:
                    explication = "+10 points" if part < 40 else "40 %, haut atteint"
                    part = min(40, part + 10)
                else:
                    f, explication = suivant(q, f, haut, echelle)
            premiere = False
            if pct_sl:
                f = Format(1, arrondi5(longues[rang - 1] * part / 100) * 60, 1, True)
                explication += f", {part} % de {fmt_duree(longues[rang - 1])}"
            hausse = "" if dose is None or temps(dose) == temps(f) else (
                f", {100 * (temps(f) / temps(dose) - 1):+.0f} %".replace("-", "−"))
            dose = f
            segments.append(f"sem. {rang} {fmt_dose(f)}")
        else:
            entiere = dose or f         # aucune dose de charge avant elle : celle du départ (Q284)
            courte = entiere.reps == 2 and entiere.series == 1 and not entiere.continu     # QS46
            f_all = affuter(entiere, 0.60, trail) if courte else reduire(entiere, 0.60)
            explication, hausse = (f"60 % de {fmt_s(temps(entiere))}"
                                   + (", " if dose else " (dose de départ), ")
                                   + ("2 fractions plus courtes" if courte else "même fraction")), ""
            segments.append(f"allégée {fmt_dose(f_all)}")
        g = dose if s["type"] == "charge" else f_all
        recup, _ = recuperation(q, g)
        r.calculs.append(f"{tete} : {q}, {fmt_dose(g)}"
                         + (" en fin de sortie longue" if en_sl and q in (SPE_MARATHON, SPE_TRAIL)
                            else "")
                         + (f", récupération {recup}" if recup else "")
                         + f" ({explication}{hausse}) (01, règle 9).")
        formats.append({"semaine": s["num"], "lundi": s["lundi"].isoformat(), "type": s["type"],
                        "format": fmt_format(g), "repetitions": g.reps,
                        "series": g.series, "fraction_s": g.frac, "minutes": temps(g) / 60})
    if any(n >= rang or n < 1 for n in non_tenues):
        r.signaux.append("non_tenues : la dernière semaine de charge du bloc ne change que le bloc "
                         "suivant (champ `depart`) (01, règle 9).")
    dose = dose or f                    # seule semaine de charge = retour de l'intensité
    ratio = recuperation(q, dose)[1]
    if velo:
        r.calculs.append(f"Cible à vélo : {VELO[q]} (01, règle 9).")

    # À la carte (01, règle 8)
    carte, texte_carte = None, ""
    if niveau != "debutant":
        voulue_c = lire_choix(e, "a_la_carte", "qualité de l'à la carte", choix, defaut=None) \
            if e.get("a_la_carte") is not None else None
        prevue_c = (prevu.get("a_la_carte") or "").split(",")[0]
        qc = voulue_c or (prevue_c if prevue_c in TABLEAU else None)
        if qc == VITESSE:
            raise DonneeManquante("Endurance de vitesse : jamais en à la carte (01, règle 8).")
        if qc == SPE:
            qc = spe()
        if qc and qc == q:
            raise DonneeManquante("L'à la carte travaille une autre qualité que la principale "
                                  "(01, règle 8).")
        if qc:
            fs = depart(qc, niveau, fraction, ultra)[0]
            fm = reduire(fs, 2 / 3)
            carte = {"qualite": qc, "soutenue": fmt_format(fs), "moyenne": fmt_format(fm)}
            texte_carte = (f" · à la carte {qc} : Soutenue {fmt_format(fs)}, Moyenne "
                           f"{fmt_format(fm)}")
            r.calculs.append(
                f"À la carte {qc} : Soutenue {fmt_dose(fs)}, dose de départ ; Moyenne "
                f"{fmt_dose(fm)}, deux tiers ; récupération {recuperation(qc, fs)[0]} "
                "(01, règle 8).")
        elif prevue_c:
            texte_carte = f" · à la carte : {prevue_c}"
            r.calculs.append(f"À la carte : {prevue_c}, la sortie longue contient déjà l'effort "
                             "spécifique (01, règle 8).")

    if carte and retour and any(
            0 <= (s["lundi"] - lundi(retour)).days <= 7 for s in semaines):
        r.calculs.append("À la carte : Aucune ou Légère la semaine du retour de l'intensité et la "
                         "suivante (06, règle 1).")
        texte_carte += " (Aucune ou Légère la semaine du retour de l'intensité et la suivante)"

    # Affûtage (01, règle 9)
    texte_aff, affutage = "", []
    if dernier:
        palier_4 = velo or voulue is not None or prevu.get("palier") == 4
        texte_aff, affutage = calculer_affutage(e, st, r, niveau, q if palier_4 else spe(), dose,
                                                semaines, palier_4)

    r.ligne = (f"Calcul des doses (01, règle 9) : bloc {numero}, principale "
               f"{prevu.get('principale') if voulue is None and prevu else q}, "
               f"{NOMS_NIVEAUX[niveau]}, {origine} · " + " · ".join(segments)
               + f" · récupération {ratio}{texte_carte}{texte_aff}.")
    r.entrees.insert(0, ("découpage refait : " if velo else "paliers refaits : ") + decoupage_ligne)
    r.entrees += [f"bloc {numero}", "semaines non tenues : "
                  + (", ".join(map(str, sorted(non_tenues))) or "aucune")]
    if voulue:
        r.entrees.append(f"qualité principale choisie : {q}")
    r.donnees = {"bloc": numero, "qualite": q, "semaines": formats, "a_la_carte": carte,
                 "affutage": affutage, "affutage_qualites": [
                     q if velo or voulue is not None or prevu.get("palier") == 4 else spe(),
                     st.get("carte_affutage")]}
    return r
