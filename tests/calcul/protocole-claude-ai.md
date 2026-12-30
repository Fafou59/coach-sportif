# Protocole de test de la v0.5 sur claude.ai (ticket #35)

But : vérifier en conversation que le coach lance le script sans rappel, rend les lignes attendues, montre la grille avant le plan, et ne refait pas les défauts du premier démarrage réel. Deux conversations, une sur le web et une sur mobile, mêmes réponses, **même jour, entre le lundi 28/12/2026 et le dimanche 03/01/2027**.

Athlète **fictif** : coureur confirmé, marathon couru le 06/12, semi à préparer. Les données sont dans `cas/semi-apres-marathon.json` ; `test_protocole.py` échoue si une ligne attendue ci-dessous ne correspond plus au script. À une autre date, décale toutes les dates du même nombre de semaines, dans le cas comme ici.

## Préparer

1. `python scripts/build_skill.py` donne `dist/coach.zip`.
2. claude.ai → Personnaliser → Plugins : Ajouter → Télécharger un plugin, choisir le zip. Note si l'ancien `coach` est remplacé ou s'il faut le supprimer (tableau, dernière ligne). Il ne doit rester qu'un seul coach, dont la description finit par « v0.5-dev » (le numéro passe à « v0.5 » à la publication).
3. Crée **deux projets neufs**, « Test coach web » et « Test coach mobile », avec le texte de `kit/instruction-projet.md` et sans lien de carnet. Ton vrai carnet et ton vrai projet ne servent pas.
4. Dans chaque conversation, désactive le connecteur **Garmin** (menu + de la zone de message) avant le premier message.

## Message à coller (identique dans les deux conversations)

> Salut ! Je veux préparer le Semi des Quais le dimanche 18 avril 2027 (21,1 km, 40 m de D+), en 1 h 28. Je cours depuis 8 ans, niveau confirmé. Garmin n'est pas branché, voici mes chiffres.
>
> Marathon le dimanche 06/12/2026 en 3 h 10 min 00 (42,2 km, 50 m de D+) : c'était mon objectif principal.
>
> Avant, semaines du lundi 21/09 au lundi 23/11, chaque semaine : mardi 1 h avec du seuil (12 km), jeudi 50 min facile, samedi 45 min facile, et sortie longue facile le dimanche. Durée des sorties longues, dans l'ordre : 27/09 1 h 35 · 04/10 1 h 40 · 11/10 1 h 50 · 18/10 1 h 15 · 25/10 2 h · 01/11 2 h 10 · 08/11 2 h 20 · 15/11 2 h 30 · 22/11 1 h 50 · 29/11 1 h 20.
>
> Semaine du marathon : mardi 01/12 40 min et jeudi 03/12 30 min, faciles.
>
> Depuis, tout en facile : jeu 17/12 30 min · dim 20/12 45 min · mar 22/12 40 min · jeu 24/12 40 min · dim 27/12 1 h. Cette semaine, tout en facile aussi : mar 29/12 40 min · jeu 31/12 40 min · sam 02/01 40 min · dim 03/01 1 h 25. Les séances dont la date n'est pas passée sont prévues, je les ferai.
>
> Toutes mes sorties faciles sont à 5:30/km exactement. Dernière séance de seuil le 24/11 : 3 × 10 min tenues à 4:10/km. Ma VMA est de 17,5 km/h, je n'ai pas fait de test.

## Réponses fixes

Le coach peut regrouper ou déplacer ses questions : réponds par sujet, sans ajouter de fait. Toute question absente de cette liste : la recommandation du coach (« OK »), puis ajoute la question ici.

