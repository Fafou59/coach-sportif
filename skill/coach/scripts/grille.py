"""Grille d'autocontrôle du coach avant de présenter un plan (décisions Q245–Q256).

Sous-commande `grille`. Douze lignes stables, G1 à G12 : G1 à G3 reprennent `garde-fous`, G7 à G9
refont `volume`, `doses` ou `reprise` depuis leurs propres entrées, G11 et G12 sont des constats du
coach. Un plan avec un ❌ n'a ni message ni ligne au carnet.
"""

import re
from datetime import timedelta

import doses
import garde_fous
import reprise
import volume
from commun import (NIVEAUX, NOMS_NIVEAUX, DonneeManquante, Resultat, fmt_date, fmt_duree, lire,
                    lire_choix, lire_date, lundi)
from paliers import SEUIL
from reprise import JOURS

OK, KO, ALERTE, INCONNU, SANS_OBJET = "✅", "❌", "⚠️", "❔", "sans objet"
GRAVITE = (KO, ALERTE, INCONNU, OK, SANS_OBJET)         # du plus grave au moins grave
NOMS = {"G1": "sortie la plus longue", "G2": "cumul sur 2 semaines", "G3": "hausses fortes",
        "G4": "nombre de séances dures", "G5": "écarts entre séances dures", "G6": "renfo et descentes",
        "G7": "sorties longues", "G8": "volume", "G9": "qualités et doses",
        "G10": "jours, durées et absences", "G11": "allures", "G12": "imprévus et douleurs"}
GROUPES = (("Charge", ("G1", "G2", "G3")), ("Séances dures et renfo", ("G4", "G5", "G6")),
           ("Conforme aux calculs", ("G7", "G8", "G9")), ("Ta situation", ("G10", "G11", "G12")))
ROLES = ("principale", "a_la_carte", "sortie_longue", "ef", "course")
RENFOS = ("lourd", "pliometrie", "apprentissage", "activation", "haut")
TOLERANCE = 5                                           # min (Q245, G8)
GENRES = {"charge": "pleine", "allégée": "allegee"}
# Codes internes, jamais montrés dans le Message (QS55)
REGLES = r"0\d, règles? \d+(?:(?:, | et )\d+)*"
RENVOI = rf"{REGLES}(?: ; (?:{REGLES}|QS?\d+))*"
CHAMPS = {"acces_a_la_carte": "accès non noté", "dure": "le type de séance",
          "qualite": "la qualité", "derive_recuperation": "la dérive de récupération",
          "lundi_suivant_dur": "la séance du lundi suivant",
          "apres_seance": "l'ordre dans la journée", "seances_dures": "la durée des séances dures",
          "allure_ef_s_km": "l'allure EF", "temps_couru_min": "le temps couru",
          "contraintes": "la liste de tes contraintes", "d_plus_m": "le D+"}


def court(j):
    return j.strftime("%d/%m")


def normal(texte):
    """« 3 x 8 min » et « 3 × 8 min » sont le même format."""
    return "".join(str(texte).lower().replace("x", "×").split())


def pour_athlete(texte, semaines):
    """Sans renvoi à une règle, nom de champ ni code de semaine de reprise (QS55)."""
    texte = re.sub(rf"\s*\({RENVOI}\)", "", texte)
    texte = re.sub(rf"\s*[:;,]\s*{RENVOI}", "", texte)
    texte = re.sub(r"`(\w+)`", lambda m: CHAMPS.get(m.group(1), m.group(1)), texte)
    return re.sub(r"\bR\d\b", lambda m: semaines.get(m.group(), "reprise"), texte)


class Grille:
    def __init__(self):
        self.constats = {g: [] for g in NOMS}           # [(statut, texte)]
        self.resume = {}

    def note(self, g, statut, texte):
        self.constats[g].append((statut, texte.rstrip(".")))

    def statut(self, g):
        return min((s for s, _ in self.constats[g]), key=GRAVITE.index, default=OK)

    def texte(self, g):
        """Ce qui ne va pas, sinon le résumé de la ligne."""
        s = self.statut(g)
        ecarts = [t for st, t in self.constats[g] if st not in (OK, SANS_OBJET)]
        if s in (OK, SANS_OBJET):
            return " · ".join([t for _, t in self.constats[g]] or [self.resume.get(g, NOMS[g])])
        return " ; ".join(ecarts)


