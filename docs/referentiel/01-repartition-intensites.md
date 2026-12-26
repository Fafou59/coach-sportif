# 01 — Répartition des intensités

Ce fichier fixe comment le coach répartit le temps d'entraînement entre facile, modéré et dur, combien de séances dures il programme et comment il les espace. Il utilise le modèle en 3 intensités de Seiler, nommées comme les bandes FC (CONTEXT) pour ne pas les confondre avec les zones Z1–Z5 de Garmin : **Facile** (sous le 1er seuil, SV1/LT1), **Seuil** (entre les seuils), **Au-dessus** (au-dessus du 2e seuil, SV2/LT2/vitesse critique) (décision du 17/11/2026). Les correspondances avec les zones détaillées sont dans le fichier 02.

## Règles

**1. Majorité du volume en bande Facile**
- **Règle** : programmer la grande majorité du temps d'entraînement en endurance facile (bande Facile), quel que soit le modèle choisi.
- **Valeur par défaut** (révisée le 16/11/2026) : la répartition est un **indicateur suivi au bilan, pas une règle bloquante**. Repère : ≈ 80/20 (temps en bande Facile / hors bande Facile) au-dessus de 5 h/semaine, jusqu'à 70/30 en dessous. Le temps en bande Facile se lit dans Garmin comme le temps en Z1 + Z2 (Friel en course, Coggan à vélo), pas dans la seule Z1 (17/11/2026). Alerte seulement si le temps Au-dessus dépasse 30 % plusieurs semaines de suite. Sous ≈ 7 séances/semaine, compter en **temps**, pas en pourcentage de séances. Les contraintes réelles sont le budget de séances dures (règle 3), l'écart entre séances dures (règle 4) et la progression (fichier 03).
- **Indice** : B (principe, chez l'élite) — règle ; C (repères 80/20 et 70/30, alerte Au-dessus > 30 %) — indicateur.
- **Niveau de preuve** : Moyen chez l'élite (études descriptives convergentes, ≈ 75–90 % du temps en bande Facile). **Non démontré chez l'amateur** : chez des récréatifs, 77 % contre 40–46 % du temps en bande Facile donnent des gains similaires à court terme (Muñoz 2014, Festa 2020), sans données sur les blessures ni sur une saison. Voir `recherches/seance-complementaire-et-tests.md`.
- **Sources** : Seiler & Kjerland, 2006, *Scand J Med Sci Sports*, doi:10.1111/j.1600-0838.2004.00418.x ; Seiler, 2010, *IJSPP*, doi:10.1123/ijspp.5.3.276 ; Casado et al., 2022, *IJSPP*, doi:10.1123/ijspp.2021-0435.

**2. Modèle par défaut : pyramidal ; polarisé en option**
- **Règle** : utiliser une répartition pyramidale (Facile > Seuil > Au-dessus) en phase de base et pour les amateurs. Passer éventuellement à une répartition plus polarisée (peu de Seuil, Au-dessus un peu plus présent) dans les 6–8 semaines avant l'objectif, chez les athlètes confirmés.
- **Valeur par défaut** : pas de répartition cible en trois bandes ; la répartition se suit en indicateur (règle 1). À titre descriptif seulement, les études décrivent le pyramidal autour de 80 / 15 / 5 % du temps (Facile / Seuil / Au-dessus) et le polarisé autour de 80 / 5 / 15 % (retiré comme cible le 17/11/2026).
- **Indice** : A (équivalence des deux modèles, Rosenblat 2025) — règle ; C (polarisé en phase spécifique, Filipas) — valeur de départ.
- **Niveau de preuve** : Moyen.
  - Stöggl & Sperlich (2014) et Rosenblat (2019) trouvent un avantage au polarisé face au « seuil » ou au « haut volume ».
  - La méta-analyse de Silva Oliveira (2024) ne trouve un avantage qu'en VO2max, surtout pour les interventions < 12 semaines et les athlètes très entraînés, et aucun sur la performance en contre-la-montre.
  - La méta-analyse sur données individuelles de Rosenblat (2025) ne trouve aucune différence globale entre polarisé et pyramidal. Dans une analyse en sous-groupe, le pyramidal semble plus favorable aux récréatifs.
  - Filipas (2022) observe que l'enchaînement pyramidal puis polarisé donne les meilleurs résultats.
- **Sources** :
  - Stöggl & Sperlich, 2014, *Front Physiol*, doi:10.3389/fphys.2014.00033
  - Rosenblat et al., 2019, *J Strength Cond Res*, doi:10.1519/JSC.0000000000002618
  - Silva Oliveira, Boppre & Fonseca, 2024, *Sports Med* 54:2071–2095, doi:10.1007/s40279-024-02034-z
  - Rosenblat et al., 2025, *Sports Med* 55:655–673, doi:10.1007/s40279-024-02149-3
  - Filipas et al., 2022, *Scand J Med Sci Sports* 32:498–511, doi:10.1111/sms.14101
  - Casado et al., 2022 (voir règle 1)
- **Adaptation par niveau** :
  - Débutant : quasi 100 % en bande Facile, avec des éléments de vitesse courts (lignes droites).
  - Intermédiaire : pyramidal.
  - Confirmé : pyramidal en base, puis polarisé possible en phase spécifique.

**3. Nombre de séances dures par semaine**
- **Règle** : limiter le nombre de séances « dures » par semaine, en comptant ensemble course et vélo. Une séance est dure si son objectif principal est dans le haut de la bande Seuil ou Au-dessus (seuil, VMA, PMA, répétitions en côte de plus de 15 s, fractionné, descente rapide, montées lestées ; décision Q183 du 28/11/2026). Les sprints en côte de 15 s au plus, avec récupération complète, restent hors budget comme les lignes droites (règle 8 ; décision du 17/11/2026).
- **Valeur par défaut** : 2 séances dures par semaine. Jamais plus de 3, sortie longue incluse si elle contient de l'allure spécifique.
- **Indice** : C — valeur de départ (budget 0–1 / 1–2 / 2) ; garde-fou de prudence, non prouvé (plafond de 3 ; débutant sans séance dure les 4–8 premières semaines).
- **Niveau de preuve** : Faible (abaissé le 17/11/2026 : le fichier disait Moyen). La pratique observée chez l'élite comme chez les sous-élites est d'environ 2 séances intenses par semaine. Le plafond chez l'amateur est extrapolé.
- **Sources** : Seiler, 2010 (voir règle 1) ; Casado et al., 2022 (voir règle 1), qui recommande l'alternance jour dur / jour facile.
- **Adaptation par niveau** :
  - Débutant : 0 séance dure pendant les 4–8 premières semaines, puis 1. Au plan macro : la première tombe dans le premier bloc qui commence après **6 semaines**, milieu de la fourchette (QS34 du 26/12/2026).
  - Intermédiaire : 1–2.
  - Confirmé : 2, et 3 de façon ponctuelle (bloc court, puis allègement).

**4. Espacement des séances dures**
- **Règle** (révisée le 17/11/2026) : espacer deux séances dures (course ou vélo) de 48 h par défaut, avec une journée facile ou de repos entre elles.
- **Valeur par défaut** :
  - 48 h entre deux séances dures.
  - Tolérance : 24 h pour un confirmé, si la 2e séance est au Seuil et qu'aucune métrique de récupération ne dérive (fichier 08).
  - Après une **descente rapide** : 72 h avant la séance dure suivante (décision QD18 du 18/12/2026) : la force est encore à −9 à −10 % à J+2 après une longue descente à fond (Giandolini 2016, n = 23).
  - Pas de renforcement lourd des membres inférieurs dans les 24 h **avant** une séance dure ; placement le lendemain ou le même jour après la séance dure, selon le fichier 07 (règle 6).
- **Indice** : C (écart de 48 h ; 72 h après une descente rapide, Giandolini) — valeur de départ ; B (pas de renfo lourd dans les 24 h avant, Doma) — règle.
- **Niveau de preuve** : Faible pour le délai de 48 h (abaissé le 17/11/2026 : le fichier disait Moyen) : il repose sur la cinétique de la VFC, pas sur un critère de blessure ou de performance. Faible pour le placement du renforcement, qui relève surtout de la pratique.
  - Après une séance au-dessus de SV1, la récupération de la VFC est plus lente qu'après une séance facile.
  - La réactivation parasympathique peut prendre 24–48 h après une séance de haute intensité.
- **Sources** : Seiler, Haugen & Kuffel, 2007, *Med Sci Sports Exerc* 39:1366–1373, doi:10.1249/mss.0b013e318060f17d ; Stanley et al., 2013, *Sports Med*, doi:10.1007/s40279-013-0083-4.

**5. Comment compter l'intensité : objectif de séance d'abord, temps en zone ensuite**
- **Règle** : planifier et contrôler la répartition à l'échelle de la séance (méthode « session goal »). Utiliser le temps passé en zone (FC, allure, puissance) seulement comme contrôle secondaire.
- **Valeur par défaut** :
  - Classer chaque séance comme Facile, Seuil ou Au-dessus selon son objectif principal.
  - Pas de cible en pourcentage de séances (la cible « 75–80 % des séances en Z1 » est retirée le 17/11/2026 : la répartition se lit en temps, règle 1).
  - Pour lire du temps en zone de FC, appliquer un facteur ≈ ×3 sur la part Seuil + Au-dessus pour retrouver la logique « séance ».
- **Indice** : B (comptage par objectif de séance, Sylta 2014) — règle ; C (facteur ≈ × 3) — valeur de départ.
- **Niveau de preuve** : Moyen. Sylta et al. (2014) montrent que le temps en zone de FC sous-estime d'environ 3 fois la part d'intensité haute par rapport à l'objectif de séance. La FC est en retard pendant les fractions, et l'échauffement et le retour au calme sont comptés en bande Facile.
- **Sources** : Sylta, Tønnessen & Seiler, 2014, *IJSPP* 9:100–107, doi:10.1123/ijspp.2013-0298.

**6. Multi-sport (course + vélo)**
- **Règle** : faire un seul budget de séances dures pour tous les sports, et tenir des seuils et des zones séparés par sport.
- **Valeur par défaut** :
  - Les séances dures de vélo comptent dans le maximum hebdomadaire de la règle 3.
  - Le vélo sert en priorité à ajouter du volume facile sans charge d'impact.
  - Les zones de FC de course ne doivent jamais être appliquées telles quelles au vélo.
- **Indice** : B (zones séparées par sport, Millet) — règle ; D (budget commun course + vélo) — garde-fou de prudence, non prouvé ; C (vélo = volume facile sans impact) — valeur de départ.
- **Niveau de preuve** : Moyen pour la spécificité des seuils et le transfert. Faible pour le budget commun, qui est déduit logiquement.
  - La VO2max et les seuils sont spécifiques à chaque activité.
  - La FC diffère entre course et vélo, aux intensités maximales comme sous-maximales. En pratique elle est souvent plus basse à vélo, mais la direction et l'ampleur n'ont pas été vérifiées dans le texte intégral.
  - Le transfert d'entraînement est plus important de la course vers le vélo que l'inverse.
- **Sources** : Millet, Vleck & Bentley, 2009, *Sports Med* 39:179–206, doi:10.2165/00007256-200939030-00002.

**7. Amateurs à faible volume**
- **Règle** : quand le volume total est faible (< 5 h/semaine), garder le budget de séances dures du niveau (règle 3, jusqu'à 2) et ne pas réduire l'intensité sous prétexte de polarisation. La séance dure représente alors une part plus élevée du temps total, et c'est acceptable.
- **Valeur par défaut** : sous 5 h/semaine, jusqu'à ≈ 30 % du temps hors bande Facile (repère 70/30 de la règle 1 ; harmonisé le 17/11/2026, le fichier disait « < 4 h : 25–30 % »).
- **Indice** : C — valeur de départ.
- **Niveau de preuve** : Faible. Les études chez les récréatifs (Muñoz, 2014 ; Festa, 2020) sont petites. Le résultat en sous-groupe de Rosenblat (2025) va dans le sens du pyramidal.
- **Sources** : Muñoz et al., 2014, *IJSPP* 9:265–272, doi:10.1123/ijspp.2012-0350 ; Festa et al., 2020, *Front Sports Act Living*, doi:10.3389/fspor.2019.00070 ; Rosenblat et al., 2025 (voir règle 2).

**8. Séance principale et séance à la carte**
- **Règle** (validée le 16/11/2026) : quand un athlète a droit à 2 séances dures, la semaine en contient une **principale**, prioritaire, et une **à la carte**.
  - Principale : porte la qualité du bloc, placée après un jour facile, protégée en premier quand la semaine se complique. Déplaçable dans la semaine. (Le « verrouillage » et l'obligation d'en parler au coach avant de la supprimer, sans fondement, sont retirés le 17/11/2026.)
  - À la carte : menu de 4 options, toutes dans les garde-fous, **décrites par leur contenu** (décision du 17/11/2026 ; les anciens % de charge, sans source, sont retirés). Les doses de Moyenne et Soutenue se calculent depuis la règle 9 (décision QD6 du 18/12/2026), pour la qualité de l'à la carte et le niveau de l'athlète :

    | Option | Contenu | Séance dure ? |
    |---|---|---|
    | Aucune | EF classique | Non |
    | Légère | EF + 6 × 15 s de lignes droites | Non |
    | Moyenne | ≈ deux tiers du temps cumulé de la Soutenue, même fraction, arrondi à la répétition inférieure (au moins 2) | Oui |
    | Soutenue | dose de départ de la qualité au niveau de l'athlète (règle 9) | Oui |

    Pas de progression : Moyenne et Soutenue gardent ces doses tout le plan. Ex. intermédiaire, à la carte au Seuil : Soutenue 3 × 8 min, Moyenne 2 × 8 min.
  - **Deux qualités différentes** (décision Q129 du 21/11/2026, précisée par Q178 du 28/11/2026) : la principale porte la qualité principale du bloc ; une à la carte Moyenne ou Soutenue travaille une autre qualité de la liste fermée du fichier 04 (règle 11), où le terrain n'est pas une qualité : VMA en côte et VMA à plat sont la même qualité (Ferley 2014). Ex. VMA en principale, puissance en côte ou seuil en à la carte. Trail : la qualité de l'à la carte est le palier précédent de l'escalier (fichier 04 règle 11), y compris en affûtage, où l'à la carte reprend le palier 3 à sa dose d'affûtage (règle 9 ; Q192 ; Shepley 1992 : 7 j de faible volume à haute intensité, temps limite +22 %, n = 9). Route : même règle (fichier 04 règle 12, Q205 du 29/11/2026) ; en affûtage, l'à la carte reprend le palier 3, sauf pour un 5–10 km : VMA, plus rapide que l'allure de course (Houmard 1994 : 5 km −3 %, n = 24), placée en semaine A-2 (règle 9), la dernière séance d'intensité restant à l'allure de course (Spilsbury 2019). L'exception « deux séances courtes à l'allure de course » est retirée. L'athlète peut demander autrement. Indice D (habitude de coach, non prouvée) : mélanger les qualités dans la semaine équivaut à les séquencer (Sylta 2016). Hors option Légère, elle compte dans le budget de séances dures et dans les 48 h. Jamais d'endurance de vitesse (dont les sprints de 30 s) en à la carte, quel que soit le niveau ; pour un confirmé qui prépare un 5–10 km, elle reste possible en séance principale, sur sa demande seulement, hors du tableau par défaut (décisions du 17/11/2026 et Q201 du 29/11/2026).
  - **Descente rapide** (Q183) : option d'à la carte pour un confirmé, en phase spécifique d'un trail accidenté ou montagne, une fois la descente en EF montée à 30 min (fichier 05 règle 10) ; jamais dans le tableau par défaut. Séance dure : FC et respiration au maximum, fatigue musculaire plus forte qu'une montée au même VO2 (Lemire 2021b, n = 8) ; force encore −9 à −10 % à J+2 après une longue descente à fond (Giandolini 2016, n = 23). Indice C.
  - Le coach recommande une option selon l'état de la semaine ; si une métrique de récupération dérive, il ne propose que Aucune ou Légère. Seule l'option validée (« GO ») est créée dans Garmin ; pour en changer, l'athlète le demande au coach.
  - Accès : intermédiaire ou confirmé, ≈ 3 h 30/semaine et au moins 4 séances, après au moins 4 semaines avec une séance dure bien tolérée. Débutant : non. Après une reprise de course : accès conservé si l'athlète tolérait des séances dures avant la course, mais seulement Aucune ou Légère pendant les 2 premières semaines du retour de l'intensité, soit la semaine du retour et la suivante (fichier 06, règle 1) (décision Q134 du 21/11/2026, précisée par Q160 du 28/11/2026 ; habitude de coach, non prouvée). Si la sortie longue contient de l'allure spécifique, l'à la carte de l'intermédiaire est limitée à Aucune ou Légère.
- **Lignes droites et sprints courts** (≤ 15 s, à plat ou en côte, récupération complète, ≥ 2 min pour les sprints courts ; CONTEXT) : ajoutés à la fin d'une séance d'EF, hors budget, hors règle des 48 h. Les répétitions en côte de plus de 15 s font une séance dure (règle 3 ; décision du 17/11/2026).
- **Indice** : C (principe principale + à la carte, indirect ; principale prioritaire, protégée en premier) — valeur de départ ; D (contenus des options, Moyenne ≈ deux tiers de la Soutenue) — valeur de départ ; C (lignes droites et sprints courts hors budget) — valeur de départ ; D (pas d'endurance de vitesse ni de sprints de 30 s en à la carte, tous niveaux) — garde-fou de prudence, non prouvé.
- **Niveau de preuve** : Faible pour les seuils chiffrés (conventions). Moyen pour le principe : l'intensité choisie améliore le ressenti (Andrade 2024, revue de 29 études) ; l'ajustement à l'état du jour ne coûte pas en performance et réduit les non-répondeurs (Düking 2021) ; mélanger les qualités dans la semaine équivaut à les séquencer (Sylta 2016). Aucune étude ne compare directement « 1 principale + 1 plus légère » à « 2 séances aussi dures ».
- **Sources** (ajoutées le 28/11/2026 et le 29/11/2026) : Houmard et al., 1994, *Med Sci Sports Exerc* 26:624–631, doi:10.1249/00005768-199405000-00016 ; Spilsbury et al., 2019, *Appl Physiol Nutr Metab* 44:783–790, doi:10.1139/apnm-2018-0551 ; Lemire et al., 2021, *J Sports Sci* 39:815–825, doi:10.1080/02640414.2020.1847502 ; Giandolini et al., 2016, *Scand J Med Sci Sports* 26:1321–1333, doi:10.1111/sms.12583 ; Shepley et al., 1992, *J Appl Physiol* 72:706–711, doi:10.1152/jappl.1992.72.2.706 ; Ferley et al., 2014 (fichier 04 règle 8).

**9. Dose des séances dures : tableau par qualité et progression calculée** (décisions QD1–QD20 du 18/12/2026, voir `recherches/dose-des-seances.md`)
- **Règle** : la dose d'une séance dure est son **temps cumulé** à l'intensité de sa qualité, récupérations exclues, en minutes, sur route, en trail et à vélo. Elle se tire d'un **tableau par défaut** (qualité × niveau) et d'une **progression calculée** : mêmes données (qualité, niveau, rang de la semaine dans le bloc, séances réalisées), même séance. Le coach la propose ; un autre choix de l'athlète est une **préférence** notée au Carnet. Deux repères fixes par qualité : le temps cumulé (la dose) et le **ratio effort / récupération** (la récupération découle de la durée des fractions, elle n'est jamais un levier de progression).
- **Valeur par défaut** :
  - **Tableau** : dose de départ (1re semaine du 1er bloc d'un palier) → haut de fourchette du niveau, jamais dépassé. Temps cumulé entre parenthèses.

    | Qualité | Échelle des fractions | Récupération | Débutant | Intermédiaire | Confirmé |
    |---|---|---|---|---|---|
    | Puissance en côte | 20 → 30 → 45 s | 4 × la fraction, au moins 2 min, redescente marchée ou trottinée | 6 × 20 s (2) → 4 | 6 × 30 s (3) → 6 | 8 × 30 s (4) → 7,5 |
    | VMA | 30/30 → 1 → 2 → 3 min | 1:1 trottinée ; 30/30 en séries, 3 min trottinées entre les séries | 2 × 6 × 30/30 (6) → 8 | 2 × 8 × 30/30 (8) → 12 | 6 × 2 min (12) → 18 |
    | Seuil haut | 4 → 5 → 6 → 8 → 10 min | 4:1 trottinée, au moins 1 min | 3 × 4 min (12) → 16 | 4 × 5 min (20) → 24 | 5 × 5 min (25) → 30 |
    | Seuil | 8 → 10 → 12 → 15 → 20 min | 5:1 trottinée, au moins 1 min | 2 × 8 min (16) → 20 | 3 × 8 min (24) → 30 | 3 × 10 min (30) → 40 |
    | Effort spécifique, allure 5 km | 2 → 3 → 4 min | 1:1 trottinée | 5 × 2 min (10) → 12 | 4 × 3 min (12) → 16 | 4 × 4 min (16) → 20 |
    | Effort spécifique, allure 10 km (≈ Seuil haut, fichier 02 tableau A bis) | 4 → 5 → 6 → 8 → 10 min | 4:1 trottinée, au moins 1 min | 3 × 4 min (12) → 16 | 4 × 5 min (20) → 24 | 5 × 5 min (25) → 30 |
    | Effort spécifique, allure semi | 10 → 12 → 15 → 20 min | 5:1 trottinée | 2 × 10 min (20) → 30 | 3 × 10 min (30) → 40 | 4 × 10 min (40) → 50 |
    | Effort spécifique, allure marathon | fin de sortie longue (fichier 05 règle 5) ; débutant : séance courte | blocs continus ; débutant : 5:1 trottinée entre les 2 fractions (QS45 du 26/12/2026) | 2 × 15 min → 2 × 25 min, +5 min par fraction et par semaine de charge | 20 % → 40 % de la sortie longue | 20 % → 40 % de la sortie longue |
    | Effort spécifique, trail | fraction = médiane des montées (fichier 04 règle 11), fixe | redescente trottinée ou marchée, au moins la moitié de la fraction | 12 → 20 | 20 → 30 | 30 → 45 |
    | Endurance de vitesse (sur demande, règle 8) | 30 s | 1:7, marche ou trot | — | — | 6 × 30 s (3) → 10 × 30 s (5) |
    | Descente rapide (option, règle 8) | 1 → 2 min, pente −8 à −15 % | remontée marchée | — | — | 4 × 1 min (4) → 6 × 2 min (12) |

  - **Progression dans le bloc** : allure fixe sur tout le bloc (recalée seulement en fin de bloc, fichier 02 règle 10). Chaque semaine de charge après la première, la dose monte d'un pas : on prend le premier format qui monte le temps cumulé de **25 % au plus** sans dépasser le haut :
    1. une répétition de plus, même fraction (30/30 : une de plus par série) ;
    2. sinon, la fraction du premier cran plus long de l'échelle qui permet une hausse, avec autant de répétitions que possible.

    Aucun format ne convient : la dose est gardée. Haut atteint : la dose ne monte plus ; aux semaines de charge suivantes, les fractions s'allongent d'un cran à temps cumulé égal, ou inférieur de 10 % au plus ; sinon, on prend le cran d'après (QS36 du 26/12/2026 : intermédiaire au Seuil, 3 × 10 → 2 × 15, car 2 × 12 perdrait 20 %). Exemples : débutant au Seuil, 2 × 8 → 2 × 10 (3 × 8 ferait +50 %) ; confirmé au Seuil haut, 5 × 5 → 6 × 5 (+20 %).
  - **Trail** : nombre de fractions = temps cumulé ÷ fraction, arrondi à l'entier inférieur, au moins 2 ; progression d'une répétition par semaine de charge, sans dépasser le haut. Si 2 fractions dépassent déjà le haut (longues montées) : 2 fractions de la moitié du haut, à la minute inférieure (intermédiaire : 2 × 15 min). Séance continue : dose de départ d'un bloc, + 25 % au plus par semaine de charge, arrondi à 5 min vers le bas. Au-delà de 60 km-effort : 30 → 60 min à l'effort de course en fin de sortie longue (fichier 04 règle 11), une répétition de plus par semaine de charge jusqu'à 60 min (QS37 du 26/12/2026).
  - **Allure marathon** : en fin de sortie longue, 20 % du temps de la sortie la 1re semaine, +10 points par semaine de charge jusqu'à 40 %, arrondi à 5 min ; pas de plafond en minutes (fichier 05 règle 5).
  - **Autorégulation** : la dose ne monte que si la séance précédente de la même qualité a été **tenue** (toutes les fractions faites, la dernière dans la cible d'allure, de FC en trail) et qu'aucune métrique du fichier 08 ne dérive ; sinon la dose est reconduite.
  - **Semaine allégée** : même qualité, même allure, même fraction que la dernière semaine de charge, **60 %** de son temps cumulé, arrondi à la répétition inférieure, au moins 2 (fichier 04 règle 3). Si la dernière semaine de charge n'a que 2 fractions : 2 fractions de la moitié des 60 %, à la minute inférieure, comme en affûtage ; ex. 2 × 15 min → 2 × 9 min (QS46 du 26/12/2026).
  - **Bloc suivant, même qualité** : les allures viennent d'être recalées ; le bloc repart du format de sa **semaine 2** du bloc précédent, puis la progression reprend.
  - **Nouveau palier** : dose de départ de la nouvelle qualité, au niveau de l'athlète.
  - **Affûtage** (décisions QA1–QA10 du 19/12/2026, voir `recherches/dose-affutage.md`) : l'affûtage n'est pas un bloc, la dose n'y fait que baisser. **Dose d'affûtage** = un pourcentage d'une dose de référence, selon le rang de la semaine calendaire (lundi à dimanche) comptée depuis la course, quelle que soit la durée de l'affûtage :

    | Semaine | Dose d'affûtage | Séances dures |
    |---|---|---|
    | A-3 | 80 % | autant que dans le bloc |
    | A-2 | 60 % | autant que dans le bloc ; 5–10 km : la VMA à la carte se place ici (fichier 04 règle 12) |
    | A-1 (semaine de la course) | 40 % | la principale seule, à **J-4**, puis EF et lignes droites ; la course compte comme séance dure |

    L'affûtage compte 1, 2 ou 3 semaines entières (fichier 04 règles 4 et 13) : un affûtage d'une semaine n'a que A-1. J-4 se compte en jours : une course un mardi met la dernière séance dure en A-2.
    - **Référence (100 %)** : principale = temps cumulé de la **dernière semaine de charge** du palier 4, jamais une semaine allégée ; à la carte = sa dose **Soutenue** (règle 8), à la qualité fixée par le fichier 04 (règles 11 et 12).
    - **Sans palier 4** (plan trop court, un seul bloc ou aucun ; QS47 du 26/12/2026) : référence = dose de départ de l'effort spécifique au niveau de l'athlète (allure marathon : 20 % de la dernière sortie longue). Sans séance dure avant l'affûtage : pas d'à la carte (accès de la règle 8), et aucune séance dure pour un débutant (règle 3).
    - **Allure** : celle du dernier bloc.
    - **Format** : même fraction que la référence, moins de répétitions (entier inférieur) ; s'il en reste moins de 2 : **2 fractions de la moitié** du temps cumulé, à la minute inférieure (QS40 du 26/12/2026 ; trail : au moins 3 min). Marathon et trail de plus de 60 km-effort : l'effort spécifique quitte la sortie longue (fichier 05 règle 5) et passe en **séance courte** : EF puis un bloc continu, arrondi à 5 min ; référence = temps à l'effort spécifique de la dernière sortie longue de charge. Ex. semi, intermédiaire, référence 4 × 10 min (40 min) : A-2 = 24 min → 2 × 10 min ; A-1 = 16 min → 2 × 8 min.
    - **Autorégulation** : jamais de hausse. Séance non tenue ou métrique du fichier 08 qui dérive : à la carte limitée à Aucune ou Légère ; la principale garde sa dose d'affûtage.
    - **Vélo** : même mécanique, référence = dernière semaine de charge de la principale.
    - **Débutant sur un trail de 30 km-effort ou plus** (principale = sortie longue avec D+, fichier 04 règle 11) : aucune séance dure pendant l'affûtage ; seule la sortie longue baisse (fichier 05).
  - **Hausse forte** : une hausse de dose de cette règle est une **petite hausse** ; le premier bloc d'un palier n'en est pas une non plus (fichier 03 règle 6).
  - **Pas de plafond en % du volume hebdomadaire** (décision QD16 du 18/12/2026) : sous 5 h par semaine, le budget de séances dures du niveau reste entier (règle 7). La dose est bornée par le haut de fourchette, l'autorégulation et l'alerte de la règle 1 (temps Au-dessus > 30 % plusieurs semaines).
  - **Vélo** : même tableau en temps cumulé, cibles en zones Coggan : Seuil = Z4 (91–100 % FTP), Seuil haut = haut de Z4 (100–105 %), VMA = Z5, endurance de vitesse = Z6 ; puissance en côte, effort spécifique et descente rapide : course seulement.
  - **Arrondis** : répétitions à l'entier inférieur, au moins 2 ; récupérations à 15 s près, jamais sous leur minimum ; allure marathon en sortie longue à 5 min près.
- **Indice** : C (temps cumulé et fractions longues : Seiler 2013, Wen 2019 ; VMA : 12–24 min et fractions de 50–60 % du temps limite, Smith 2003, Laursen 2002 ; récupération ≈ 2 min, Seiler & Hetlelid 2005 ; autorégulation, Nuuttila 2022 ; semaine allégée à intensité gardée, Bosquet 2007, Hickson 1985 ; allure marathon en fin de sortie longue, Smyth 2022 ; affûtage : intensité gardée et fractionné réduit de 50 à 85 % sans perte, Mujika 2000 et 2002, Houmard 1994, Shepley 1992 ; dernière séance à l'allure de course, Spilsbury 2019) — valeur de départ ; D (valeurs du tableau hors VMA, ratios hors VMA, pas de 25 %, 60 % en semaine allégée, semaine 2 au bloc suivant, même qualité en semaine allégée, vélo, pourcentages d'affûtage 80 / 60 / 40 %, dernière séance dure à J-4) — valeur de départ ; S (arrondis, unité en temps) — choix de conception.
- **Niveau de preuve** : Faible. Aucun essai ne compare des façons de faire progresser une séance, ni de doses chez l'amateur hors VMA.
  - À temps cumulé égal ou supérieur, des fractions plus longues à intensité un peu plus basse donnent plus de gains (4 × 8 min contre 4 × 4 min, Seiler 2013, cyclistes récréatifs) ; méta-analyse : gains de VO2max plus grands avec des fractions ≥ 2 min et ≥ 15 min par séance (Wen 2019).
  - Le gain de la récupération plafonne vers 2 min, durée que les coureurs choisissent quand ils sont libres (Seiler & Hetlelid 2005).
  - Ajuster l'entraînement à l'état du coureur fait mieux qu'un plan fixe chez le récréatif (Nuuttila 2022, en partie financé par Polar).
  - Faire progresser l'intensité ne blesse pas plus que faire progresser le volume chez le récréatif (Ramskov 2018, essai randomisé) ; les plafonds en % du volume de Daniels (**source secondaire**) ne sont pas repris.
  - Le temps limite à la VMA varie beaucoup d'un coureur à l'autre (Billat 1994) : le tableau est un départ, l'autorégulation et le recalage l'ajustent.
  - Affûtage : chez des demi-fondeurs et coureurs de fond entraînés, réduire le fractionné de 50 % ou de 75 % donne le même résultat (Mujika 2000, n = 8) ; −80 % améliore le 800 m si l'on garde un entraînement quotidien (Mujika 2002, n = 9) ; 7 j à volume −85 % avec des fractions intenses : 5 km −3 % (Houmard 1994, n = 24) ; temps limite +22 % (Shepley 1992, n = 9). Aucune étude chez l'amateur, ni sur le semi, le marathon ou le trail ; résumés seulement, le détail des séances n'a pas été lu.
- **Sources** :
  - Seiler et al., 2013, *Scand J Med Sci Sports* 23:74–83, doi:10.1111/j.1600-0838.2011.01351.x
  - Seiler & Hetlelid, 2005, *Med Sci Sports Exerc* 37:1601–1607, doi:10.1249/01.mss.0000177560.18014.d8
  - Wen et al., 2019, *J Sci Med Sport* 22:941–947, doi:10.1016/j.jsams.2019.01.013
  - Smith, Coombes & Geraghty, 2003, *Eur J Appl Physiol* 89:337–343, doi:10.1007/s00421-003-0806-6
  - Laursen et al., 2002, *Med Sci Sports Exerc* 34:1801–1807, doi:10.1097/00005768-200211000-00017
  - Billat et al., 1994, *Med Sci Sports Exerc* 26:254–257
  - Nuuttila et al., 2022, *Med Sci Sports Exerc* 54:1690–1701, doi:10.1249/MSS.0000000000002968
  - Ramskov et al., 2018, *BMJ Open Sport Exerc Med* 4:e000333, doi:10.1136/bmjsem-2017-000333
  - Mujika et al., 2000, *Med Sci Sports Exerc* 32:511–517, doi:10.1097/00005768-200002000-00038
  - Mujika et al., 2002, *Int J Sports Med* 23:367–373, doi:10.1055/s-2002-33146
  - Houmard 1994, Spilsbury 2019, Shepley 1992 (règle 8) ; Giandolini 2016 (règle 8), Bosquet 2007 (fichier 04 règle 4), Hickson 1985 (fichier 03 règle 9), Smyth 2022 (fichier 04 règle 12)
  - Daniels, *Daniels' Running Formula*, 4e éd., 2021 (**source secondaire**, non lu) ; références vérifiées par recherche web sur les résumés, Europe PMC et Crossref inaccessibles (note de recherche)

## Ce qui ne fait pas consensus

- **Polarisé ou pyramidal** : les méta-analyses divergent selon la façon de mesurer la répartition (temps en zone ou séance) et selon le critère étudié (VO2max ou performance). Aucune ne montre de supériorité nette sur la performance chez l'amateur.
- **Définition des zones** : les études utilisent des seuils différents (ventilatoires, lactate, %FCmax). La même semaine peut donc apparaître « polarisée » ou « pyramidale » selon la méthode.
- **Plafond de séances dures chez l'amateur** : ce n'est pas un résultat d'essai contrôlé, c'est une extrapolation de la pratique élite.
- **Classement de la sortie longue** : elle est facile physiologiquement, mais coûteuse en fatigue mécanique. Son classement comme « séance clé » est une convention de coaching.
- **Interférence course/vélo/renforcement chez l'amateur** : il y a peu de données directes.
- **Dose et progression des séances** : aucun essai ne compare des schémas de progression ; Daniels plafonne chaque séance en % du volume hebdomadaire (**source secondaire**), règle non reprise ici parce qu'elle bride les petits volumes (règle 7).

## Décisions validées (14, 16 et 17/11/2026, révisées le 28/11/2026, le 29/11/2026, le 18/12/2026 et le 19/12/2026)

| Paramètre | Recommandation |
|---|---|
| Modèle par défaut | Pyramidal ; polarisé optionnel pour les confirmés en phase spécifique ; pas de répartition cible en trois bandes (17/11) |
| Nommage des 3 intensités de Seiler | Bandes Facile / Seuil / Au-dessus, jamais Z1/Z2/Z3 (réservés aux zones Garmin) (17/11) |
| Répartition des intensités | Indicateur, pas règle : ≈ 80/20 en temps en bande Facile (Garmin : Z1 + Z2 de Friel ou Coggan) au-dessus de 5 h/sem., jusqu'à 70/30 en dessous ; alerte si Au-dessus > 30 % plusieurs semaines (17/11) |
| Séances dures/semaine (débutant / intermédiaire / confirmé) | 0–1 / 1–2 / 2 (3 au maximum) |
| Écart entre deux séances dures | 48 h par défaut ; 24 h tolérées pour un confirmé si la 2e séance est au Seuil et qu'aucune métrique ne dérive (17/11) |
| Méthode de comptage | Objectif de séance (principale), temps en zone (contrôle) ; pas de cible en % de séances (17/11) |
| Sortie longue comptée comme séance dure | Oui si elle contient de l'allure spécifique, quelle que soit sa durée, sinon non (elle reste une séance clé dans tous les cas) (17/11) |
| Côtes | Répétitions en côte de plus de 15 s = séance dure ; sprints en côte ≤ 15 s avec récupération complète = hors budget, comme les lignes droites (17/11) |
| Budget commun course + vélo | Oui |
| Deux qualités, affûtage, descente rapide (Q178, Q183, Q192, Q205) | Qualités de la liste fermée (04, règle 11), terrain exclu ; trail et route : à la carte = palier précédent, affûtage compris (route 5–10 km en affûtage : VMA) ; descente rapide = séance dure, option d'à la carte (28/11, 29/11) |
| Séance principale / à la carte | Règle 8 : principale prioritaire, protégée en premier, plus « verrouillée » (17/11) ; pas d'endurance de vitesse en à la carte, tous niveaux ; en principale, sur demande seulement, pour un confirmé qui prépare un 5–10 km (17/11, 29/11) ; Soutenue = dose de départ de sa qualité, Moyenne ≈ deux tiers (18/12) |
| Dose des séances dures (QD1–QD20) | Règle 9 : temps cumulé, tableau qualité × niveau, ratio effort / récupération fixe ; +1 répétition ou fraction allongée, pas ≤ 25 %, allure fixe dans le bloc ; autorégulation ; semaine allégée à 60 %, même qualité ; bloc suivant depuis la semaine 2 ; pas de plafond en % du volume ; 72 h après une descente rapide (18/12) |
| Dose en affûtage (QA1–QA10) | Règle 9 : dose d'affûtage = A-3 80 %, A-2 60 %, A-1 40 % (semaine calendaire comptée depuis la course) de la dernière semaine de charge (principale) ou de la dose Soutenue (à la carte) ; allure du dernier bloc, même fraction, sinon 2 fractions de la moitié ; A-1 : principale seule à J-4 ; marathon et trail > 60 km-effort : séance courte ; jamais de hausse ; vélo idem ; débutant trail ≥ 30 km-effort : aucune séance dure (19/12) |
