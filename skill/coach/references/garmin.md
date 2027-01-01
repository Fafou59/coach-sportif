# Séances Garmin : conventions et déroulé

Connecteur : missingmcp, qui fait tourner garmin_mcp sans modification (commit `a2ca5fc`, validé le 17/11/2026). Si un outil cité ici manque ou a changé de nom, dis-le et passe en mode dégradé (séances en texte). Repères de l'athlète (allures, FTP, bandes FC) : onglet Repères du carnet. Bornes des bandes FC et zones Coggan : référentiel 02 (règle 7, tableau B).

Sommaire : Séances prévues : carnet ou calendrier · Déroulé de création · Réponse au bloc GO · Modifier, déplacer, supprimer · Ménage de la bibliothèque · Nom des séances · Cibles · Gabarits `upload_workout` · Lectures utiles · Parcours et PacePro · Zones FC du compte · Exemples.

## Séances prévues : carnet ou calendrier

`get_scheduled_workouts` oublie des séances passées, faites ou non, sans message d'erreur ; plus rarement, une séance d'aujourd'hui ou à venir. Une réponse vide ne prouve donc pas que rien n'était prévu. Le carnet, c'est ici le tableau « Bloc en cours » de l'onglet Plan, sans les séances retirées.

| Jour | Le prévu se lit | Si les deux diffèrent |
|---|---|---|
| Hier et avant | Carnet | Séance du carnet absente de Garmin : elle était prévue, n'en parle pas comme d'une anomalie. Séance que seul Garmin montre, ou à une autre date : ajoute-la, ou prends la date de Garmin |
| Aujourd'hui | Calendrier et carnet | Séance du carnet absente du calendrier : faite si une activité du jour lui correspond, sinon encore à faire |
| Demain et après | Calendrier, comparé au carnet | Séance du carnet absente du calendrier : dis-le et demande à l'athlète avant d'en créer une autre ce jour-là |

Carnet sans tableau pour la période passée : prends le calendrier, dis qu'il peut être incomplet et demande à l'athlète ce qui manque.

## Déroulé de création

1. **Tableau de la semaine** en format B (jour, nom de séance) ; séance principale marquée ★. Avant lui, lis le calendrier avec `get_scheduled_workouts` **depuis aujourd'hui** jusqu'à la fin de la période, comparé au carnet (§ Séances prévues : carnet ou calendrier) : chaque séance déjà prévue ce jour-là ou après, quelle que soit son origine, figure dans le tableau (garder, retirer ou remplacer).
   - **Cibles** : une ligne sous le tableau avec chaque cible qui part dans ces séances (plafond FC, allure, % FTP). Le nom `R | EF 45'` ne montre pas son plafond.
   - **Séance à la carte à choisir** : chaque option proposée figure avec son jour et son nom complet, et passe la grille ; la recommandée est marquée, et le message de la grille est le sien.
2. Bloc ✅ **GO requis** en fin de message (format B) ; seul le mot « GO » de l'athlète valide. La liste couvre tout ce qui sera écrit, réglage du compte compris. Une ❓ qui décide du contenu d'une ligne se pose dans un message d'avant, sans bloc GO ; à côté du bloc restent le choix entre versions affichées et les ❓ dont la réponse laisse d'ordinaire la liste intacte.
3. **Trier la réponse** avant tout appel d'écriture : § Réponse au bloc GO.
4. **Créer** chaque séance avec `upload_workout` (renfo simple : `create_strength_workout`).
5. **Planifier** à sa date : `schedule_workout(workout_id, date)`, ou `schedule_week([{date, workout_id}])` qui renvoie aussi les ID d'entrées de calendrier.
6. **Relire** chaque séance avec `get_workout_by_id(id, raw=true)` : nom, sport, nombre de répétitions, cibles ; surtout l'unité `percent` des % FTP et l'ordre des bornes d'allure.
7. **Confirmer** à l'athlète : tableau de ce qui est créé, et toute anomalie corrigée ou restante.
8. **Carnet** dans le même message : relis `get_scheduled_workouts` d'aujourd'hui à la fin de la période, puis écris au Plan (bloc en cours et journal) les séances créées, retirées et restantes, telles que le calendrier les montre, avec l'**ID de séance** de chacune (colonne ID Garmin, à ajouter si le tableau ne l'a pas). Une séance planifiée que le calendrier relu ne montre pas s'écrit aussi, et tu le dis. Les lignes des jours passés restent.

N'utilise pas `push_workout_to_device` : le calendrier se synchronise seul, et chaque appel ajoute une copie sur la montre.

## Réponse au bloc GO