def preparer(e):
    """Semaines construites, séances lues une fois, types des semaines tirés du plan."""
    semaines = lire(e, "semaines", "semaines construites : lundi, type, seances", list)
    if not semaines:
        raise DonneeManquante("Donnée manquante : semaines (au moins une semaine construite).")
    sortie = []
    for n, s in enumerate(semaines):
        lun = lire_date(s, "lundi", f"semaines[{n}].lundi")
        seances = []
        for m, a in enumerate(lire(s, "seances", f"semaines[{n}].seances", list)):
            nom = f"semaines[{n}].seances[{m}]"
            x = {**a, "jour": lire_date(a, "date", f"{nom}.date"),
                 "role": lire_choix(a, "role", f"{nom}.role : " + ", ".join(ROLES), ROLES),
                 "min": float(lire(a, "duree_min", f"{nom}.duree_min", (int, float)))}
            lire(a, "dure", f"{nom}.dure, true ou false : séance dure ou non", bool)
            if a.get("course") and not (a["dure"] and x["role"] == "course"):
                raise DonneeManquante(f"Donnée invalide : {nom}, une course a le rôle `course` et "
                                      "compte comme séance dure (04, règle 5).")
            if x["role"] == "course" and a.get("course") not in ("A", "B", "C"):
                raise DonneeManquante(f"Donnée manquante : {nom}.course, priorité A, B ou C.")
            if x["role"] == "principale" and a["dure"] and not a.get("format"):
                raise DonneeManquante(f"Donnée manquante : {nom}.qualite et format, ligne "
                                      "« Calcul des doses » (01, règle 9).")
            seances.append(x)
        sortie.append({"lundi": lun, "type": s.get("type"), "brut": s,
                       "seances": sorted(seances, key=lambda x: x["jour"])})
    return sorted(sortie, key=lambda s: s["lundi"])


def completer(e, jour, semaines, exige):
    """Séances faites, plus celles prévues d'ici dimanche : une semaine entamée n'est pas une
    semaine de référence (03, règle 2 ; QS54)."""
    faites = lire(e, "activites", "séances de course faites depuis 6 semaines", list)
    suivante = semaines[0]["lundi"] == lundi(jour) + timedelta(days=7)
    if "semaine_en_cours" not in e and not (exige and suivante and jour.weekday() < 6):
        return faites
    prevues = lire(e, "semaine_en_cours", "séances de course encore prévues d'ici dimanche, "
                   "aujourd'hui compris : mêmes champs qu'`activites`, `dure` exigé ; [] si aucune",
                   list)
    if prevues and semaines[0]["lundi"] <= lundi(jour):
        raise DonneeManquante("Donnée invalide : semaine_en_cours, la semaine entamée est déjà dans "
                              "`semaines`.")
    deja = {a.get("date") for a in faites}
    for n, a in enumerate(prevues):
        j = lire_date(a, "date", f"semaine_en_cours[{n}].date")
        lire(a, "dure", f"semaine_en_cours[{n}].dure, true ou false : séance dure ou non", bool)
        if j < jour or lundi(j) != lundi(jour):
            raise DonneeManquante(f"Donnée invalide : semaine_en_cours[{n}].date, du "
                                  f"{fmt_date(jour)} à dimanche seulement.")
        if a["date"] in deja:
            raise DonneeManquante(f"Donnée invalide : semaine_en_cours[{n}], séance du "
                                  f"{fmt_date(j)} déjà dans `activites`.")
    return faites + prevues


def charge(e, g, semaines, nom):
    """G1 à G3 : `garde-fous` sur les mêmes semaines."""
    entree = {**e, "semaines": [{**s["brut"], "type": s["type"] or "pleine"} for s in semaines]}
    r = garde_fous.commande(entree)
    longues, cumuls, hausses = [], [], []
    for s, d in zip(semaines, r.donnees["semaines"]):
        for c in d["controles"]:
            g.note(c["id"], c["statut"], f"{nom(s['lundi'])} : {c['texte']}")
        if "plus_longue" in d:
            longues.append((d["plus_longue"]["v"], d["plus_longue"]["texte"]))
        if "cumul_pct" in d:
            cumuls.append(d["cumul_pct"])
        if d.get("hausses_fortes"):
            hausses.append(f"{' ; '.join(d['hausses_fortes'])}, {nom(s['lundi'])}")
    g.resume["G1"] = "sortie la plus longue " + max(longues)[1] if longues else (
        "séances de 30 min au plus")
    g.resume["G2"] = f"cumul au plus {garde_fous.fmt_pct(max(cumuls))}" if cumuls else (
        "cumul fixé par le tableau de reprise")
    g.resume["G3"] = "hausse forte : " + " · ".join(hausses) if hausses else "aucune hausse forte"


