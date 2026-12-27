"""Garde-fous de volume sur des semaines construites (03, règles 1, 2, 6, 8 et 10).

Sous-commande `garde-fous`. Les semaines contrôlées s'enchaînent : chacune entre dans
l'historique de la suivante. `grille` reprend ces contrôles (lignes G1 à G3) par `controles`.
"""

import math
from datetime import timedelta

from commun import (NIVEAUX, NOMS_NIVEAUX, DonneeManquante, Resultat, allure_ef, fmt_date,
                    fmt_duree, lire, lire_choix, lire_date, lundi)

# « course » : semaine d'une course A, comptée comme une semaine d'affûtage (03, règle 2).
SAUTEES = ("allegee", "affutage", "recuperation", "course")
TYPES = ("pleine", "reprise", "imprevu") + SAUTEES
REPERES = {"debutant": 10, "intermediaire": 15, "confirme": 20}


def nb(x, unite):
    if unite == "km":
        return f"{x:.1f}".rstrip("0").rstrip(".").replace(".", ",") + " km"
    return fmt_duree(x)


def pct(neuf, ref):
    return 100 * (neuf / ref - 1)


def fmt_pct(p):
    return f"{p:+.0f} %".replace("-", "−")


def lire_seance(a, nom, ef, prevue=False):
    if prevue:
        lire(a, "dure", f"{nom}.dure, true ou false : séance dure ou non", bool)
    s = {"date": lire_date(a, "date", f"{nom}.date"),
         "min": float(lire(a, "duree_min", f"{nom}.duree_min", (int, float))),
         "km": lire(a, "distance_km", f"{nom}.distance_km", (int, float), defaut=None),
         "couru": lire(a, "temps_couru_min", f"{nom}.temps_couru_min", (int, float), defaut=None),
         "d_plus": lire(a, "d_plus_m", f"{nom}.d_plus_m", (int, float), defaut=None),
         "dure": a.get("dure"), "course": a.get("course"),
         "premiere_descente": a.get("premiere_descente")}
    if s["km"] is None and ef:
        s["km"] = s["min"] * 60 / ef
    return s


