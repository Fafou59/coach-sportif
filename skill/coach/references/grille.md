# Grille d'autocontrôle

Douze lignes à passer **avant** de présenter un plan. Le plan arrive déjà corrigé devant l'athlète, avec le résultat de la grille.

## Quand et sur quoi

| Moment | Semaines contrôlées | Lignes |
|---|---|---|
| Bloc 1 (démarrage, étape 7), reprise après course comprise | toutes | G1 à G12 |
| Nouveau bloc (fin de bloc) | toutes | G1 à G12 |
| Bilan du dimanche, bilan express | la semaine à créer | G1 à G12 ; G7 à G9 : tu compares au bloc validé du carnet |
| Semaine-type montrée ou modifiée | la semaine-type | G5 et G6, que tu lis toi-même jour par jour |

Un créneau à la carte pas encore choisi compte comme un jour dur.

## Les douze lignes

| Ligne | Contrôle | Règles | Qui |
|---|---|---|---|
| G1 | Chaque sortie de course ≤ 1,10 × la plus longue des 30 derniers jours ; débutant : sans plafond jusqu'à 30 min | 03, règles 1 et 10 | script |
| G2 | Volume ≤ 1,30 × celui de la semaine N-2 (ou de la dernière semaine pleine avant elle), semaine entamée comptée avec ses séances prévues | 03, règles 2 et 8 | script |
| G3 | Une hausse forte au plus par semaine, D+ et première descente compris | 03, règle 6 ; 05, règle 10 | script |
| G4 | Nombre de séances dures, vélo compris, selon le niveau, la reprise et l'accès à l'à la carte | 01, règles 3 et 8 ; 06, règle 1 | script |
| G5 | 48 h entre deux séances dures (24 h : confirmé, 2e au Seuil, sans dérive) ; 72 h après une descente rapide et avant une course B ; 48 h après la première descente ou le premier renfo ; dernière à J-4 d'une course A | 01, règles 4 et 9 ; 04, règle 5 ; 05, règle 10 ; 07, règle 6 | script |
| G6 | Ni renfo lourd des jambes ni pliométrie dans les 24 h avant une séance dure ; arrêt du renfo et des longues descentes avant une course A | 07, règles 6 et 7 ; 05, règle 10 | script |
| G7 | Sortie longue = série calculée, ou tableau de la reprise | 05, règle 1 ; 06, règle 1 | script (bloc), toi (semaine) |
| G8 | Volume = volume calculé, à 5 min près | 03, règle 11 ; 06, règle 1 | script (bloc), toi (semaine) |
| G9 | Qualité et dose = calcul, ou choix noté au carnet ; principale et à la carte de qualités différentes | 01, règles 8 et 9 ; 04, règles 11 et 12 | script (bloc), toi (semaine) |
| G10 | Jours disponibles, durées maximales et absences respectés | contraintes de l'athlète | script |
| G11 | Allures et bandes FC de chaque séance = onglet Repères | 02, règle 9 | toi |
| G12 | Conduite des imprévus ouverts et des douleurs appliquée | 06 | toi |

**Renfo lourd** (07, règle 6) : exercice des jambes à 2 répétitions en réserve ou moins, haltères à la maison compris. Le poids du corps loin de l'échec, la phase d'apprentissage, le haut du corps et le gainage se placent n'importe quel jour.

## Conduite

1. Lance `calcul.py grille` (données : [calculs.md](calculs.md)), avec tes constats, chacun disant ce que tu as comparé.
2. **❌** : corrige le plan et relance, jusqu'à ce qu'il n'y en ait plus. La sécurité (G1 à G6) passe avant la conformité (G7 à G9).
   Deux hausses fortes, dans l'ordre : reviens aux chiffres calculés ; décale la descente ou le D+ ; baisse le volume, et garde l'écart avec `maintenus` : `{"G8": "réduit par G3"}`.
3. **❔** : demande la donnée et relance. Sans réponse possible, présente le plan avec ce ❔ et dis-le au verdict.
4. **⚠️** : un ❌ que l'athlète maintient après ton challenge (SKILL.md, § Challenger une fois), ou un écart imposé par la sécurité, passé dans `maintenus` avec sa raison. Dis-le au verdict.
5. Recopie la partie **Message** telle quelle sous le tableau des séances. Passe tes corrections dans `corriges` : la ligne « Corrigé avant de te le montrer » s'écrit toute seule.
6. Recopie la **Ligne carnet** : bloc → sous « Bloc en cours » (Plan) ; semaine → au journal, seulement s'il y a un ⚠️ ou un ❔.

L'athlète écrit « grille » : montre les douze lignes de la partie Calculs.

La grille est passée quand le script affiche une partie Message (aucun ❌) et que chaque ⚠️ et ❔ est au verdict.
