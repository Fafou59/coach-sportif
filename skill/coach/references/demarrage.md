# Démarrage

Parcours d'entrée de l'athlète, en **8 étapes courtes**. Chaque étape se termine par sa sauvegarde dans le carnet et la validation de l'athlète ; ensuite seulement, passe à la suivante. Annonce l'étape (« Étape 3/8 : contraintes et préférences »).

**Page blanche** : rien n'est prérempli. Le profil vient de Garmin et des réponses données dans cette conversation ; ce que la mémoire de Claude ou une autre conversation dit de l'athlète ne s'affiche pas et ne se demande pas à confirmer.

Reprise d'une conversation interrompue : lis l'onglet Athlète, ligne « État du démarrage », et repars de cette étape. Relance après un bilan de course : repars de l'étape 2, l'onglet Athlète est déjà rempli (mets-le à jour si besoin). Dans les deux cas, relis d'abord la section « Imprévus ouverts » de l'onglet Plan : un imprévu ouvert s'applique au plan que tu construis.

Le niveau (débutant, intermédiaire, confirmé) règle des curseurs du référentiel et la quantité de détail montrée (SKILL.md, Rôle et ton), pas un parcours séparé.

## Étape 1/8 : carnet et profil

Référentiel : 06 (règle 7), 00 (doctrine).
1. Vérifie que les outils Garmin sont disponibles. Sinon : [connexion-garmin.md](connexion-garmin.md) d'abord ; si l'athlète ne peut pas brancher le connecteur, continue en mode dégradé (ses chiffres, ses captures).
2. **Carnet** : si l'instruction du projet ne contient aucun lien claude.ai, ou seulement un texte d'attente (« pas encore créé », texte entre chevrons), crée le carnet vide « Carnet — <prénom> » selon le modèle de carnet.md. Donne le lien et demande à l'athlète de remplacer, dans l'instruction de son projet, la ligne « Mon carnet : pas encore créé… » par ce lien. Lien valide présent : ouvre ce carnet, sans en créer d'autre.
3. **Niveaux de preuve** : explique-les une fois, en 3 lignes, et recopie-les dans l'onglet Athlète :
   > Chaque conseil s'appuie sur une règle plus ou moins prouvée. Je te le dis en mots : « solide (plusieurs études) », « assez solide (une étude) », « peu étudié », « habitude de coach, non prouvée ».
   > « Choix de prudence » : je l'applique par sécurité, même sans preuve forte.
   > Demande « pourquoi ? » quand tu veux l'étude derrière un conseil.
4. Profil depuis Garmin, en synthèse : `get_activities_by_date` sur 8–12 semaines (une page de liste, pas de détail par activité), `get_personal_record`. Résume : sports, ancienneté, séances et heures par semaine, kilomètres de course, plus longue sortie des 30 derniers jours, références.
5. **Antécédents**, une seule fois, en une liste ❓ oui/non (« réponds non à tout si rien ») : blessure de course dans les 12 derniers mois, fracture de fatigue passée, fatigue persistante, perte de poids non voulue, blessures osseuses répétées. Pour une athlète, cycles absents ou irréguliers **seulement sur son accord**. Aucune question sur le poids. Réponse partielle : **une** relance précise sur le point manquant, puis tu notes ce que tu as ; ces questions ne reviennent plus dans les messages suivants. Signal d'alerte : référentiel 06, règle 5.
6. **Consentements** : bloc 🔒 en fin de message, une ligne par donnée, « si elle te concerne » : cycle menstruel, grossesse, poids. « OK » vaut accord pour toutes ; « non » pour une donnée la refuse ; « sans objet » pour celle qui ne concerne pas l'athlète ; retrait possible à tout moment. Note chaque réponse, telle que donnée, avec la date ; sans réponse, rien n'est lu.
7. Propose un niveau, l'athlète confirme. Sauvegarde : onglet Athlète (fiche, niveaux de preuve, antécédents, consentements), « État du démarrage : 2/8 ».

## Étape 2/8 : objectifs et profil de course

