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
   - **Ligne carnet** : recopiée telle quelle au carnet (`garde-fous` n'en a pas).
   - **Message** (`grille` seulement) : recopié tel quel dans le message.
   - **Calculs** : montrés dans le message, une ligne par chiffre (tu peux les mettre en tableau sans changer un chiffre).
   - **Signaux** : chacun devient une ligne du verdict ou une ❓ ; « Choix de l'athlète » : ❓ avec la valeur du script comme recommandation.
   - **Entrées** : gardées pour toi ; elles servent à vérifier que deux calculs partent des mêmes données.
4. `ÉCHEC : Donnée manquante …` : demande la donnée à l'athlète ou lis-la dans Garmin, puis relance. Un choix de l'athlète (rythme 2 + 1, semaine allégée maintenue) entre dans le JSON.
5. **Relance** seulement si une donnée ou un choix du JSON a changé ; sinon recopie la ligne du carnet.

Le calcul est terminé quand la Ligne carnet est au carnet et que chaque Signal a sa ❓ ou sa ligne de verdict.

## Sous-commandes

| Sous-commande | Ligne du carnet | Étapes | Règles |
|---|---|---|---|
| `allures` | lignes du tableau Allures (Repères) | Démarrage 4 ; fin de bloc ; bilan de course | 02, règles 2, 3, 9 et 10, tableau A bis |
| `decoupage` | Calcul du découpage | Démarrage 6 ; fin de bloc (nouveau découpage) | 04, règles 4 et 13 |
| `paliers` | Calcul des paliers (course à pied) | Démarrage 6 | 04, règles 8, 11 et 12 |
| `zones` | lignes des tableaux Bandes FC et Puissances (Repères) | Démarrage 4 ; fin de bloc si la LTHR ou la FTP change | 02, règles 5 à 7 |
| `doses` | Calcul des doses | Démarrage 7 ; fin de bloc | 01, règles 8 et 9 |
| `reprise` | Calcul de la reprise | Bilan de course ; Démarrage 6 et 8 après une course récente | 06, règle 1 |
| `garde-fous` | aucune : indicateurs du bilan | Bilan, temps 1 (semaine faite) | 03, règles 1, 2, 6 et 10 |
| `grille` | Grille d'autocontrôle | Démarrage 7 ; fin de bloc ; bilan, temps 2 ; bilan express | [grille.md](grille.md) |
| `sortie-longue` | Calcul de la sortie longue | Démarrage 4, 6 et 7 | 05, règles 1, 3 et 12 ; 03, règles 1 et 6 |
| `volume` | Calcul du volume | Démarrage 6 et 7 ; fin de bloc | 03, règle 11 |

### `allures`

Donne tout ce que tu as : le script choisit la meilleure donnée (course, test, vitesse critique, estimation) et contrôle la cohérence.

| Champ | Contenu | Source |
|---|---|---|
| `date_plan` | aujourd'hui | conversation |
| `objectif_a` | `sport` ; route : `distance_km`, et `chrono_vise_min` s'il est validé | Objectifs |
| `courses` | courses sur route, y compris anciennes ou vallonnées (contrôle) : `nom`, `date`, `distance_km`, `duree_s`, `d_plus_m` | Garmin |
| `entrainement_continu` | `true` si l'entraînement a continué normalement depuis la course (fenêtre de 12 semaines au lieu de 8) | Garmin |
| `test` | `allure` donnée par le test (`VMA`, `Seuil`, `5 km`…), `s_km`, `source` avec protocole et date | tests |
| `efforts` | efforts quasi maximaux de 3 à 20 min des 16 dernières semaines : `date`, `distance_m`, `duree_s` | Garmin |
| `estimation` | `allure`, `s_km`, `source` ; `sans_donnee_recente` = `true` après une blessure ou plus de 3 semaines d'arrêt | séances au seuil, historique, estimation Garmin |
| `activites` | sorties des 6 dernières semaines : `date`, `duree_min`, `distance_km`, `facile` | Garmin |
| `seances_tenues` | séances dures tenues : `date`, `allure`, `s_km` des fractions | Garmin |

### `decoupage`

| Champ | Contenu | Source |
|---|---|---|
| `date_plan` | aujourd'hui, AAAA-MM-JJ | conversation |
| `objectif_a.nom`, `.date`, `.sport` | nom, date, `route`, `trail` ou `velo` | onglet Objectifs |
| `objectif_a.distance_km` | distance officielle (route, trail) | Objectifs |
| `objectif_a.d_plus_m` | D+ (trail) | Profil de course |
| `rythme` | `3+1` (par défaut) ou `2+1` sur critère observé | Plan |
| `courses_recentes` | courses A des **12** dernières semaines, B et C des 6 dernières : `date`, `priorite` (`A`, `B` ou `C`) ; `[]` s'il n'y en a pas. Inutile si `activites` est donné | Garmin et Objectifs ; priorité inconnue : ❓ à l'athlète |
| `blocs_faits` | nouveau découpage seulement : blocs déjà faits, `phase` (`base` ou `specifique`), `palier` (1 à 4, ou `null`), `semaines` | Plan |
| `debut_bloc1` | exigé après une course A : lundi du bloc 1, même passé (06, règle 1) | Plan, ligne « Calcul de la reprise » |

**Bloc 1 déjà passé à la semaine 1** (démarrage après la reprise, 06, règle 1) : le script déduit du réalisé le départ et les semaines déjà faites. Donne en plus, à `decoupage` et à toutes les sous-commandes qui le refont :

| Champ | Contenu | Source |
|---|---|---|
| `activites` | **toutes** les séances de course depuis la course A comprise, celles du jour aussi : `date`, `duree_min`, `distance_km` (route), `course` | Garmin |
| `types_semaines` | seulement si l'athlète confirme que la semaine en cours est finie et réduite, ou qu'une semaine lue autrement était pleine : lundi → `allegee`, `imprevu` ou `pleine` | réponse à la ❓ |

Aux bilans, garde la date de « réalisé au … », les mêmes `activites` et les mêmes `types_semaines` : les blocs restent identiques.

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
| `date_plan` | après le démarrage : la date de la semaine 1 de la ligne « Calcul du découpage », pour retrouver les mêmes blocs (bloc 1 déjà passé au démarrage : la date de « réalisé au … ») | Plan |
| `bloc` | numéro du bloc ; `1` si le découpage n'a aucun bloc (affûtage seul) | Plan |
| `depart` | semaine 2 **réellement tenue** du bloc précédent de même qualité, si elle diffère de la ligne : `{"repetitions": 3, "fraction_min": 10}` (`series` pour un 30/30) ; exigé après un nouveau découpage | Plan |
| `non_tenues` | rangs des semaines de charge dont la principale n'a pas été tenue, ex. `[2]` : dose reconduite | bilans |
| `sorties_longues_min` | marathon, bloc d'allure marathon ou plan trop court pour en avoir un : sorties longues des semaines de charge du bloc | série de `sortie-longue` |
| `principale`, `a_la_carte` | qualité choisie par l'athlète à la place du calcul ; `principale` exigée à vélo : `Seuil`, `Seuil haut`, `VMA`, `Puissance en côte` (course), `Endurance de vitesse` (confirmé) | réponse à la ❓ |
| `retour_intensite` | bloc 1 après un 10 km, si le retour de l'intensité y tombe : sa date | ligne « Calcul de la reprise » |
| `premiere_seance_dure` | exigé au bloc 1 après une course A, sauf après un 10 km dont le retour de l'intensité tombe dans le bloc 1 : date **réelle** de la première séance dure depuis la course, faite ou encore prévue avant la semaine 1, sinon `"aucune"` ; remplace `retour_intensite` | Garmin et séances annoncées, jamais la date du tableau de reprise ; en cas de doute, ❓ à l'athlète |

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
| `activites` | course A : séances de course des **10 semaines** avant la course, et toutes celles faites depuis (comparées au tableau, écart de plus de 10 % signalé) : `date`, `duree_min`, `distance_km`, `course` = priorité, `facile` | Garmin |
| `allure_ef_s_km` | route : allure EF ; sans elle, médiane des sorties `facile` | Repères |
| `footings` | marathon, ultra : `true` ou `false`, réponse de l'athlète à la ❓ | conversation |
| `volumes_prevus_km` (trail : `volumes_prevus_min`) | course B : volumes prévus au plan pour la semaine suivante (deux pour un marathon ou plus) | Plan, ligne « Calcul du volume » |

### `sortie-longue`

Les champs de `decoupage`, plus :

| Champ | Contenu | Source |
|---|---|---|
| `niveau` | `debutant`, `intermediaire` ou `confirme` | Athlète |
| `objectif_a.duree_estimee_min` | durée de course, en min : chrono visé validé par l'athlète, sinon ton estimation | Objectifs |
| `activites` | chaque séance de course des **6 semaines** avant `date_plan` : `date`, `duree_min`, `distance_km` (route), `facile` = `true` pour une sortie facile, et pour une course `course` = sa priorité (`A`, `B` ou `C`) | Garmin, `get_activities_by_date` |
| `activites[].temps_couru_min` | débutant : temps couru de chaque séance, égal à la durée s'il court sans marcher ; sous 30 min, déclenche les + 5 min par semaine | Garmin, ou réponse de l'athlète |
| `contrainte_weekend_min` | durée maximale du week-end, si l'athlète en a une | Athlète, contraintes |
| `allegee` | `-25%` (par défaut) ou `maintenue` | choix de l'athlète |
| `allure_ef_s_km` | route : allure EF, en secondes par km ; sans elle, le script prend la médiane des sorties `facile` ; l'une des deux est exigée de plus de 25 km au marathon | Repères |
| `objectif_a.d_plus_m` | exigé en trail et sur route au-delà du marathon (`0` si plat) : la course s'y classe en km-effort | Profil de course |
| `depart_reprise_min` | exigé après une course A : dernière sortie longue de la reprise, en min ; bloc 1 déjà passé, sert à montrer « théorie → réel » | Plan, ligne « Calcul de la reprise » |

Exemple :

```json
{"date_plan": "2026-12-19", "niveau": "intermediaire",
 "objectif_a": {"nom": "Trail des Crêtes", "date": "2027-05-30", "sport": "trail",
                "distance_km": 55, "d_plus_m": 2500, "duree_estimee_min": 480},
 "activites": [{"date": "2026-12-13", "duree_min": 110},
               {"date": "2026-12-06", "duree_min": 150, "course": "B"}]}
```

La série va jusqu'à A-2 ; la semaine de la course n'a pas de sortie longue. Débutant qui ne court pas encore : `activites` = `[]`. Arrêt avant le plan : donne les séances telles quelles, le script compte les semaines sans course et réduit le départ.

### `volume`

Volume de chaque semaine du plan, affûtage compris. Refait le découpage et la sortie longue : donne les **mêmes valeurs** qu'à `sortie-longue`. Course à pied seulement.

Les champs de `sortie-longue`, plus :

| Champ | Contenu | Source |
|---|---|---|
| `semaine_type` | rôle de chaque jour de course, comme pour `reprise` ; fixe le nombre de sorties | Plan, Semaine-type |
| `duree_max_min` | durée maximale par jour de course, ex. `{"mardi": 60}` ; le jour de la sortie longue reste dans `contrainte_weekend_min` | Athlète, contraintes |
| `volume_max` | seulement si l'athlète demande moins de volume : `{"min": 240}` ou, sur route, `{"km": 40}` | réponse de l'athlète |
| `activites[].temps_couru_min` | débutant, comme pour `sortie-longue` ; le plan passe alors en durée | Garmin, ou réponse de l'athlète |
| `tient_12_min` | course-marche : `true` si l'athlète court 12 min sans s'arrêter, sinon `false` ; exigé d'un débutant qui ne court pas encore, à demander aussi après un arrêt | réponse à la ❓ (demarrage.md, étape 6) |
| `types_semaines` | comme pour `garde-fous` | Plan |
| `volume_reference_km` et `volume_bloc1_km` (ou `_min`) | exigés après une course A, tels que la ligne les donne (reprise en retard : le script baisse lui-même la semaine 1), dans l'unité du nouveau plan : km sur route, min en trail et en course-marche (avec `temps_couru_depart_min` : temps couru de la dernière semaine de reprise) | ligne « Calcul de la reprise » |
| `seances_dures` | pour détailler les EF d'un bloc : durée **totale** des séances dures par numéro de semaine, ex. `{"4": {"principale": 55}}`, `{}` pour une semaine sans séance dure | `doses`, plus échauffement, récupérations et retour au calme |

### `garde-fous`

Contrôle de la semaine **faite** : 1,10 ×, cumul sur 2 semaines, hausses fortes. Avant de présenter un plan, c'est `grille`, qui les reprend.

| Champ | Contenu | Source |
|---|---|---|
| `niveau`, `terrain` | niveau ; `route` ou `trail` selon l'objectif | Athlète, Objectifs |
| `activites` | séances de course faites depuis **6 semaines** : `date`, `duree_min`, `distance_km`, `dure` (`true` ou `false`), `d_plus_m` (trail), `temps_couru_min` (course-marche) | Garmin |
| `types_semaines` | semaines passées non pleines, lundi → `allegee`, `affutage`, `recuperation` (après une course B ou C), `course` (semaine d'une course A), `reprise` ou `imprevu` ; démarrage après la reprise : `allegee` pour une seule semaine réduite, `imprevu` à partir de deux de suite | Plan |
| `semaines` | semaines à contrôler, dans l'ordre : `lundi`, `type` (`pleine` par défaut), `seances` (mêmes champs que `activites` ; `dure` exigé, `premiere_descente` s'il y a lieu) | Garmin |
| `dures_autres` | dates des séances dures à vélo, passées et prévues | Garmin, Plan |
| `allure_ef_s_km` | convertit les séances prévues en durée | Repères |

### `grille`

Les 12 lignes de [grille.md](grille.md), sur un bloc, une reprise ou une semaine. Refait `garde-fous`, et pour un bloc `volume` et `doses`, pour une reprise `reprise`.

Les champs de `garde-fous` (`terrain` peut valoir `velo`), plus :

| Champ | Contenu | Source |
|---|---|---|
| `date` | aujourd'hui | conversation |
| `semaine_en_cours` | exigé si la première semaine contrôlée commence lundi prochain et qu'on n'est pas dimanche : séances de course **encore prévues** d'ici dimanche, aujourd'hui compris, mêmes champs qu'`activites`, `dure` exigé ; `[]` si aucune. Celles déjà faites restent dans `activites` ; pendant une reprise, prévues = le tableau | Garmin (calendrier), réponse de l'athlète |
| `semaines` | semaine entamée (bilan express) : ses séances déjà faites et celles à venir, sans les répéter dans `activites` | Garmin, plan construit |
| `semaines[].seances[]` | en plus : `role` (`principale`, `a_la_carte`, `sortie_longue`, `ef`, `course`) ; séance dure : `qualite` et `format`, recopiés de la ligne « Calcul des doses » (créneau à la carte pas encore choisi : sans `format`) ; course : `course` = priorité, `dure` = `true` ; trail : `descente_min`, `premiere_descente`, `descente_rapide` | plan construit |
| `plan` | bloc : les données passées à `volume` **et** à `doses`, `bloc`, `seances_dures` et `premiere_seance_dure` compris. Toutes les semaines du bloc sont exigées | JSON des calculs |
| `reprise` | semaines de reprise : les données passées à `reprise` | JSON du calcul |
| `course_a` | date de la prochaine course A, `null` s'il n'y en a pas ; inutile avec `plan` | Objectifs |
| `renfo` | séances de renfo : `date`, `contenu` (`lourd`, `pliometrie`, `apprentissage`, `activation`, `haut`), `apres_seance` si une séance dure tombe le même jour, `premier` = `true` pour la toute première ; `[]` si aucune | plan construit |
| `lundi_suivant_dur` | seulement si un renfo lourd tombe le dernier dimanche : le lendemain est-il un jour dur ? | Plan |
| `contraintes` | `jours` : durée maximale par jour de course, `null` = sans limite ; `absences` : dates indisponibles, `[]` si aucune | Athlète |
| `acces_a_la_carte` | l'athlète y a-t-il droit (01, règle 8) ? Exigé dès qu'une séance à la carte est dure | Plan |
| `retour_intensite` | après une course : date réelle de la première séance dure, faite ou prévue | Plan, ligne « Calcul de la reprise » ou bloc détaillé |
| `derive_recuperation` | confirmé, deux séances dures à 24 h : une métrique dérive-t-elle ? | Repères |
| `constats` | tes lignes, avec ce que tu as comparé : `{"G12": "aucun imprévu ouvert"}`, ou `{"G12": {"statut": "❌", "texte": "…"}}`. Toujours G11 et G12 ; sans `plan` ni `reprise`, aussi G7 à G9 ; à vélo, aussi G1 à G3 | carnet |
| `maintenus` | ❌ gardé → ⚠️, avec sa raison : `{"G8": "réduit par G3"}` | réponse de l'athlète, grille.md |
| `corriges` | corrections déjà faites : `[{"lignes": ["G7"], "texte": "sem. 5, sortie longue 1 h 40 → 1 h 35"}]` | passage précédent |

## Mode dégradé

Le script ne tourne pas (erreur Python, fichier absent, exécution de code coupée) : dis-le en une ligne, lis dans le référentiel les règles citées au tableau des sous-commandes, fais le calcul à la main, et marque chaque chiffre « calculé sans le script », dans le message comme au carnet.