L'athlète a validé ce qu'il a vu : **tu écris seulement des lignes affichées, telles quelles**. Lis son message en entier, réponses aux ❓ comprises, puis prends la dernière ligne du tableau qui s'applique :

| Réponse | Exemple | Ce que tu écris |
|---|---|---|
| GO seul | « GO » | Toute la liste ; à la carte : l'option recommandée |
| GO + choix | « Moyenne, GO » | La liste, avec cette option affichée |
| GO + retrait | « GO sauf jeudi » | Les autres lignes. Remplacement retiré : l'ancienne séance reste, la nouvelle n'est pas créée |
| GO + changement | « GO, mais 1h20 dimanche » | **Rien**, même les lignes non touchées : liste corrigée, repassée à la grille, et nouveau bloc GO |

**Changement** : la liste à écrire ne serait plus celle affichée, parce qu'une ligne est modifiée (jour, contenu, durée, cible, réglage du compte) ou **ajoutée** (« GO, et ajoute du renfo samedi », « GO, et règle aussi mes zones FC »). Un chiffre donné par l'athlète en est un : 1h20 au lieu de 1h10 change aussi la description (glucides au-delà de 75 min) et le volume de la semaine. Une douleur, une maladie ou une contrainte apprise dans la réponse aussi, même sans demande ; traite-la d'abord (check.md, § 3). Dans le doute, c'est un changement.

Dis en une ligne que rien n'est encore écrit, et pourquoi. Le nouveau GO vaut pour toute la liste corrigée.

## Modifier, déplacer, supprimer

- **Déplacer** une séance de date : `reschedule_workout(scheduled_workout_id, date)`. L'ID d'entrée de calendrier se lit avec `get_scheduled_workouts` (champ `scheduled_workout_id`, différent de l'ID de séance). Pas de suppression.
- **Modifier** (contenu, durée, cible) : aucun outil ne modifie une séance. Supprime puis recrée, après une liste précise (séance retirée → séance qui la remplace) et un nouveau GO qui couvre les deux.
- **Supprimer** : `delete_workouts(ids)` d'abord avec `confirm=false` (aperçu), puis `confirm=true` après GO. C'est définitif.

### Ménage de la bibliothèque (bilan du dimanche)

Supprimer une séance de la bibliothèque retire probablement aussi toutes ses entrées passées du calendrier (une séance supprimée disparaît de toutes ses dates). D'où, dans l'ordre :
1. Le ménage vient **après** la comparaison prévu / fait du temps 1 ; le détail de la semaine est déjà dans le carnet.
2. Candidates : les séances de la semaine écoulée inscrites au carnet, chacune **identifiée par son ID de séance** (colonne ID Garmin), jamais par son nom : deux séances peuvent porter le même nom. ID absent du carnet : prends celui de `get_scheduled_workouts` s'il montre la séance à sa date ; sinon elle reste dans la bibliothèque, dis-le en une ligne.
3. Garde seulement celles qui n'ont **aucune occurrence future**, ni au calendrier ni au carnet (même ID aujourd'hui ou plus tard ; ligne du carnet sans ID : même nom) ; une séance encore prévue plus tard reste.
4. Tableau (séance, dernière date, « future : non ») dans le bloc ✅ GO requis du temps 2, puis `delete_workouts(ids)` aperçu (`confirm=false`) et confirmation (`confirm=true`). Les activités réalisées restent.

## Nom des séances

Format : `<sport> | <type> <durée> [contenu]` (256 caractères au plus, sinon Garmin tronque).

| Exemple | Sens |
|---|---|
| `R \| EF 45'` | Course, endurance fondamentale |
| `R \| EF 45' + 6×15" LD` | EF avec lignes droites |
| `R \| SL 1h30` · `V \| SL 2h` | Sortie longue course, vélo |
| `R \| Frac. 55' 5×5' @Seuil haut r:2'` | Fractionné : répétitions, allure nommée, récupération |
| `R \| Côtes 50' 8×1' r:descente` | Côtes |
| `R \| Test 30'` · `V \| Test FTP 1h` | Tests |
| `Renfo \| 30'` · `Mobilité \| 20'` | Renfo, mobilité |

- Allures : `@EF`, `@Seuil`, `@Seuil haut`, `@VMA`, allure objectif `@42K`, `@21K`, `@10K`, `@5K`. Jamais d'allure objectif en trail : on pilote à l'effort.
- `★` en fin de nom : séance principale. `(à la carte)` : l'option retenue.
- **Description** : objectif de la séance, consignes (effort, terrain, marche en côte), et au-delà de 75 min les glucides par heure (référentiel 09, règle 1).

