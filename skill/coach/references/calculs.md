# Calculs par le script

`scripts/calcul.py`, dans le dossier où tu as lu `SKILL.md`, fait les calculs chiffrés du coach : mêmes données, mêmes chiffres.

## Lancer le script

1. Rassemble les **données brutes** du tableau ci-dessous : dates, durées, réponses de l'athlète, telles que Garmin et la conversation les donnent. Le script fait lui-même médianes, arrondis et découpage.
2. Lance la sous-commande depuis le dossier du skill, les données en JSON sur l'entrée standard :

   ```bash
   cd <dossier du skill> && python3 scripts/calcul.py sortie-longue <<'EOF'
   { ... }
   EOF
   ```

3. Utilise la sortie :
   - **Ligne carnet** : recopiée telle quelle au carnet.
   - **Calculs** : montrés dans le message, une ligne par chiffre (tu peux les mettre en tableau sans changer un chiffre).
   - **Signaux** : chacun devient une ligne du verdict ou une ❓ ; « Choix de l'athlète » : ❓ avec la valeur du script comme recommandation ; « Question sur le référentiel » : SKILL.md, Règles et preuves.
   - **Entrées** : gardées pour toi ; elles servent à vérifier que deux calculs partent des mêmes données.
4. `ÉCHEC : Donnée manquante …` : demande la donnée à l'athlète ou lis-la dans Garmin, puis relance. Un choix de l'athlète (rythme 2 + 1, semaine allégée maintenue) entre dans le JSON.
5. **Relance** seulement si une donnée ou un choix du JSON a changé ; sinon recopie la ligne du carnet.

Le calcul est terminé quand la Ligne carnet est au carnet et que chaque Signal a sa ❓ ou sa ligne de verdict.

## Sous-commandes

| Sous-commande | Ligne du carnet | Étapes | Règles |
|---|---|---|---|
| `decoupage` | Calcul du découpage | Démarrage 6 ; fin de bloc (nouveau découpage) | 04, règles 4 et 13 |
| `sortie-longue` | Calcul de la sortie longue | Démarrage 4, 6 et 7 | 05, règles 1, 3 et 12 ; 03, règles 1 et 6 |

### `decoupage`

| Champ | Contenu | Source |
|---|---|---|
| `date_plan` | aujourd'hui, AAAA-MM-JJ | conversation |
| `objectif_a.nom`, `.date`, `.sport` | nom, date, `route`, `trail` ou `velo` | onglet Objectifs |
| `objectif_a.distance_km` | distance officielle (route, trail) | Objectifs |
| `objectif_a.d_plus_m` | D+ (trail) | Profil de course |
| `rythme` | `3+1` (par défaut) ou `2+1` sur critère observé | Plan |
| `courses_recentes` | courses des 6 dernières semaines : `date`, `priorite` (`A`, `B` ou `C`) ; `[]` s'il n'y en a pas. Inutile si `activites` est donné | Garmin et Objectifs ; priorité inconnue : ❓ à l'athlète |
| `debut_bloc1` | exigé après une course A : lundi du bloc 1 (06, règle 1) | Plan, ligne « Calcul de la reprise » |

### `sortie-longue`

Les champs de `decoupage`, plus :

| Champ | Contenu | Source |
|---|---|---|
| `niveau` | `debutant`, `intermediaire` ou `confirme` | Athlète |
| `objectif_a.duree_estimee_min` | durée de course, en min : chrono visé validé par l'athlète, sinon ton estimation | Objectifs |
| `activites` | chaque séance de course des **6 semaines** avant `date_plan` : `date`, `duree_min`, `distance_km` (route), et pour une course `course` = sa priorité (`A`, `B` ou `C`) | Garmin, `get_activities_by_date` |
| `contrainte_weekend_min` | durée maximale du week-end, si l'athlète en a une | Athlète, contraintes |
| `allegee` | `-25%` (par défaut) ou `maintenue` | choix de l'athlète |
| `allure_ef_s_km` | route : allure EF, en secondes par km ; sert à contrôler 1,10 × en distance | Repères |
| `depart_reprise_min` | exigé après une course A : dernière sortie longue de la reprise, en min | Plan, ligne « Calcul de la reprise » |

Exemple :

```json
{"date_plan": "2026-12-19", "niveau": "intermediaire",
 "objectif_a": {"nom": "Trail des Crêtes", "date": "2027-05-30", "sport": "trail",
                "distance_km": 55, "d_plus_m": 2500, "duree_estimee_min": 480},
 "activites": [{"date": "2026-12-13", "duree_min": 110},
               {"date": "2026-12-06", "duree_min": 150, "course": "B"}]}
```

## Mode dégradé

Le script ne tourne pas (erreur Python, fichier absent, exécution de code coupée) : dis-le en une ligne, fais le calcul à la main avec la règle citée dans le tableau des sous-commandes (sortie longue : `demarrage.md` § Calcul de la sortie longue), et marque chaque chiffre « calculé sans le script », dans le message comme au carnet.