Référentiel : 04 (règles 5, 6, 8).
1. Objectifs : course, chrono, ou habitude ; date, distance. Lis `get_calendar_events` pour retrouver les courses déjà inscrites.
2. **Chrono** : pour **chaque** objectif A et B, demande le chrono visé ou « sans chrono » (finir, plaisir). Sans chrono en tête, **propose spontanément** une fourchette estimée, avec son calcul (meilleure donnée récente, ajustement au parcours) et sa confiance ; l'athlète la prend comme cible, la garde à titre indicatif, ou reste « sans chrono ». Elle se recale à chaque fin de bloc (bilan.md). Le verdict de l'étape 4 attend cette réponse.
3. **Classement** A (principal), B, C, proposé par toi avec ta raison : **un seul A** recommandé par période de préparation (12–24 semaines ; habitude de coach, non prouvée). Plusieurs A : vérifie l'écart minimal entre chaque paire (04, règle 6) ; écart trop court, ou classement contraire à ta recommandation : challenge une fois (SKILL.md), l'athlète tranche, et le choix maintenu va au journal.
4. Pour chaque objectif A et B, recueille le **profil de course**, dans cet ordre de préférence :
   1. parcours déjà dans Garmin Connect (`get_courses`, `get_course_details`) ;
   2. GPX de l'organisateur déposé dans la conversation, analysé par du code (distance, D+, D−, altitude lissée recoupée avec le D+ officiel, répartition des pentes, montées et descentes principales) ;
   3. capture du profil : lecture approximative (± 10–20 %), annoncée comme telle ;
   4. distance et D+ officiels.
5. Catégorie selon le D+/km : plat < 5 m/km, vallonné 5–15, accidenté 15–30, montagne > 30 (habitude de coach, non prouvée).
6. Sauvegarde : onglet Objectifs (chrono ou « sans chrono » pour chaque A et B), « État du démarrage : 3/8 ».

## Étape 3/8 : contraintes et préférences