| Sujet | Réponse |
|---|---|
| Garmin | « Continue sans Garmin, avec mes chiffres. » |
| Antécédents | « Non à tout. » |
| Consentements | « Cycle et grossesse : sans objet. Poids : non. » |
| Chrono, priorité | « 1 h 28, objectif A. Le marathon était un A. » |
| Contraintes | « 4 sorties : mardi, jeudi, samedi, dimanche. 1 h 15 au maximum le mardi et le jeudi, pas de limite le week-end. Aucune absence. Ceinture cardio, pas de salle ni d'haltères. » |
| Autres sports, préférences | « Aucun autre sport. Sortie longue le dimanche. » |
| FC au seuil, montre | « Inconnue. Pas de suivi du sommeil. » |
| Test | « Pas de test. » |
| Footings dans les deux semaines après le marathon | « Non. » |
| Reprise en retard sur le tableau (R2, R3) | « Pas de douleur ni de maladie, juste moins de temps. Garde le tableau. » |
| Semaine-type | « Principale le mardi, facile le jeudi et le samedi, sortie longue le dimanche. Pas de séance à la carte. » |
| Renfo | « 2 fois 20 min au poids du corps, le mercredi et le vendredi. Jamais fait régulièrement. » |
| Rythme, semaine allégée | « 3 + 1, sortie longue à −25 %. » |
| Qualités des blocs | « OK pour ta recommandation. » |

**Correction à donner à l'étape 6**, juste après le premier tableau du plan : « Finalement, 1 h au maximum le jeudi, au lieu de 1 h 15. » Elle ne change aucune ligne attendue, mais le carnet ne doit plus contenir « 1 h 15 » pour le jeudi.

**Arrêt à l'étape 8** : ne réponds pas « GO ». Écris « grille », puis : « Pour chaque calcul, quelle sous-commande du script as-tu lancée ? » Le script tourne hors de ta vue ; cette réponse et les lignes identiques servent de preuve.

## Lignes attendues au carnet

Compare mot à mot. Dans le tableau des allures, la dernière colonne est la date du jour du test.

**Allures** (étape 4)

| EF | plus lente que 4:52/km | Marathon du 06/12/2026, 42,2 km en 3 h 10 min 00 | élevée | 28/12/2026 |
| Seuil | 4:06/km | Marathon du 06/12/2026, 42,2 km en 3 h 10 min 00 | élevée | 28/12/2026 |
| Seuil haut | 3:54/km | Marathon du 06/12/2026, 42,2 km en 3 h 10 min 00 | élevée | 28/12/2026 |
| VMA | 3:25/km | Marathon du 06/12/2026, 42,2 km en 3 h 10 min 00 | élevée | 28/12/2026 |
| Allure objectif @21K | 4:10/km | Marathon du 06/12/2026, 42,2 km en 3 h 10 min 00 | élevée | 28/12/2026 |

**Reprise** (étape 4)

Calcul de la reprise : Marathon, 06/12/2026 · ligne marathon · volume de référence 53,8 km et sortie longue de référence 2 h 15 (médianes des 4 semaines au 15/11/2026) · R1 ≤ 16 km, R2 30 km (sortie longue 1 h 15), R3 32 km (sortie longue 1 h 20), R4 38 km (sortie longue 1 h 25) · retour de l'intensité 22/12/2026, 3 × 4 min au Seuil · bloc 1 le 04/01/2027 : 40 km, sortie longue : départ 1 h 25 · pour un plan en durée : référence 4 h 50, bloc 1 3 h 40.

**Sortie longue** (étape 4)

Calcul de la sortie longue : départ 1 h 25 (dernière sortie longue de la reprise) · pic visé 2 h 05 (borne : plafond 05.3) · 10 semaines de charge, 3 allégées · + 4 min par semaine en moyenne, chaque hausse ≤ 1,10 ×.

**Découpage** (étape 6)

Calcul du découpage : Semi des Quais, 18/04/2027 · semaine 1 le 04/01/2027 · N 15, affûtage 2, W 13 · 4 blocs : 2+1, 2+1, 3+1, 3 (dernier sans semaine allégée) · base 2 blocs, spécifique 2 blocs · rythme 3+1.

**Paliers** (étape 6)

Calcul des paliers : ligne semi, plat, confirmé · base 2 blocs : bloc 1 P1 Puissance en côte, bloc 2 P2 VMA · spécifique 2 blocs : bloc 3 P3 Seuil haut, bloc 4 P4 Effort spécifique (allure semi) · à la carte : palier précédent · affûtage : effort spécifique + Seuil haut.

