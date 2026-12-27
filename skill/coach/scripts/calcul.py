#!/usr/bin/env python3
"""Calculs du coach : mêmes données, mêmes chiffres.

Une sous-commande par ligne « Calcul des … » du carnet (QS7). Entrées en JSON sur l'entrée standard ; sortie en
texte (Ligne carnet, Calculs, Signaux, Entrées), ou en JSON avec --json.

Usage :
    python scripts/calcul.py decoupage < entrees.json
    python scripts/calcul.py sortie-longue --json < entrees.json
Format des entrées : references/calculs.md.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from commun import DonneeManquante  # noqa: E402
import allures  # noqa: E402
import decoupage  # noqa: E402
import doses  # noqa: E402
import garde_fous  # noqa: E402
import grille  # noqa: E402
import paliers  # noqa: E402
import reprise  # noqa: E402
import sortie_longue  # noqa: E402
import volume  # noqa: E402
import zones  # noqa: E402

COMMANDES = {
    "allures": allures.commande,
    "decoupage": decoupage.commande,
    "doses": doses.commande,
    "garde-fous": garde_fous.commande,
    "grille": grille.commande,
    "paliers": paliers.commande,
    "reprise": reprise.commande,
    "sortie-longue": sortie_longue.commande,
    "volume": volume.commande,
    "zones": zones.commande,
}


def main(argv=None):
    p = argparse.ArgumentParser(description="Calculs du coach.")
    p.add_argument("commande", choices=sorted(COMMANDES))
    p.add_argument("--json", action="store_true", help="sortie JSON (tests)")
    args = p.parse_args(argv)
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8")
    brut = sys.stdin.buffer.read().decode("utf-8-sig")
    try:
        entrees = json.loads(brut)
    except json.JSONDecodeError as err:
        print(f"ÉCHEC : entrée JSON illisible ({err}).", file=sys.stderr)
        return 2
    try:
        r = COMMANDES[args.commande](entrees)
    except DonneeManquante as err:
        print(f"ÉCHEC : {err}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(r.json(), ensure_ascii=False, indent=2))
    else:
        print(r.texte())
    return 0


if __name__ == "__main__":
    sys.exit(main())
