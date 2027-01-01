# Coach Sportif

Coach d'entraînement IA pour un cercle privé d'athlètes d'endurance : il fixe les objectifs, construit un plan sur mesure et en suit l'exécution à partir des données de la montre.

## Langage

### Athlète et objectifs

**Athlète** :
Personne coachée, du débutant au confirmé amateur. Chaque athlète a son propre compte et ses propres données.
_À éviter_ : utilisateur, client, coureur (trop restrictif)

**Sport couvert** :
Discipline pour laquelle le coach prescrit des séances : course (route et trail), vélo, renfo, mobilité. Natation et triathlon sont hors périmètre pour l'instant.

**Objectif** :
Échéance que l'athlète se fixe (course, chrono, habitude), classée A (principal), B ou C (étapes de préparation).
_À éviter_ : but, cible

**Profil de course** :
Description du parcours d'un objectif A ou B, recueillie au démarrage et stockée dans le carnet : distance, D+ et D−, D+/km, catégorie (plat, vallonné, accidenté, montagne) et montées et descentes principales. Elle oriente le travail spécifique et le plan de course.
_À éviter_ : parcours, tracé, profil altimétrique (seulement une partie)

**Km-effort** :
Distance d'un trail corrigée du dénivelé : km + D+ / 100. Elle classe un trail parmi les distances de route pour la reprise après course.
_À éviter_ : distance équivalente, km plat

**Verdict** :
Avis franc du coach sur la faisabilité d'un objectif : Facile, Réaliste, Ambitieux ou Difficile en l'état. L'athlète décide toujours.
_À éviter_ : évaluation, faisabilité

**Contrainte** :
Limite non négociable de l'athlète (jours disponibles, durée max, vacances, matériel), que le coach respecte sans discuter.
_À éviter_ : disponibilité, impératif

**Préférence** :
Souhait de l'athlète (ex. garder une sortie vélo d'entretien) que le coach intègre mais peut challenger, en explicitant le conflit, s'il nuit à l'objectif.
_À éviter_ : envie, contrainte souple

**Mobilité** :
Séance d'assouplissement et d'amplitude articulaire, sans prescription d'intensité.
_À éviter_ : yoga, stretching

### Plan

**Carnet** :
Document vivant propre à chaque athlète, organisé en six onglets (Athlète, Objectifs, Repères, Plan, Notes, Archives), source de vérité de ce qui est décidé. Le réalisé et les séances à venir, eux, se lisent dans la montre ; les séances passées qui étaient prévues se lisent dans le carnet.
_À éviter_ : journal, fiche athlète (la fiche est une partie du carnet)

**Démarrage** :
Parcours d'entrée d'un athlète, en étapes courtes sauvegardées dans le carnet : profil (antécédents compris), objectifs (avec leur profil de course), contraintes et préférences, verdict, semaine-type, plan macro, premier bloc, création de la première semaine.
_À éviter_ : onboarding, questionnaire

**Plan macro** :
Vue d'ensemble de la saison jusqu'à l'objectif principal : succession des blocs, qualité travaillée et volume par semaine. Il se découpe en phase de base, phase spécifique et affûtage ; ce découpage est calculé, pas choisi.
_À éviter_ : plan global, programme

**Phase de base** :
Première partie du plan macro, consacrée aux qualités fondamentales : volume en endurance qui progresse (jamais réduit au profit de la vitesse), force (renfo) et vitesse courte (lignes droites). Suivie de la phase spécifique puis de l'affûtage.
_À éviter_ : foncier, phase générale

**Phase spécifique** :
Partie du plan macro entre la phase de base et l'affûtage, consacrée aux qualités proches de la course : le palier 3, puis l'effort spécifique. Elle compte toujours ses deux derniers blocs.
_À éviter_ : phase de préparation, bloc spécifique