def commande(e):
    r = Resultat("garde-fous")
    niveau = lire_choix(e, "niveau", "debutant, intermediaire ou confirme", NIVEAUX)
    terrain = lire_choix(e, "terrain", "route ou trail, selon l'objectif", ("route", "trail"))
    semaines = lire(e, "semaines", "semaines à contrôler : lundi, type, seances", list)
    acts = lire(e, "activites", "séances de course faites, 6 semaines : date, duree_min, "
                "distance_km, dure", list)
    if not semaines:
        raise DonneeManquante("Donnée manquante : semaines (au moins une semaine à contrôler).")
    premier = min(lire_date(s, "lundi", "semaines.lundi") for s in semaines)
    ef, source_ef = allure_ef(e, premier)
    types = {}
    for jour, t in lire(e, "types_semaines", "type des semaines passées non pleines", dict,
                        defaut={}).items():
        if t not in TYPES:
            raise DonneeManquante(f"Valeur invalide : types_semaines {jour} = {t!r} ; attendu : "
                                  + ", ".join(TYPES) + ".")
        types[lundi(lire_date({"j": jour}, "j", "types_semaines"))] = t

    # Séances dures des autres sports : même budget (01, règle 6)
    dures_autres = [lundi(lire_date({"d": d}, "d", "dures_autres")) for d in
                    lire(e, "dures_autres", "dates des séances dures à vélo", list, defaut=[])]

    histo = [lire_seance(a, f"activites[{n}]", ef) for n, a in enumerate(acts)]
    prevues = []
    for n, s in enumerate(semaines):
        lun = lire_date(s, "lundi", f"semaines[{n}].lundi")
        if lun.weekday():
            raise DonneeManquante(f"Date invalide : semaines[{n}].lundi n'est pas un lundi.")
        types[lun] = lire_choix(s, "type", f"semaines[{n}].type", TYPES, defaut="pleine")
        seances = [lire_seance(a, f"semaines[{n}].seances[{m}]", ef, True) for m, a in enumerate(
            lire(s, "seances", f"semaines[{n}].seances", list))]
        if not seances or any(lundi(x["date"]) != lun for x in seances):
            raise DonneeManquante(f"Donnée invalide : semaines[{n}].seances, une séance manque ou "
                                  "tombe hors de la semaine.")
        prevues.append((lun, sorted(seances, key=lambda x: x["date"])))
    prevues.sort(key=lambda x: x[0])
    toutes = histo + [x for _, ss in prevues for x in ss]
    km_ok = all(x["km"] is not None for x in toutes)
    unite_sl = "km" if terrain == "route" and km_ok else "min"
    if niveau == "debutant" and all(x["couru"] is not None for x in toutes):
        cle_vol, unite_vol, nom_vol = "couru", "min", "temps couru"
    elif km_ok and terrain == "route":      # trail : en durée (03, règle 2 ; Q220)
        cle_vol, unite_vol, nom_vol = "km", "km", "volume"
    else:
        cle_vol, unite_vol, nom_vol = "min", "min", "volume" if terrain == "trail" else "volume en durée"
    r.calculs.append(
        "Unités : 1,10 × " + ("en distance" if unite_sl == "km" else "en durée")
        + (" (trail)" if terrain == "trail" else "" if unite_sl == "km" else
           ", faute de distance") + f" ; {nom_vol} en {unite_vol}"
        + (f" ; durées converties à l'allure EF ({source_ef})" if ef else "")
        + " (03, règles 1, 2 et 10).")

    def semaine(lun):
        return [x for x in histo if lundi(x["date"]) == lun]

    def reference(lun):
        """Remonte aux semaines pleines, d'imprévu ou de reprise (03, règle 2)."""
        limite = min((x["date"] for x in histo), default=lun)
        while types.get(lun) in SAUTEES and lun > limite:
            lun -= timedelta(days=7)
        return lun, semaine(lun)

    donnees, depassements = [], 0
    for lun, seances in prevues:
        tete = f"Sem. du {fmt_date(lun)}"
        d = {"lundi": lun.isoformat(), "depassements": [], "controles": []}

        def alerte(texte, ligne, statut="❌"):
            d["controles"].append({"id": ligne, "statut": statut, "texte": texte})
            r.signaux.append(f"{tete} : {texte}")
            d["depassements"].append(texte)

        # 03, règles 1 et 10 : chaque séance face à la plus longue des 30 derniers jours
        lignes = []
        for s in seances:
            passe = [x for x in histo if s["date"] - timedelta(days=30) <= x["date"] < s["date"]]
            v = s[unite_sl]
            nom = f"{fmt_date(s['date'])} {nb(v, unite_sl)}"
            if niveau == "debutant" and s["min"] <= 30:
                lignes.append((v, f"{nom}, séance de 30 min au plus : pas de plafond ✅"))
            elif not passe:
                lignes.append((v, f"{nom}, non comparé"))
                alerte(f"{nom} : aucune sortie dans les 30 jours d'avant, 1,10 × non comparé "
                       "(reprise après arrêt : 03, règle 8).", "G1", "❔")
            else:
                m = max(passe, key=lambda x: x[unite_sl])
                ref = m[unite_sl]
                cap = 1.10 * ref
                ok = v <= cap + 1e-9
                montre = math.floor(cap * (10 if unite_sl == "km" else 1) + 1e-9)
                montre = montre / 10 if unite_sl == "km" else montre
                if v > d.get("plus_longue", {"v": -1})["v"]:
                    d["plus_longue"] = {"v": v, "texte": f"{nb(v, unite_sl)} {'≤' if ok else '>'} "
                                                         f"{nb(montre, unite_sl)}"}
                comp = (f"{nom} {'≤' if ok else '>'} 1,10 × {nb(ref, unite_sl)} (sortie du "
                        f"{fmt_date(m['date'])}) = {nb(montre, unite_sl)} {'✅' if ok else '❌'}")
                lignes.append((v, comp))
                if not ok:
                    ratio = v / ref
                    alerte(comp + (" ; plus du double" if ratio > 2 else
                                   " ; alerte forte, au-delà de 1,30 ×" if ratio > 1.3 else "")
                           + (f" : course {s['course']}, pic de course à dire et à faire choisir "
                              "(03, règle 1)." if s["course"] in ("B", "C") else
                              f" : ramener à {nb(montre, unite_sl)} (03, règle 1)."),
                           "G1", "⚠️" if s["course"] in ("B", "C") else "❌")
            histo.append(s)
        r.calculs.append(f"{tete}, {len(seances)} séance(s), la plus longue : "
                         f"{max(lignes, key=lambda x: x[0])[1]} (03, règle 1).")

        vol = sum(x[cle_vol] for x in seances)
        sl = max(x["min"] for x in seances)
        d["volume"] = vol
        # 03, règle 2 : cumul sur 2 semaines
        lr, ss = reference(lun - timedelta(days=14))
        t = types.get(lr, "pleine")
        if types[lun] == "reprise":
            r.calculs.append(f"{tete}, cumul sur 2 semaines : fixé par le tableau de la reprise "
                             "(06, règle 1).")
        elif not ss or t in SAUTEES:
            alerte("cumul sur 2 semaines non comparé, aucune séance dans la semaine de "
                   f"référence du {fmt_date(lr)} (03, règle 2).", "G2", "❔")
        elif t == "imprevu":
            alerte(f"la semaine du {fmt_date(lr)} a été réduite par un imprévu : volume de reprise "
                   "selon la durée de l'arrêt (03, règle 8), pas 1,30 ×.", "G2", "❔")
        else:
            ref = sum(x[cle_vol] for x in ss)
            ok = vol <= 1.30 * ref + 1e-9
            d["cumul_pct"] = pct(vol, ref)
            comp = (f"cumul sur 2 semaines : {nb(ref, unite_vol)} (sem. du {fmt_date(lr)}"
                    + (", dernière semaine pleine d'avant" if lr != lun - timedelta(days=14)
                       else "")
                    + f") → {nb(vol, unite_vol)} = {fmt_pct(pct(vol, ref))} {'✅' if ok else '❌'}")
            r.calculs.append(f"{tete}, {comp} (03, règle 2).")
            if not ok:
                alerte(f"{comp} : plafond {nb(math.floor(1.30 * ref + 1e-9), unite_vol)} "
                       "(03, règle 2).", "G2")

        # 03, règles 2 et 6 : hausse face à la dernière semaine pleine (QS29)
        lr, ss = reference(lun - timedelta(days=7))
        if not ss or types.get(lr) in SAUTEES:
            alerte("hausses non comparées, aucune séance dans la semaine de référence du "
                   f"{fmt_date(lr)} (03, règle 6).", "G3", "❔")
        else:
            ref = sum(x[cle_vol] for x in ss)
            p = pct(vol, ref)
            sl_ref = max(x["min"] for x in ss)
            p_sl = pct(sl, sl_ref)
            n_dur = sum(bool(x["dure"]) for x in seances) + dures_autres.count(lun)
            n_ref = sum(bool(x["dure"]) for x in ss) + dures_autres.count(lr)
            fortes = []
            if p > 10 + 1e-9:
                fortes.append(f"{nom_vol} {fmt_pct(p)}")
            # En reprise, la sortie longue est fixée et bornée par le tableau (06, règle 1 ; QS32)
            # Débutant : +5 min par semaine jusqu'à 30 min de séance (03, règles 6 et 10 ; Q258)
            petite = niveau == "debutant" and sl <= 30 and sl - sl_ref <= 5
            if types[lun] != "reprise" and not petite and (p_sl > 10 + 1e-9 or sl - sl_ref > 15):
                fortes.append(f"sortie longue {fmt_pct(p_sl)} (+{sl - sl_ref:.0f} min)")
            d_plus = None
            if terrain == "trail" and all(x["d_plus"] is not None for x in seances + ss):
                a, b = sum(x["d_plus"] for x in ss), sum(x["d_plus"] for x in seances)
                if a:
                    d_plus = a, b
                    if pct(b, a) > 15 + 1e-9:           # QS48
                        fortes.append(f"D+ {fmt_pct(pct(b, a))}")
            if any(x["dure"] is None for x in ss):
                if n_dur:
                    alerte("séances dures non comparées : `dure` manque sur les séances de la "
                           f"semaine du {fmt_date(lr)} (03, règle 6).", "G3", "❔")
            elif n_dur > n_ref:
                fortes.append(f"séances dures {n_ref} → {n_dur}")
            if any(x["premiere_descente"] for x in seances):
                fortes.append("première descente en EF")            # 05, règle 10
            d["hausses_fortes"] = fortes
            if types[lun] == "reprise" and n_dur > 1:
                alerte(f"{n_dur} séances dures pendant la reprise : une seule (06, règle 1).", "G4")
            r.calculs.append(
                f"{tete}, face à la semaine du {fmt_date(lr)} : {nom_vol} {nb(ref, unite_vol)} → "
                f"{nb(vol, unite_vol)} ({fmt_pct(p)}, repère {REPERES[niveau]} %) ; plus longue "
                f"sortie {fmt_duree(sl_ref)} → {fmt_duree(sl)} ({fmt_pct(p_sl)}) ; séances dures "
                f"{n_ref} → {n_dur} (03, règles 2 et 6).")
            if types[lun] == "reprise" and not n_dur:
                r.calculs.append(f"{tete}, hausses fortes : non comptées avant le retour de "
                                 "l'intensité (03, règle 6).")
                d["hausses_fortes"] = []
            else:
                ok = len(fortes) <= 1
                r.calculs.append(f"{tete}, hausses fortes : {len(fortes)}"
                                 + (f" ({' ; '.join(fortes)})" if fortes else "")
                                 + f", une au plus {'✅' if ok else '❌'} (03, règle 6).")
                if not ok:
                    alerte(f"{len(fortes)} hausses fortes ({' ; '.join(fortes)}) : en garder une "
                           "(03, règle 6).", "G3")
                if p > REPERES[niveau]:
                    r.signaux.append(f"{tete} : {nom_vol} {fmt_pct(p)}, au-dessus du repère de "
                                     f"{REPERES[niveau]} % ; indicateur à dire, non bloquant "
                                     "(03, règle 2).")
            if d_plus is not None:
                a, b = d_plus
                r.calculs.append(f"{tete}, D+ : {a:g} → {b:g} m ({fmt_pct(pct(b, a))}, repère "
                                 "provisoire 10–15 %) (03, règle 6).")
            elif terrain == "trail":
                r.signaux.append(f"{tete} : D+ non comparé, `d_plus_m` manque ou la semaine de "
                                 "référence n'en a pas (03, règle 6).")
                if any(x["d_plus"] is None for x in seances + ss):
                    d["controles"].append({"id": "G3", "statut": "❔", "texte":
                                           "D+ non comparé, `d_plus_m` manque (03, règle 6)."})
        depassements += len(d["depassements"])
        donnees.append(d)

    r.ligne = "Aucune : ces contrôles se montrent dans le message, sans ligne au carnet."
    r.entrees = [f"niveau {NOMS_NIVEAUX[niveau]}, {terrain}",
                 f"{len(acts)} séance(s) faite(s), {len(prevues)} semaine(s) contrôlée(s)",
                 "semaines non pleines : " + (", ".join(
                     f"{fmt_date(j)} {t}" for j, t in sorted(types.items()) if t != "pleine")
                     or "aucune")]
    r.donnees = {"semaines": donnees, "respectes": depassements == 0}
    return r
