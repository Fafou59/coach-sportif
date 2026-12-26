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
| `paliers` | Calcul des paliers (course à pied) | Démarrage 6 | 04, règles 8, 11 et 12 |
| `zones` | lignes des tableaux Bandes FC et Puissances (Repères) | Démarrage 4 ; fin de bloc si la LTHR ou la FTP change | 02, règles 5 à 7 |
| `doses` | Calcul des doses | Démarrage 7 ; fin de bloc | 01, règles 8 et 9 |
| `reprise` | Calcul de la reprise | Bilan de course ; Démarrage 6 et 8 après une course récente | 06, règle 1 |
| `garde-fous` | aucune : contrôles montrés dans le message | Démarrage 7 ; bilan, temps 2 | 03, règles 1, 2, 6 et 10 |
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
| `blocs_faits` | nouveau découpage seulement : blocs déjà faits, `phase` (`base` ou `specifique`), `palier` (1 à 4, ou `null`), `semaines` | Plan |
| `debut_bloc1` | exigé après une course A : lundi du bloc 1 (06, règle 1) | Plan, ligne « Calcul de la reprise » |

### `paliers`

Les champs de `decoupage`, plus :

| Champ | Contenu | Source |
|---|---|---|
| `niveau` | `debutant`, `intermediaire` ou `confirme` | Athlète |
| `objectif_a.d_plus_m` | D+, sur route aussi (`0` si plat) : donne la catégorie | Profil de course |
| `objectif_a.duree_estimee_min` | trail : durée de course, en min | Objectifs |
| `objectif_a.montees_min` | trail : liste des durées estimées des montées principales, en min ; `[]` = aucune ; `"inconnues"` si seuls distance et D+ sont connus | Profil de course |
| `cote_accessible_min` | trail : plus longue côte accessible, en min | Athlète, contraintes |

### `zones`

Un sport par appel.

| Champ | Contenu | Source |
|---|---|---|
| `sport` | `course` ou `velo` | |
| `source`, `confiance` | test ou course avec sa date ; `elevee`, `moyenne` ou `faible` | Garmin, tests |
| `lthr_bpm` | FC au seuil du sport : moyenne des 20 dernières min de 30 min à fond, ou d'un 10 km à fond | Garmin |
| `plafond_parole_bpm` | plafond Facile au test de la parole, s'il est fait | Repères |
| `ftp_w`, ou `puissance_20min_w` avec `date` et `date_effort`, ou `puissance_1min_rampe_w` | vélo : FTP connue, meilleur effort de 20 min, ou meilleure minute du test rampe | Garmin, `get_power_duration_curve` |

### `doses`

Un bloc par appel. Les champs de `paliers` (à vélo : ceux de `decoupage`), plus :

| Champ | Contenu | Source |
|---|---|---|
| `date_plan` | après le démarrage : la date de la semaine 1 de la ligne « Calcul du découpage », pour retrouver les mêmes blocs | Plan |
| `bloc` | numéro du bloc | Plan |
| `depart` | semaine 2 **réellement tenue** du bloc précédent de même qualité, si elle diffère de la ligne : `{"repetitions": 3, "fraction_min": 10}` (`series` pour un 30/30) ; exigé après un nouveau découpage | Plan |
| `non_tenues` | rangs des semaines de charge dont la principale n'a pas été tenue, ex. `[2]` : dose reconduite | bilans |
| `sorties_longues_min` | marathon, bloc d'allure marathon : sorties longues des semaines de charge du bloc | série de `sortie-longue` |
| `principale`, `a_la_carte` | qualité choisie par l'athlète à la place du calcul ; `principale` exigée à vélo : `Seuil`, `Seuil haut`, `VMA`, `Puissance en côte` (course), `Endurance de vitesse` (confirmé) | réponse à la ❓ |
| `retour_intensite` | bloc 1 après un 10 km, si le retour de l'intensité y tombe : sa date | ligne « Calcul de la reprise » |

### `reprise`

À lancer avant `decoupage` après une course A : `debut_bloc1` et `depart_reprise_min` se lisent dans sa ligne.