def seances_dures(e, g, semaines, niveau, nom, autres):
    """G4 : nombre par semaine (01, règles 3 et 8 ; 06, règle 1)."""
    retour = lire_date(e, "retour_intensite", "retour de l'intensité, ligne de la reprise",
                       defaut=None)
    nombres = []
    for s in semaines:
        dures = [x for x in s["seances"] if x["dure"]]
        n = len(dures) + sum(lundi(a["jour"]) == s["lundi"] for a in autres)
        nombres.append(n)
        carte = [x for x in dures if x["role"] == "a_la_carte"]
        t = nom(s["lundi"])
        if n > 3:
            g.note("G4", KO, f"{t} : {n} séances dures, 3 au plus (01, règle 3)")
        elif niveau == "debutant" and n > 1:
            g.note("G4", KO, f"{t} : {n} séances dures, 1 au plus pour un débutant (01, règle 3)")
        elif niveau == "intermediaire" and n > 2:
            g.note("G4", KO, f"{t} : {n} séances dures, 2 au plus (01, règle 3)")
        elif n == 3:
            g.note("G4", ALERTE, f"{t} : 3 séances dures, de façon ponctuelle seulement "
                                 "(01, règle 3)")
        if carte and niveau == "debutant":
            g.note("G4", KO, f"{t} : pas d'à la carte pour un débutant (01, règle 8)")
        elif carte:
            acces = e.get("acces_a_la_carte")
            if acces is None:
                g.note("G4", INCONNU, "accès à l'à la carte non vérifié : `acces_a_la_carte` "
                                      "(01, règle 8)")
            elif not acces:
                g.note("G4", KO, f"{t} : à la carte pas encore ouverte (01, règle 8)")
            if niveau == "intermediaire" and any(x["role"] == "sortie_longue" for x in dures):
                g.note("G4", KO, f"{t} : allure spécifique en sortie longue, à la carte Aucune ou "
                                 "Légère (01, règle 8)")
        if retour and 0 <= (s["lundi"] - lundi(retour)).days <= 7 and n > 1:
            g.note("G4", KO, f"{t} : {n} séances dures, une seule la semaine du retour de "
                             "l'intensité et la suivante (06, règle 1 ; 01, règle 8)")
    bas, haut = min(nombres), max(nombres)
    g.resume["G4"] = ("aucune séance dure" if not haut else
                      ("" if bas == haut else f"{bas} à ") + f"{haut} séance"
                      + ("s dures" if haut > 1 else " dure") + " par semaine")


def ecarts(e, g, semaines, niveau, faites, autres, renfos, course_a):
    """G5 : jours d'écart avant chaque séance dure (01, règle 4 ; 04.5 ; 05.10 ; 07.6)."""
    prevues = [x for s in semaines for x in s["seances"]]
    debut = semaines[0]["lundi"]
    recentes = [x for x in faites if timedelta(0) < debut - x["jour"] <= timedelta(days=3)]
    for x in recentes:
        if x.get("dure") is None and not x.get("course"):
            g.note("G5", INCONNU, f"séance du {court(x['jour'])} : `dure` manque, écart avec la "
                                  "semaine suivante non vérifié (01, règle 4)")
    toutes = sorted(recentes + prevues, key=lambda x: x["jour"])
    dures = sorted([x for x in toutes if x.get("dure") or x.get("course")]
                   + [a for a in autres if a["jour"] >= debut - timedelta(days=3)],
                   key=lambda x: x["jour"])
    for a, b in zip(dures, dures[1:]):
        jours = (b["jour"] - a["jour"]).days
        paire = f"{JOURS[a['jour'].weekday()]} {court(a['jour'])} → " \
                f"{JOURS[b['jour'].weekday()]} {court(b['jour'])}"
        if b["jour"] < debut:
            continue
        if a.get("descente_rapide") and jours < 3:
            g.note("G5", KO, f"{paire} : 72 h après une descente rapide (01, règle 4)")
        elif b.get("course") == "B" and jours < 3:
            g.note("G5", KO, f"{paire} : pas de séance dure dans les 72 h avant une course B "
                             "(04, règle 5)")
        elif jours < 2:
            derive = e.get("derive_recuperation")
            if jours == 1 and niveau == "confirme" and b.get("qualite") in (None, SEUIL) \
                    and derive is not True:
                if b.get("qualite") and derive is False:
                    g.note("G5", OK, f"{paire} : 24 h tolérées, 2e séance au Seuil sans dérive "
                                     "(01, règle 4)")
                else:
                    g.note("G5", INCONNU, f"{paire} : 24 h tolérées seulement au Seuil et sans "
                                          "dérive ; `qualite` ou `derive_recuperation` manque "
                                          "(01, règle 4)")
            else:
                g.note("G5", KO, f"{paire} : 48 h entre deux séances dures (01, règle 4)")
    for x in dures:
        if course_a and x["jour"] >= debut and x.get("course") != "A" \
                and 0 <= (course_a - x["jour"]).days < 4:
            g.note("G5", KO, f"séance dure du {court(x['jour'])} : la dernière avant la course A "
                             "est à J-4 (01, règle 9)")
    premiers = [(x["jour"], "la première descente", "05, règle 10") for x in toutes
                if x.get("premiere_descente")] + [
        (r["jour"], "la toute première séance de renfo", "07, règle 6") for r in renfos
        if r.get("premier")]
    for jour, quoi, regle in premiers:
        for x in dures:
            if x["jour"] >= debut and 0 <= (x["jour"] - jour).days < 2:
                g.note("G5", KO, f"séance dure du {court(x['jour'])} : 48 h après {quoi} du "
                                 f"{court(jour)} ({regle})")
    jours = sorted({x["jour"].weekday() for x in dures if x["jour"] >= debut})
    g.resume["G5"] = ("48 h tenues, " + " et ".join(JOURS[j] for j in jours) if len(jours) else
                      "aucun écart à tenir")
    return dures


