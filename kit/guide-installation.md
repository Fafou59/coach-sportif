# Installer ton coach sportif

Ce guide t'installe un coach d'entraînement (course, trail, vélo, renfo, mobilité) dans Claude. Il lit les données de ta montre **Garmin**. Compte environ **20 minutes**, sur un **ordinateur** pour l'installation et le branchement de Garmin ; ensuite tout se fait aussi depuis ton téléphone.

**Un menu ne correspond pas ?** Les menus de Claude changent souvent. Colle ce message dans une conversation Claude, avec une capture de ton écran :

```
Lis ce guide : https://github.com/Fafou59/coach-sportif/blob/main/kit/guide-installation.md
Aide-moi à le suivre, une étape à la fois. Si un menu a changé, cherche son nom actuel dans l'aide officielle (support.claude.com).
```

## Ce qu'il te faut

- Une montre Garmin et ton compte **Garmin Connect** (e-mail et mot de passe). Sans Garmin, le coach fonctionne aussi, mais tu lui donnes tes chiffres toi-même et tu saisis les séances dans ton appli.
- Le fichier **`coach.zip`**, à télécharger sur la page des versions : https://github.com/Fafou59/coach-sportif/releases/latest (bloc « Assets »). Ne le décompresse pas.

## 1. Créer ton compte Claude

1. Va sur https://claude.ai et crée un compte.
2. Prends le forfait **Pro**, au mois. Le prix est affiché sur https://claude.ai/upgrade. Le forfait gratuit marche aussi, avec des pauses de quota.
3. Installe l'appli **Claude** sur ton téléphone, avec le même compte.

## 2. Vérifier l'exécution de code

Sans cette option, ni le coach ni ton carnet ne fonctionnent.

1. Ouvre https://claude.ai/settings/capabilities (**Paramètres > Capacités**).
2. Vérifie que **« Exécution de code et création de fichiers »** (ou **« Créer et modifier des fichiers »**) est activé.

## 3. Importer le coach

1. Ouvre https://claude.ai/plugins.
2. Clique sur **Ajouter**, puis **Télécharger un plugin**, et choisis **`coach.zip`**.
3. Vérifie que **coach** apparaît et qu'il est **activé**.

## 4. Créer ton projet « Coach »

1. Ouvre https://claude.ai/projects, clique sur **Nouveau projet** et nomme-le **« Coach »**.
2. Si tu vois **« Coordinateur de projet »**, désactive-le.
3. Clique sur **Définir les instructions du projet**, colle exactement ce texte et enregistre :

```
Tu es mon coach d'entraînement. Utilise le skill `coach` pour chaque message.

Mon carnet : pas encore créé, le coach le créera au démarrage.
(Quand le coach t'a donné le lien du carnet, remplace la ligne ci-dessus par : « Mon carnet est le Claude Doc à ce lien : » suivi du lien.)

Ouvre le carnet avec l'outil Claude Docs à partir de son lien ; ce n'est pas un fichier Google Drive. Il n'existe qu'un carnet : dès que le lien est là, travaille toujours dans celui-ci.
```

## 5. Ton premier échange : le démarrage

1. Dans le projet **Coach**, ouvre une nouvelle conversation.
2. Si Google Drive est connecté à ton compte Claude, désactive-le dans cette conversation (**+** près de la zone de message, puis **Connecteurs**) : sinon Claude risque de chercher ton carnet dans Drive.
3. Écris : **« Je veux commencer »**.
4. **Garmin** : le coach te propose de brancher ta montre. Il t'explique d'abord les risques de ce service non officiel (missingmcp), puis te guide pas à pas, **sur ordinateur**. Tu peux refuser.
5. Le coach crée ton **carnet** (un document Claude où il note tout) et te donne son lien. **Colle ce lien dans les instructions du projet**, comme indiqué entre parenthèses.
6. Réponds à ses questions, étape par étape (8 étapes : profil, objectifs, contraintes, verdict, semaine-type, plan, premier bloc, première semaine). Tu peux t'arrêter après chaque étape.

## 6. Au quotidien

Un seul mot à retenir : **« check »**.

| Tu écris | Quand | Ce que fait le coach |
|---|---|---|
| **« check »** | quand tu veux, surtout après une séance importante, et le **dimanche** après ta séance | Il regarde ta montre et choisit lui-même : un point rapide (« RAS » s'il n'y a rien à dire), le **bilan de la semaine** le dimanche (quelques questions, puis la semaine suivante), ou un bilan court si tu as sauté le dimanche |
| ce qui t'arrive | dès que ça arrive | Douleur, maladie, voyage, semaine chargée : il adapte |

**En option, avec un forfait payant**, Claude peut préparer ton bilan tout seul. Dans le projet, écris : « Chaque dimanche à 19 h, utilise le skill coach et prépare le temps 1 de mon bilan du dimanche. Mon carnet : » suivi de ton lien. Clique sur **Planifier**. Le dimanche soir, ouvre la notification (ou **Planifiées**, dans le menu de gauche) et réponds aux questions.

Quelques règles du jeu :

- **Sans cette option, c'est toi qui lances le coach**, avec « check ».
- **Rien ne change dans ta montre sans ton « GO »** : le coach te montre d'abord ce qu'il va créer, déplacer ou supprimer, puis attend que tu écrives **GO**. Si tu demandes un changement ou un ajout dans le même message, il n'écrit rien : il te remontre la liste corrigée et attend un nouveau GO.
- Ses questions sont numérotées (❓ Q1, Q2…). Quand il te donne une recommandation (➡️), répondre **« OK »** veut dire que tu la suis.
- Il te dit à quel point chaque conseil est prouvé (« solide », « peu étudié », « habitude de coach »…). Demande **« pourquoi ? »** pour avoir l'étude.
- Il propose, **tu décides**. Il peut te challenger une fois, puis il applique ton choix.

## 7. Mettre à jour le coach

Quand une nouvelle version sort, télécharge le nouveau **`coach.zip`** sur https://github.com/Fafou59/coach-sportif/releases/latest et réimporte-le comme à l'étape 3. Si l'ancien reste affiché, supprime-le. Ton carnet et tes séances ne bougent pas.

## Bon à savoir

- **Ce n'est pas un médecin.** En cas de douleur forte, de douleur qui augmente, de malaise ou de fièvre, le coach te dira de consulter : suis ce conseil.
- **Ton carnet t'appartient** : il est dans ton compte Claude. Le coach te proposera d'en exporter une copie. Ne le supprime pas.
- **Quota de messages** : tous les forfaits en ont un, plus haut en Pro. S'il est atteint, reprends quelques heures plus tard. Le carnet garde les étapes terminées.

## En cas de souci

| Ce qui se passe | Que faire |
|---|---|
| Le coach dit que Garmin n'est pas branché | Vérifie que le connecteur Garmin est activé dans la conversation (**+ > Connecteurs**) ; sinon, le coach te guide pour le brancher |
| Le coach ne retrouve pas ton carnet | Vérifie que le lien du carnet est bien dans les instructions du projet, et que Google Drive est désactivé |
| Le coach ne semble pas « coach » | Vérifie que le skill **coach** est activé (étape 3) et que tu écris dans le projet **Coach** |
