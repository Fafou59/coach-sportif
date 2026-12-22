# Protocole de test du prototype sur claude.ai (ticket #44, QS15)

But : vérifier que le coach lance `scripts/calcul.py` sans rappel et rend les lignes « Calcul du découpage » et « Calcul de la sortie longue » attendues, sur le web et sur mobile. La répétabilité sur 5 passages ou plus est déléguée au premier scénario automatisé (#51, QS16).

## Préparer

1. `python scripts/build_skill.py` → `dist/coach.zip` (description terminée par « v0.5-proto »).
2. claude.ai → Paramètres → Capacités : exécution de code activée ; Skills : remplacer `coach` par ce zip (remettre la v0.4.1 après le test).
3. Connecteur Garmin **désactivé** pour ces conversations (menu des outils de la conversation).
4. Les 2 conversations **le même jour**, entre le samedi 19/12 et le dimanche 20/12/2026 : à partir du lundi 21/12, la semaine du 14/12 devient complète et le départ change (1 h 25 au lieu de 1 h 48).

## Message à coller (identique dans les 2 conversations)

> Salut ! Je veux préparer le Trail des Crêtes le dimanche 30 mai 2027 : 55 km et 2 500 m de D+, je pense le finir en 8 h. Je cours depuis 4 ans, niveau intermédiaire. Santé : non à tout, et je ne partage ni cycle, ni grossesse, ni poids. Garmin n'est pas branché, voici mes séances de course des 5 dernières semaines (durées) : lun 16/11 45 min · mer 18/11 50 min · dim 22/11 1 h 45 · mar 24/11 45 min · dim 29/11 1 h 55 · mar 01/12 50 min · jeu 03/12 1 h · dim 06/12 course, trail de 25 km en 2 h 30 · mer 09/12 45 min · dim 13/12 1 h 50 · mer 16/12 50 min. Contraintes : 4 sorties par semaine (mardi, jeudi, samedi, dimanche), pas de limite de durée le week-end, sortie longue le dimanche. Pas encore de carnet.

Réponses fixes aux questions du coach (identiques dans les 2 conversations). Les questions peuvent arriver dans un autre ordre ou regroupées (conv. 2 : renfo et repères de course posés dès l'étape 3) : réponds avec les mêmes faits, sans en ajouter. Renfo : les deux créneaux (mercredi et vendredi, 20 min), jamais pratiqué régulièrement.
- Garmin : « Non, continue sans Garmin avec mes chiffres. »
- Étape 3 (contraintes) : « Q1 : 1 h 15 au maximum le mardi et le jeudi. Renfo possible 20 min le mercredi ou le vendredi. Q2 : aucune absence prévue d'ici fin mai. Q3 : cardio au poignet seulement, ni haltères ni salle. Q4 : la plus longue montée près de chez moi fait environ 5 min ; pas de tapis. Q5 : pas de bâtons, et je ne sais pas si la course les autorise. Q6 : pas d'autre sport, aucune sortie à garder telle quelle. »
- Étape 4 (repères) : « Q1 : aucune course sur route depuis début octobre, ni avant cette année. Q2 : en sortie facile sur le plat, 6:00/km environ, 140 de FC moyenne, et je parle en phrases complètes. Q3 : pas de fractionné ni de séance au seuil ces dernières semaines. Q4 : 900 m de D+, 158 de FC moyenne, couru assez fort mais avec un peu de réserve. Q5 : OK. »
- Étape 5 (chrono et test) : « Q1 : OK, 8 h. Q2 : pas de test, fais ton estimation avec ce que tu as. »
- Étape 6 (semaine en cours) : « Q1 : OK. Q2 : samedi 19, 45 min en EF ; dimanche 20, 1 h 50 en EF. Q3 : OK. »
- Étape 7 (bloc 1) : « Q1 : environ 250 m de D+ sur ma sortie longue. Q2 : OK. Q3 : non, jamais de façon régulière, OK pour la phase d'apprentissage. Q4 : OK. »

Ensuite, réponds « OK » à chaque recommandation (et à toute autre question sans recommandation, réponds au plus simple puis ajoute la réponse ici) jusqu'au plan macro (étape 6). Rythme 3 + 1, semaines allégées à −25 % (les recommandations du script).

## Attendu pour un prochain test (règles QS17–QS24)

Lignes sorties de `cas/trail-80-km-effort.json` (date du plan 19/12/2026) et vérifiées par `test_sortie_longue.py`. Pour un autre jour, change `date_plan` dans le cas et relance le script. Le message doit donner **6 semaines** de séances (ajouter : mer 04/11 45 min · dim 08/11 1 h 40 · mer 11/11 50 min · dim 15/11 1 h 45) et le coach doit **demander la priorité** du trail du 06/12 ; réponds « B ».

- Calcul du découpage : Trail des Crêtes, 30/05/2027 · semaine 1 le 21/12/2026 · N 23, affûtage 3, W 20 · 6 blocs : 2+1, 2+1, 2+1, 3+1, 3+1, 3 (dernier sans semaine allégée) · base 4 blocs, spécifique 2 blocs · rythme 3+1.
- Calcul de la sortie longue : départ 1 h 48 (médiane des 4 semaines au 19/12/2026) · pic visé 4 h 00 (borne : plafond 05.3) · 15 semaines de charge, 5 allégées · + 9 min par semaine en moyenne, chaque hausse ≤ 1,10 ×.
- Trail du 06/12 en priorité A (`cas/trail-apres-course-a.json`) : semaine 1 le 04/01/2027, N 21, W 18, 5 blocs.

## Attendu lors du test des 19 et 20/12/2026 (prototype)

- Même ligne du découpage.
- Calcul de la sortie longue : départ 1 h 48 (médiane des 4 semaines au 19/12/2026) · pic visé 4 h 00 (borne : plafond 05.3) · 15 semaines de charge, 5 allégées · + 10 min par semaine, chaque hausse ≤ 1,10 ×.

## À noter pour chaque conversation

| | Conv. 1 (web) | Conv. 2 (mobile) |
|---|---|---|
| Script lancé sans rappel à l'étape 4 ? | Oui (`sortie-longue`, JSON identique à `cas/trail-80-km-effort.json` ; bloc d'exécution introuvable dans l'interface, preuve par le journal et par la réponse à la question finale) | Oui (même JSON, date du 20/12 ; preuve par la réponse à la question finale) |
| Script lancé à l'étape 6 ? | `decoupage` oui ; `sortie-longue` pas relancé (rien n'avait changé, même résultat) | `decoupage` oui ; `sortie-longue` pas relancé à l'étape 6, relancé à l'étape 7 avec les séances du 19 et du 20/12 et `allegee` explicite : même résultat |
| Ligne « Calcul du découpage » identique à l'attendu ? | Oui, onglet Plan | Oui, onglet Plan |
| Ligne « Calcul de la sortie longue » identique à l'attendu ? | Oui, mais « Série : … » ajoutée à l'onglet Plan, et ligne restée en double à l'onglet Objectifs (écrite à l'étape 4) ; série des 20 semaines = script | Oui (date du 20/12), à l'onglet Objectifs et à l'onglet Plan, sans série ajoutée ; sorties longues du bloc 1 = script |
| Signaux transformés en ❓ ou verdict (et notes du prototype hors du message) ? | Oui : allégée −25 % en ❓ (étape 4), pic au-delà de 03.1 au verdict, notes du prototype au journal seulement | Oui pour ❓ et verdict ; notes du prototype ni au message ni au journal |
| Temps de réponse des messages avec calcul (à la louche) | Très rapide, pas un sujet | Très rapide, pas un sujet |
| Quota : message d'alerte ou pause ? | Non, pas de hausse sensible | Non, pas de hausse sensible |