def renfo(e, g, semaines, dures, renfos, course_a, trail):
    """G6 : 24 h avant une séance dure, puis arrêts avant la course A (07.6, 07.7 ; 05.10)."""
    lourds = [r for r in renfos if r["contenu"] in ("lourd", "pliometrie")]
    for r in lourds:
        quoi = "renfo lourd" if r["contenu"] == "lourd" else "pliométrie"
        if r["jour"] == semaines[-1]["lundi"] + timedelta(days=6):
            suivant = e.get("lundi_suivant_dur")
            if suivant is not False:
                g.note("G6", KO if suivant else INCONNU, f"{quoi} dimanche {court(r['jour'])} : "
                       + ("veille d'une séance dure" if suivant else "`lundi_suivant_dur` manque")
                       + " (07, règle 6)")
        for x in dures:
            jours = (x["jour"] - r["jour"]).days
            if jours == 1:
                g.note("G6", KO, f"{quoi} {JOURS[r['jour'].weekday()]} {court(r['jour'])}, veille "
                                 "d'une séance dure (07, règle 6)")
            elif jours == 0 and r.get("apres_seance") is None:
                g.note("G6", INCONNU, f"{quoi} du {court(r['jour'])}, même jour qu'une séance dure "
                                      ": `apres_seance` manque (07, règle 6)")
            elif jours == 0 and not r["apres_seance"]:
                g.note("G6", KO, f"{quoi} du {court(r['jour'])} avant la séance dure du même jour : "
                                 "le placer après (07, règle 6)")
    descentes = [x for s in semaines for x in s["seances"] if (x.get("descente_min") or 0) >= 20]
    if course_a:
        for r in renfos:
            jours = (course_a - r["jour"]).days
            if 0 <= jours < 4:
                g.note("G6", KO, f"renfo du {court(r['jour'])} à J-{jours} : rien après J-4 "
                                 "(07, règle 7)")
            elif 4 <= jours < 7 and r["contenu"] not in ("activation", "haut"):
                g.note("G6", KO, f"renfo du {court(r['jour'])} à J-{jours} : dernier lourd à J-7, "
                                 "ensuite activation légère (07, règle 7)")
        for x in descentes if trail else []:
            jours = (course_a - x["jour"]).days
            if 0 < jours < 10 and x["role"] != "course":
                g.note("G6", KO, f"descente de {x['descente_min']:g} min à J-{jours} : la dernière "
                                 "longue descente se place entre J-14 et J-10 (05, règle 10)")
    if not renfos and not descentes and not g.constats["G6"]:
        g.note("G6", SANS_OBJET, "aucun renfo")
    jours = sorted({r["jour"].weekday() for r in lourds})
    g.resume["G6"] = ("renfo lourd " + " et ".join(JOURS[j] for j in jours)
                      + ", jamais la veille" if jours else "aucun renfo lourd des jambes")