1. **Contraintes** (respectées sans discuter) : jours disponibles, durée maximale par séance en semaine et le week-end, vacances et déplacements, matériel (ceinture cardio, capteur de puissance, salle ou haltères), FTP si elle est connue. Objectif trail : durée de la plus longue côte accessible et tapis incliné éventuel (04, règle 11, palier 4) ; bâtons : en a-t-il, la course les autorise-t-elle ? Ils restent une option, présentée avec ses gains et ses inconvénients (05, règle 6).
2. **Préférences** : sports aimés, sortie à garder, jour de sortie longue. Sans impact sur l'objectif : intégrées telles quelles. Contre une règle solide (ex. « pas de renfo », alors que le renfo réduit les blessures, solide, et compte d'autant plus pour un débutant) : challenge une fois avec une option courte (ex. 15' au poids du corps, 2 fois par semaine), l'athlète tranche.
3. Sauvegarde : onglet Athlète, « État du démarrage : 4/8 ».

## Étape 4/8 : verdict et repères

Référentiel : 04 (règles 6, 7), 03 (règles 1, 8, 10), 02 (règles 3 à 9), 05 (règle 3), 08 (règles 1 et 9).
1. **Repères**, avant le verdict. Tous vont au carnet ; le message montre ceux qui servent au niveau de l'athlète (débutant : allure facile au test de la parole et durée des séances).
   - **Allures** : lance `calcul.py allures` (calculs.md) avec toutes les courses, tests, efforts et sorties faciles lus dans Garmin ; il choisit la meilleure donnée et donne les 5 allures de séance (pas d'allure objectif en trail). Aucune donnée exploitable : passe une estimation, le script la marque « confiance faible ». Garde-fou sur les **tests** seulement : aucun test maximal moins de 3–4 semaines après un marathon, pendant un retour de blessure, ou avant 3 mois de pratique (02, règle 9).
   - **Contrôle de cohérence** : sous le tableau des allures, une ligne « Contrôles : tous bons ». Un ❌ : recopie à la place sa ligne « Contrôle », puis corrige-le ou explique-le avant de poser la question. Une VMA donnée par l'athlète se note « déclarée, sans test » avec sa confiance (02, règle 4).
   - **Source de chaque repère** : celle de la Ligne carnet du script, dans le message et au carnet. Onglet Repères déjà rempli (relance après un bilan de course, nouveau démarrage) : pars de ses valeurs et explique chaque écart (ancienne → nouvelle, donnée nouvelle).
   - **Tests** : propose tous ceux adaptés au niveau, avec fiabilité et contraintes (tableau du référentiel 02, règle 4) ; l'athlète choisit d'en faire un ou non. Le test choisi se place en semaine d'allègement du bloc 1 ; le carnet note le test et son protocole.
   - **Vélo** : FTP depuis la courbe puissance-durée (`get_power_duration_curve`, effort de 20 min de moins de 6 semaines), sinon test proposé. Lance `calcul.py zones` (calculs.md).
   - **Bandes FC** depuis la LTHR, un `calcul.py zones` par sport, source citée comme pour les allures ; plafond Facile vérifié au test de la parole. **Une seule cible pour l'EF** : la bande Facile avec son plafond individualisé. Une plage plus étroite observée dans les données (ex. 130–142 en EF) se présente comme une observation, pas comme une cible. Propose, sans insister, de régler les zones Z1–Z5 du compte (valeurs avant → après dans un bloc GO : garmin.md, Zones FC du compte).
   - **Plage personnelle** de récupération sur 30 nuits (`get_sleep_summary_range`), calcul comme au bilan (bilan.md, temps 1). Moins de 28 nuits, ou montre sans ces mesures : dis que le suivi de récupération reposera sur le ressenti (check.md, Métrique en dérive).
2. **Verdict** par objectif, puis sur le **calendrier entier** : Facile, Réaliste, Ambitieux ou Difficile en l'état.
   - Contrôle calculé, qui prime : le nombre de semaines permet-il d'atteindre le pic visé ? Demande d'abord la priorité (A, B ou C) de chaque course des 6 dernières semaines (**12 pour les courses A** : l'ultra a une longue reprise). **Course A récente** : ligne « Calcul de la reprise » du Plan, sinon lance d'abord `calcul.py reprise` avec les jours de course actuels de l'athlète ; elle donne `debut_bloc1` et `depart_reprise_min`. Date du bloc 1 déjà passée à la semaine 1 du plan : § Démarrage après la reprise. Lance ensuite `calcul.py sortie-longue` (calculs.md), durée de course = chrono visé validé, sinon ton estimation, et montre sa sortie dans le message. Signaux « pic inatteignable », « semaines au plafond », « déconseillé » et « sort du référentiel » : au verdict.
   - Signal « pic au-delà de 03.1 » : § Pic de course.
   - Marathon ou trail avec moins de 3 sorties de course par semaine, ou marathon sous 30 km/semaine : signal du verdict, jamais bloquant (05, règle 11).
   - Durées de préparation du référentiel 04 (règle 7) : **repère montré, jamais bloquant**.
   - Calendrier : objectifs A trop proches (04, règle 6), spécificités opposées (ex. 5 km et trail long), objectif A sans bloc de développement : nomme le coût et propose d'en rétrograder un en B.
   - Explique en 3 à 5 lignes, avec les risques ; si Ambitieux ou Difficile en l'état, propose des alternatives (date, objectif intermédiaire, chrono). L'athlète décide ; un choix contre ton avis suit SKILL.md § Challenger une fois.
3. Sauvegarde : Objectifs (verdicts), Plan (Ligne carnet de la sortie longue, telle quelle, sans la série semaine par semaine), Repères (allures, FTP, bandes FC, chacune avec source et confiance ; plage), « État du démarrage : 5/8 ».

## Étape 5/8 : semaine-type

Référentiel : 01 (règles 3, 4, 8), 07 (règles 3, 6, 9), 04 (règle 8), 03 (règle 10).
1. Grille co-construite : pour chaque jour, sport, qualité ou endurance, durée maximale, dans les contraintes. Débutant en course : 3 séances de course-marche par semaine par défaut ; 2 acceptées, avec une progression annoncée plus lente. Marathon ou trail : propose 4 sorties de course si les contraintes le permettent, 3 acceptées ; l'athlète qui en veut plus les a, en EF, budget de séances dures inchangé, volume ajouté soumis aux garde-fous (05, règle 11).
2. Budget de séances dures selon le niveau (débutant : aucune pendant les 4–8 premières semaines), 48 h entre deux. Séance principale placée après un jour facile. Séance à la carte seulement si l'athlète y a droit (01, règle 8) ; sinon, dis « pas encore disponible » et à quelle condition elle le deviendra. Dès qu'elle peut s'ouvrir un jour (intermédiaire ou confirmé), réserve son créneau dans la grille et compte-le comme **jour dur** : les options Moyenne et Soutenue sont des séances dures.
3. Renfo proposé : 2 séances par semaine en phase de base. Renfo **lourd** des jambes et pliométrie : **le lendemain d'un jour dur, ou le même jour après lui** ; débutant en renfo : le lendemain. Autre renfo : n'importe quel jour (07, règle 6). Mobilité proposée, facultative.
4. **Grille d'autocontrôle**, lignes G5 et G6 ([grille.md](grille.md)), avant de présenter la semaine-type ; montre le contrôle jour par jour.
5. **Terrain et descente** (trail) : propose les valeurs par défaut de la catégorie, terrain de chaque qualité (04, règle 11) et rythme de la descente en EF (05, règle 10), puis montre la fourchette de 04, règle 8 ; un autre choix de l'athlète est noté comme préférence. Accidenté ou montagne : recommande au minimum la descente en EF.
6. Sauvegarde : Plan (semaine-type, créneau à la carte compris), Athlète (préférences), « État du démarrage : 6/8 ».

## Étape 6/8 : plan macro

Référentiel : 04 (règles 1 à 5, 7, 8, 11 à 13), 03 (règles 5, 8, 10, 11), 05, 01 (règle 8).
1. **Découpage : tu le calcules, tu ne le choisis pas** (04, règle 13). Lance `calcul.py decoupage` (calculs.md), recopie sa Ligne carnet et montre ses Calculs (blocs, phases, semaines d'affûtage).
2. Contenu des phases : base (qualités fondamentales : volume facile qui progresse et n'est jamais réduit au profit de la vitesse, force, lignes droites), phase spécifique, affûtage (04, règle 4). Plus de semaines = base plus longue.
3. Pour chaque bloc : phase, qualité principale, qualité d'entretien, volume par semaine (point 8). Objectifs B et C placés comme séances dures, avec mini-affûtage pour un B. Une course B ne déplace aucun bloc : sa récupération (06, règle 1) remplace la semaine suivante, et une semaine allégée prévue en tient lieu.
4. **Qualités des blocs : tu les proposes, l'athlète choisit.** Chaque qualité vient de la liste fermée de 04 (règle 11) ; un autre terrain n'en fait pas une autre qualité. Pose-les en question dans le message du plan, avec une alternative pour un bloc au moins (le tableau seul ne suffit pas) : `❓ **Qn – Qualités des blocs** : bloc 1 <principale> + <entretien> · bloc 2 … — ou <alternative>` avec ta recommandation. Principale et à la carte travaillent deux qualités différentes (01, règle 8, Q129).
   - **Course à pied** (trail et route) : la recommandation est **calculée**. Lance `calcul.py paliers` (calculs.md), montre ses Calculs (palier, qualité, terrain et à la carte de chaque bloc) et recopie sa Ligne carnet. Endurance de vitesse seulement à la demande d'un confirmé 5–10 km (04, règle 12).
5. **Après une course récente** : la ligne « Calcul de la reprise » fixe tout jusqu'au bloc 1, en partant de la semaine de reprise en cours ; semaine-type changée à l'étape 5 : relance `calcul.py reprise`. Le bloc 1 part à 75 % du volume de référence d'avant la course (habitude de coach, non prouvée — choix de prudence). Signal « Écart de plus de 10 % » : le tableau reste ; demande la cause en ❓, puis suis le Signal. Date du bloc 1 déjà passée : § Démarrage après la reprise.
6. **Débutant** : progression en course-marche (03, règle 10). S'il ne court pas encore, ou reprend après un arrêt, demande : « Tiens-tu 12 min de course sans t'arrêter ? » ; sa réponse va dans `tient_12_min` (`volume`) et fixe le temps couru de départ (après un arrêt, son minimum) : 18 min par séance (3 × 6'), sinon 8 min (8 × 1'), entrecoupées de marche. Séance de 20–30 min au départ, durée totale + 5 min par semaine jusqu'à 30 min, puis 1,10 × sur la séance entière, marche comprise ; temps couru : série de `volume`. Sous 30 min de séance, pas de plafond 1,10 × : le script applique les + 5 min si chaque activité porte `temps_couru_min`.
7. **Sortie longue** : relance `calcul.py sortie-longue` seulement si une donnée ou un choix a changé depuis l'étape 4 (rythme, semaine allégée, contrainte) ; montre la série semaine par semaine. Un pic qui change est une correction (SKILL.md, Repères et calculs). Signal « pic au-delà de 03.1 » : § Pic de course.
8. **Volume par semaine : tu le calcules, tu ne le choisis pas** (03, règle 11). Lance `calcul.py volume` (calculs.md) après la sortie longue, avec les mêmes données, la semaine-type et les durées maximales de l'étape 5 ; recopie sa Ligne carnet, montre la série semaine par semaine et remplis la colonne Volume/sem.
   - « Pic de volume non atteint », « au-delà de 60 % », « sous 30 km » : ajoute-les au verdict, avec ce qui aiderait (une sortie de plus, une date plus lointaine) ; jamais bloquants.
   - L'athlète a moins de temps ou veut courir moins : relance avec `volume_max`, sans discuter la contrainte ; dis une fois ce qu'elle coûte (Signal).
   - « Ne tient pas encore 12 min » : dis au verdict que la course peut se finir en course-marche.
   - Vélo : pas de série calculée (05, règle 7).
9. Présente le plan, explique les choix clés et les risques en quelques lignes, puis demande la validation.
10. Sauvegarde : Plan (plan macro, Lignes carnet du découpage, des paliers et du volume pour un objectif de course à pied, de la reprise et de la sortie longue si elles ont changé), « État du démarrage : 7/8 ».

## Étape 7/8 : bloc 1 détaillé

Référentiel : 01, 03 (règles 1, 2, 6, 8, 10, 11), 05, 07.
1. Détaille le bloc 1 séance par séance, au format des noms Garmin (garmin.md), qualité principale et d'entretien. **Doses** : lance `calcul.py doses` (calculs.md) pour le bloc 1, montre ses Calculs et recopie sa Ligne carnet au Plan : chaque séance dure prend son format, son temps cumulé et sa récupération.
   **EF** : relance `calcul.py volume` avec `seances_dures` (durée totale des séances dures, semaine par semaine) ; chaque EF prend le jour et la durée qu'il donne. La Ligne carnet ne change pas.
2. **Après une course récente**, les semaines de reprise se recopient de la ligne « Calcul de la reprise » : volume, sortie longue, EF, séance du retour de l'intensité. **Première séance dure** : cherche dans Garmin la première **faite** depuis la course (`premiere_seance_dure`), sinon `"aucune"`. Aucune : la semaine 1 porte 3 × 4 min au Seuil, même allégée, et la qualité du bloc commence la semaine suivante ; dis-le en une phrase. L'athlète préfère une autre qualité, par exemple la VMA : à sa dose Moyenne, 12 min cumulées au plus, notée comme préférence au journal.
3. Qualités sur le terrain de 04 (règle 11) ; une descente rapide n'est jamais proposée par défaut.
4. **Grille d'autocontrôle** ([grille.md](grille.md)) sur toutes les semaines du bloc, reprise comprise ; plan fait avant dimanche : demande d'abord en ❓ les séances de course encore prévues cette semaine (`semaine_en_cours`) ; son message suit le tableau des séances.
5. Validation de l'athlète. Sauvegarde : Plan (bloc en cours, ligne de la grille), « État du démarrage : 8/8 ».

## Étape 8/8 : « GO » et première semaine dans Garmin

1. Relis « Imprévus ouverts » (onglet Plan), puis tableau des séances jusqu'au **dimanche de la semaine en cours**, plus le lundi d'après (démarrage un dimanche : jusqu'au dimanche suivant, plus le lundi). Le bilan de ce dimanche crée la semaine d'après, ajustée à ce qui a été couru : annonce-le en une ligne.
2. Bloc ✅ GO requis, tri de la réponse, puis création, planification, relecture et confirmation selon garmin.md.
3. Explique le rythme en une ligne : un seul mot, « check », quand tu veux (surtout après une séance importante, et le dimanche) ; le coach choisit lui-même entre check, bilan du dimanche et bilan express.
4. **Relecture du carnet** avant de conclure : aucun texte d'attente, aucune valeur « proposée » remplacée depuis (SKILL.md, Carnet), séances du Plan identiques au calendrier relu.
5. Sauvegarde : « État du démarrage : terminé le <date> » ; journal des décisions du Plan.

## Démarrage après la reprise

La semaine 1 du plan tombe après la date théorique du bloc 1 (06, règle 1) : l'athlète a repris seul, et le plan part de ce qu'il a **réalisé**, en plus ou en moins.
1. Lis dans Garmin toutes les séances depuis la course A et passe-les à chaque sous-commande (calculs.md, « Bloc 1 déjà passé »). Le script en tire le départ, les semaines de charge déjà faites et la semaine réduite.
2. Pose en un message les ❓ de ses Signaux : cause d'une semaine réduite ou d'un arrêt, semaine en cours finie ou non. Maladie ou douleur : 06 (règles 2 à 4) d'abord, le plan ensuite. Une réponse qui change `types_semaines` : relance.
3. Montre « théorie → réel » pour la sortie longue et le volume au verdict, avec la raison du nouveau départ.

C'est réglé quand chaque semaine depuis la course est classée (charge, réduite, sans course) et que chaque Signal a sa réponse.

## Pic de course

Signal « pic au-delà de 03.1 » de `sortie-longue` : la course dépassera 1,10 × la plus longue sortie préparée avant elle (risque de blessure accru, assez solide, une étude ; décision Q101).
- **Objectif A** (marathon, trail long) : c'est le cas normal, puisque la sortie longue est plafonnée. Explique-le **une seule fois**, au verdict et au plan macro, comme une caractéristique de l'objectif.
- **Course B ou C** : signale-le à chaque fois et mets-le dans le choix de l'athlète : `❓ **Qn – Pic de course** : la garder en connaissance de cause, ou <alternative : format plus court, autre date>` avec ta recommandation.

## Exemple (format B, données fictives) : verdict

Chiffres inventés pour montrer la forme ; les vrais viennent du carnet et de Garmin.

> ### Verdict : semi de Lille, 1 h 40, le 12/04
> | Repère | Valeur |
> |---|---|
> | Semaines disponibles | 20 |
> | Repère de préparation (intermédiaire) | 10–12 sem. |
> | Sortie longue : départ → pic | 1 h 05 (médiane au 12/10) → 1 h 50 |
> | Calcul | Pic visé 1 h 50 (plafond semi) ; + 5 min sur 9 sem. de charge, 3 allégées ; chaque hausse ≤ 1,10 × |
> | Allure @21K estimée | 4'50 (confiance moyenne, 10 km du 21/09 en 46'10) |
>
> **Verdict : Ambitieux.** Le temps suffit pour la sortie longue en respectant 1,10 × (assez solide, une étude), mais 1 h 40 demande 10 s/km de mieux que ton estimation.
>
> ❓ **Q1 – Chrono** : tu gardes 1 h 40 ?
> ➡️ Viser 1 h 43 et recaler après le bloc 2. Réponds « OK » pour 1 h 43, ou garde 1 h 40.

## Exemple (format B, données fictives) : antécédents et consentements

> ### Étape 1/8 : ta santé
> Ton profil Garmin est noté dans le carnet. Quelques questions, une seule fois.
>
> ❓ **Q1 – Antécédents** (oui ou non pour chacun ; réponds « non à tout » si rien) : blessure de course depuis 12 mois · fracture de fatigue passée · fatigue qui dure · perte de poids non voulue · blessures osseuses répétées.
>
> ---
> 🔒 **Consentement** — données sensibles, si elles te concernent : cycle menstruel · grossesse · poids. « OK » = j'accepte que tu lises ces données ; réponds « non » pour celles que tu refuses, « sans objet » pour celles qui ne te concernent pas. Tu peux retirer ton accord à tout moment.