## Cibles par type de séance

| Séance | Cible | Encodage |
|---|---|---|
| EF, sortie longue course | **Une seule cible** : bande FC Facile en bpm, plafond individualisé (une plage plus étroite observée dans les données est une observation, jamais une seconde cible) | ID 4 `heart.rate.zone`, `targetValueOne`/`Two` en bpm, **sans** `zoneNumber` |
| Fractionné sur le plat | Allure nommée ± 5 s/km (habitude de coach, non prouvée) | ID 6 `pace.zone`, bornes en **m/s** |
| Côtes, trail | Bande FC Seuil ou Au-dessus, ou pas de cible + effort perçu en description | ID 4 en bpm, ou ID 1 |
| Récupérations | Aucune | ID 1 `no.target` |
| Vélo avec capteur | % FTP (zones Coggan) | ID 2 `power.zone` + `targetValueUnit: {"unitKey": "percent"}` |
| Vélo sans capteur | Bande FC vélo en bpm | ID 4 en bpm |
| Renfo | Séries × répétitions | `create_strength_workout` ; `upload_workout` sport 5 pour charges et gainage en secondes |
| Mobilité | Aucune, étapes en temps | `upload_workout` sport 11 `mobility` (à tester à blanc ; repli : sport 6) |

Pièges :
- **Puissance : jamais l'ID 6.** La docstring de `upload_workout` le propose pour les watts, mais Garmin l'enregistre comme une allure. Toujours l'ID 2 `power.zone`.
- Sans l'unité `percent`, Garmin lit les bornes ID 2 comme des watts.
- FC : soit une plage en bpm, soit un `zoneNumber`, jamais les deux (Garmin efface la plage).
- Borne basse de la bande Facile : basse et large (≈ 60 % de la LTHR) ; seul le plafond compte.
- Allure : m/s = 1000 ÷ secondes par km (5'00/km = 300 s = 3,333 m/s). Mets la vitesse lente en `targetValueOne` et la rapide en `targetValueTwo`, puis vérifie l'ordre à la relecture (ordre à valider à la répétition à blanc).

**Échauffement et retour au calme** : pour les fractionnés et les tests, étapes au **bouton tour** (`conditionTypeId 1`, `lap.button`), durées indicatives en description (20' / 10'). Pas d'échauffement séparé pour une EF.

## Gabarits `upload_workout`

Codes : `stepTypeId` 1 échauffement, 2 retour au calme, 3 intervalle, 4 récupération, 5 repos, 6 répétition. `conditionTypeId` 1 bouton tour, 2 temps (s), 3 distance (m), 7 itérations, 10 répétitions (renfo). Sports : 1 course, 2 vélo, 5 renfo, 6 cardio, 11 mobilité. `stepOrder` est un compteur unique en profondeur : un bloc répété prend le numéro suivant et ses étapes continuent (bloc 2, enfants 3 et 4, retour au calme 5).

Les valeurs de cible des gabarits sont des emplacements ou des exemples de calcul : chaque cible réelle (plafond Facile, allure, % FTP) vient de l'onglet Repères du carnet.

**EF course, bande Facile** (`<plancher>` ≈ 60 % de la LTHR course, `<plafond>` = plafond Facile de l'onglet Repères, en bpm) :

```json
{"workoutName": "R | EF 45'", "description": "Endurance fondamentale. Tu dois pouvoir parler.",
 "sportType": {"sportTypeId": 1, "sportTypeKey": "running"},
 "workoutSegments": [{"segmentOrder": 1, "sportType": {"sportTypeId": 1, "sportTypeKey": "running"},
  "workoutSteps": [{"type": "ExecutableStepDTO", "stepOrder": 1,
   "stepType": {"stepTypeId": 3, "stepTypeKey": "interval"},
   "endCondition": {"conditionTypeId": 2, "conditionTypeKey": "time"}, "endConditionValue": 2700,
   "targetType": {"workoutTargetTypeId": 4, "workoutTargetTypeKey": "heart.rate.zone"},
   "targetValueOne": <plancher>, "targetValueTwo": <plafond>}]}]}
```

**Fractionné à l'allure** (exemple de calcul : 5 × 5' @Seuil haut, ici 4'12 ± 5 s/km → 3,891–4,049 m/s, récupération 2') :

```json
{"workoutName": "R | Frac. 55' 5×5' @Seuil haut r:2' ★",
 "description": "Séance principale. Échauffement 20' au bouton tour, retour au calme 10'.",
 "sportType": {"sportTypeId": 1, "sportTypeKey": "running"},
 "workoutSegments": [{"segmentOrder": 1, "sportType": {"sportTypeId": 1, "sportTypeKey": "running"},
  "workoutSteps": [
   {"type": "ExecutableStepDTO", "stepOrder": 1, "stepType": {"stepTypeId": 1, "stepTypeKey": "warmup"},
    "endCondition": {"conditionTypeId": 1, "conditionTypeKey": "lap.button"},
    "targetType": {"workoutTargetTypeId": 1, "workoutTargetTypeKey": "no.target"}},
   {"type": "RepeatGroupDTO", "stepOrder": 2, "stepType": {"stepTypeId": 6, "stepTypeKey": "repeat"},
    "numberOfIterations": 5, "endCondition": {"conditionTypeId": 7, "conditionTypeKey": "iterations"},
    "workoutSteps": [
     {"type": "ExecutableStepDTO", "stepOrder": 3, "stepType": {"stepTypeId": 3, "stepTypeKey": "interval"},
      "endCondition": {"conditionTypeId": 2, "conditionTypeKey": "time"}, "endConditionValue": 300,
      "targetType": {"workoutTargetTypeId": 6, "workoutTargetTypeKey": "pace.zone"},
      "targetValueOne": 3.891, "targetValueTwo": 4.049},
     {"type": "ExecutableStepDTO", "stepOrder": 4, "stepType": {"stepTypeId": 4, "stepTypeKey": "recovery"},
      "endCondition": {"conditionTypeId": 2, "conditionTypeKey": "time"}, "endConditionValue": 120,
      "targetType": {"workoutTargetTypeId": 1, "workoutTargetTypeKey": "no.target"}}]},
   {"type": "ExecutableStepDTO", "stepOrder": 5, "stepType": {"stepTypeId": 2, "stepTypeKey": "cooldown"},
    "endCondition": {"conditionTypeId": 1, "conditionTypeKey": "lap.button"},
    "targetType": {"workoutTargetTypeId": 1, "workoutTargetTypeKey": "no.target"}}]}]}
```

**Vélo en % FTP** (étape de 20' à 76–90 % FTP, tempo) : comme ci-dessus avec `sportTypeId 2 cycling` et, sur l'étape :

```json
"targetType": {"workoutTargetTypeId": 2, "workoutTargetTypeKey": "power.zone"},
"targetValueOne": 76, "targetValueTwo": 90, "targetValueUnit": {"unitKey": "percent"}
```

**Mobilité** : `sportType {"sportTypeId": 11, "sportTypeKey": "mobility"}`, étapes en temps, `no.target`.

**Renfo** : `create_strength_workout(name, exercises=[{name, sets, reps, rest_seconds, category}])`. `category` appartient au catalogue Garmin (SQUAT, LUNGE, DEADLIFT, PLANK…) ; `UNASSIGNED` et `OTHER` sont refusés. Gainage en secondes ou charge : `upload_workout` sport 5 avec `category`, `exerciseName`, `weightValue`, `weightUnit` et une fin en temps ou en répétitions.

## Lectures utiles

| Besoin | Outil | Remarque |
|---|---|---|
| Activités d'une période | `get_activities_by_date(start, end)` | Plage courte ; sans effort perçu |
| Détail d'une activité, effort perçu | `get_activity(id)` | `workout_rpe` sur 0–100 : divise par 10 |
| Répétitions d'un fractionné | `get_activity_splits(id)` ou `get_activity_typed_splits(id)` | Séance clé seulement |
| Temps par zone FC | `get_activity_hr_in_timezones(id)` | Bande Facile = Z1 + Z2 |
| Séances planifiées | `get_scheduled_workouts(start, end)` | Incomplet pour le passé : § Séances prévues : carnet ou calendrier |
| Sommeil, FC de repos, VFC nocturne | `get_sleep_summary_range(start, end)` | 90 nuits au plus ; un appel pour 28–30 j |
| VFC en tendance | `get_hrv_trend(start, end)` | 30 jours au plus |
| FC de repos d'un jour | `get_rhr_day(date)` | |
| Courses au calendrier | `get_calendar_events(start, end)` | Lecture seule |
| Parcours | `get_courses`, `get_course_details(id)` | Distance, D+, D−, points d'intérêt ; pas le tracé |
| Records | `get_personal_record` | Démarrage |
| Puissance-durée | `get_power_duration_curve` | Estimation de FTP |

Indicateurs propriétaires (Training Effect, charge Garmin, Body Battery, Training Readiness, statut VFC, VO2max, prédictions de course) : hors des messages sauf demande (SKILL.md). `get_training_load_trend` contient un ratio aigu/chronique que le référentiel n'utilise pas (fichier 03, règle 3).

## Parcours et PacePro

Le connecteur lit un parcours de Garmin Connect mais ne peut ni l'importer, ni l'envoyer à la montre, ni créer ou lire une stratégie PacePro. Profil fin : GPX déposé dans la conversation, analysé par du code. À J-7, le coach propose des réglages PacePro que l'athlète saisit lui-même dans l'app Garmin Connect, ou à défaut l'envoi du parcours sur la montre par l'athlète, étapes à l'appui. C'est une option, jamais une obligation.

## Zones FC du compte (Z1–Z5, analyse)

Optionnel. Lis d'abord `get_heart_rate_zones(sport)`, puis mets le réglage dans la liste du bloc GO : une ligne par sport, planchers Z1 à Z5 **avant → après**, et FC max si elle change. Revenir à d'anciennes zones est un réglage comme un autre : nouvelle liste, nouveau GO.

Après GO, un sport à la fois : `set_heart_rate_zones(sport="running" ou "cycling", calculation_method="custom_bpm", max_hr=…, zone_boundaries=[Z1, Z2, Z3, Z4, Z5])`, 5 planchers en bpm strictement croissants.
- Planchers Z2 à Z5 : ceux que donne `calcul.py zones` pour le sport (calculs.md), Friel en course, Coggan à vélo ; Z1 = plancher actuel conservé.
- **Ne passe jamais `resting_hr`** : cela coupe la mise à jour automatique de la FC de repos par Garmin.
- Relis le résultat renvoyé. Aucun effet sur les activités passées.

## Exemples de messages (format B)

Chiffres inventés pour montrer la forme ; les vrais viennent du carnet (onglet Repères) et de Garmin.

**Avant création :**

> ### Semaine du 24/11 à créer
> | Jour | Séance |
> |---|---|
> | Mer | `R \| EF 40' + 6×15" LD` |
> | Jeu | `R \| Frac. 45' 4×4' @Seuil r:2' ★` |
> | Ven | `Renfo \| 30'` |
> | Dim | `R \| SL 1h10` |
>
> Cibles : Facile ≤ 148 bpm (mer, dim) · Seuil 4'25–4'35 (jeu).
>
> **Verdict :** 4 séances, dans le budget (1 séance dure).
>
> ---
> ✅ **GO requis** — création et planification de ces 4 séances dans Garmin — Réponds « GO » pour valider.

**Avant suppression :**

> ### Séances à supprimer de la bibliothèque
> | Séance | Dernière date | Future ? |
> |---|---|---|
> | `R \| EF 45'` | 18/11 | non |
> | `R \| Frac. 50' 6×3' @VMA r:2' ★` | 20/11 | non |
>
> **Verdict :** semaine écoulée, déjà comparée au réalisé et notée dans ton carnet ; tes activités réalisées restent.
>
> ---
> ✅ **GO requis** — suppression de ces 2 séances de la bibliothèque (leurs entrées passées du calendrier disparaîtront aussi) — Réponds « GO » pour valider.

**GO avec un changement** (réponse de l'athlète : « GO, mais 1h20 dimanche ») :

> ### Semaine du 24/11, corrigée
> | Jour | Séance |
> |---|---|
> | Mer | `R \| EF 40' + 6×15" LD` |
> | Jeu | `R \| Frac. 45' 4×4' @Seuil r:2' ★` |
> | Ven | `Renfo \| 30'` |
> | Dim | `R \| SL 1h20` (au lieu de 1h10), avec 30 à 60 g de glucides par heure |
>
> Cibles : Facile ≤ 148 bpm (mer, dim) · Seuil 4'25–4'35 (jeu).
>
> **Verdict :** rien n'est encore écrit dans Garmin, car dimanche a changé ; 1h20 reste dans tes garde-fous.
>
> ---
> ✅ **GO requis** — création et planification de ces 4 séances dans Garmin — Réponds « GO » pour valider.

**Réglage du compte :**

> ✅ **GO requis** — zones FC course de ton compte, planchers Z1 à Z5 : 100 · 136 · 144 · 152 · 160 → 100 · 141 · 149 · 157 · 165 bpm — Réponds « GO » pour valider.

**Après création :**

> ### Créé dans Garmin
> | Jour | Séance | Relue |
> |---|---|---|
> | Mer | `R \| EF 40' + 6×15" LD` | ✅ |
> | Jeu | `R \| Frac. 45' 4×4' @Seuil r:2' ★` | ✅ allure 4'25–4'35 |
>
> **Verdict :** tout est planifié ; ta montre se synchronise seule.