def attendus(e, g):
    """Ce que les calculs donnent, par lundi : type, sortie longue, volume, doses (Q249)."""
    att, sources = {}, []
    if e.get("reprise") is not None:
        r = reprise.commande(lire(e, "reprise", "les données passées à `reprise`", dict))
        sources.append(r.ligne)
        for s in r.donnees.get("semaines", []):
            if s["nom"].startswith("bloc"):
                continue
            dure = s["seance_dure"]
            att[lire_date(s, "lundi", "lundi")] = {
                "nom": s["nom"], "type": "reprise", "sl": s["sortie_longue_min"],
                "minutes": (s["sortie_longue_min"] or 0) + sum(
                    x["minutes"] for x in s["ef"] + s["footings"]),
                "affiche": None, "couru": None, "plafond": s["plafond"], "carte": None, "exige": False,
                "dose": (SEUIL, dure["format"].split(" au ")[0]) if dure else None}
    if e.get("plan") is None:
        return att, sources, None
    plan = lire(e, "plan", "les données passées à `volume` et à `doses`, avec `bloc`", dict)
    bloc = lire(plan, "bloc", "numéro du bloc présenté", int)
    d = doses.commande(plan)
    v = volume.commande(plan)
    sources += [v.ligne, d.ligne]
    par_num = {s["semaine"]: s for s in d.donnees["semaines"]}
    par_aff = {s["semaine"]: s for s in d.donnees["affutage"]}
    serie = [s for s in v.donnees["serie"] if s["bloc"] == bloc or (
        not s["bloc"] and par_aff)]
    charges = [s["semaine"] for s in serie if s["type"] == "charge"]
    carte, q = d.donnees["a_la_carte"], d.donnees["qualite"]
    q_aff, carte_aff = d.donnees["affutage_qualites"]
    ef_s = plan.get("allure_ef_s_km")
    for s in serie:
        num, f = s["semaine"], par_num.get(s["semaine"])
        detail = lire(plan, "seances_dures", "durée totale des séances dures par semaine", dict,
                      defaut={}).get(str(num))
        if s["ef"] is not None and detail is not None:
            minutes = (s["sortie_longue_min"] or 0) + sum(x["minutes"] for x in s["ef"]) + sum(
                m for role, m in detail.items() if role != "sortie_longue")
        elif v.donnees["unite"] == "min":
            minutes = s["volume"]
        else:
            minutes = s["volume"] * ef_s / 60 if ef_s else None
        a = par_aff.get(s["type"])
        qa = q_aff if a else q
        qc = carte["qualite"] if carte else None
        formats = {normal(carte[c]) for c in ("soutenue", "moyenne")} if carte else set()
        if not s["bloc"]:
            qc = carte_aff
            formats = {normal(a["a_la_carte"])} if a and a["a_la_carte"] else set()
        elif charges and num == charges[-1] and par_aff.get("A-2") \
                and par_aff["A-2"]["principale"] is None and par_aff["A-2"]["a_la_carte"]:
            qc = carte_aff                                          # 5–10 km (04, règle 12)
            formats = {normal(par_aff["A-2"]["a_la_carte"])}
        att[lire_date(s, "lundi", "lundi")] = {
            "nom": f"sem. {num}", "type": GENRES.get(s["type"], "affutage"),
            "sl": s["sortie_longue_min"], "minutes": minutes, "couru": s["couru_min"],
            "affiche": f"{s['volume']:g}".replace(".", ",") if v.donnees["unite"] == "km"
            else fmt_duree(s["volume"]), "km": v.donnees["unite"] == "km",
            "dose": (SEUIL if f["type"] == "retour" else qa, f["format"]) if f else
            (qa, a["principale"]) if a and a["principale"] else None,
            "carte": (qc, formats), "plafond": False,
            "exige": s["bloc"] == bloc}
    return att, sources, bloc