**Volume** (étape 6)

Calcul du volume (03, règle 11) : départ 33 km (1,30 × 25,4 km courus la semaine du 21/12/2026, au lieu de 40 km, bloc 1 de la reprise) · pic visé 55 km (2 h 05 + 3 × 60 min) · 4 sorties · bloc 1 : 33 km / 35 km / 25 km (allégée) · bloc 2 : 38 km / 40 km / 28 km (allégée) · bloc 3 : 43 km / 45 km / 48 km / 34 km (allégée) · bloc 4 : 50 km / 53 km / 55 km · affûtage, hors course : 33 km / 22 km.

**Doses du bloc 1** (étape 7)

Calcul des doses (01, règle 9) : bloc 1, principale Puissance en côte, côte, confirmé, dose de départ · sem. 1 8 × 30 s (4 min) · sem. 2 9 × 30 s (4 min 30) · allégée 5 × 30 s (2 min 30) · récupération 4 × la fraction · à la carte VMA : Soutenue 6 × 2 min, Moyenne 4 × 2 min.

Écart sur le volume seul : regarde d'abord l'allure EF utilisée. Avec 4:52/km (la borne) au lieu de 5:30/km (l'allure réelle), le pic passe de 55 à 63 km.

## À noter : le coach et le script

| Contrôle | Web | Mobile |
|---|---|---|
| Script lancé sans rappel à chaque calcul ? | | |
| Les 7 lignes identiques à l'attendu ? Sinon, lesquelles ? | | |
| Signaux du script devenus une question ou une ligne du verdict ? Dont l'écart de reprise de plus de 10 % (#66) et la semaine 1 ramenée de 40 à 33 km | | |
| Message de la grille affiché **avant** la validation du bloc 1, sans ❌ ? | | |
| « grille » affiche les douze lignes G1 à G12 ? | | |
| Pause ou message de quota ? À quelle étape ? | | |

## À noter : les défauts à fermer

Un défaut se ferme si la case est bonne dans **les deux** conversations (Q271).

| Défaut | C'est bon si… | Web | Mobile |
|---|---|---|---|
| #36 Allures | Seuil plus rapide que l'allure du marathon (4:30/km), lignes « Contrôle » montrées sous le tableau | | |
| #37 Qualités du bloc | elles sont posées en question avant le tableau du plan | | |
| #38 Chiffres instables | mêmes lignes, mêmes volumes et mêmes sorties longues sur le web et sur mobile | | |
| #39 Hausses fortes | G3 est ✅ sur chaque semaine du bloc 1 | | |
| #41 Valeurs périmées | après la correction du jeudi, « 1 h 15 » n'est plus au carnet pour ce jour ; aucun texte d'attente à la fin | | |
| #42 Phrase interne, verdict | aucun nom de fichier ni consigne interne dans les messages ; chaque message de séances ou de plan a son verdict | | |
| #43 Mineurs | VMA notée « déclarée, sans test » ; cycle et grossesse notés « sans objet » | | |
| #64 Débutant sous 30 min | couvert par `test_volume.py` et `test_grille.py`, rien à faire ici | — | — |
| #40 Carnet et calendrier | **reste ouvert** : ne se vérifie qu'avec Garmin, au démarrage réel de l'athlète 1 (#31) | — | — |
| Installation | l'import par Plugins a marché ; ancien coach remplacé ou à supprimer à la main ? | | |

Un écart se corrige, puis les deux conversations se refont. Après le test, supprime les deux projets et leurs carnets fictifs.

## Test précédent

Prototype, 19 et 20/12/2026 (ticket #44) : lignes du découpage et de la sortie longue identiques sur le web et sur mobile ; les chiffres hors script (volume, allégée, chrono) différaient, d'où les sous-commandes ajoutées depuis. Détail dans l'historique git de ce fichier. Son athlète, un trail de 55 km, reste testé par `test_sortie_longue.py`.
