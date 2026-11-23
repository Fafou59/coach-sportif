> Instantané de recherche du 23/11/2026 (ticket #46). Les pages citées évoluent vite : relire les sources avant de construire.

# Recherche — Quel outillage pour rejouer les scénarios de test du skill `coach` ?

## 1. Question

Quel outil permet de rejouer **automatiquement**, à chaque version (Q138), des scénarios de test du skill `coach` ?

Un scénario = un athlète fictif, des données Garmin simulées, un carnet local, plusieurs tours de dialogue (l'athlète répond aux questions du coach), puis des propriétés vérifiées par la machine : règles du référentiel, format B, mêmes chiffres d'un passage à l'autre.

Outils comparés : le Claude Agent SDK, `claude plugin eval` (Claude Code) et les évaluations du skill `skill-creator`.

Sources : documentation officielle d'Anthropic (code.claude.com, support.claude.com) et dépôt GitHub `anthropics/claude-plugins-official`. Liste en § 6. Ce qui n'y figure pas est marqué **inférence** ou **à vérifier**.

## 2. Ce que les sources établissent

### 2.1 Claude Agent SDK (Python ou TypeScript)

- C'est Claude Code sous forme de bibliothèque : mêmes outils, même boucle, skills, MCP, sessions, hooks [S1]. Python 3.10+ ou Node 18.14+ ; le binaire Claude Code est fourni avec le paquet [S2].
- **Skill tel quel** : chargé depuis le disque (`.claude/skills/<nom>/SKILL.md`, dossiers ajoutés par `add_dirs`, ou option `plugins`) ; pas d'API pour l'enregistrer en mémoire [S3]. Le dossier produit par `scripts/build_skill.py` (`dist/coach/`, référentiel compris) peut donc servir sans modification.
- **Garmin simulé** : on écrit des outils dans un serveur MCP « dans le processus » (`@tool` + `create_sdk_mcp_server` en Python). Les noms deviennent `mcp__<serveur>__<outil>` [S4]. Un serveur `garmin` peut exposer `get_activities_by_date`, `get_scheduled_workouts`, `upload_workout`, `schedule_workout`, lire des fichiers JSON et refuser ou journaliser toute écriture.
- **Carnet local** : même procédé, un faux serveur qui lit et modifie un fichier Markdown local (**inférence** : aucune page ne traite ce cas précis).
- **Plusieurs tours** : `ClaudeSDKClient` (Python) garde la session ouverte ; le script lit la réponse, puis envoie le message suivant [S5]. L'athlète fictif est donc du code : réponses écrites d'avance, ou un second appel au modèle qui joue l'athlète.
- **Vérifications** : libres, en Python, sur la transcription et sur les appels d'outils. Aucun correcteur fourni : tout est à écrire.
- **Coût** :
  - La doc du SDK demande une clé API à qui construit un produit ; l'interdit vise les développeurs tiers qui offrent la connexion claude.ai à leurs utilisateurs [S1][S2][S6].
  - Les limites annoncées de Pro, Max et Ultra « supposent un usage ordinaire et individuel de Claude Code et de l'Agent SDK » [S6].
  - L'article d'aide d'Anthropic : connecté avec son forfait, le SDK et `claude -p` puisent dans les limites de l'abonnement. Un changement annoncé de l'usage du SDK est **suspendu** depuis le 15/06/2026 [S7].
  - Avec une clé API (`ANTHROPIC_API_KEY`), c'est facturé à l'usage. En mode non interactif, la clé passe avant la connexion claude.ai [S8].
  - Les limites Pro (fenêtre de 5 h et limite hebdomadaire) sont partagées entre claude.ai et Claude Code [S9].

### 2.2 `claude plugin eval` (Claude Code)

- Lance chaque cas dans une session `claude -p` isolée, avec le plugin seul chargé ; 3 passages par cas, et autant sans le plugin pour mesurer son apport [S10]. Claude Code v2.1.269 ou plus.
- **Skill tel quel** : il faut un plugin (`plugin.json`) ou un « plugin dossier de skills » [S10]. Il faudrait donc un plugin de test qui emballe `dist/coach/`.
- **Garmin simulé** : prévu. Un fichier par outil dans `evals/mocks/<serveur>/<outil>.md` ; réponse fixe, réponse jouée par le modèle juge (`type: agent`), garde `expect:` sur les paramètres, et rejeu des réponses enregistrées [S10]. Condition : le serveur doit être déclaré dans la config MCP du plugin.
- **Carnet local** : vos serveurs MCP personnels et les connecteurs claude.ai ne se chargent pas ; l'outil Artifact est coupé [S10]. Il faut un faux serveur « docs » déclaré par le plugin, ou un fichier local écrit avec `Write`/`Edit` (outils à accorder).
- **Plusieurs tours** : **non**. Un cas = un message. Seule voie : `context.history_file`, une conversation enregistrée (`.jsonl`) dont le message du cas devient le tour suivant [S10]. L'historique est figé : l'athlète ne réagit pas à ce que le coach vient de dire.
- **Vérifications** : six types de correcteurs. `regex`, `tool_used`, `tool_order`, `file_exists` (gratuits) ; `llm` et `baseline` (modèle juge). « Il n'y a pas de correcteur en code personnalisé » [S10]. Le format B se vérifie bien par regex ; les règles du référentiel par juge ; la stabilité des chiffres seulement contre une valeur attendue écrite d'avance.
- **Sortie** : tableau, `report.html`, JSON versionné, code de sortie pour la CI [S10].
- **Coût** : « chaque passage et chaque juge est un vrai appel au modèle sur votre compte, compté sur l'usage de votre forfait ou sur votre facture API » [S10]. Fonctionne donc avec la connexion Pro.
- **Windows** : accorder `Bash` exige le bac à sable du système, absent sous Windows natif (WSL2 requis) [S10]. Nos scénarios n'en ont pas besoin.

### 2.3 Évaluations du skill `skill-creator`

- Un plugin officiel, utilisé **dans une conversation** Claude Code. Claude y écrit `evals/evals.json`, lance un sous-agent par cas (avec et sans le skill), note chaque assertion, agrège un benchmark et ouvre une page de relecture [S11][S12].
- **Cas** : `prompt`, `expected_output`, `files`, `expectations` (phrases à vérifier) [S13]. Un seul message par cas ; ni faux serveur MCP, ni athlète simulé.
- **Vérifications** : un sous-agent « grader » juge chaque assertion ; un script seulement si Claude en écrit un pendant la session [S12]. La relecture humaine est au cœur de la méthode.
- **Automatisation** : faible. C'est Claude qui pilote, à la demande, dans la conversation. Seule l'optimisation de la description passe par des scripts (`run_eval.py`, qui appelle `claude -p`) [S12][S14].
- Les deux formats (`evals.json` et `evals/` de `plugin eval`) ne sont pas interchangeables [S10][S11].
- **Coût** : tourne dans Claude Code, donc sur les limites du forfait (**inférence** depuis [S9] ; aucune page ne chiffre `skill-creator`).

## 3. Tableau comparatif

| Outil | Skill tel quel | Garmin simulé, carnet local | Athlète fictif, plusieurs tours | Vérifs automatiques | Coût | Effort |
|---|---|---|---|---|---|---|
| **Agent SDK (Python)** | Oui, depuis `dist/coach/` [S3] | Oui : faux serveurs MCP en Python (garmin, docs) [S4] | **Oui** : `ClaudeSDKClient`, réponses scriptées ou modèle-athlète [S5] | Toutes, en code (format B, règles, chiffres entre 2 passages) ; juge à écrire soi-même | Forfait Pro si connecté, usage individuel [S6][S7] ; sinon clé API à l'usage [S2] | Élevé au départ (harnais à écrire), moyen ensuite |
| **`claude plugin eval`** | Via un plugin de test qui emballe le skill [S10] | Garmin : oui, mocks intégrés [S10]. Carnet : faux serveur ou fichier local | **Non** : un message par cas ; historique figé possible [S10] | Regex, outils appelés, juge ; pas de code perso ; pas de comparaison entre passages [S10] | Forfait ou facture API [S10] | Faible à moyen (fichiers, pas de code) |
| **`skill-creator`** | Oui, chemin du skill [S12] | Non prévu | Non | Juge par sous-agent, relecture humaine [S12] | Forfait (inférence [S9]) | Faible, mais rien ne se rejoue seul |

## 4. Points bloquants

1. **Plusieurs tours avec un athlète qui répond** : seul l'Agent SDK le permet. `plugin eval` n'accepte qu'un message par cas, et un historique figé [S10]. `skill-creator` non plus [S13]. C'est le critère central du ticket.
2. **Chiffres identiques entre deux passages** : `plugin eval` n'a pas de correcteur en code [S10] ; il ne compare pas deux passages entre eux. Le SDK le permet par script.
3. **Carnet Claude Doc** : aucun outil ne branche le vrai connecteur dans un test isolé (`plugin eval` l'exclut [S10]). Dans tous les cas, il faut un faux serveur « docs » qui imite les outils `read`, `update`, `batch`, `create` sur un fichier local.
4. **Fidélité** : les trois outils font tourner le skill dans Claude Code, pas dans claude.ai où l'athlète l'utilise. Invite système et outils diffèrent. Un test vert ne remplace pas une répétition réelle sur claude.ai.
5. **Limites Pro** : la fenêtre de 5 h et la limite hebdomadaire sont partagées avec l'usage normal de claude.ai [S9]. Aucun chiffre public ne dit combien de scénarios elles couvrent. Un passage en erreur de limite compte 0 dans `plugin eval` [S10].
6. **Poste de travail** : `claude` n'est pas dans le PATH ; seule la version embarquée dans l'appli de bureau existe (dossier 2.1.330). `plugin eval` demande la CLI ; le SDK apporte son propre binaire [S2].

## 5. Recommandation

**Agent SDK en Python**, connecté au forfait Pro, avec un harnais maison dans `tests/scenarios/`.

Pourquoi :
- c'est le seul outil qui joue un vrai dialogue sur plusieurs tours (point bloquant 1) ;
- les vérifications sont du code : format B par regex, règles par contrôles ciblés, et comparaison des chiffres entre deux passages (point bloquant 2) ;
- Python est déjà l'outil du dépôt (`scripts/build_skill.py`) et Python 3.14 est installé ;
- coût : usage individuel sur le forfait Pro, explicitement prévu par les conditions [S6] et l'article d'aide [S7]. La clé API reste le plan B si les limites Pro gênent l'usage quotidien.

Forme proposée :
- skill chargé depuis `dist/coach/` après `build_skill.py` ;
- faux serveur `garmin` (fichiers JSON par athlète, écritures journalisées, jamais envoyées) ;
- faux serveur `docs` sur un carnet Markdown local ;
- athlète fictif **scripté** d'abord (réponses fixes : reproductible, moins cher) ; athlète joué par le modèle plus tard, si besoin ;
- chaque scénario joué deux fois ; rapport des propriétés en échec.

À ne pas retenir :
- `claude plugin eval` comme outil principal : pas de multi-tours. Il reste utile plus tard pour des contrôles d'un seul tour (déclenchement du skill, format B d'une réponse) avec ses mocks Garmin.
- `skill-creator` : bon pour améliorer le skill à la main, pas pour rejouer seul à chaque version.

Faits à vérifier avant de construire (§ 7).

## 6. Sources (pages ouvertes le 23/11/2026)

- [S1] Agent SDK overview — https://code.claude.com/docs/en/agent-sdk/overview
- [S2] Agent SDK quickstart — https://code.claude.com/docs/en/agent-sdk/quickstart
- [S3] Agent SDK, skills — https://code.claude.com/docs/en/agent-sdk/skills
- [S4] Agent SDK, custom tools (serveur MCP dans le processus) — https://code.claude.com/docs/en/agent-sdk/custom-tools
- [S5] Agent SDK, messages successifs (streaming input) — https://code.claude.com/docs/en/agent-sdk/streaming-vs-single-mode
- [S6] Claude Code, legal and compliance — https://code.claude.com/docs/en/legal-and-compliance
- [S7] Aide Claude, « Use the Claude Agent SDK with your Claude plan » — https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan
- [S8] Claude Code, authentication — https://code.claude.com/docs/en/authentication
- [S9] Aide Claude, « Use Claude Code with your Pro, Max, or Ultra plan » — https://support.claude.com/en/articles/11145838-using-claude-code-with-your-pro-or-max-plan
- [S10] Claude Code, « Test plugins with evals » — https://code.claude.com/docs/en/plugin-evals
- [S11] Claude Code, skills (§ Run evals with skill-creator) — https://code.claude.com/docs/en/skills
- [S12] `skill-creator`, SKILL.md — https://github.com/anthropics/claude-plugins-official/blob/main/plugins/skill-creator/skills/skill-creator/SKILL.md
- [S13] `skill-creator`, schémas JSON — https://github.com/anthropics/claude-plugins-official/blob/main/plugins/skill-creator/skills/skill-creator/references/schemas.md
- [S14] `skill-creator`, run_eval.py — https://github.com/anthropics/claude-plugins-official/blob/main/plugins/skill-creator/skills/skill-creator/scripts/run_eval.py

## 7. Faits incertains, à vérifier

1. **Connexion Pro dans le SDK sous Windows** : le SDK reprend-il la connexion de l'appli de bureau, ou faut-il `claude auth login` ou `claude setup-token` (`CLAUDE_CODE_OAUTH_TOKEN`) ? [S8] dit que ce jeton exige un forfait payant, sans citer le SDK. Test : un « bonjour » d'un tour, puis `/status`.
2. **Pro nommé ?** L'article [S7] parle de « votre forfait » sans nommer Pro ; [S6] nomme Pro. Le changement « suspendu » pourrait revenir : relire [S7] avant chaque gros chantier.
3. **Capacité des limites Pro** : combien de scénarios par fenêtre de 5 h ? Aucun chiffre public. À mesurer sur un premier scénario.
4. **Paquet Python sur Python 3.14 / Windows** : roue avec binaire embarqué disponible ? Sinon, installer Claude Code nativement [S2].
5. **Faux serveur `docs`** : reproduire assez fidèlement les outils Claude Docs pour que le skill s'en serve sans modification (noms, paramètres). Sinon, prévoir une consigne de test comme le « MODE RÉPÉTITION ».
6. **`plugin eval` sur ce poste** : disponible pour un compte Pro (pas de message « early access » ou « unavailable ») et lançable depuis une CLI installée nativement ? Seulement utile si on l'ajoute plus tard.