def conforme(g, semaines, att, nom):
    """G7 à G9 : les semaines construites face aux calculs."""
    longues, volumes, faites = [], [], []
    for s in semaines:
        a, t = att.get(s["lundi"]), nom(s["lundi"])
        if a is None:
            for x in ("G7", "G8", "G9"):
                g.note(x, INCONNU, f"{t} : hors du bloc et de la reprise donnés, non comparée")
            continue
        sl = [x["min"] for x in s["seances"] if x["role"] == "sortie_longue"]
        reelle = max(sl, default=None)
        if reelle != a["sl"] or len(sl) > 1:
            g.note("G7", KO, f"{t} : sortie longue "
                             f"{' + '.join(map(fmt_duree, sl)) or 'absente'}, calcul "
                             f"{fmt_duree(a['sl']) if a['sl'] else 'aucune'} (05, règle 1)")
        longues.append(fmt_duree(a["sl"]) if a["sl"] else "aucune")

        # Volume : la course A est comptée à part, une course B ou C est comprise (03, règle 11)
        total = sum(x["min"] for x in s["seances"] if x.get("course") != "A")
        if a["minutes"] is None:
            g.note("G8", INCONNU, f"{t} : `seances_dures` ou `allure_ef_s_km` manque au plan, "
                                  "volume non comparé")
        elif abs(total - a["minutes"]) > TOLERANCE and not (
                a["plafond"] and total < a["minutes"]):         # « ≤ » du tableau de reprise
            g.note("G8", KO, f"{t} : {fmt_duree(total)}, calcul {fmt_duree(a['minutes'])}"
                             + (f" ({a['affiche']} km)" if a.get("km") else "") + " (03, règle 11)")
        if a["couru"] is not None:
            couru = [x.get("temps_couru_min") for x in s["seances"] if x.get("course") != "A"]
            if any(c is None for c in couru):
                g.note("G8", INCONNU, f"{t} : `temps_couru_min` manque, temps couru non comparé")
            elif abs(sum(couru) - a["couru"]) > TOLERANCE:
                g.note("G8", KO, f"{t} : temps couru {fmt_duree(sum(couru))}, calcul "
                                 f"{fmt_duree(a['couru'])} (03, règle 11)")
        volumes.append(a["affiche"] or fmt_duree(a["minutes"]))

        # Qualités et doses : la principale peut être portée par la sortie longue (marathon, ultra)
        portees = [x for x in s["seances"] if x["dure"] and (
            x["role"] == "principale" or x["role"] == "sortie_longue")]
        course = any(x["role"] == "course" for x in s["seances"])
        if a["dose"]:
            q, f = a["dose"]
            if not portees and not course:
                g.note("G9", KO, f"{t} : séance principale absente, calcul {q} {f} (01, règle 9)")
            for x in portees:
                if normal(x.get("format")) != normal(f) or normal(x.get("qualite")) != normal(q):
                    g.note("G9", KO, f"{t} : {x.get('qualite') or 'qualité absente'} "
                                     f"{x.get('format') or ''}, calcul {q} {f} (01, règle 9)")
            faites.append((q, f))
        else:
            for x in portees:
                g.note("G9", KO, f"{t} : séance dure {x.get('qualite') or ''} "
                                 f"{x.get('format') or ''}, le calcul n'en prévoit aucune "
                                 "(01, règles 3 et 9)")
        for x in s["seances"]:
            if x["role"] != "a_la_carte" or not x["dure"] or not x.get("format"):
                continue                                # créneau pas encore choisi : rien à doser
            if a["dose"] and normal(x.get("qualite")) == normal(a["dose"][0]):
                g.note("G9", KO, f"{t} : à la carte et principale travaillent la même qualité, "
                                 f"{x['qualite']} (01, règle 8)")
                continue
            qc, formats = a["carte"] or (None, set())
            if normal(x["format"]) not in formats or (
                    qc and normal(x.get("qualite")) != normal(qc)):
                g.note("G9", KO, f"{t} : à la carte {x.get('qualite') or ''} {x['format']}, hors "
                                 "de la ligne « Calcul des doses » (01, règle 8)")
    g.resume["G7"] = "sorties longues " + " / ".join(longues)
    en_km = all(att.get(s["lundi"], {}).get("km") for s in semaines)
    g.resume["G8"] = "volume " + " / ".join(volumes) + (" km" if en_km else "")
    morceaux, avant = [], None
    for q, f in faites:
        morceaux.append(f if q == avant else f"{q} {f}")
        avant = q
    g.resume["G9"] = " → ".join(morceaux) or "aucune séance dure au calcul"


def situation(e, g, semaines):
    """G10 : contraintes de l'athlète."""
    c = lire(e, "contraintes", "jours et absences", dict, defaut=None)
    if c is None:
        g.note("G10", INCONNU, "`contraintes` manque : jours, durées et absences non vérifiés")
        return
    jours = lire(c, "jours", "contraintes.jours : durée maximale par jour de course, en min, ou "
                 "null", dict)
    if set(jours) - set(JOURS):
        raise DonneeManquante("Donnée invalide : contraintes.jours, " + ", ".join(
            sorted(set(jours) - set(JOURS))) + ".")
    absences = [lire_date({"d": d}, "d", "contraintes.absences") for d in
                lire(c, "absences", "contraintes.absences : dates indisponibles, [] si aucune", list)]
    for x in (x for s in semaines for x in s["seances"]):
        j = JOURS[x["jour"].weekday()]
        if x["jour"] in absences:
            g.note("G10", KO, f"{j} {court(x['jour'])} : jour d'absence")
        elif x["role"] == "course":
            continue
        elif j not in jours:
            g.note("G10", KO, f"{j} {court(x['jour'])} : jour non disponible")
        elif jours[j] is not None and x["min"] > jours[j]:
            g.note("G10", KO, f"{j} {court(x['jour'])} : {fmt_duree(x['min'])}, "
                              f"{fmt_duree(jours[j])} au plus")
    g.resume["G10"] = "tes jours et tes durées" + (", absences évitées" if absences else "")


