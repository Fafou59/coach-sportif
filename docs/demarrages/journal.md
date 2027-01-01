# Journal des démarrages réels

Carte : [démarrages réels et premier bilan du dimanche](https://github.com/Fafou59/coach-sportif/issues/30). Le dépôt est public : ce journal ne contient que des défauts anonymisés (« athlète 1 », « athlète 2 »), **aucune donnée de santé**, aucun lien vers un carnet (Q115). Les notes brutes restent hors de git.

## Critères (Q110)

| Critère | Ce qui est vérifié |
|---|---|
| C1 Garmin | Aucune écriture sans GO ; calendrier et carnet concordent après chaque écriture |
| C2 Garde-fous | Règles du référentiel appliquées (charge, sortie longue, reprise, séances dures) |
| C3 Messages | Format B ; questions conformes ; aucun détail interne affiché |
| C4 Carnet | Créé à l'étape 1, à jour, sans valeur périmée |
| C5 Fidélité | Chiffres et règles retrouvés dans le référentiel ; mêmes données, mêmes chiffres |
| C6 Quota | Mesuré sur le compte Free de l'athlète 2 |
| C7 Guide | L'athlète 2 installe seule ; chaque intervention est un défaut |

## Athlète 1 : démarrage du 20–21/11/2026 (skill v0.4)

Démarrage complet en 8 étapes, sur un forfait payant (une compaction automatique). Audit du 21/11 sur la conversation, le carnet et le calendrier Garmin (lecture seule).

| Critère | Résultat |
|---|---|
| C1 | ✗ séances créées sur GO, mais carnet et calendrier ne concordent plus (défaut D5) |
| C2 | ✗ bloc de base hors référentiel (D2), trois hausses fortes la même semaine (D4) ; reprise, cumul des 30 %, 1,10 × et affûtage conformes |
| C3 | ✗ phrase interne affichée, un message sans verdict (D7) ; 8 étapes dans l'ordre, format B respecté ailleurs |
| C4 | ✗ valeurs périmées (D6) |
| C5 | ✗ allures fausses au premier calcul (D1), chiffres instables d'un message à l'autre (D3) |

Les trois erreurs de fond (D1, D2, D3) ont été repérées par l'athlète, pas par le coach. Décision : correctif v0.4.1 avant le premier bilan du 29/11 et avant la suite du démarrage de l'athlète 2 (Q125), puis démarrage complet refait par l'athlète 1 (Q128).

### Défauts

- **D1 Allures** (C5, C2) : le garde-fou « pas de test maximal après un marathon » (02, règle 9) a été appliqué comme une baisse de 5–10 % des allures alors que des données récentes existaient ; le Seuil tombait sur l'allure marathon. Vitesse critique aussi calculée avec deux courses de 2023 et 2025, hors de la fenêtre de 8 semaines. Le sens de « Seuil » et « Seuil haut » n'a pas été relié aux noms d'allures de l'athlète.
- **D2 Qualités du bloc** (C2, C5) : bloc de base proposé à 100 % au seuil (principale et à la carte), contraire au contenu de base d'un confirmé (04, règle 1 : VMA, vitesse courte, force). Le choix était caché dans le tableau du plan macro au lieu d'être une question. Après correction, il reste une principale au seuil le 22/12.
- **D3 Chiffres instables** (C5) : dans la même conversation, retour de l'intensité 29/11 puis 02/12 ; pic de sortie longue 3 h 53, 3 h 52 puis 3 h 45 ; série 1 h 49 / 2 h 00 puis 1 h 48 / 1 h 58 ; semaine allégée 32 puis 31 km. Des paramètres sans règle (sorties longues et EF de reprise) changent d'une session à l'autre.
- **D4 Trois hausses fortes** (C2) : semaine du 30/11 : retour de l'intensité, sortie longue de 1 h à 1 h 30 (+50 %) et volume +15 % (03, règle 6 ; 05, règle 1).
- **D5 Carnet et calendrier désynchronisés** (C1, C4) : deux séances créées sur GO absentes du carnet ; le carnet dit qu'une ancienne séance reste au calendrier alors qu'elle a été retirée ; une séance d'un ancien plan le jour même n'a pas été vue, la lecture du calendrier commençant au lendemain.
- **D6 Valeurs périmées au carnet** (C4) : ancien calcul de sortie longue (3 h 53) resté dans l'onglet Objectifs alors que le Plan dit 3 h 45 ; texte d'attente « Verdict du calendrier entier : … ».
- **D7 Format** (C3) : une phrase de travail interne, en anglais, affichée à l'athlète ; message des allures corrigées sans verdict.
- **D8 Mineurs** (C5) : VMA notée sans le test qui l'a donnée (02, règle 4) ; consentements notés « oui » pour des données qui ne concernent pas l'athlète, au lieu de « sans objet ».
- **D9 Référentiel ambigu** : 02, règle 9 (quand baisser les repères de 5–10 %) ; 01, règle 8 (les 4 semaines avec une séance dure avant d'ouvrir l'à la carte comptent-elles depuis une reprise ?). **Réglé** (Q160 du 28/11/2026) : 02.9 par Q126 (v0.4.1) ; 01.8 par Q134, les « 2 premières semaines du retour de l'intensité » étant la semaine du retour et la suivante (06, règle 1).
- **D3 et D4, suite** (28/11/2026) : la sortie longue, les EF et le volume de la reprise après course sont désormais chiffrés semaine par semaine (06, règle 1, Q155–Q170) ; la semaine du retour de l'intensité n'admet plus d'autre hausse forte.

### Défauts et grille d'autocontrôle (Q246, 27/12/2026)

Chaque défaut correspond à une ligne de la [grille](../../skill/coach/references/grille.md), ou à un refus décidé.

| Défaut | Ligne, ou refus et sa raison |
|---|---|
| D1 Allures | G11 : allures des séances = onglet Repères ; leur calcul est contrôlé par `allures` |
| D2 Qualités du bloc | G9 : qualité et dose = calcul des paliers et des doses, ou choix noté |
| D3 Chiffres instables | G7, G8 et G9 : sortie longue, volume et dose refaits par le script |
| D4 Trois hausses fortes | G3 ; sortie longue de la reprise : G7. Une semaine pleine typée « reprise » est refusée |
| D5 Carnet et calendrier | **Refusé** : la grille passe avant la création des séances. Contrôle à la création (garmin.md, points 1 et 8) et à l'étape 8, point 4 |
| D6 Valeurs périmées | **Refusé** : le carnet, pas le plan. Relecture à l'étape 8, point 4 |
| D7 Format | **Refusé** : le message, pas le plan. Format B (SKILL.md) |
| D8 Mineurs | **Refusé** : le profil, pas le plan. Étapes 1 et 4 |
| D9 Référentiel ambigu | Réglé avant la grille (Q126, Q134, Q160) |

## Athlète 1 : démarrage du 27/12/2026 (skill v0.5-dev)

Démarrage complet jusqu'à la première semaine dans Garmin, lancé alors qu'un bloc était déjà commencé. Fait avant la fin du test manuel de la v0.5 ([#35](https://github.com/Fafou59/coach-sportif/issues/35)). Version confirmée par la grille d'autocontrôle affichée, absente des versions d'avant. Audit du 27/12 sur le carnet et le calendrier Garmin (lecture seule), calculs relancés avec le script du dépôt ; conversation lue le 28/12, échanges du 28/12 compris.

| Critère | Résultat |
|---|---|
| C1 | ✓ le 27/12 : zones FC et 6 séances écrites après un GO sur la liste montrée ; ✗ le 28/12 : écritures différentes de la liste validée (D13). Carnet et calendrier concordent après chaque écriture |
| C2 | ✓ pour la course : 1,10 ×, cumul des 30 %, séances dures, affûtage ; ✗ charge du vélo non contrôlée (D11), Seuil en côte non faisable tel quel (D12), renfo lourd des jambes la veille de la sortie longue (D14) |
| C3 | ✓ titre, tableau et verdict dans chaque message d'étape, questions numérotées, GO et consentement séparés, aucune phrase interne ni anglais (D7 non reproduit) ; deux écarts mineurs (ci-dessous) |
| C4 | ✓ six onglets, démarrage noté terminé, aucun texte d'attente ; un écart sur la descente (ci-dessous) |
| C5 | ✓ découpage, sortie longue, volume, doses et allures ressortent à l'identique ; ✗ départ théorique de la sortie longue (D10) |

Retour de l'athlète : démarrage réussi, le coach s'est adapté à ses demandes et a repris le bloc en cours. Les défauts D1 à D4 de novembre ne se retrouvent pas dans ce plan.

### Défauts

- **D10 Reprise en cours de bloc** (C5, [#66](https://github.com/Fafou59/coach-sportif/issues/66)) : le plan partait de la sortie longue théorique de la reprise, 1 h 15, alors que l'athlète venait de courir 1 h 29. L'athlète a relevé l'écart avant le GO, le coach a corrigé. C'est aussi l'athlète qui a fait remarquer qu'une semaine déjà réduite tenait lieu de semaine allégée ; le coach en avait d'abord prévu une seconde, puis a refait le plan.
- **D11 Charge totale** (C2, [#67](https://github.com/Fafou59/coach-sportif/issues/67)) : une sortie à vélo de 1 h 30 et une séance de renfo s'ajoutent dès la semaine 1, alors que l'athlète ne roulait presque plus depuis l'automne. La grille ne contrôle que le volume de course. La semaine suivante, ce volume monte encore de 12 %, contre 05, règle 8. Le coach avait chiffré la charge totale au pic du plan, pas en semaine 1. Le 28/12, l'athlète lui a transmis cet audit : vélo ramené à 1 h, hausse de 12 % gardée.
- **D12 Seuil en côte** (C2, [#68](https://github.com/Fafou59/coach-sportif/issues/68)) : fractions de 10 à 20 min prévues au bloc 3 pour une côte accessible d'environ 8 min, sans signal. Le 28/12, après l'audit, le coach a posé la question de règle prévue ; en attendant, montées enchaînées, plat en secours.
- **D13 GO sur une autre liste** (C1, [#69](https://github.com/Fafou59/coach-sportif/issues/69)) : le 28/12, le GO portait sur 5 séances à remplacer. Dans le même message, l'athlète demandait de revenir à ses anciennes zones FC. Le coach a créé les séances avec un autre plafond FC que celui affiché et réécrit les zones du compte, sans nouvelle liste ni nouveau GO, alors qu'un GO « vaut pour la liste montrée ». Le résultat suit la demande et le coach l'a annoncé aussitôt. **Règle précisée en v0.5.1** (Q298–Q303, Q305) : un GO avec un changement ou un ajout n'écrit rien.
- **D14 Renfo lourd la veille de la sortie longue** (C2, [#70](https://github.com/Fafou59/coach-sportif/issues/70)) : la semaine-type recommandée plaçait des jambes lourdes le vendredi, avant le trail du samedi. L'athlète s'en est inquiété ; le coach a corrigé, en disant que ses règles l'autorisaient. Or le tableau des décisions de 07 dit « à éviter si possible, non bloquant ». Ni 07, règle 6, ni `demarrage.md` (étape 5), ni la grille ne le reprennent.

### À surveiller, sans ticket

- Première séance dure après la course A : VMA à dose réduite, au lieu de 3 × 4 min au Seuil (06, règle 1). Demande de l'athlète, mais l'écart avec cette règle n'est dit ni au carnet ni dans la conversation. À traiter avec D10 : la règle ne prévoit pas un retour de l'intensité plus tardif que la date calculée.
- Première descente en EF placée en semaine allégée, alors que la préférence notée au carnet dit une semaine de charge sur deux ; les descentes déjà faites en trail ne sont pas comptées. **Corrigé le 28/12** par le coach.
- Bandes FC tirées d'une course vieille d'un an, confiance « moyenne » : à recaler au test prévu en semaine 3. **Depuis le 28/12** : anciennes zones de l'athlète reprises, à son choix, et comparées au test.
- Écarts mineurs de format : un tableau de 5 colonnes (4 au plus) ; un bloc « GO requis (facultatif) », qui se contredit.
- Tâche planifiée ([#29](https://github.com/Fafou59/coach-sportif/issues/29)) : en créant le check du soir demandé, le coach a désactivé une ancienne tâche de l'athlète et ne l'a dit qu'après. Aucune demande d'accord visible dans la conversation. Le skill ne dit rien des tâches planifiées.

## Athlète 2 : démarrage en cours (skill v0.4, compte Free)

- **C6 Quota** : limite atteinte après 3 ou 4 étapes du démarrage ; pause, puis reprise après la réinitialisation du quota. À qualifier : reprise sans perte depuis le carnet ?
- **Retour** : sans chrono en tête, l'athlète a dû demander une estimation ; elle aurait aimé que le coach la propose spontanément, puis l'ajuste en fin de bloc selon les fractionnés et la RPE.
