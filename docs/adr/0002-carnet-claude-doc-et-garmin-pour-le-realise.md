# Le carnet est un Claude Doc ; Garmin fait foi pour le réalisé

En Free, Claude ne peut ni modifier les fichiers d'un projet ni rouvrir un artefact classique depuis une autre conversation, et sa mémoire automatique n'est pas pilotable. Un test sur compte Free (14/11/2026) a montré qu'un Claude Doc peut être rouvert et modifié depuis une nouvelle conversation à partir de son lien. Chaque athlète a donc un **carnet** sous forme de Claude Doc, tenu à jour par le coach, qui fait foi pour tout ce qui est décidé ; le calendrier et les activités Garmin font foi pour ce qui est planifié à court terme et réalisé.

## Options écartées
- Fichier du projet régénéré et réimporté à la main : corvée pour l'athlète, risque de version périmée.
- Artefact : pas de mise à jour documentée depuis une autre conversation en Free ; stockage persistant payant.
- Mémoire Claude seule : non contrôlable, résumée.

## Revue pour le forfait payant (04/12/2026, QP6, ticket #55)
Confirmé. Le carnet reste un Claude Doc, mais la raison n'est plus la contrainte Free : les Claude Docs sont sortis de bêta le 08/10/2026 sur toutes les offres, se modifient depuis le mobile, et le test du 14/11/2026 a montré qu'on les rouvre et les modifie depuis une autre conversation. Le carnet reste lisible et modifiable par l'athlète. Les alternatives ouvertes par le forfait payant ne font pas mieux :
- artifacts à stockage persistant : réservés aux forfaits payants, modification depuis une autre conversation non documentée ;
- mémoire des nouveaux Projets (fichiers écrits par Claude) : bêta avec liste d'attente ; **à revoir à leur sortie de bêta** ;
- fichiers de projet : toujours non modifiables par Claude.

Changer de carnet obligerait aussi à refaire le faux serveur de carnet du harnais de test.

La mémoire du compte reste active dans le projet du coach, mais le coach continue de l'ignorer : elle n'est pas une source (QP7, QP11). Raisons : données sensibles sans accord noté, résumé que Claude révise seul et qui peut être périmé, et scénarios automatisés qui tournent sans mémoire.

## Précision sur le planifié (01/01/2027, ticket #92)
Garmin renvoie un calendrier incomplet pour le passé : des séances faites ou manquées n'y figurent plus, sans message d'erreur. Le calendrier ne fait donc foi que pour aujourd'hui et la suite, comparé au carnet ; le prévu des jours passés se lit dans le carnet, qui garde aussi l'identifiant Garmin de chaque séance.