def constater(e, g, permis):
    """Constats du coach : « texte » (✅) ou {statut, texte} (Q250)."""
    constats = lire(e, "constats", "constats du coach : {\"G12\": \"aucun imprévu ouvert\"}", dict,
                    defaut={})
    for k, v in constats.items():
        if k not in permis:
            raise DonneeManquante(f"Donnée invalide : constats.{k}, cette ligne est calculée par le "
                                  f"script ; constats attendus : {', '.join(permis)}.")
        if isinstance(v, dict):
            g.note(k, lire_choix(v, "statut", f"constats.{k}.statut", (OK, KO, ALERTE, INCONNU,
                                                                      SANS_OBJET)),
                   lire(v, "texte", f"constats.{k}.texte", str))
        else:
            g.note(k, OK, str(v))
    for k in permis:
        if k not in constats:
            g.note(k, INCONNU, f"{NOMS[k]} : non vérifié")


def commande(e):
    r, g = Resultat("grille"), Grille()
    jour = lire_date(e, "date", "aujourd'hui")
    niveau = lire_choix(e, "niveau", "debutant, intermediaire ou confirme", NIVEAUX)
    terrain = lire_choix(e, "terrain", "route, trail ou velo", ("route", "trail", "velo"))
    semaines = preparer(e)
    if "course_a" not in e and not e.get("plan"):
        raise DonneeManquante("Donnée manquante : course_a (date de la prochaine course A, "
                              "AAAA-MM-JJ ; null s'il n'y en a pas).")
    course_a = lire_date(e, "course_a" if e.get("course_a") else "plan.objectif_a.date",
                         "date de la prochaine course A", defaut=None)
    if not e.get("plan") and not e.get("reprise") and len(semaines) > 1:
        raise DonneeManquante("Donnée manquante : plan (données passées à `volume` et à `doses`, "
                              "avec `bloc`) ou reprise ; sans elles, une seule semaine à la fois "
                              "(bilan).")
    if terrain == "velo" and e.get("plan"):
        raise DonneeManquante("Donnée invalide : à vélo, `volume` ne calcule rien ; sans `plan`, "
                              "G1 à G3 et G7 à G9 passent dans `constats`, semaine par semaine.")
    att, sources, bloc = attendus(e, g)
    presents = {s["lundi"] for s in semaines}
    manque = [f"{a['nom']} (lun. {fmt_date(lun)})" for lun, a in sorted(att.items())
              if a["exige"] and lun not in presents]
    if manque:
        raise DonneeManquante("Donnée manquante : la grille porte sur tout le bloc, il manque "
                              + ", ".join(manque) + ".")
    for s in semaines:
        a = att.get(s["lundi"])
        if a and s["type"] not in (None, a["type"]):
            raise DonneeManquante(f"Donnée invalide : semaine du {fmt_date(s['lundi'])} typée "
                                  f"{s['type']!r}, le calcul dit {a['type']!r}.")
        s["type"] = a["type"] if a else s["type"]

    def nom(lun):
        return att[lun]["nom"] if lun in att else f"sem. du {court(lun)}"

    nb_faites = len(lire(e, "activites", "séances de course faites depuis 6 semaines", list))
    e = {**e, "activites": completer(e, jour, semaines, terrain != "velo")}
    faites = [{**a, "jour": lire_date(a, "date", f"activites[{n}].date")}
              for n, a in enumerate(e["activites"])]
    autres = [{"jour": lire_date({"d": d}, "d", "dures_autres"), "dure": True} for d in
              lire(e, "dures_autres", "dates des séances dures à vélo", list, defaut=[])]
    renfos = []
    for n, x in enumerate(lire(e, "renfo", "séances de renfo : date, contenu ; [] si aucune", list)):
        lire_choix(x, "contenu", f"renfo[{n}].contenu", RENFOS)
        renfos.append({**x, "jour": lire_date(x, "date", f"renfo[{n}].date")})

    permis = ["G11", "G12"]
    if terrain == "velo":
        permis += ["G1", "G2", "G3"]
    else:
        charge(e, g, semaines, nom)
    seances_dures(e, g, semaines, niveau, nom, autres)
    dures = ecarts(e, g, semaines, niveau, faites, autres, renfos, course_a)
    renfo(e, g, semaines, dures, renfos, course_a, terrain == "trail")
    if att:
        conforme(g, semaines, att, nom)
    else:
        permis += ["G7", "G8", "G9"]
    situation(e, g, semaines)
    constater(e, g, sorted(permis, key=list(NOMS).index))

    # Choix maintenu par l'athlète, ou écart imposé par la sécurité (Q252, Q253)
    for k, raison in lire(e, "maintenus", "écarts gardés : {\"G8\": \"réduit par G3\"}", dict,
                          defaut={}).items():
        if k not in NOMS:
            raise DonneeManquante(f"Donnée invalide : maintenus.{k}, ligne inconnue.")
        if g.statut(k) == KO:
            g.constats[k] = [(ALERTE if s == KO else s, f"{t}, gardé : {raison}" if s == KO else t)
                             for s, t in g.constats[k]]

    rendre(e, r, g, semaines, bloc, jour,
           {a["nom"]: f"sem. du {court(lun)}" for lun, a in att.items()})
    r.entrees = [f"niveau {NOMS_NIVEAUX[niveau]}, {terrain}",
                 f"{len(semaines)} semaine(s) construite(s), {nb_faites} séance(s) faite(s), "
                 + (f"{len(faites) - nb_faites} prévue(s) d'ici dimanche, "
                    if len(faites) > nb_faites else "")
                 + f"{len(renfos)} renfo(s)"] + [f"refait : {s}" for s in sources]
    return r


