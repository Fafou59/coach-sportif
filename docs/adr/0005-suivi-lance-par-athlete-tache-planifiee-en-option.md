# Suivi lancé par l'athlète ; tâche planifiée en option sur forfait payant

Remplace l'ADR 0001. Depuis Q136, la V1 vise un forfait payant, où les tâches planifiées existent : l'argument « pas de proactivité sur Claude Free » ne tient plus. Le **check** lancé par l'athlète reste pourtant le mécanisme de base du suivi (QP3, 04/12/2026, ticket #55) : un check planifié chaque jour répondrait « RAS » la plupart du temps en consommant du quota, et le parcours principal doit rester faisable sans fonction réservée au forfait payant (QP1 : Pro d'abord, Free toléré ; une fonction réservée au Pro n'est qu'une option qui s'ajoute). Une **tâche planifiée qui prépare le bilan du dimanche** (synthèse et questions, sans écriture Garmin) reste une option sur forfait payant, tranchée par le prototype « Tâches planifiées : bilan du dimanche et check quotidien » (#29).

## Conséquences
- Une tâche planifiée n'écrit jamais dans Garmin : la création attend toujours le « GO » de l'athlète dans la conversation.
- Au 04/12/2026, aucune source officielle ne documente de notification sur le téléphone à la fin d'une tâche planifiée : c'est le point décisif du prototype #29.

## Options écartées
- Check quotidien planifié : coût en quota pour un « RAS » la plupart du temps.
- Suivi qui dépend d'une tâche planifiée : réservé aux forfaits payants, et les tâches planifiées dans un projet sont en bêta.
- Alerte par un script sur un serveur personnel : toujours en V2.