| Champ | Contenu | Source |
|---|---|---|
| `date_plan` | aujourd'hui | conversation |
| `course` | `nom`, `date`, `sport`, `distance_km`, `d_plus_m` (trail), `duree_min`, `priorite` ; course B : `rpe` sur 10 | Garmin, Profil de course, Objectifs |
| `niveau` | `debutant`, `intermediaire` ou `confirme` | Athlète |
| `haut_fourchettes` | `true` sur critère observé : récupération lente, blessures, tendons sensibles | Athlète |
| `seances_dures` | débutant : `true` si le plan contient des séances dures | Plan |
| `semaine_type` | rôle de chaque jour de course : `principale`, `a_la_carte`, `ef` ou `sortie_longue`, ex. `{"mardi": "principale", "dimanche": "sortie_longue"}` | Plan, Semaine-type |
| `activites` | course A : séances de course des **10 semaines** avant la course : `date`, `duree_min`, `distance_km`, `course` = priorité, `facile` | Garmin |
| `allure_ef_s_km` | allure EF ; sans elle, médiane des sorties `facile` | Repères |
| `footings` | marathon, ultra : `true` ou `false`, réponse de l'athlète à la ❓ | conversation |
| `volumes_prevus_km` | course B : volumes prévus au plan pour la semaine suivante (deux pour un marathon ou plus) | Plan |

### `sortie-longue`

Les champs de `decoupage`, plus :

| Champ | Contenu | Source |
|---|---|---|
| `niveau` | `debutant`, `intermediaire` ou `confirme` | Athlète |
| `objectif_a.duree_estimee_min` | durée de course, en min : chrono visé validé par l'athlète, sinon ton estimation | Objectifs |
| `activites` | chaque séance de course des **6 semaines** avant `date_plan` : `date`, `duree_min`, `distance_km` (route), `facile` = `true` pour une sortie facile, et pour une course `course` = sa priorité (`A`, `B` ou `C`) | Garmin, `get_activities_by_date` |
| `contrainte_weekend_min` | durée maximale du week-end, si l'athlète en a une | Athlète, contraintes |
| `allegee` | `-25%` (par défaut) ou `maintenue` | choix de l'athlète |
| `allure_ef_s_km` | route : allure EF, en secondes par km ; sans elle, le script prend la médiane des sorties `facile` | Repères |
| `depart_reprise_min` | exigé après une course A : dernière sortie longue de la reprise, en min | Plan, ligne « Calcul de la reprise » |

Exemple :

```json
{"date_plan": "2026-12-19", "niveau": "intermediaire",
 "objectif_a": {"nom": "Trail des Crêtes", "date": "2027-05-30", "sport": "trail",
                "distance_km": 55, "d_plus_m": 2500, "duree_estimee_min": 480},
 "activites": [{"date": "2026-12-13", "duree_min": 110},
               {"date": "2026-12-06", "duree_min": 150, "course": "B"}]}
```

### `garde-fous`

Contrôle des semaines **construites** : 1,10 ×, cumul sur 2 semaines, hausses fortes. ❌ : corrige la semaine, puis relance.

| Champ | Contenu | Source |
|---|---|---|
| `niveau`, `terrain` | niveau ; `route` ou `trail` selon l'objectif | Athlète, Objectifs |
| `activites` | séances de course faites depuis **6 semaines** : `date`, `duree_min`, `distance_km`, `dure` (`true` ou `false`), `d_plus_m` (trail), `temps_couru_min` (course-marche) | Garmin |
| `types_semaines` | semaines passées non pleines, lundi → `allegee`, `affutage`, `recuperation` (après une course B ou C), `course` (semaine d'une course A), `reprise` ou `imprevu` | Plan |
| `semaines` | semaines à contrôler, dans l'ordre : `lundi`, `type` (`pleine` par défaut), `seances` (mêmes champs que `activites`) | semaine construite |
| `allure_ef_s_km` | convertit les séances prévues en durée | Repères |

## Mode dégradé

Le script ne tourne pas (erreur Python, fichier absent, exécution de code coupée) : dis-le en une ligne, fais le calcul à la main avec la règle citée dans le tableau des sous-commandes (sortie longue : `demarrage.md` § Calcul de la sortie longue), et marque chaque chiffre « calculé sans le script », dans le message comme au carnet.