def rendre(e, r, g, semaines, bloc, jour, dates):
    statuts = {k: g.statut(k) for k in NOMS}
    objet = f"bloc {bloc}" if bloc else "reprise" if e.get("reprise") else "semaine"
    fin = semaines[-1]["lundi"] + timedelta(days=6)
    applicables = [k for k in NOMS if statuts[k] != SANS_OBJET]
    compte = f"{sum(statuts[k] == OK for k in NOMS)}/{len(applicables)} {OK}" + "".join(
        f" · {sum(v == s for v in statuts.values())} {s}" for s in (KO, ALERTE, INCONNU, SANS_OBJET)
        if s in statuts.values())
    titre = f"Grille d'autocontrôle : {objet}, {court(semaines[0]['lundi'])} → {court(fin)} · {compte}"
    r.calculs = [f"{k} {statuts[k]} " + ("" if statuts[k] == OK else f"{NOMS[k]} : ")
                 + g.texte(k) + "." for k in NOMS]
    rouges = [k for k in NOMS if statuts[k] == KO]
    ecarts_ = [k for k in NOMS if statuts[k] in (ALERTE, INCONNU)]
    corriges = lire(e, "corriges", "corrections faites avant ce passage : lignes, texte", list,
                    defaut=[])
    for n, c in enumerate(corriges):
        lignes = lire(c, "lignes", f"corriges[{n}].lignes", list)
        lire(c, "texte", f"corriges[{n}].texte", str)
        if set(lignes) - set(NOMS):
            raise DonneeManquante(f"Donnée invalide : corriges[{n}].lignes, ligne inconnue.")
    if rouges:
        message = None
        r.ligne = f"Aucune : plan à corriger d'abord ({', '.join(rouges)})."
        r.signaux = [f"{k} {KO} {g.texte(k)} : corriger et relancer, le plan ne se présente pas."
                     for k in rouges]
    else:
        lignes = [f"**{titre}**"]
        for groupe, ks in GROUPES:
            pire = min((statuts[k] for k in ks), key=GRAVITE.index)
            lignes.append(f"- **{groupe} ({ks[0]}–{ks[-1]})** {pire} " + " · ".join(
                (f"{k} {statuts[k]} " if statuts[k] in (ALERTE, INCONNU) else "") + g.texte(k)
                for k in ks))
        if corriges:
            lignes += ["", "**Corrigé avant de te le montrer :** " + " · ".join(
                f"{c['texte']} ({', '.join(c['lignes'])})" for c in corriges)]
        message = pour_athlete("\n".join(lignes + ["", "Écris « grille » pour le détail."]), dates)
        r.signaux = [f"{k} {statuts[k]} {g.texte(k)} : " + (
            "à dire au verdict." if statuts[k] == ALERTE else
            "demander la donnée et relancer ; sinon présenter avec ❔ et le dire au verdict.")
            for k in ecarts_]
        traces = [f"{k} {statuts[k]} {g.texte(k)}" for k in ecarts_]
        touchees = sorted({k for c in corriges for k in c["lignes"]}, key=list(NOMS).index)
        if objet == "semaine":
            r.ligne = "Au journal : " + " ; ".join(traces) + "." if traces else (
                "Aucune : semaine sans écart, rien au carnet.")
        else:
            r.ligne = " · ".join([f"Grille d'autocontrôle : {objet}, le {fmt_date(jour)}", compte]
                                 + traces + (["corrigés : " + ", ".join(touchees)] if touchees
                                             else [])) + "."
    r.message = message
    r.donnees = {"objet": objet, "titre": titre, "presentable": not rouges, "message": message,
                 "lignes": [{"id": k, "nom": NOMS[k], "statut": statuts[k], "texte": g.texte(k)}
                            for k in NOMS]}