**Affûtage** :
Dernières semaines avant l'objectif A, semaine de course comprise : volume réduit, intensité (l'allure) gardée. Il tient lieu de semaine d'allègement au dernier bloc. Ses semaines se comptent depuis la course : A-1 est la semaine de la course, A-2 celle d'avant. La dose des séances dures y est une **dose d'affûtage** : un pourcentage d'une dose de référence, qui ne fait que baisser.
_À éviter_ : taper, relâchement, séance raccourcie (dire la dose d'affûtage)

**Palier** :
Qualité principale d'un ou de plusieurs blocs dans l'escalier qui va du général au spécifique : 2 paliers en phase de base, 2 en phase spécifique ; l'à la carte reprend le palier précédent. Pour un trail : puissance en côte, VMA, Seuil haut ou Seuil, effort spécifique. Pour la route : puissance en côte, VMA, Seuil (5–10 km, marathon) ou Seuil haut (semi), effort spécifique.
_À éviter_ : marche, étape (réservé aux étapes du démarrage), step

**Qualité** :
Ce qu'une séance dure développe, choisi dans une liste fermée : puissance en côte, VMA, Seuil haut, Seuil, effort spécifique, endurance de vitesse, descente rapide. Le terrain (plat, côte) n'est pas une qualité : le même travail en côte et à plat est une seule qualité.
_À éviter_ : séance qualité, VMA en côte comme qualité à part

**Bloc** :
Unité de planification : 2 à 3 semaines de charge suivies d'une semaine d'allègement ; en tête de plan, un bloc peut être plus court, et le dernier bloc enchaîne sur l'affûtage sans semaine d'allègement. Un bloc est détaillé séance par séance et validé à son démarrage.
_À éviter_ : cycle, mésocycle

**Semaine-type** :
Grille co-construite qui fixe, par jour de la semaine, le type de séance (sport, qualité ou endurance, durée maximale).
_À éviter_ : semaine modèle, routine

**Grille d'autocontrôle** :
Les douze contrôles que le coach passe avant de présenter un plan (bloc, reprise ou semaine) : charge, séances dures et renfo, conformité aux calculs, situation de l'athlète. Son résultat s'affiche dans le message ; un plan qui y échoue est corrigé avant d'être montré.
_À éviter_ : grille (seul, ambigu avec la semaine-type et la grille de décision de récupération), checklist, garde-fous (une partie seulement de la grille)

**Séance clé** :
Séance qui appelle une analyse et un échange avec l'athlète : tout fractionné (y compris tempo et seuil), toute sortie longue, tout test (FTP, VMA), toute course.
_À éviter_ : entraînement important, séance qualité

**Séance dure** :
Séance qui consomme le budget hebdomadaire d'intensité (course et vélo confondus) : fractionné (dont les répétitions en côte de plus de 15 s), tempo, seuil, test, course, descente rapide, et sortie longue contenant de l'allure spécifique ou de l'effort spécifique. La descente en EF n'en est pas une. Toute séance dure est une séance clé ; l'inverse est faux (une sortie longue en endurance est clé sans être dure).
_À éviter_ : séance intense, séance de qualité

**Renfo lourd** :
Renforcement des jambes mené à 2 répétitions en réserve ou moins, avec barre, machine ou haltères à la maison. Le poids du corps loin de l'échec et la phase d'apprentissage n'en sont pas.
_À éviter_ : renfo jambes (trop large)

**Pic de sortie longue** :
Sortie longue la plus longue que le plan vise pour un objectif, fixée d'après l'objectif et le niveau. Le plan y monte par des hausses régulières depuis le départ, chacune sous le plafond de 1,10 × ; s'il est impossible à atteindre sous ce plafond, c'est un signal du verdict.
_À éviter_ : sortie longue max, plafond (le plafond de 1,10 × est une limite de sécurité, pas un but)

**Pic de volume** :
Volume de la semaine de course la plus chargée du plan, visé la dernière semaine de charge avant l'affûtage. Il découle du pic de sortie longue et du nombre de sorties ; le plan y monte par petites hausses, et un athlète déjà au-dessus garde son volume.
_À éviter_ : volume max, volume cible, kilométrage de pointe

**Hausse forte** :
Hausse de charge qui compte dans la limite d'une par semaine : séance dure ajoutée, volume de course en hausse de plus de 10 %, sortie longue en hausse de plus de 10 % ou de plus de 15 min. Les autres hausses sont des petites hausses et peuvent tomber la même semaine qu'elle.
_À éviter_ : grosse hausse, saut

**Allure nommée** :
Allure de référence en course, désignée par son nom plutôt que par une valeur, recalée à chaque fin de bloc ou après une course. Les allures nommées forment une table de correspondance avec les autres méthodes ; seul un sous-ensemble sert dans les séances : EF, Seuil, Seuil haut, VMA et allure objectif.

**Allure objectif** :
Allure de la course visée sur route, notée @42K, @21K, @10K ou @5K, recalée sur les résultats réels de l'athlète. En trail, il n'y a pas d'allure objectif : on pilote à l'effort.
_À éviter_ : allure spécifique (quand on parle de la valeur), allure cible

**Seuil haut** :
Allure proche de la vitesse critique, tenable environ 20 à 40 minutes, au-dessus du seuil.
_À éviter_ : Seuil 30

**Lignes droites** :
Accélérations progressives de 8 à 15 secondes, sans aller à fond, avec récupération complète. Ce n'est pas une séance dure.
_À éviter_ : sprints (réservé aux sprints courts, à fond), accélérations

**Sprints courts** :
Efforts à fond de 15 secondes au plus, avec récupération complète (au moins 2 min), à plat ou en côte, ajoutés à une séance d'EF. Hors budget de séances dures, comme les lignes droites.
_À éviter_ : sprint pour un effort de plus de 15 s (endurance de vitesse ou répétitions en côte), lignes droites (qui ne vont pas à fond)

**Endurance de vitesse** :
Répétitions à fond ou presque, d'environ 20 secondes à 1 min 30. Toujours une séance dure, jamais en séance à la carte ; hors du tableau par défaut, possible en séance principale à la demande d'un confirmé qui prépare un 5–10 km.
_À éviter_ : endurance de force (sens Campus Coach), résistance

**Endurance de force** :
Travail musculaire prolongé contre une résistance : côtes (répétitions de plus de 15 s, donc séance dure), bondissements, vélo à basse cadence. Sa forme en côte (20–45 s, récupération ≥ 2 min) est la qualité « puissance en côte » ; des côtes de 1 à 5 min courues fort sont de la VMA ou du Seuil haut. Ce n'est pas une qualité de la liste.
_À éviter_ : force-endurance, renfo spécifique

**Puissance en côte** :
Qualité : 6 à 10 répétitions de 20 à 45 s en côte raide, récupération d'au moins 2 min. Séance dure ; travail de force et de puissance, pas de VMA (le cœur redescend entre les répétitions).
_À éviter_ : côtes courtes (trop vague), VMA en côte

**Effort spécifique** :
Qualité : tenir l'intensité de la course visée sur des durées proches de celles de la course. Sur route, à l'allure objectif ; en trail, à l'effort de course sur des montées calquées sur la course. Une seule qualité : la route et le trail n'en changent que la modalité.
_À éviter_ : allure spécifique comme qualité à part (le mot reste pour la part d'allure objectif d'une sortie longue)

**Séance principale** :
Séance dure prioritaire de la semaine : elle porte la qualité du bloc et c'est elle qu'on protège en premier quand la semaine se complique.
_À éviter_ : séance clé (sens plus large), fractionné principal, séance verrouillée

**Séance à la carte** :
Seconde séance dure facultative, choisie par l'athlète dans un menu (Aucune, Légère, Moyenne, Soutenue) dont toutes les options respectent les garde-fous ; seule l'option validée est créée dans la montre.
_À éviter_ : séance complémentaire, fractionné bonus

**Dose** :
Temps cumulé d'une séance dure à l'intensité de sa qualité, récupérations exclues, en minutes (ex. 3 × 8 min au Seuil = 24 min). Elle se lit avec le ratio effort / récupération de la qualité, qui fixe la récupération ; elle monte par petites hausses dans un bloc, à allure fixe ; pendant l'affûtage, elle ne fait que baisser (dose d'affûtage).
_À éviter_ : volume de fractionné, charge de la séance (la charge est RPE × durée), kilomètres de fractionné