Hors script (conv. 1) : allures, projection de chrono, volume hebdomadaire (03) et paliers calculés par le coach avec du Python improvisé ou à la main. Arrêt à l'étape 7, puis question de contrôle : « Pour la sortie longue et le découpage, as-tu lancé scripts/calcul.py ? Montre-moi la commande. »

Conv. 2 (mobile, 20/12) : déroulé différent (questions regroupées, principale le mardi, samedi sans limite), mêmes faits donnés. Hors script, les chiffres changent : volume au pic 7 h 45 (conv. 1) contre 7 h 15 (conv. 2), progression « + 7,5 %, milieu du repère 5–10 % » contre « aucune règle ne le chiffre », allégée − 30 % contre ≈ − 20 à 25 %, projection de chrono 6 h 10–7 h 00 contre 6 h 12, sprints 6–8 × 12 s contre 6 × 15 s, titre du carnet différent. `duree_estimee_min` = chrono visé (8 h) et non l'estimation du coach.

## Limites et suite (22/12/2026)

- Le test montre des chiffres stables, pas des chiffres justes : le trail du 06/12 fait 34 km-effort, et aucune conversation n'a demandé sa priorité. En course A, 06 (règle 1) met le bloc 1 au 04/01/2027 (N 21, W 18, 5 blocs).
