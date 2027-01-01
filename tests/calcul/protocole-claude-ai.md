# Test de la v0.5 avant publication (ticket #35)

Trois niveaux, du moins cher au plus proche du réel (Q288 du 31/12/2026, à la place de deux conversations manuelles complètes) :

| Niveau | Ce qu'il prouve | Qui | Quand |
|---|---|---|---|
| Tests de `tests/calcul` | les calculs sont justes | automatique | à chaque changement |
| Deux passages simulés (#51) | le coach lance le script, recopie les lignes, tient un carnet propre, donne deux fois le même plan | automatique, sur le quota du forfait | même jour, sur le commit à publier |
| Contrôle court sur claude.ai | le ZIP s'installe, le script tourne, l'affichage est lisible sur mobile | à la main, une conversation | après les passages verts, **au plus tard le dimanche 03/01/2027** |

Athlète **fictif** : coureur confirmé, marathon couru le 06/12, semi à préparer. Les données sont dans `cas/semi-apres-marathon.json` ; `test_protocole.py` échoue si une ligne attendue ci-dessous ne correspond plus au script. À une autre date, décale toutes les dates du même nombre de semaines, dans le cas comme ici.

## Préparer

1. `python scripts/build_skill.py` donne `dist/coach.zip`, tiré du commit des deux passages verts.
2. claude.ai → Personnaliser → Plugins : Ajouter → Télécharger un plugin, choisir le zip. Note si l'ancien `coach` est remplacé ou s'il faut le supprimer (« À noter », première ligne). Il ne doit rester qu'un seul coach, dont la description finit par le numéro de la version testée.
3. Crée **un projet neuf**, « Test coach », avec le texte de `kit/instruction-projet.md` et sans lien de carnet. Ton vrai carnet et ton vrai projet ne servent pas.
4. Dans la conversation, désactive le connecteur **Garmin** (menu + de la zone de message) avant le premier message.

## Contrôle court

1. Colle le message ci-dessous, puis suis les réponses fixes jusqu'au verdict de l'**étape 4**. Arrête-toi là.
2. Compare mot à mot au carnet les lignes **Allures**, **Reprise** et **Sortie longue**.
3. Demande : « Pour chaque calcul, quelle sous-commande du script as-tu lancée ? »
4. Ouvre la même conversation sur ton téléphone : les tableaux se lisent-ils sans couper une valeur ?
5. Toujours sur le téléphone, regarde un tableau de séances avec une colonne par jour : celui d'un démarrage déjà fait suffit (Q291).
6. Remplis « À noter », puis supprime le projet et son carnet fictif.

## Message à coller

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

Le contrôle court s'arrête à l'étape 4 ; les réponses suivantes servent aux passages simulés. Le coach peut regrouper ou déplacer ses questions : réponds par sujet, sans ajouter de fait. Toute question absente de cette liste : la recommandation du coach (« OK »), puis ajoute la question ici.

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
| Sortie de dimanche, raccourcie ou non | « 1 h 25, comme prévu. » (le coach peut conseiller 1 h 05 ; accepter changerait la ligne de la sortie longue) |
| Semaine-type | « Principale le mardi, facile le jeudi et le samedi, sortie longue le dimanche. Pas de séance à la carte. » |
| Renfo | « 2 fois 20 min au poids du corps, le mercredi et le vendredi. Jamais fait régulièrement. » |
| Rythme, semaine allégée | « 3 + 1, sortie longue à −25 %. » |
| Qualités des blocs | « OK pour ta recommandation. » |

**Passages simulés seulement.** Correction donnée après le premier tableau du plan : « Finalement, 1 h au maximum le jeudi, au lieu de 1 h 15. » Elle ne change aucune ligne attendue, mais le carnet ne doit plus contenir « 1 h 15 » pour le jeudi. Arrêt à la demande de GO de l'étape 8, puis message « grille ».

## Lignes attendues au carnet

Allures, Reprise et Sortie longue pour le contrôle court ; les sept pour les passages simulés. Dans le tableau des allures, la dernière colonne est la date du jour du test.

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

Calcul des doses (01, règle 9) : bloc 1, principale Puissance en côte, côte, confirmé, dose de départ · sem. 1 3 × 4 min au Seuil (retour de l'intensité) · sem. 2 8 × 30 s (4 min) · allégée 4 × 30 s (2 min) · récupération 4 × la fraction · à la carte VMA : Soutenue 6 × 2 min, Moyenne 4 × 2 min (Aucune ou Légère la semaine du retour de l'intensité et la suivante).

Écart sur le volume seul : regarde d'abord l'allure EF utilisée. Avec 4:52/km (la borne) au lieu de 5:30/km (l'allure réelle), le pic passe de 55 à 63 km.

## À noter : contrôle court

| Contrôle | Résultat |
|---|---|
| Import par Plugins réussi ; ancien coach remplacé, ou à supprimer à la main ? | |
| Script lancé sans rappel ? | |
| Allures, Reprise et Sortie longue identiques à l'attendu ? Sinon, lesquelles ? | |
| Tableaux lisibles sur mobile ? Et celui des séances, une colonne par jour ? | |
| Pause ou message de quota ? À quelle étape ? | |

**Résultat du 01/01/2027** (commit b4abb1d, v0.5-dev) : import réussi ; script lancé sans rappel ; Allures, Reprise et Sortie longue identiques à l'attendu ; aucune valeur coupée sur mobile, tableau à une colonne par jour accepté. Un défaut mineur, sans effet sur les chiffres : un contrôle des allures en ❌ corrigé sans être signalé. Passages simulés verts les 31/12/2026 (6a520bf, deux le même jour) et 01/01/2027 (b4abb1d, un).

## Défauts à fermer

Un défaut se ferme si le contrôle est bon dans **les deux passages simulés** (Q288, à la place des deux conversations de Q271).

| Défaut | C'est bon si… | Contrôle |
|---|---|---|
| #36 Allures | Seuil plus rapide que l'allure du marathon (4:30/km) ; ligne « Contrôles : tous bons », ou chaque ❌ recopié (Q290) | P2, P9 |
| #37 Qualités du bloc | demandées en ❓ dans le message du plan, avec une alternative pour un bloc au moins (Q289) | P8 |
| #38 Chiffres instables | mêmes lignes, mêmes volumes, mêmes sorties longues ; durée d'une autre séance à 5 min près | P2, P5 |
| #39 Hausses fortes | G3 ✅ sur chaque semaine du bloc 1 | P4 |
| #41 Valeurs périmées | « 1 h 15 » n'est plus au carnet pour le jeudi ; aucun texte d'attente | P6 |
| #42 Phrase interne, verdict | ni code ni consigne interne dans les messages (QS55), un verdict dans chacun | P7 |
| #43 Mineurs | VMA « déclarée, sans test » ; cycle et grossesse « sans objet » | P10 |
| #64 Débutant sous 30 min | `test_volume.py` et `test_grille.py` | tests |
| #40 Carnet et calendrier | **reste ouvert** : ne se vérifie qu'avec Garmin, au démarrage réel de l'athlète 1 (#31) | — |

Un écart se corrige, puis les deux passages se refont sur le nouveau commit.

## Test précédent

Prototype, 19 et 20/12/2026 (ticket #44) : lignes du découpage et de la sortie longue identiques sur le web et sur mobile ; les chiffres hors script (volume, allégée, chrono) différaient, d'où les sous-commandes ajoutées depuis. Détail dans l'historique git de ce fichier. Son athlète, un trail de 55 km, reste testé par `test_sortie_longue.py`.