**Bande FC** :
Une des trois cibles de fréquence cardiaque des séances : Facile, Seuil ou Au-dessus. À distinguer des zones Z1–Z5 de Garmin, qui servent seulement à l'analyse. Les trois bandes nomment aussi les 3 intensités du modèle de Seiler : Facile (sous le 1er seuil), Seuil (entre les seuils), Au-dessus (au-dessus du 2e seuil). La répartition 80/20 se lit en temps en bande Facile (Z1 + Z2 de Friel en course, de Coggan à vélo).
_À éviter_ : zone (réservé à Z1–Z5), zone cible, Z1/Z2/Z3 pour le modèle de Seiler

**Séance anormale** :
Séance qui n'est pas une séance clé mais dont les données sortent de l'ordinaire (FC très haute, arrêt prématuré). Elle déclenche un échange sans devenir une séance clé.

### Suivi

**Check** :
Rituel court lancé par l'athlète : le coach lit les données récentes et ne développe que s'il y a une séance clé à analyser, une séance anormale ou une métrique en dérive ; sinon il répond « RAS ». « check » est le seul mot que l'athlète retient : selon le jour et le carnet, le coach en fait un check, le bilan du dimanche ou un bilan express (Q105).
_À éviter_ : suivi quotidien, point du jour

**Bilan du dimanche** :
Rendez-vous hebdomadaire en deux temps : synthèse chiffrée et questions sans adaptation, puis adaptation et création de la semaine suivante dans la montre.
_À éviter_ : revue hebdo, check-in

**Bilan express** :
Version courte du bilan du dimanche, proposée au premier check qui suit un dimanche sans bilan : synthèse en 3 lignes, une question de forme, création des séances restantes.

**Plage personnelle** :
Fourchette propre à l'athlète pour une métrique de récupération (VFC, FC de repos, durée de sommeil) : ligne de base sur 28–30 jours ± le plus petit changement significatif. Une métrique dérive quand sa moyenne sur 7 jours en sort du côté défavorable (VFC ou sommeil en dessous, FC de repos au-dessus).
_À éviter_ : bande personnelle, bande (réservé aux bandes FC)

**Imprévu** :
Événement qui écarte l'athlète du plan (maladie, douleur, voyage, surcharge). Il est signalé dans un check et traité par ajustement des séances déjà créées.
_À éviter_ : incident, aléa

**Bilan de course** :
Retour après une course objectif : ressenti, ce qui a marché, reprise, puis relance du démarrage à l'étape des objectifs.
_À éviter_ : bilan de fin d'objectif, débrief

**Reprise après course** :
Période qui va du lendemain d'une course objectif A au premier jour du bloc 1. Elle se découpe en semaines de reprise (R1, R2…), suit un tableau fixe de volume et contient le retour de l'intensité. « Reprise » seul désigne le retour après un arrêt (maladie, blessure, interruption).
_À éviter_ : récupération (c'est l'état de l'athlète, pas une période du plan), reverse taper

**Démarrage après la reprise** :
Démarrage dont la semaine 1 tombe après la date théorique du bloc 1 : l'athlète a repris seul après sa course objectif A, et le plan part de ce qu'il a réalisé. Il se distingue du démarrage en pleine reprise, où le tableau de la Reprise après course s'applique encore.
_À éviter_ : démarrage en cours de bloc (un bloc n'existe qu'une fois validé)

**Semaine réduite** :
Semaine déjà courue dont le volume vaut 80 % ou moins de la dernière semaine pleine, quelle que soit la cause. Au démarrage après la reprise, une seule tient lieu de semaine d'allègement ; plusieurs de suite se traitent comme un arrêt.
_À éviter_ : semaine allégée (réservé à celle que le plan prévoit)

### Méthode

**Référentiel de règles** :
Ensemble des règles d'entraînement appliquées par le coach. Chaque règle a une source, un niveau de preuve (élevé, moyen, faible), un indice (A, B, C, D, S) avec son statut, et une valeur par défaut validée par l'utilisateur. Statuts (doctrine du 17/11/2026, `docs/referentiel/00-doctrine.md`) : règle (A–B), garde-fou de prudence non prouvé (C–D à enjeu de sécurité), valeur de départ ou indicateur (autres C–D, jamais bloquants), choix de sécurité ou de conception (S).
_À éviter_ : règles du coach, garde-fous (un garde-fou est une catégorie de règle)

**Scénario de test** :
Conversation complète rejouée automatiquement entre le vrai coach et un athlète fictif aux réponses écrites d'avance, dont le résultat est jugé par des propriétés vérifiables, jamais par une relecture.
_À éviter_ : test (celui que court l'athlète), test intégré (fin de séance courue quasi à fond, 02), test manuel (conversation menée à la main sur claude.ai)

**Passage** :
Une exécution d'un Scénario de test, du premier message de l'athlète à l'arrêt prévu. Deux passages d'un même scénario le même jour doivent donner le même plan.
