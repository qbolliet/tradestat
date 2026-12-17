# Prompts de refactoring : découpage en trois dépôts de code et un dépôt de déploiement, puis fin de la mise en production

> Compagnon de **`REFACTORING_ARCHITECTURE.md`** (ci-après « RARCH »), qui fait foi pour la
> répartition du code. `PIPELINE_ARCHITECTURE.md` (« ARCH ») reste la référence du
> comportement du pipeline. Chaque prompt se colle **tel quel** dans une **nouvelle session
> Claude Code**, ouverte à la racine du dépôt indiqué. Il contient le contexte nécessaire et
> renvoie aux sections de RARCH et d'ARCH à lire.
>
> Rédigé le 2026-12-02, après K-01 à K-17d de `PIPELINE_PROMPTS.md` (production active en
> `cloud`). Les deux prompts restants de ce fichier, **K-17b** et **K-18**, sont **réécrits**
> ici pour la nouvelle organisation en fin de parcours. Ils remplacent leurs versions de
> `PIPELINE_PROMPTS.md`.
>
> Dépôts, tous clonés dans le même dossier parent (`…\COD Code\`) :
> **`tradestat`** (existant, renommé depuis `trade-analysis` en M-00 ; ne gardera que la
> méthodologie), **`armature`** (nouveau,
> squelette de mise en production réutilisable par tout pipeline Kedro : ML, statistique,
> règles métier ; **backend seulement**), **`trade-analysis`** (nouveau, projet de
> production : backend et frontend), **`platform`** (nouveau, déploiement GitOps par ArgoCD
> des services partagés et des projets, sans code), plus l'arbre de travail en lecture
> seule **`tradestat-pre-split`** (tag `pre-split`, créé en M-01).
>
> **Révision du 2026-12-16** (après le point 2 de M-06b) : **la suite se trouve dans
> `FINALISATION_PROMPTS.md`**, qui remplace tout à partir du point 3 de M-06b. Rien n'est en
> production, donc la bascule prudente et ses semaines de surveillance n'ont plus d'objet. Ne
> reste à exécuter depuis ce fichier que R-13, quand le projet PIB sera prêt. E-10 est abandonné
> (Superset est conservé) et P-04 n'a plus d'objet.
>
> **Révision du 2026-12-03** (après M-00) : `armature` ne gabarise que le backend ; le
> frontend Superset devient un chart autonome du projet ; la bascule R-12 se fait sous
> ArgoCD ; les services avec état (PostgreSQL, MLflow) sont migrés sous `platform` en P-02.
> Voir RARCH RD-15 à RD-21.
>
> **Révision du 2026-12-09** (après P-01, avant M-06b), à la suite d'une relecture des
> quatre dépôts : voir `REVISION_ARCHITECTURE.md` (« VARCH ») et `REVISION_PROMPTS.md`.
> - Les prompts **V-01 à V-06** de `REVISION_PROMPTS.md` s'exécutent **avant M-06b**. Ils
>   comprennent la restructuration des dépendances (utilitaires DuckLake dans
>   `dt-ducklake-manager`, `armature` sans base imposée, adoption par `trade-analysis`).
>   Celle-ci est avancée avant la bascule, pour qu'une seule recette demo, lente, valide
>   la structure définitive. Les anciens E-01 à E-03 sont devenus V-04 à V-06.
> - Deux phases s'ajoutent ici :
>   - la **phase 6** (E-04 : adoption du SMAA corrigé), après M-07, pendant l'attente
>     de M-08 ;
>   - la **phase 7** (E-05 à E-10, P-03, P-04 : alignement sur le template, exposition
>     par l'API GraphQL et un portail), après M-09.
> - `PIPELINE_ARCHITECTURE.md` (« ARCH ») et `PIPELINE_PROMPTS.md` ne sont pas rétablis
>   (RARCH, décision du 2026-12-08). Les prompts restants lisent donc les pages
>   `docs/architecture.md`, `docs/exploitation.md` et `docs/supervision.md` du projet, et y
>   écrivent leurs runbooks. Pour un identifiant historique (PD-xx, PQ-xx), ils le lisent
>   au besoin par `git show f5f06ec^:PIPELINE_ARCHITECTURE.md` dans
>   `../tradestat-pre-split`, en lecture seule.

## Mode d'emploi

1. Respecter l'ordre du tableau ci-dessous et les **actions manuelles** 🖐 placées entre les
   prompts. R-07 → R-08 (dépôt `armature`) et R-09 (dépôt `tradestat`) peuvent tourner
   en parallèle.
2. Avant de coller un prompt : `/model` pour le modèle, `/effort` pour le niveau d'effort,
   et `Shift+Tab` jusqu'à « plan mode » quand c'est indiqué. Relire et valider le plan avant
   l'exécution.
3. Lancer la session **depuis le dossier du dépôt indiqué**, avec les dossiers frères
   listés dans « Lancement » (`claude --add-dir …`) : une session n'a sinon pas le droit de
   lire ou d'écrire hors de son dépôt.
4. Chaque prompt se termine par des **critères d'acceptation**. Le prompt n'est pas terminé
   tant qu'ils ne sont pas vérifiés.
5. **Aucune session ne commite.** Chaque prompt se termine par la proposition d'un ou
   plusieurs messages de commit (Conventional Commits, en anglais, avec les fichiers
   concernés). Après chaque prompt : relire le diff, lancer `uv run pytest -m "not slow"`,
   puis commiter soi-même avec le message proposé, ajusté au besoin. Seule exception
   encadrée : l'historique extrait par `git filter-repo` en R-07 et R-10. La session le
   prépare hors du dépôt et le présente ; il n'est importé qu'après relecture et accord
   explicite. Ce sont alors des commits existants réécrits, pas un diff de la session.
6. Si une session découvre qu'une hypothèse de RARCH est fausse, elle **met RARCH à jour**
   (section concernée + journal) dans le même travail et le signale dans son résumé final.
7. **Gel fonctionnel** de R-01 à R-12 (RARCH RD-14) : aucune évolution de comportement. Un
   correctif de production passe par une branche `hotfix/*`.
8. 🔌 : prompt lancé **depuis un service VSCode Onyxia** (accès `kubectl`, `helm`,
   PostgreSQL, S3, MLflow, Superset). Les autres se lancent en local.
9. **Sous-agents** : à partir de R-04, chaque prompt autorise la session à déléguer à des
   sous-agents moins coûteux (bloc « SOUS-AGENTS »). Le modèle et l'effort du tableau
   restent ceux de la session principale.

## Vue d'ensemble

| ID | Titre | Phase | Dépôt de la session | Modèle | Effort | Mode plan | Dépend de |
|---|---|---|---|---|---|---|---|
| 🖐 M-00 | Décisions, branche de référence, outils | 0 | — | — | — | — | — |
| 🖐 M-00b | Vérification de la plateforme (ArgoCD, CloudNativePG, secrets) | 0 | — | — | — | — | — (avant R-06) |
| R-01 | Inventaire, manifeste et références de non-régression | 0 | tradestat | **Opus** | high | **Oui** | M-00 |
| R-02 | Frontière de `tradestat` : protocole de suivi, verrou méthodologique, contrats d'import | 1 | tradestat | **Opus** | high | **Oui** | R-01 |
| R-03 | Socle en place (1/3) : DuckLake, fraîcheur, curseurs, service, maintenance, résultat d'étape | 1 | tradestat | **Opus** | xhigh | **Oui** | R-02 |
| R-04 | Socle en place (2/3) : intégration Kedro, MLflow, Argo, commandes d'administration | 1 | tradestat | **Opus** | xhigh | **Oui** | R-03 |
| R-05 | Socle en place (3/3) : étapes génériques de téléchargement et de publication | 1 | tradestat | **Opus** | high | **Oui** | R-04 |
| R-06 | Déploiement réutilisable en place : chart bibliothèque backend, charts du projet, console `armature`, CI réutilisable | 1 | tradestat | **Opus** | high | **Oui** | R-05, M-00b |
| 🖐 M-01 | Fusion, tag `pre-split`, arbre de travail | — | — | — | — | — | R-06 |
| 🖐 M-02 | Création des dépôts GitHub `armature`, `trade-analysis` et `platform` | — | — | — | — | — | M-01 |
| R-07 | Création du dépôt `armature` (historique, paquet, CI, charts, docs) | 2 | **armature** | **Opus** | high | **Oui** | M-02 |
| 🖐 M-03 | Push, release `armature` v0.1.0, charts publics | — | — | — | — | — | R-07 |
| R-08 | Template copier et exemple « prévision » | 2 | **armature** | **Opus** | high | **Oui** | M-03 |
| 🖐 M-04 | Release `armature` v0.2.0 | — | — | — | — | — | R-08 |
| R-09 | Recentrage du dépôt `tradestat` sur son paquet | 2 | tradestat | Sonnet | high | **Oui** | M-01 |
| 🖐 M-05 | Fusion, release `tradestat` v0.2.0 | — | — | — | — | — | R-09 |
| R-10 | Création du dépôt `trade-analysis` | 2 | **trade-analysis** | **Opus** | xhigh | **Oui** | M-04, M-05 |
| R-11 | CI, image, chart et documentation du projet | 2 | **trade-analysis** | Sonnet | medium | Non | R-10 |
| 🖐 M-06 | Push, image et charts publics, Pages, clone sur Onyxia | — | — | — | — | — | R-11 |
| P-01 | Dépôt `platform` : amorçage ArgoCD, Applications du projet, secrets | 3 | **platform** | **Opus** | high | **Oui** | M-06, M-00b |
| V-01 → V-06 | Révision avant bascule : correctifs, restructuration des dépendances (voir `REVISION_PROMPTS.md`) | 3 | tradestat, dashboard-template-database, statflows, armature, trade-analysis | Sonnet / **Opus** (V-02, V-04, V-05) | medium à xhigh | selon le prompt | P-01 |
| 🖐 M-06b | Push de `platform`, amorçage d'ArgoCD et de l'application racine | — | — | — | — | — | MV-01, MV-03 |
| R-12 🔌 | Recette post-découpage (zéro recalcul) et bascule de la production sous ArgoCD | 3 | **trade-analysis** (+ `platform`) | **Opus** | high | **Oui** | M-06b |
| 🖐 M-07 | Surveillance d'une semaine de production | — | — | — | — | — | R-12 |
| E-04 🔌 | `trade-analysis` : SMAA corrigé, recalcul ciblé | 6 | **trade-analysis** (+ `platform`) | **Opus** | high | **Oui** | M-07 |
| 🖐 ME-04 | Surveillance après recalcul | — | — | — | — | — | E-04 |
| 🖐 M-08 | Données réelles complètes, présentation passée | — | — | — | — | — | M-07 (ME-04 conseillé) |
| K-17b 🔌 | Retrait des données de démonstration et fictives sur le cluster (réécrit) | 4 | **trade-analysis** | Sonnet | high | **Oui** | M-08 |
| P-02 🔌 | Services partagés sous `platform` : PostgreSQL CloudNativePG, MLflow, Argo Workflows | 4 | **platform** | **Opus** | high | **Oui** | K-17b |
| 🖐 M-10 | Surveillance, arrêt des anciens services Onyxia | — | — | — | — | — | P-02 |
| K-18 | Nettoyage final des quatre dépôts (réécrit) | 4 | **trade-analysis** (+ frères) | Sonnet | high | **Oui** | M-10 |
| 🖐 M-09 | Commits, releases, nettoyage local | — | — | — | — | — | K-18 |
| E-05 | Alignement sur le template après le découpage (cadences, versions des charts) | 7 | **trade-analysis** (+ `armature`, `platform`) | Sonnet | high | **Oui** | M-09 |
| 🖐 ME-05 | Releases et montée de version dans `platform` | — | — | — | — | — | E-05 |
| E-06 | `armature` : publication de service au contrat de données, fragment d'exposition | 7 | **armature** | **Opus** | high | **Oui** | M-09 |
| E-07 | API GraphQL : secrets par catalogue, branchement des projets | 7 | **dashboard-template-api** | Sonnet | high | **Oui** | M-09 |
| 🖐 ME-06 | Releases `armature` v0.4.0 et chart de l'API ; dépôt `portal` ; domaine | — | — | — | — | — | E-06, E-07 |
| E-08 | `trade-analysis` : exposition des résultats au contrat | 7 | **trade-analysis** (+ `platform`) | Sonnet | high | **Oui** | ME-05, ME-06 |
| E-09 | Portail : instance du template frontend | 7 | **portal** | Sonnet | high | **Oui** | ME-06 |
| 🖐 ME-07 | Releases du projet et du portail | — | — | — | — | — | E-08, E-09 |
| P-03 🔌 | `platform` : API GraphQL et portail sous ArgoCD | 7 | **platform** | **Opus** | high | **Oui** | ME-07 |
| 🖐 ME-08 | Recette du portail par les utilisateurs | — | — | — | — | — | P-03 |
| E-10 🔌 | *(facultatif)* Retrait de Superset | 7 | **trade-analysis** (+ `platform`) | Sonnet | high | **Oui** | ME-08 |
| P-04 | *(facultatif)* Gabarit de plateforme `platform-template` | 7 | **platform-template** | **Opus** | high | **Oui** | P-03, seconde instance prévue |
| R-13 | *(facultatif)* Amorçage du projet PIB / finances publiques depuis le template | 5 | **gdp-forecast** | Sonnet | high | **Oui** | M-04 |

```mermaid
flowchart LR
  M00((M-00)) --> M00b
  M00 --> R01 --> R02 --> R03 --> R04 --> R05 --> R06 --> M01((M-01))
  M01 --> M02((M-02)) --> R07 --> M03((M-03)) --> R08 --> M04((M-04))
  M01 --> R09 --> M05((M-05))
  M04 --> R10
  M05 --> R10 --> R11 --> M06((M-06)) --> P01 --> V01_06[V-01 → V-06] --> M06b((M-06b)) --> R12 --> M07((M-07)) --> M08((M-08)) --> K17b --> P02 --> M10((M-10)) --> K18 --> M09((M-09))
  M00b((M-00b)) --> R06
  M00b --> P01
  M04 -.-> R13
  M07 --> E04 --> ME04((ME-04))
  ME04 -.-> M08
  M09 --> E05 --> ME05((ME-05))
  M09 --> E06 --> ME06((ME-06))
  M09 --> E07 --> ME06
  ME05 --> E08
  ME06 --> E08 --> ME07((ME-07))
  ME06 --> E09 --> ME07
  ME07 --> P03 --> ME08((ME-08)) -.-> E10
  P03 -.-> P04
```

**Choix des modèles.** **Opus** pour les prompts qui déplacent du code en préservant des
invariants subtils : empreintes de fraîcheur, contrat externe, ordre des hooks, rendu Argo
identique, noms de ressources Helm. Opus aussi pour ceux qui conçoivent une interface
réutilisée par d'autres projets (R-07, R-08), qui réécrivent un historique (R-10), qui
conçoivent le déploiement GitOps (P-01) ou qui pilotent une bascule de production ou une
migration de données (R-12, P-02). **Sonnet** pour les prompts dont la
spécification est fermée : suppression guidée par un manifeste (R-09), CI (R-11), procédures
d'exploitation déjà rodées (K-17b), nettoyage (K-18), amorçage depuis un template documenté
(R-13). **Haiku n'est retenu pour aucun prompt** : tous touchent plusieurs fichiers liés
par des invariants, ou des opérations irréversibles. Il convient en revanche aux petites
retouches entre deux prompts : corriger un lint, mettre à jour un lien, régénérer une
référence après un changement déjà admis.

**Niveaux d'effort.** `xhigh` pour les trois prompts les plus volumineux et les plus
risqués (R-03, R-04 : couche générique ; R-10 : historique, renommage du paquet et
alignement sur le template). `high` par défaut. `medium` pour R-11 (CI). **Mode plan**
partout où un mauvais départ coûte cher. R-11 seul s'en passe : la spécification est fermée
et réversible.

**Phases 6 et 7 (révision du 2026-12-09).**
- **Opus** pour les prompts qui conçoivent un contrat réutilisé (E-06), qui modifient une
  valeur calculée en production (E-04) ou qui touchent le cluster (P-03), et pour le
  gabarit de plateforme (P-04).
- **Sonnet** pour les adoptions et les intégrations dont la spécification est fermée par le
  prompt précédent (E-05, E-07, E-08, E-09, E-10).
- Les choix des prompts V-01 à V-06 sont justifiés dans `REVISION_PROMPTS.md`.
- **Mode plan** partout : chaque prompt traverse au moins deux dépôts ou une release.

Les décisions de ces phases sont dans VARCH.

---

## 🖐 M-00 — Avant R-01 : décisions, branche de référence, outils

1. **Décisions** : relire RARCH §6. RQ-01 est tranché (`armature` ; `trade-analysis`,
   paquet `trade_analysis`). Valider au minimum RQ-02 (paquet + copier), RQ-05 (verrou
   dans le projet) et RQ-06 (charts bibliothèques). Pour changer un nom, faire un
   rechercher-remplacer dans `REFACTORING_ARCHITECTURE.md` **et** `REFACTORING_PROMPTS.md`
   avant R-01.
2. **Branche de référence** (RQ-04) : sur GitHub, PR `qb-vulnerabilities` → `main`, fusion
   par *merge commit* (historique conservé). Puis, en local :
   `git switch main; git pull; git switch -c refacto/split`.
3. **Renommage du dépôt actuel en `tradestat`** (le nom `trade-analysis` est réservé au
   projet de production, créé en M-02) :
   - GitHub : **Settings → General → Repository name** → `tradestat`. Mettre à jour la
     description (« International trade statistics toolkit (methodology) »). L'image
     `ghcr.io/qbolliet/trade-analysis` garde son nom (déclaré en dur dans `image.yml`) : les
     correctifs de production (RD-14) continuent de se construire depuis ce dépôt.
   - Local : fermer l'IDE et les sessions Claude Code, puis depuis le dossier parent
     `Rename-Item trade-analysis tradestat`. Dans le dossier renommé :
     `git remote set-url origin https://github.com/qbolliet/tradestat.git`,
     `git fetch`, `uv sync` (l'environnement virtuel contient des chemins absolus).
     À partir de R-01, **toutes les sessions se lancent depuis `tradestat`**.
   - L'ancienne URL du dépôt redirige vers `tradestat` jusqu'à la création du nouveau dépôt
     `trade-analysis` (M-02). Les liens internes (`mkdocs.yml`, README, `Chart.yaml`) ne sont
     pas modifiés avant R-09 à R-11 (RARCH RR-10) : le site Pages migre vers
     `qbolliet.github.io/tradestat` jusqu'à ce que le projet reprenne l'ancienne adresse (M-06).
4. **Outils** (poste local) : `helm` (`winget install Helm.Helm`),
   `uv tool install git-filter-repo`, `uv tool install copier`. Vérifier
   `helm version`, `git filter-repo --version`, `copier --version`. Facultatif :
   `actionlint`.
5. **Gel fonctionnel** (RD-14) : rien ne change sur le cluster jusqu'à R-12.

## 🖐 M-00b — Avant R-06 : vérification de la plateforme (lecture seule)

Ajouté le 2026-12-03 (RARCH RD-17, RD-18, RD-19, RQ-15, RQ-18, RQ-21). À faire depuis un
service VSCode Onyxia, **sans rien créer ni modifier**. Le résultat conditionne P-01 et la
forme de la bascule R-12 : sous ArgoCD, ou repli sur deux releases Helm.

1. **ArgoCD** :
   - `kubectl api-resources | grep -i argoproj` : `applications`, `appprojects` présents ?
   - `kubectl auth can-i create applications.argoproj.io -n <namespace>` ;
   - Onyxia propose-t-il un service ArgoCD dans son catalogue ? Une instance existe-t-elle
     déjà ? Sinon, demander aux administrateurs du SSP Cloud si les CRD d'ArgoCD peuvent
     être installées pour une instance namespacée.
2. **CloudNativePG** :
   - `kubectl api-resources | grep -i cnpg` : `clusters`, `backups`, `scheduledbackups`,
     `databases` ?
   - version de l'opérateur, lue sur un `Cluster` existant (`kubectl get cluster -o yaml`,
     champ `status`, sans afficher de secret) ;
   - `kubectl auth can-i create clusters.postgresql.cnpg.io -n <namespace>`.
3. **Secrets** : CRD `externalsecrets.external-secrets.io` présentes ? Accès au Vault du
   SSP Cloud depuis le namespace ?
4. **Argo Workflows** : version du contrôleur, et possibilité de l'installer soi-même en
   namespacé (CRD présentes).
5. Consigner les réponses dans RARCH (RQ-15, RQ-18, RQ-21, avec journal). Si ArgoCD est
   **impossible**, appliquer le repli de RD-20 : P-01 produit alors des valeurs Helm
   versionnées et des commandes `helm upgrade --install`, et R-12 s'y adapte.

> **Fait le 2026-12-03.** ArgoCD disponible (CRD, droits, service au catalogue Onyxia) :
> pas de repli. CloudNativePG : CRD `clusters`, `backups`, `scheduledbackups` et
> `databases` présentes, droit de créer un `Cluster` ; **version de l'opérateur non
> relevée** : le prompt qui écrit le manifeste `Cluster` (P-01 / P-02) la lit sur le
> cluster et la consigne dans RARCH. External Secrets + Vault disponibles. Argo Workflows :
> CRD présentes, contrôleur namespacé installable.

---

## R-01 — Inventaire, manifeste et références de non-régression

- **Modèle** : Opus · **Effort** : high · **Mode plan** : Oui · **Phase** : 0 · **Dépend de** : M-00
- **Dépôt** : `tradestat`, branche `refacto/split` · **Lancement** : `claude` depuis `tradestat`
- **Après** : relire le diff, commiter avec le message proposé

````text
CONVENTIONS DE RÉDACTION DU CODE (à appliquer à tout le code écrit ou modifié)
- Commentaires internes en FRANÇAIS, à formulation nominale (ex. `# Vérification des
  arguments`, pas `# Vérifier les arguments`) ; expliquer le « pourquoi » plutôt que le
  « quoi » quand le code est clair.
- Docstrings en ANGLAIS, selon la convention Google Style : description concise, puis
  `Args:` (noms, types et descriptions), `Returns:` (type et description), `Raises:`
  (exceptions possibles) et `Examples:` (cas d'usage concrets, doctest quand possible).
- Ne cite dans le code, les commentaires et les docstrings aucun identifiant ni paragraphe
  d'un document d'architecture ou de spécification : décris explicitement toute
  l'information utile (règle, motivation, valeurs attendues) à l'endroit où elle sert.

Dépôt `tradestat`, branche `refacto/split`. Lis `CLAUDE.md`,
`REFACTORING_ARCHITECTURE.md` en entier (ci-après RARCH), puis dans
`PIPELINE_ARCHITECTURE.md` (ARCH) : §2, PD-01, PD-02, PD-10, PD-13, PD-14, PD-24, PD-25,
PD-28, PS-01, PS-10, PS-21, PS-29. Parcours `pyproject.toml`, `kedro_pipeline/`,
`tradestat/tracking/`, `helm/`, `tests/`.

CONTEXTE : je vais découper ce dépôt en trois (RARCH §2) : `tradestat` (méthodologie
`tradestat` seule), `armature` (squelette de mise en production réutilisable par tout
pipeline Kedro — apprentissage automatique, statistique, règles métier : intégration
Kedro, Argo, MLflow, DuckLake, chart Helm du BACKEND seulement) et `trade-analysis`
(projet de production : backend, et frontend Superset en chart autonome). Un quatrième dépôt,
`platform`, déploiera le tout par ArgoCD (RARCH RD-15 à RD-20). La production tourne en environnement `cloud` et devra basculer sans
recalcul ni changement visible. Ce prompt ne modifie AUCUN code de production : il établit
l'inventaire et les références qui prouveront la non-régression à chaque étape suivante.

TRAVAIL
1. Manifeste `refactoring/split-manifest.yml` : chaque fichier suivi (`git ls-files`)
   exactement une fois, avec `destination` ∈ {tradestat, armature, project, split,
   not-migrated}, `target` (chemin cible, RARCH §2.2) et `note` (obligatoire pour `split` :
   ce qui part où, symbole par symbole). Pars de RARCH RS-01. Pour chaque test, applique
   « un test va où va le code qu'il teste » en lisant ses imports ; pour
   `tests/conftest.py`, `tests/sqlite_catalog.py`, `tests/baci_synthetic.py`, décide
   fixture par fixture (ne confonds pas une fixture de test de BACI avec le monde fictif
   de démonstration). Toute divergence avec RS-01 : corrige RS-01 et note-la au journal
   de RARCH.
   Script `refactoring/check_manifest.py` (avec son test) : exhaustivité (aucun fichier
   suivi absent, aucun doublon) et analyse statique des imports (AST) : un fichier
   `armature` n'importe aucun fichier `project`, `tradestat` ou `not-migrated` ; un fichier
   `tradestat` n'importe ni `kedro*`, ni `mlflow`, ni `argo_kedro`, ni `kedro_pipeline`, ni
   `scripts`. Les violations actuelles sont la feuille de route des prompts suivants :
   écris-les dans `refactoring/coupling-report.md`, groupées par prompt (R-02 à R-05) selon
   RARCH.
   Liste dans `refactoring/untracked.md` les fichiers NON suivis de la racine (nom, taille,
   date), SANS ouvrir ni afficher leur contenu : je déciderai de leur sort.
2. Références de non-régression (RARCH RS-08), sous `tests/golden/split/`, pour les
   environnements `cloud`, `demo` et `test` :
   a. `contract-<env>.json` : le contrat externe (RARCH §2.3), calculé SANS I/O à partir de
      la configuration et du code. Catalogues DuckLake (base, alias, schémas, tables,
      `DATA_PATH`), gabarits des registres S3 (fraîcheur, curseurs, téléchargements,
      travail BACI, cache de correspondances), expérience MLflow de chaque tâche, clés de
      tags posées par les hooks, ressources Argo (WorkflowTemplate, CronWorkflow, points
      d'entrée, tâches, paramètres, mutex, labels), noms des secrets et clés
      d'environnement lues (JAMAIS de valeur), schémas Superset.
   b. `fingerprints-<env>.json` : empreinte de fraîcheur de chaque métrique, méthode et
      étape (et par sens de flux), `revision` du verrou méthodologique comprises. Repère
      les fonctions qui construisent ces empreintes dans `kedro_pipeline/steps/` et
      `kedro_pipeline/io/freshness.py`. Quand une empreinte dépend de l'unité, prends un
      petit jeu d'unités représentatif, documenté en tête du fichier.
   c. `dag-<env>.yaml` (`cloud`, `demo` : rendu de `kedro trade render-argo`),
      `serving-<env>.sql` (SQL rendu de chaque table de service, sans connexion),
      `datasets-<env>.json` (`expected_datasets` de `config_check`).
   d. `k8s-<préréglage>-<env>.yaml` : `helm template` du parapluie `helm/trade-analysis`
      (après `helm dependency build`) pour onyxia + cloud, onyxia + demo, generic + cloud,
      NORMALISÉ (RARCH RS-08). Chaque ressource est indexée par (kind, nom) et classée
      `backend` (sous-chart `pipeline`) ou `frontend` (sous-chart `dashboard` et Superset).
      Le parapluie va disparaître et les deux parties seront déployées séparément : la
      comparaison se fera donc ressource par ressource. Pour le frontend, ne garde que le
      contenu comparable (export du tableau de bord, configuration de lecture du
      catalogue), pas les noms. Si `helm` n'est pas installé, arrête-toi et demande-moi de
      l'installer.
   e. `api-tradestat.json`, `api-kedro_pipeline.json` : étends `tools/api_snapshot.py` pour
      accepter une liste de paquets (comportement par défaut inchangé).
   `allowed_changes.yml` : liste vide d'entrées {référence, chemin JSON ou motif, avant,
   après, justification, prompt}, précédée en commentaire des seuls changements
   admissibles (RARCH §2.3).
   `tests/test_split_golden.py` (marqueur `split` déclaré dans `pyproject.toml`, exécuté par
   défaut) recalcule chaque référence et la compare en appliquant `allowed_changes.yml`. En
   cas d'échec, le message est un diff lisible. `refactoring/update_golden.py --check|--write`
   régénère les références : l'écriture ne sert qu'ici ; ensuite, toute différence passe par
   `allowed_changes.yml`. Regroupe le calcul dans un seul module
   (`tests/golden/split/compute.py`, imports en tête) : il suivra le projet en R-10.
3. Ligne de base dans `refactoring/baseline.md` : `uv run pytest` complet (slow compris),
   avec le nombre de tests, la durée et les échecs préexistants éventuels, et les versions
   de kedro, kedro-mlflow, argo-kedro, statflows, dt-ducklake-manager, duckdb, mlflow.

CRITÈRES D'ACCEPTATION
- Manifeste exhaustif (vérifié par test) ; rapport de couplage produit et groupé par prompt.
- `uv run pytest -m "not slow"` vert, `tests/test_split_golden.py` vert ; aucun fichier de
  `tradestat/`, `kedro_pipeline/`, `scripts/`, `config/` ou `helm/` modifié
  (`git diff --stat`).
- RARCH : RS-01 corrigé si besoin, journal complété.
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants.
````

---

## R-02 — Frontière de `tradestat` : protocole de suivi, verrou méthodologique, contrats d'import

- **Modèle** : Opus · **Effort** : high · **Mode plan** : Oui · **Phase** : 1 · **Dépend de** : R-01
- **Dépôt** : `tradestat`, branche `refacto/split` · **Lancement** : `claude` depuis `tradestat`

````text
CONVENTIONS DE RÉDACTION DU CODE (à appliquer à tout le code écrit ou modifié)
- Commentaires internes en FRANÇAIS, à formulation nominale (ex. `# Vérification des
  arguments`, pas `# Vérifier les arguments`) ; expliquer le « pourquoi » plutôt que le
  « quoi » quand le code est clair.
- Docstrings en ANGLAIS, selon la convention Google Style : description concise, puis
  `Args:` (noms, types et descriptions), `Returns:` (type et description), `Raises:`
  (exceptions possibles) et `Examples:` (cas d'usage concrets, doctest quand possible).
- Ne cite dans le code, les commentaires et les docstrings aucun identifiant ni paragraphe
  d'un document d'architecture ou de spécification : décris explicitement toute
  l'information utile (règle, motivation, valeurs attendues) à l'endroit où elle sert.

RÈGLES DU DÉCOUPAGE
- Gel fonctionnel : aucun changement de comportement ; le contrat externe (RARCH §2.3) est
  intangible.
- `tests/test_split_golden.py` reste vert. Une différence n'est ajoutée à
  `tests/golden/split/allowed_changes.yml` (avec sa justification) que si elle fait partie
  des changements admis de RARCH §2.3 ; sinon, arrête-toi et demande.
- Renommage franc : aucun module de compatibilité, aucun ré-export d'ancien chemin ; tous
  les imports sont mis à jour (code, tests, outils, configuration).
- `git mv` pour tout déplacement (historique conservé).
- `uv run pytest` complet (slow compris) vert avant de rendre la main.
- Si une hypothèse de RARCH est fausse : mets RARCH à jour (section + journal) et signale-le.

Dépôt `tradestat`, branche `refacto/split`. Lis `CLAUDE.md`,
`REFACTORING_ARCHITECTURE.md` (RARCH : §1, §2, RD-03 à RD-06, RS-01 à RS-04, RS-08),
`refactoring/coupling-report.md` (section R-02), ARCH PS-19 et PS-31 (suivi et rapport de
run), puis `tradestat/tracking/` et `kedro_pipeline/methodology.py`.

OBJECTIF : rendre `tradestat` indépendant de toute orchestration, et créer le paquet
`armature/` (à la racine du dépôt, sous son nom définitif) avec ses deux premiers modules :
suivi d'exécution et verrou méthodologique.

TRAVAIL
1. Suivi (RARCH RD-04).
   - `tradestat/tracking/` devient le module `tradestat/tracking.py`, réduit à `RunTracker`,
     `NullTracker`, `NULL_TRACKER`, `flatten_metrics`, `run_params` (et leurs dépendances
     privées). Mets à jour les imports de `tradestat/trade`, sans autre changement de
     méthodologie.
   - `armature/tracking/base.py` : protocole `RunTracker` structurellement identique,
     traqueurs de capture et d'enregistrement, `ArtifactCollector`, `flatten_*`,
     `log_metrics_series`, `rekey_metrics`, `run_params`. `armature/tracking/mlflow.py`.
     `armature/tracking/report.py` (moteur pur).
   - `armature/tracking/sections.py` : registre `étape → (chiffres clés, sections)` consommé
     par le moteur de rapport. `tradestat/tracking/figures.py` part dans
     `kedro_pipeline/reporting/figures.py`, qui déclare ses sections. Le registre est
     INJECTÉ là où le rapport est construit (pas de registre global implicite).
   - Test de conformité : les traqueurs de `armature` satisfont
     `tradestat.tracking.RunTracker` (signatures comparées, pas seulement `isinstance`).
2. Verrou méthodologique (RARCH RD-05).
   - `armature/methodology.py` : mécanisme générique (empreinte d'AST normalisée, lecture et
     écriture du lock, `--bump`, `--accept`, vérification). Les sources sont déclarées
     `module[::objet]` et résolues par `importlib`, et non plus par chemin relatif à la
     racine du dépôt. Le chemin du lock et les déclarations sont des arguments.
   - `kedro_pipeline/methodology_sources.py` reçoit les déclarations actuelles, converties
     en noms de module. `kedro_pipeline/methodology.lock` reste en place. `revised()` et la
     lecture des `revision` passent par `armature.methodology`. La commande
     `python -m kedro_pipeline.methodology lock …` est conservée jusqu'à R-04.
   - Si `code_hash` change pour une raison purement mécanique, régénère avec `--accept`
     UNIQUEMENT et ajoute l'entrée à `allowed_changes.yml`. AUCUNE `revision` ne bouge :
     compare le lock avant et après.
3. Contrats d'import : `import-linter` (groupe dev) et `.importlinter`.
   (a) `tradestat` n'importe ni `kedro`, `kedro_mlflow`, `kedro_datasets`, `mlflow`,
   `argo_kedro`, `plotly`, `kedro_pipeline`, `scripts`, `armature`.
   (b) `armature` n'importe ni `tradestat`, ni `kedro_pipeline`, ni `scripts`.
   Le contrat (b) peut lister en `ignore_imports` les couplages encore présents, CHACUN
   annoté du prompt qui le supprimera (R-03 à R-05) ; la liste sera vide à la fin de R-05.
   Ajoute `uv run lint-imports` à `.github/workflows/ci.yml`. Test d'exécution : un
   sous-processus importe `tradestat` et tous ses sous-modules derrière un « meta path
   finder » qui refuse `kedro*`, `mlflow*`, `argo_kedro*`, `armature*`, `kedro_pipeline*`.
4. Dépendances optionnelles : `plotly` (extra `reports`) et `mlflow` (extra `tracking`)
   restent importés paresseusement dans `armature` ; leur absence ne désactive que les
   fonctions qui en ont besoin, comme aujourd'hui.

CRITÈRES D'ACCEPTATION
- `uv run lint-imports` vert ; test d'isolation de `tradestat` vert.
- `uv run pytest` complet vert, dont `tests/test_split_golden.py` (empreintes inchangées) et
  `tests/test_methodology_lock.py`.
- `grep -rn "tradestat.tracking" --include=*.py` ne montre que les cinq noms conservés.
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants.
````

---

## R-03 — Socle en place (1/3) : DuckLake, fraîcheur, curseurs, service, maintenance, résultat d'étape

- **Modèle** : Opus · **Effort** : xhigh · **Mode plan** : Oui · **Phase** : 1 · **Dépend de** : R-02
- **Dépôt** : `tradestat`, branche `refacto/split` · **Lancement** : `claude` depuis `tradestat`

````text
CONVENTIONS DE RÉDACTION DU CODE (à appliquer à tout le code écrit ou modifié)
- Commentaires internes en FRANÇAIS, à formulation nominale (ex. `# Vérification des
  arguments`, pas `# Vérifier les arguments`) ; expliquer le « pourquoi » plutôt que le
  « quoi » quand le code est clair.
- Docstrings en ANGLAIS, selon la convention Google Style : description concise, puis
  `Args:` (noms, types et descriptions), `Returns:` (type et description), `Raises:`
  (exceptions possibles) et `Examples:` (cas d'usage concrets, doctest quand possible).
- Ne cite dans le code, les commentaires et les docstrings aucun identifiant ni paragraphe
  d'un document d'architecture ou de spécification : décris explicitement toute
  l'information utile (règle, motivation, valeurs attendues) à l'endroit où elle sert.

RÈGLES DU DÉCOUPAGE
- Gel fonctionnel : aucun changement de comportement ; le contrat externe (RARCH §2.3) est
  intangible.
- `tests/test_split_golden.py` reste vert. Une différence n'est ajoutée à
  `tests/golden/split/allowed_changes.yml` (avec sa justification) que si elle fait partie
  des changements admis de RARCH §2.3 ; sinon, arrête-toi et demande.
- Renommage franc : aucun module de compatibilité, aucun ré-export d'ancien chemin ; tous
  les imports sont mis à jour (code, tests, outils, configuration).
- `git mv` pour tout déplacement (historique conservé).
- `uv run pytest` complet (slow compris) vert avant de rendre la main.
- Si une hypothèse de RARCH est fausse : mets RARCH à jour (section + journal) et signale-le.

Dépôt `tradestat`, branche `refacto/split`. Lis `CLAUDE.md`, RARCH (§2.3, RD-03,
RD-06, RS-01, RS-02, RS-03), `refactoring/coupling-report.md` (section R-03), ARCH PD-04,
PD-10, PD-16, PD-21, PS-06, PS-10, PS-18, PS-24, PS-29.1.

OBJECTIF : déplacer dans `armature/` la couche d'entrées-sorties et les utilitaires
génériques de `kedro_pipeline/`, débarrassés de toute hypothèse propre au commerce, sans
changer aucun comportement.

TRAVAIL
1. Déplacements (RARCH RS-01, RS-02) :
   - `kedro_pipeline/io/{ducklake,cursors,maintenance}.py` →
     `armature/ducklake/{location,connector,table,cursors,maintenance}.py`. `ducklake.py` est
     découpé par responsabilité ; `armature/ducklake/__init__.py` exporte l'API de RS-02.
   - `kedro_pipeline/io/freshness.py` → `armature/freshness/` (registre, empreinte, forçage,
     décision).
   - `kedro_pipeline/io/serving.py` → `armature/serving/catalog.py`.
   - `kedro_pipeline/io/download_report.py` → `armature/steps/downloads.py` (politique
     d'échec ; l'exécution des téléchargements viendra en R-05).
   - `kedro_pipeline/io/tracking.py` → `armature/tracking/publish.py`, SAUF `vintage_step`,
     `flow_run_metrics` et tout ce qui nomme millésime, flux, reporter ou produit, qui part
     dans `kedro_pipeline/reporting/`.
   - `kedro_pipeline/steps/{result,maintenance}.py` → `armature/steps/` ;
     `kedro_pipeline/parallel.py` → `armature/parallel.py`.
   - Les datasets Kedro (`io/datasets.py`, `io/mlflow_datasets.py`) attendent R-04.
2. Neutralisation : aucun nom de domaine dans `armature` (code, docstrings, exemples,
   messages) : `comtrade`, `eurostat`, `baci`, `reporter`, `trade`, `tradestat`, `HS…`.
   Les exemples de docstrings prennent des noms neutres (`catalog_alias="sales"`,
   `data_path="project/datasets/sales"`). Les valeurs codées en dur qui désignent le projet
   (préfixes de chemins de registres, nom de secret cité, gabarits par défaut) deviennent
   des arguments sans défaut propre au commerce. `kedro_pipeline` (configuration ou
   constante du projet) fournit les valeurs actuelles, si bien que le contrat externe ne
   change pas.
3. Imports et tests : mise à jour de tous les imports et des chaînes `type:` de
   `config/*/catalog.yml` si elles changent. Les tests du code déplacé partent dans
   `tests/armature/`. Ils n'utilisent AUCUNE fixture ni donnée du commerce : réécris les
   fixtures nécessaires de façon générique (`tests/armature/conftest.py`), sans affaiblir
   une seule assertion.
4. `.importlinter` : retire les exceptions levées par ce prompt.

CRITÈRES D'ACCEPTATION
- Références vertes, avec pour seules différences admises les chaînes `type:` du catalogue
  et les chemins d'import (listés dans `allowed_changes.yml`).
- `uv run pytest` complet vert ; `uv run lint-imports` vert.
- `grep -rniE "comtrade|eurostat|baci|reporter|tradestat|\btrade\b" armature tests/armature` :
  aucune occurrence, ou chacune justifiée dans le rapport final.
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants.
````

---

## R-04 — Socle en place (2/3) : intégration Kedro, MLflow, Argo, commandes d'administration

- **Modèle** : Opus · **Effort** : xhigh · **Mode plan** : Oui · **Phase** : 1 · **Dépend de** : R-03
- **Dépôt** : `tradestat`, branche `refacto/split` · **Lancement** : `claude` depuis `tradestat`

````text
CONVENTIONS DE RÉDACTION DU CODE (à appliquer à tout le code écrit ou modifié)
- Commentaires internes en FRANÇAIS, à formulation nominale (ex. `# Vérification des
  arguments`, pas `# Vérifier les arguments`) ; expliquer le « pourquoi » plutôt que le
  « quoi » quand le code est clair.
- Docstrings en ANGLAIS, selon la convention Google Style : description concise, puis
  `Args:` (noms, types et descriptions), `Returns:` (type et description), `Raises:`
  (exceptions possibles) et `Examples:` (cas d'usage concrets, doctest quand possible).
- Ne cite dans le code, les commentaires et les docstrings aucun identifiant ni paragraphe
  d'un document d'architecture ou de spécification : décris explicitement toute
  l'information utile (règle, motivation, valeurs attendues) à l'endroit où elle sert.

SOUS-AGENTS (économie de tokens)
- Je t'autorise à lancer des sous-agents plus économes que la session (paramètres `model` et
  `effort` de l'outil Agent), chaque fois que le résultat attendu est équivalent pour un coût
  moindre, en mode plan comme à l'exécution. Un `fork` ne convient pas : il garde le modèle
  et l'effort de la session. N'en lance pas si le faire toi-même coûte moins cher.
- Repères : recherches, inventaires, lecture large → `explorer-sonnet` ou `Explore`
  (`haiku` ou `sonnet`, effort `low` à `medium`) ; modifications mécaniques à spécification
  fermée (imports, renommages, report d'un motif) et exécution de tests ou de contrôles →
  `sonnet`, effort `low` à `medium`. La conception, les arbitrages, les invariants subtils
  et la relecture finale restent à la session.
- Un sous-agent démarre sans ce prompt : donne-lui les fichiers à lire et les règles qui
  s'appliquent à sa tâche (conventions de code, aucun commit). Vérifie son travail avant de
  t'y fier.

RÈGLES DU DÉCOUPAGE
- Gel fonctionnel : aucun changement de comportement ; le contrat externe (RARCH §2.3) est
  intangible.
- `tests/test_split_golden.py` reste vert. Une différence n'est ajoutée à
  `tests/golden/split/allowed_changes.yml` (avec sa justification) que si elle fait partie
  des changements admis de RARCH §2.3 ; sinon, arrête-toi et demande.
- Renommage franc : aucun module de compatibilité, aucun ré-export d'ancien chemin ; tous
  les imports sont mis à jour (code, tests, outils, configuration).
- `git mv` pour tout déplacement (historique conservé).
- `uv run pytest` complet (slow compris) vert avant de rendre la main.
- Si une hypothèse de RARCH est fausse : mets RARCH à jour (section + journal) et signale-le.

Dépôt `tradestat`, branche `refacto/split`. Lis `CLAUDE.md`, RARCH (§2.3, RD-03, RD-05,
RD-06, RS-02, RS-03, RS-04), `refactoring/coupling-report.md` (section R-04), ARCH PD-01,
PD-03, PD-13, PD-14, PD-23, PS-03, PS-07, PS-11, PS-19, PS-20, PS-21, puis `tests/deploy/`.

OBJECTIF : déplacer dans `armature/kedro/` et `armature/deploy/` l'intégration Kedro,
kedro-mlflow et argo-kedro ainsi que les commandes d'administration, paramétrées par
l'identité du projet, de sorte qu'un projet Kedro quelconque puisse s'en servir.
`kedro_pipeline` n'en garde que la configuration du projet commerce.

TRAVAIL
1. Settings : `armature.kedro.project_settings(...)` (RARCH RS-04) produit `CONF_SOURCE`, la
   classe et les arguments du chargeur (fusion `soft`, motifs `argo` / `mlflow`, résolveurs
   `<namespace>.env` et `<namespace>.test_root`), les hooks dans l'ordre requis et les
   plugins désactivés. `kedro_pipeline/settings.py` l'appelle avec les valeurs actuelles
   (`namespace="trade"`, `TRADE_TEST_ROOT`, …). `load_parameters` part dans
   `armature/kedro/config.py` ; les fonctions de millésimes et de macros SQL de
   `kedro_pipeline/config.py` restent.
2. Hooks : `GuardedMlflowHook` → `armature/kedro/mlflow_hook.py`. `TradeRunHooks` devient
   `armature.kedro.hooks.RunHooks`, paramétré (préfixe des labels et tags, nom de tâche,
   résolution de `n_jobs`) ; les tags posés restent les mêmes (références `contract-*`).
3. Datasets : `io/datasets.py`, `io/mlflow_datasets.py` → `armature/kedro/`. Les chaînes
   `type:` de `config/*/catalog.yml` sont mises à jour.
4. Plomberie des nœuds : `pipelines/_common.py` → `armature/kedro/nodes.py`. Les constantes
   de cadence deviennent des tags libres `cadence.<point d'entrée>` déclarés par la
   configuration ; les pipelines de `kedro_pipeline/pipelines/*` s'en servent sans que le
   DAG change.
5. Maintenance : `pipelines/maintenance/` devient la fabrique
   `armature.kedro.pipelines.maintenance.create_pipeline(...)`, appelée par
   `pipeline_registry.py` (mêmes nœuds, mêmes noms, mêmes entrées).
6. Rendu Argo : `deploy/` → `armature/deploy/`. Généralise les points d'entrée :
   `schedule: "<cron>"` remplace `minute` / `hour` / `weekly`. Pour le projet commerce, le
   jour hebdomadaire (`runtime.WEEKLY_DAY`) doit rester l'UNIQUE source de vérité :
   l'expression cron de `weekly` en est dérivée par le projet, ou sa cohérence est vérifiée
   par `config-check`. Retiens la solution la plus simple et justifie-la. Répertoire de
   sortie, préfixe de label (`trade-analysis/kedro-env`) et nom de chart deviennent des
   paramètres. La sortie rendue est STRICTEMENT identique aux références `dag-*.yaml`.
   Les tests jouets (`tests/deploy/toy.py`, `test_render_toy.py`, `golden/toy/`,
   `test_run_command.py`, et `test_manifest_schema.py` s'il est générique) partent dans
   `tests/armature/deploy/`.
7. Commandes : `armature.kedro.cli.make_cli(namespace, extra_commands)` fournit :
   - `run`, l'exécution par `python -m <paquet>`, en conservant le contournement de la
     commande `run` d'argo-kedro documenté dans `cli.py` ;
   - `config-check` (mécanisme ; `expected_datasets` reste au projet), `render-argo`,
     `docs-config` (`docs_config.py` → `armature`), `methodology lock` (depuis R-02) ;
   - `invalidate-freshness`, portage de `scripts/invalidate_freshness.py` sur les registres
     déclarés par la configuration, avec les mêmes options et les mêmes effets. Le script
     devient une enveloppe de la commande jusqu'à sa suppression.
8. Preuve de généricité : `tests/armature/test_toy_project.py` crée dans un dossier
   temporaire un projet Kedro minimal (settings par `project_settings(namespace="toy")`,
   deux nœuds, catalogue DuckLake sqlite, MLflow sur fichiers locaux). Il exécute
   `python -m toy --env test`, `kedro toy render-argo` et `kedro toy config-check`, sans
   AUCUN import de `kedro_pipeline` ni de `tradestat`.

CRITÈRES D'ACCEPTATION
- Références vertes (différences admises : chaînes `type:`, imports) ;
  `kedro trade render-argo --check` vert ; `kedro trade config-check` vert pour base, cloud,
  demo, test.
- `uv run pytest` complet vert, dont `tests/pipeline/test_kedro_run.py`,
  `tests/pipeline/test_kedro_mlflow_run.py` et le projet jouet ; `lint-imports` vert.
- Aucun nom de domaine dans `armature/kedro` ni `armature/deploy` (même grep que R-03).
- ARCH mise à jour : PS-03, PS-20, PS-21 et §5 (`kedro trade invalidate-freshness` remplace
  le script dans les runbooks).
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants.
````

---

## R-05 — Socle en place (3/3) : étapes génériques de téléchargement et de publication

- **Modèle** : Opus · **Effort** : high · **Mode plan** : Oui · **Phase** : 1 · **Dépend de** : R-04
- **Dépôt** : `tradestat`, branche `refacto/split` · **Lancement** : `claude` depuis `tradestat`

````text
CONVENTIONS DE RÉDACTION DU CODE (à appliquer à tout le code écrit ou modifié)
- Commentaires internes en FRANÇAIS, à formulation nominale (ex. `# Vérification des
  arguments`, pas `# Vérifier les arguments`) ; expliquer le « pourquoi » plutôt que le
  « quoi » quand le code est clair.
- Docstrings en ANGLAIS, selon la convention Google Style : description concise, puis
  `Args:` (noms, types et descriptions), `Returns:` (type et description), `Raises:`
  (exceptions possibles) et `Examples:` (cas d'usage concrets, doctest quand possible).
- Ne cite dans le code, les commentaires et les docstrings aucun identifiant ni paragraphe
  d'un document d'architecture ou de spécification : décris explicitement toute
  l'information utile (règle, motivation, valeurs attendues) à l'endroit où elle sert.

SOUS-AGENTS (économie de tokens)
- Je t'autorise à lancer des sous-agents plus économes que la session (paramètres `model` et
  `effort` de l'outil Agent), chaque fois que le résultat attendu est équivalent pour un coût
  moindre, en mode plan comme à l'exécution. Un `fork` ne convient pas : il garde le modèle
  et l'effort de la session. N'en lance pas si le faire toi-même coûte moins cher.
- Repères : recherches, inventaires, lecture large → `explorer-sonnet` ou `Explore`
  (`haiku` ou `sonnet`, effort `low` à `medium`) ; modifications mécaniques à spécification
  fermée (imports, renommages, report d'un motif) et exécution de tests ou de contrôles →
  `sonnet`, effort `low` à `medium`. La conception, les arbitrages, les invariants subtils
  et la relecture finale restent à la session.
- Un sous-agent démarre sans ce prompt : donne-lui les fichiers à lire et les règles qui
  s'appliquent à sa tâche (conventions de code, aucun commit). Vérifie son travail avant de
  t'y fier.

RÈGLES DU DÉCOUPAGE
- Gel fonctionnel : aucun changement de comportement ; le contrat externe (RARCH §2.3) est
  intangible.
- `tests/test_split_golden.py` reste vert. Une différence n'est ajoutée à
  `tests/golden/split/allowed_changes.yml` (avec sa justification) que si elle fait partie
  des changements admis de RARCH §2.3 ; sinon, arrête-toi et demande.
- Renommage franc : aucun module de compatibilité, aucun ré-export d'ancien chemin ; tous
  les imports sont mis à jour (code, tests, outils, configuration).
- `git mv` pour tout déplacement (historique conservé).
- `uv run pytest` complet (slow compris) vert avant de rendre la main.
- Si une hypothèse de RARCH est fausse : mets RARCH à jour (section + journal) et signale-le.

Dépôt `tradestat`, branche `refacto/split`. Lis `CLAUDE.md`, RARCH (RD-06, RS-03,
RS-12), `refactoring/coupling-report.md` (section R-05), ARCH PD-06, PD-07, PS-12, PS-13,
PS-28, PS-29, puis `kedro_pipeline/steps/{downloads,serving,coverage,reference}.py`.

OBJECTIF : extraire la partie générique des étapes de téléchargement et de publication de
service, qu'un projet de prévision réutilisera (RARCH RS-12), et lever les dernières
exceptions d'`import-linter`.

TRAVAIL
1. Téléchargements : `armature.steps.downloads.run_download(planner, ...)` exécute
   `statflows.download_updates`, applique la politique d'échec (déjà déplacée), publie
   métriques et séries de métriques, et appelle un rappel facultatif du projet pour
   publier les codelists. Protocole `QueryPlanner` : liste ordonnée de requêtes, sans I/O
   ou avec un client injecté. `kedro_pipeline/steps/downloads.py` ne garde que les
   planificateurs Comtrade (année-majeur) et Comext (produit-majeur), l'appel de l'audit de
   couverture et des référentiels. Ordre des requêtes, métriques publiées et registres
   écrits : identiques. Ajoute un test d'égalité de la liste planifiée sur une
   configuration de test, en plus des tests existants.
2. Service : `armature.steps.serving.publish_serving(tables, context, catalog)` fait le
   rendu Jinja des templates SQL avec des fragments (macros) fournis par l'appelant, puis
   la publication transactionnelle par `ServingCatalog`. `kedro_pipeline/steps/serving.py`
   ne garde que la résolution des tables sources et les fragments : pivot de synthèse,
   incertitude du rang, prédicat partenaires, macros de nomenclature. SQL rendu identique
   (références `serving-*.sql`).
3. Relis `kedro_pipeline/steps/*`. Un autre code générique (lecture bornée, écriture par
   tranche, carte parallèle…) n'est déplacé que s'il a DÉJÀ plusieurs appelants ; sinon,
   note-le comme candidat dans RARCH RQ-08. Ne généralise rien qui n'a qu'un appelant.
4. `.importlinter` : plus aucune exception. `refactoring/check_manifest.py` mis à jour
   (destinations `split` résolues) : zéro violation.

CRITÈRES D'ACCEPTATION
- Références vertes ; `uv run pytest` complet vert ; `lint-imports` vert sans exception ;
  `refactoring/check_manifest.py` sans violation.
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants.
````

---

## R-06 — Déploiement réutilisable en place : chart bibliothèque backend, charts du projet, console `armature`, CI réutilisable

- **Modèle** : Opus · **Effort** : high · **Mode plan** : Oui · **Phase** : 1 · **Dépend de** : R-05, M-00b
- **Dépôt** : `tradestat`, branche `refacto/split` · **Lancement** : `claude` depuis `tradestat`
- **Après** : M-01 (push, CI GitHub verte, fusion, tag)

````text
CONVENTIONS DE RÉDACTION DU CODE (à appliquer à tout le code écrit ou modifié)
- Commentaires internes en FRANÇAIS, à formulation nominale (ex. `# Vérification des
  arguments`, pas `# Vérifier les arguments`) ; expliquer le « pourquoi » plutôt que le
  « quoi » quand le code est clair.
- Docstrings en ANGLAIS, selon la convention Google Style : description concise, puis
  `Args:` (noms, types et descriptions), `Returns:` (type et description), `Raises:`
  (exceptions possibles) et `Examples:` (cas d'usage concrets, doctest quand possible).
- Ne cite dans le code, les commentaires et les docstrings aucun identifiant ni paragraphe
  d'un document d'architecture ou de spécification : décris explicitement toute
  l'information utile (règle, motivation, valeurs attendues) à l'endroit où elle sert.

SOUS-AGENTS (économie de tokens)
- Je t'autorise à lancer des sous-agents plus économes que la session (paramètres `model` et
  `effort` de l'outil Agent), chaque fois que le résultat attendu est équivalent pour un coût
  moindre, en mode plan comme à l'exécution. Un `fork` ne convient pas : il garde le modèle
  et l'effort de la session. N'en lance pas si le faire toi-même coûte moins cher.
- Repères : recherches, inventaires, lecture large → `explorer-sonnet` ou `Explore`
  (`haiku` ou `sonnet`, effort `low` à `medium`) ; modifications mécaniques à spécification
  fermée (imports, renommages, report d'un motif) et exécution de tests ou de contrôles →
  `sonnet`, effort `low` à `medium`. La conception, les arbitrages, les invariants subtils
  et la relecture finale restent à la session.
- Un sous-agent démarre sans ce prompt : donne-lui les fichiers à lire et les règles qui
  s'appliquent à sa tâche (conventions de code, aucun commit). Vérifie son travail avant de
  t'y fier.

RÈGLES DU DÉCOUPAGE
- Gel fonctionnel : aucun changement de comportement ; le contrat externe (RARCH §2.3) est
  intangible.
- `tests/test_split_golden.py` reste vert. Une différence n'est ajoutée à
  `tests/golden/split/allowed_changes.yml` (avec sa justification) que si elle fait partie
  des changements admis de RARCH §2.3 ; sinon, arrête-toi et demande.
- Renommage franc : aucun module de compatibilité, aucun ré-export d'ancien chemin ; tous
  les imports sont mis à jour (code, tests, outils, configuration).
- `git mv` pour tout déplacement (historique conservé).
- `uv run pytest` complet (slow compris) vert avant de rendre la main.
- Si une hypothèse de RARCH est fausse : mets RARCH à jour (section + journal) et signale-le.

Dépôt `tradestat`, branche `refacto/split`. Lis `CLAUDE.md`, RARCH (§2.3, RD-08, RD-09,
RD-12, RD-15, RD-17, RD-19, RD-21, RS-05, RS-06, RS-14, RS-15, RR-14, RR-15, RR-20 ; RQ-15
tel que consigné en M-00b), ARCH PD-15, PD-28, PS-22, PS-23, PS-30, `helm/README.md`,
`superset/README.md`, `.github/workflows/*`, `tools/sync_chart_files.py`,
`tools/superset_bundle.py`.

OBJECTIF : rendre la couche de déploiement du BACKEND réutilisable, en place (chart
bibliothèque, console `armature`, workflows réutilisables, Dockerfile paramétré) ; séparer
le frontend dans un chart applicatif autonome du projet ; rendre les deux charts
déployables par ArgoCD (rendu sans cluster) ; le tout sans changer les ressources du
backend.

TRAVAIL
1. Chart bibliothèque du backend (RARCH RD-09, RS-05).
   - `helm/armature-pipeline` (`type: library`) : templates nommés issus de
     `helm/trade-pipeline/templates/` (WorkflowTemplate, CronWorkflow, compte de service,
     secrets, pré-vol, helpers), appelés avec `(dict "root" $ "values" .Values "dag" $dag)`.
     Aucun nom ni défaut propre au commerce : défauts neutres, noms requis explicitement.
     `values.schema.json` livré pour recopie.
   - Rendu sans cluster : la découverte par `lookup` (version d'Argo, Secrets
     `onyxia/discovery`) passe derrière `discovery.enabled` (faux par défaut) ; la version
     d'Argo et les noms de secrets viennent des valeurs. Le pré-vol porte les deux
     annotations `helm.sh/hook: test` et `argocd.argoproj.io/hook: PreSync` (avec une
     politique de suppression équivalente). Aucun `randAlphaNum` ni secret généré.
   - PAS de bibliothèque pour le frontend : `armature` ne gabarise que le backend (RD-15).
2. Charts du projet (encore dans ce dépôt, ils partiront dans `trade-analysis` en R-10).
   - `helm/trade-analysis-pipeline` (chart backend) : templates d'une ligne qui incluent
     la bibliothèque (dépendance `file://../armature-pipeline` pour l'instant),
     `files/dag-<env>.yaml` (sortie de `render-argo` déplacée ici), `files/armature/`
     (pré-vol synchronisé), préréglages `values-{onyxia,generic,demo}.yaml` issus de la
     partie `pipeline.*` des préréglages actuels, SANS le préfixe.
   - `helm/trade-analysis-dashboard` (chart frontend, autonome) : `helm/trade-dashboard`
     déplacé par `git mv`, avec le Superset d'Onyxia en dépendance et les préréglages issus
     de la partie `dashboard.*`. `SECRET_KEY` et identifiants d'administration par
     `existingSecret` (RR-20). Le rôle de lecture du catalogue est paramétrable (rôle
     `<prefix>_reader` à venir, identifiants du pipeline par défaut tant qu'il n'existe pas).
   - Supprime `helm/trade-pipeline`, `helm/trade-dashboard` et le parapluie
     `helm/trade-analysis`. Les dépendances amont facultatives du parapluie (argo-workflows,
     mlflow) ne sont pas reprises : elles relèveront de `platform`. Signale-le dans
     `helm/README.md`.
   - Contrôle par rapport aux références `k8s-*` (RARCH RS-08) : chaque ressource BACKEND
     doit être identique, aux changements admis près (labels `helm.sh/chart`, nom de chart,
     hook du pré-vol, chemins de valeurs : à lister). Une différence sur un nom de
     ressource, un sélecteur ou un spec du backend se CORRIGE (`nameOverride`,
     `fullnameOverride`, release de même nom) au lieu d'être admise. Pour le frontend, seul
     le contenu comparable doit être identique.
3. Outillage.
   - `helm/trade-pipeline/files/preflight.py` part dans les données du paquet
     (`armature/chart_files/`).
   - L'outillage Superset (`tools/superset_bundle.py`, `tools/sync_chart_files.py`,
     `files/{import_dashboard,superset_bundle,superset_serving}.py`) RESTE au projet :
     adapte seulement les chemins vers `helm/trade-analysis-dashboard`.
   - Console `armature` (`[project.scripts]`) :
     - `armature chart sync [--check] <chart>` copie les fichiers du socle dans
       `files/armature/` ainsi que le schéma de valeurs ;
     - `armature docs build` remplace `tools/build_docs.sh`. Prépare ici le plugin mkdocs
       `armature` (RS-15) : les pages générées (kedro-viz, configuration) sont injectées à
       la construction, et plus jamais écrites dans `docs/`.
   - Tests correspondants dans `tests/armature/`.
4. Workflows réutilisables (RARCH RS-06) : `.github/workflows/reusable-{tests,image,helm,docs}.yml`
   (`on: workflow_call`). `reusable-helm` accepte une LISTE de charts (backend, frontend
   éventuel) et rend les préréglages sans cluster. `ci.yml`, `image.yml`, `helm.yml` et `docs.yml` deviennent des
   appelants locaux (`uses: ./.github/workflows/reusable-….yml`) avec les entrées propres à
   ce dépôt. Comportement identique : mêmes déclencheurs, tags d'image, artefacts,
   publication OCI, Pages. `actionlint` s'il est disponible, sinon relecture attentive.
5. Dockerfile : arguments de construction pour les paquets copiés et les extras ; les
   valeurs par défaut reproduisent l'image actuelle.
6. `helm/README.md` et ARCH PD-28 / PS-21 : nouvelle structure (bibliothèque backend,
   chart backend et chart frontend du projet, déploiement séparé). Les commandes `helm`
   restent documentées pour un cluster sans ArgoCD ; le déploiement de production passera
   par `platform` (R-12).

CRITÈRES D'ACCEPTATION
- `helm lint` des trois charts ; `helm template` des préréglages, SANS accès au cluster,
  conforme aux références `k8s-*` (backend identique aux changements admis près, frontend
  identique sur son contenu) ; `armature chart sync --check` vert ;
  `grep -rn "lookup\|randAlphaNum" helm/` : uniquement derrière `discovery.enabled`.
- `uv run pytest` complet vert ; références vertes ; `lint-imports` vert.
- Liste des vérifications que je dois faire dans l'onglet Actions de GitHub après le push
  (jobs, artefacts, image publiée avec le tag de branche, rendu des préréglages).
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants.
````

---

## 🖐 M-01 — Après R-06 : fusion, tag `pre-split`, arbre de travail

1. Relire le diff, commiter avec les messages proposés par R-06, `git push -u origin refacto/split`. Vérifier dans **Actions** que `ci`,
   `image`, `helm` et `docs` sont verts (liste fournie par R-06). L'image de branche n'est
   **pas** déployée.
2. PR `refacto/split` → `main`, fusion.
3. Tag de la fusion : `git switch main; git pull; git tag pre-split; git push origin pre-split`.
4. Arbre de travail en lecture seule pour les sessions des nouveaux dépôts :
   `git worktree add ../tradestat-pre-split pre-split`.
5. À partir d'ici, un correctif de production part de `pre-split` (branche `hotfix/*`), et
   l'image est construite par les workflows de cette branche (RD-14).

## 🖐 M-02 — Avant R-07 : création des dépôts GitHub

1. Sur GitHub (ou `gh repo create qbolliet/<nom> --public`) : créer `qbolliet/armature`,
   `qbolliet/trade-analysis` et `qbolliet/platform` (nom à confirmer, RARCH RQ-16),
   **publics et vides** (sans README, licence ni
   `.gitignore`), pour recevoir l'historique extrait. Le nom `trade-analysis` n'est libre
   que depuis le renommage de M-00 : vérifier que l'ancien dépôt s'appelle bien `tradestat`.
2. Dans chacun, **Settings → Actions → General** : *Workflow permissions* = « Read and
   write permissions » et cocher « Allow GitHub Actions to create and approve pull
   requests » (release-please). **Settings → Pages** : *Source* = « GitHub Actions ».
3. Clones dans le dossier parent :
   `cd "…\COD Code"; git clone https://github.com/qbolliet/armature.git; git clone https://github.com/qbolliet/trade-analysis.git; git clone https://github.com/qbolliet/platform.git`.
   `platform` n'a pas besoin de Pages : réglages Actions seulement.

---

## R-07 — Création du dépôt `armature`

- **Modèle** : Opus · **Effort** : high · **Mode plan** : Oui · **Phase** : 2 · **Dépend de** : M-02
- **Dépôt** : `armature` (clone vide) · **Lancement** : `claude --add-dir ../tradestat-pre-split --add-dir ../statflows` depuis `armature`
- **Après** : M-03

````text
CONVENTIONS DE RÉDACTION DU CODE (à appliquer à tout le code écrit ou modifié)
- Commentaires internes en FRANÇAIS, à formulation nominale (ex. `# Vérification des
  arguments`, pas `# Vérifier les arguments`) ; expliquer le « pourquoi » plutôt que le
  « quoi » quand le code est clair.
- Docstrings en ANGLAIS, selon la convention Google Style : description concise, puis
  `Args:` (noms, types et descriptions), `Returns:` (type et description), `Raises:`
  (exceptions possibles) et `Examples:` (cas d'usage concrets, doctest quand possible).
- Ne cite dans le code, les commentaires et les docstrings aucun identifiant ni paragraphe
  d'un document d'architecture ou de spécification : décris explicitement toute
  l'information utile (règle, motivation, valeurs attendues) à l'endroit où elle sert.

SOUS-AGENTS (économie de tokens)
- Je t'autorise à lancer des sous-agents plus économes que la session (paramètres `model` et
  `effort` de l'outil Agent), chaque fois que le résultat attendu est équivalent pour un coût
  moindre, en mode plan comme à l'exécution. Un `fork` ne convient pas : il garde le modèle
  et l'effort de la session. N'en lance pas si le faire toi-même coûte moins cher.
- Repères : recherches, inventaires, lecture large → `explorer-sonnet` ou `Explore`
  (`haiku` ou `sonnet`, effort `low` à `medium`) ; modifications mécaniques à spécification
  fermée (imports, renommages, report d'un motif) et exécution de tests ou de contrôles →
  `sonnet`, effort `low` à `medium`. La conception, les arbitrages, les invariants subtils
  et la relecture finale restent à la session.
- Un sous-agent démarre sans ce prompt : donne-lui les fichiers à lire et les règles qui
  s'appliquent à sa tâche (conventions de code, aucun commit). Vérifie son travail avant de
  t'y fier.
- La réécriture d'historique (`git filter-repo`) et son import restent à la session.

Dépôt `armature` (clone vide de `qbolliet/armature`), dossier frère de `tradestat`.
Sources : `../tradestat-pre-split` (arbre de travail au tag `pre-split`, à ne pas
modifier). Modèle d'outillage de dépôt : `../statflows` (release-please, CI, mkdocs,
CONTRIBUTING). Lis `../tradestat-pre-split/REFACTORING_ARCHITECTURE.md` (RARCH, en
entier), `../tradestat-pre-split/refactoring/split-manifest.yml`, le `CLAUDE.md` de
`../tradestat` (conventions), puis ARCH
(`../tradestat-pre-split/PIPELINE_ARCHITECTURE.md`) aux sections listées en RARCH RD-13.

OBJECTIF : créer le dépôt `armature` à partir du paquet mis au point en place, avec son
historique, ses tests, sa CI, sa documentation et sa publication, prêt pour une release
v0.1.0.

TRAVAIL
1. Extraction avec historique (RARCH RD-07). Dans le scratchpad de la session : clone de
   `../tradestat-pre-split` à la ref `pre-split`, puis `git filter-repo` en retenant les
   chemins de destination `armature` du manifeste ET leurs anciens chemins (avant les
   déplacements de R-02 à R-06), avec `--path-rename` : `helm/armature-pipeline/` →
   `charts/armature-pipeline/`, `tests/armature/` → `tests/`. Aucun fichier du frontend
   (Superset, chart dashboard) n'entre dans `armature`. Contrôle l'historique (`git log --all --name-only`) :
   aucun fichier hors manifeste, et en particulier aucun fichier de configuration, de
   données ou d'accès. Présente-moi pour relecture le nombre de commits,
   `git log --oneline | head -20` et la liste des chemins retenus, avec le chemin du clone
   réécrit pour que je l'inspecte. N'importe le résultat dans `../armature` (branche `main`,
   `git pull <clone réécrit> main`) qu'après mon accord EXPLICITE donné après cette
   relecture. C'est la seule écriture d'historique permise ; le push reste une action
   manuelle.
2. Paquet : `pyproject.toml` (hatchling, même `requires-python` que le dépôt source).
   Dépendances minimales réellement importées : `statflows` par tag git, kedro, argo-kedro,
   duckdb, pandas, pyyaml, jinja2, joblib, threadpoolctl, etc. Extras : `mlflow`
   (kedro-mlflow, kedro-datasets, mlflow, psutil), `reports` (plotly), `docs`
   (mkdocs-material, kedro-viz, ruamel.yaml ; point d'entrée `mkdocs.plugins` du plugin
   `armature`), `viz`. Pas d'extra `superset`. Console `armature`. Versions alignées
   sur `../tradestat-pre-split/uv.lock`. `uv lock`, `uv sync --all-extras`.
3. Tests : suite autonome verte, projet jouet de R-04 compris. `.importlinter` : `armature`
   n'importe aucun paquet de domaine (`tradestat`, `trade_analysis`,
   `kedro_pipeline`).
4. Charts : `charts/armature-pipeline` versionné avec le paquet, plus un chart d'exemple de
   test (`charts/tests/example`) qui inclut la bibliothèque et que la CI rend avec
   `helm template` SANS cluster, puis valide par `kubeconform` (schémas des CRD Argo).
5. CI : `ci.yml` (appelle `reusable-tests.yml` en local) ; `charts.yml` (lint, rendu de
   l'exemple, push OCI `oci://ghcr.io/qbolliet/charts` sur tag) ; `release-please.yml` et
   sa configuration, sur le modèle de `../statflows` (composant unique, version initiale
   0.1.0) ; `docs.yml` (Pages). Les workflows réutilisables doivent fonctionner quand ils
   sont appelés DEPUIS UN AUTRE DÉPÔT (permissions déclarées par l'appelant, `secrets:
   inherit`). Documente l'appel type.
6. Documentation (RARCH RD-13, RS-11).
   - `README.md`, `CONTRIBUTING.md`, `LICENSE` (MIT, comme le dépôt source).
   - `CLAUDE.md` : conventions de code du dépôt source (commentaires français nominaux,
     docstrings Google en anglais, type hints, API sklearn), règle « aucun nom de
     domaine », points d'extension de RARCH RS-03.
   - `docs/` mkdocs-material : site du SOCLE (RARCH RD-21, RS-15).
     - Concepts : fraîcheur, curseurs, rapport de run, suivi jamais bloquant, rendu Argo et
       cadences, chart bibliothèque backend, maintenance, verrou méthodologique,
       publication de service ; séparation backend / frontend / plateforme (RD-15,
       RD-16).
     - Page « Contrat plateforme » (RS-14).
     - Guides : intégrer `armature` dans un projet Kedro, ajouter une étape, ajouter une
       cadence, déployer par ArgoCD depuis un dépôt plateforme (Application type,
       `releaseName`, suivi par annotation, synchronisation), déployer sans ArgoCD (Helm),
       ajouter un frontend à son projet.
     - Référence : mkdocstrings si `statflows` l'utilise. Prévois l'emplacement `/example/`
       (rempli en R-08 par le site de l'exemple).
   - Les pages de concepts réécrivent les décisions génériques d'ARCH, sans identifiant
     d'ARCH ni exemple tiré du commerce.

CRITÈRES D'ACCEPTATION
- `uv run pytest` vert ; `lint-imports` vert ; `helm lint` et rendu de l'exemple verts ;
  `mkdocs build --strict` vert.
- `grep -rniE "comtrade|eurostat|baci|tradestat|trade-analysis|reporter|superset" .` : aucune
  occurrence hors historique git, sinon justifiée (un guide qui cite Superset comme
  exemple de frontend est admis).
- Liste des actions manuelles de M-03 à faire (push, vérifications GitHub, release).
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants.
````

---

## 🖐 M-03 — Après R-07 : push, release `armature` v0.1.0

1. Relire l'historique importé et le diff de la session, commiter avec les messages proposés,
   `git push -u origin main`.
2. **Actions** : `ci`, `charts` et `docs` verts. release-please ouvre une PR « release
   0.1.0 » : la fusionner, ce qui crée le tag `v0.1.0` et la release GitHub.
3. **Packages** : le chart OCI `armature-pipeline` est publié. Dans *Package settings*,
   passer sa visibilité à **Public** (ArgoCD et `helm` le tirent sans identifiants) et le
   lier au dépôt.

---

## R-08 — Template copier et exemple « prévision »

- **Modèle** : Opus · **Effort** : high · **Mode plan** : Oui · **Phase** : 2 · **Dépend de** : M-03
- **Dépôt** : `armature`, branche `feat/template` · **Lancement** : `claude --add-dir ../tradestat-pre-split --add-dir ../ts-forecast --add-dir ../statflows` depuis `armature`
- **Après** : M-04

````text
CONVENTIONS DE RÉDACTION DU CODE (à appliquer à tout le code écrit ou modifié)
- Commentaires internes en FRANÇAIS, à formulation nominale (ex. `# Vérification des
  arguments`, pas `# Vérifier les arguments`) ; expliquer le « pourquoi » plutôt que le
  « quoi » quand le code est clair.
- Docstrings en ANGLAIS, selon la convention Google Style : description concise, puis
  `Args:` (noms, types et descriptions), `Returns:` (type et description), `Raises:`
  (exceptions possibles) et `Examples:` (cas d'usage concrets, doctest quand possible).
- Ne cite dans le code, les commentaires et les docstrings aucun identifiant ni paragraphe
  d'un document d'architecture ou de spécification : décris explicitement toute
  l'information utile (règle, motivation, valeurs attendues) à l'endroit où elle sert.

SOUS-AGENTS (économie de tokens)
- Je t'autorise à lancer des sous-agents plus économes que la session (paramètres `model` et
  `effort` de l'outil Agent), chaque fois que le résultat attendu est équivalent pour un coût
  moindre, en mode plan comme à l'exécution. Un `fork` ne convient pas : il garde le modèle
  et l'effort de la session. N'en lance pas si le faire toi-même coûte moins cher.
- Repères : recherches, inventaires, lecture large → `explorer-sonnet` ou `Explore`
  (`haiku` ou `sonnet`, effort `low` à `medium`) ; modifications mécaniques à spécification
  fermée (imports, renommages, report d'un motif) et exécution de tests ou de contrôles →
  `sonnet`, effort `low` à `medium`. La conception, les arbitrages, les invariants subtils
  et la relecture finale restent à la session.
- Un sous-agent démarre sans ce prompt : donne-lui les fichiers à lire et les règles qui
  s'appliquent à sa tâche (conventions de code, aucun commit). Vérifie son travail avant de
  t'y fier.

Dépôt `armature`, branche `feat/template`. Lis `CLAUDE.md`, `docs/`, RARCH
(`../tradestat-pre-split/REFACTORING_ARCHITECTURE.md` : RD-15, RD-16, RD-21, RS-04 à RS-07,
RS-12 à RS-15). Pour la
forme d'un projet réel : `../tradestat-pre-split/kedro_pipeline/{settings,pipeline_registry,cli,__main__}.py`,
`config/`, `helm/trade-analysis-pipeline/`, `docker/Dockerfile`, `.github/workflows/`, `mkdocs.yml`.
Pour l'exemple de branchement : `../ts-forecast/README.md` et `../statflows/README.md`.

OBJECTIF : un template copier qui génère un projet `armature` fonctionnel, et un exemple
« prévision » hors ligne, tous deux testés en CI.

TRAVAIL
1. `template/` et `copier.yml` : questions de RARCH RS-07, valeurs par défaut sûres,
   validateurs (nom de paquet Python valide, expression cron valide), `_tasks` minimales
   sans aucun accès réseau. Fichiers générés de RS-07, dont `helm/<project>-pipeline/`
   (backend seulement : AUCUN frontend gabarisé) et `deploy/platform/` (fragment à reporter
   dans un dépôt plateforme : Application backend avec `releaseName`, valeurs
   d'environnement, base et rôles, liste des secrets attendus selon le contrat plateforme).
   Règle de partage : tout ce qu'un projet doit modifier est dans le template ; tout ce
   qu'il ne doit pas modifier est dans le paquet. Pour le site, les pages génériques sont
   produites par le plugin `armature` et ne sont JAMAIS générées dans `docs/` (RS-15).
2. `examples/forecast-toy/` : projet généré par le template (réponses commitées dans
   `.copier-answers.yml`). Pipeline hors ligne de RS-07 : séries simulées, modèle naïf par
   série (unité de fraîcheur = série), prévision, publication dans un catalogue de service.
   Environnement `test` complet (catalogues sqlite + fichiers, MLflow sur fichiers),
   verrou méthodologique sur le module du modèle, contrôles du rapport de run, chart rendu.
   Son site (`armature docs build`) est construit en CI et publié sous `/example/` du site
   d'`armature`.
3. `template-smoke.yml` (PR et push).
   - `copier copy` dans un dossier temporaire, avec plusieurs jeux de réponses : avec et
     sans tableau de bord, avec et sans téléchargements `statflows`, cadences mensuelle et
     trimestrielle.
   - Puis `uv sync`, `pytest`, `kedro <ns> render-argo --check`, `kedro <ns> config-check`,
     `armature chart sync --check`, `helm template`.
   - Vérifie que `examples/forecast-toy` est à jour avec le template (régénération + diff).
   - `mkdocs build --strict` du projet généré (avec le plugin) et validation du fragment
     `deploy/platform/` (rendu de l'Application et `kubeconform`).
4. Test de `copier update` : génère un projet depuis le commit courant, modifie un fichier
   du template dans une copie de travail, puis lance `copier update` vers cette copie.
   Vérifie l'absence de conflit sur un projet non modifié et le marquage de conflit sur un
   fichier modifié localement.
5. Documentation.
   - Pages « Créer un projet », « Mettre à jour un projet » et « Déclarer le projet dans un
     dépôt plateforme » (report de `deploy/platform/`, montée de version par PR).
   - Page « Exemple : prévision du PIB et des finances publiques » : comment remplacer le
     pipeline jouet par un téléchargement `statflows` (Eurostat, OCDE), des modèles
     `tsforecast` en pseudo-temps réel, une publication des prévisions par millésime, des
     cadences mensuelle et trimestrielle, un tableau de bord de trajectoires (frontend
     ajouté par le projet, hors template).
   - Page « Autres familles de pipelines » (RARCH RS-12) : apprentissage automatique
     (entraînement et scoring par lots, modèles par kedro-mlflow, machines GPU) et règles
     métier (verrou sur les modules de règles). Pour chacune : unité de fraîcheur, contrôles
     du rapport de run, cadences.
   - Aucun code de ces dépôts n'entre dans `armature`.

CRITÈRES D'ACCEPTATION
- `template-smoke` vert en local (commande documentée) ; dans `examples/forecast-toy`,
  `uv run pytest` et `python -m forecast_toy --env test` verts, hors ligne.
- `mkdocs build --strict` vert.
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants.
````

---

## 🖐 M-04 — Après R-08 : release `armature` v0.2.0

Relire le diff, commiter avec les messages proposés, pousser `feat/template`, ouvrir la PR vers `main`, vérifier la CI (dont
`template-smoke`) et fusionner. Fusionner ensuite la PR de release-please : tag `v0.2.0`,
charts OCI publiés.

---

## R-09 — Recentrage du dépôt `tradestat` sur son paquet

- **Modèle** : Sonnet · **Effort** : high · **Mode plan** : Oui · **Phase** : 2 · **Dépend de** : M-01 (peut tourner en parallèle de R-07 / R-08)
- **Dépôt** : `tradestat`, branche `refacto/tradestat-only` (issue de `main` au tag `pre-split`) · **Lancement** : `claude --add-dir ../statflows` depuis `tradestat`
- **Après** : M-05

````text
CONVENTIONS DE RÉDACTION DU CODE (à appliquer à tout le code écrit ou modifié)
- Commentaires internes en FRANÇAIS, à formulation nominale (ex. `# Vérification des
  arguments`, pas `# Vérifier les arguments`) ; expliquer le « pourquoi » plutôt que le
  « quoi » quand le code est clair.
- Docstrings en ANGLAIS, selon la convention Google Style : description concise, puis
  `Args:` (noms, types et descriptions), `Returns:` (type et description), `Raises:`
  (exceptions possibles) et `Examples:` (cas d'usage concrets, doctest quand possible).
- Ne cite dans le code, les commentaires et les docstrings aucun identifiant ni paragraphe
  d'un document d'architecture ou de spécification : décris explicitement toute
  l'information utile (règle, motivation, valeurs attendues) à l'endroit où elle sert.

SOUS-AGENTS (économie de tokens)
- Je t'autorise à lancer des sous-agents plus économes que la session (paramètres `model` et
  `effort` de l'outil Agent), chaque fois que le résultat attendu est équivalent pour un coût
  moindre, en mode plan comme à l'exécution. Un `fork` ne convient pas : il garde le modèle
  et l'effort de la session. N'en lance pas si le faire toi-même coûte moins cher.
- Repères : recherches, inventaires, lecture large → `explorer-sonnet` ou `Explore`
  (`haiku` ou `sonnet`, effort `low` à `medium`) ; modifications mécaniques à spécification
  fermée (imports, renommages, report d'un motif) et exécution de tests ou de contrôles →
  `sonnet`, effort `low` à `medium`. La conception, les arbitrages, les invariants subtils
  et la relecture finale restent à la session.
- Un sous-agent démarre sans ce prompt : donne-lui les fichiers à lire et les règles qui
  s'appliquent à sa tâche (conventions de code, aucun commit). Vérifie son travail avant de
  t'y fier.

Dépôt `tradestat`, branche `refacto/tradestat-only`. Lis `CLAUDE.md`, RARCH (§2.1,
§2.2, RD-01, RD-04, RD-05, RD-11, RD-13, RS-01, RS-11), `refactoring/split-manifest.yml`,
`pyproject.toml`.

OBJECTIF : ne laisser dans ce dépôt que la méthodologie (`tradestat`) et ce qui la
documente, avec une roue et des dépendances réduites, et préparer la release. Les deux
autres dépôts sont construits à partir du tag `pre-split` : rien de ce que tu supprimes
n'est perdu.

TRAVAIL
1. Suppression de tout ce dont la destination n'est pas `tradestat` dans le manifeste :
   `armature/`, `kedro_pipeline/`, `scripts/`, `config/`, `helm/`, `superset/`, `docker/`,
   `.dockerignore`, `kubernetes/`, `docs/` et `mkdocs.yml` du pipeline, `tools/` sauf
   `api_snapshot.py`, tests du socle et du projet, `tests/golden/split/`. EXCEPTION :
   conserve `PIPELINE_ARCHITECTURE.md`, `PIPELINE_PROMPTS.md`, `REFACTORING_*.md` et
   `refactoring/` (retirés en K-18). Vérifie ensuite qu'aucun fichier restant n'importe un
   module supprimé (`grep`, `lint-imports`).
2. `pyproject.toml`.
   - Nom `tradestat`, description à jour.
   - Dépendances = ce que `tradestat` importe réellement (analyse AST de `tradestat/`) :
     `statflows` avec les seuls extras nécessaires à `S3Connection`, extra
     `optimal-transport` conservé. Plus de kedro, kedro-mlflow, kedro-datasets, argo-kedro,
     mlflow, plotly, ni jinja2 s'il n'est plus importé.
   - Roue : `packages = ["tradestat"]`. Plus de `[project.scripts]`, `[tool.kedro]` ni
     `[tool.kedro_telemetry]` ; marqueurs pytest inutiles retirés. Le verrou
     méthodologique n'est PAS dans ce dépôt (RARCH RD-05).
   - `uv lock`.
3. API : `tools/api_snapshot.py` sur `tradestat`, comparé à la référence
   `tests/golden/split/api-tradestat.json` de `pre-split` (`git show pre-split:…`). Seule
   différence admise : la réduction de `tradestat.tracking`, à lister.
4. CI : `ci.yml` (tests sans `slow`, `lint-imports`, snapshot d'API). Il appelle
   `reusable-tests.yml` de `armature` épinglé au tag si `v0.1.0` existe (M-03) ; sinon,
   workflow autonome. Ajoute `release-please` sur le modèle de `../statflows` (version
   suivante 0.2.0). Supprime `image.yml`, `helm.yml`, `docs.yml` et les workflows
   réutilisables (ils vivent dans `armature`).
5. `README.md` et `CLAUDE.md` réécrits (RARCH RS-11). La description du projet ne mentionne
   plus Kedro, les scripts ni le stockage générique. Elle situe `tradestat` par rapport à
   `statflows`, `armature` et `trade-analysis`, garde les conventions de code
   inchangées et cite les références méthodologiques (`Methodologie synthese
   multicritere.tex`, bibliographie). `AGREGATION_*.md`, `.tex`, `notebooks/` restent ; un
   notebook qui importait `kedro_pipeline` est signalé (pas réécrit).
6. Dans un clone temporaire et un environnement neuf (`uv sync --frozen`), `import
   tradestat` et la suite de tests passent sans aucune dépendance d'orchestration.

CRITÈRES D'ACCEPTATION
- `uv run pytest` vert ; `lint-imports` vert ; snapshot d'API conforme ; `uv build` : la
  roue ne contient que `tradestat/`.
- `grep -rnE "kedro|mlflow|argo" --include=*.py --include=*.toml .` : aucune occurrence
  hors commentaires historiques justifiés.
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants.
````

---

## 🖐 M-05 — Après R-09 : release `tradestat` v0.2.0

1. Relire le diff, commiter avec les messages proposés, pousser `refacto/tradestat-only`, PR vers `main`, CI verte, fusion.
2. Fusionner la PR de release-please : tag `v0.2.0` de `tradestat`
   (= paquet `tradestat` 0.2.0).
3. **Settings → Pages** de `tradestat` : laisser l'ancien site du pipeline en ligne
   jusqu'à M-06, puis le désactiver. Mettre à jour la description du dépôt (« International
   trade statistics toolkit (methodology) »).

---

## R-10 — Création du dépôt `trade-analysis`

- **Modèle** : Opus · **Effort** : xhigh · **Mode plan** : Oui · **Phase** : 2 · **Dépend de** : M-04, M-05
- **Dépôt** : `trade-analysis` (clone vide) · **Lancement** : `claude --add-dir ../tradestat-pre-split --add-dir ../armature --add-dir ../tradestat` depuis `trade-analysis`

````text
CONVENTIONS DE RÉDACTION DU CODE (à appliquer à tout le code écrit ou modifié)
- Commentaires internes en FRANÇAIS, à formulation nominale (ex. `# Vérification des
  arguments`, pas `# Vérifier les arguments`) ; expliquer le « pourquoi » plutôt que le
  « quoi » quand le code est clair.
- Docstrings en ANGLAIS, selon la convention Google Style : description concise, puis
  `Args:` (noms, types et descriptions), `Returns:` (type et description), `Raises:`
  (exceptions possibles) et `Examples:` (cas d'usage concrets, doctest quand possible).
- Ne cite dans le code, les commentaires et les docstrings aucun identifiant ni paragraphe
  d'un document d'architecture ou de spécification : décris explicitement toute
  l'information utile (règle, motivation, valeurs attendues) à l'endroit où elle sert.

SOUS-AGENTS (économie de tokens)
- Je t'autorise à lancer des sous-agents plus économes que la session (paramètres `model` et
  `effort` de l'outil Agent), chaque fois que le résultat attendu est équivalent pour un coût
  moindre, en mode plan comme à l'exécution. Un `fork` ne convient pas : il garde le modèle
  et l'effort de la session. N'en lance pas si le faire toi-même coûte moins cher.
- Repères : recherches, inventaires, lecture large → `explorer-sonnet` ou `Explore`
  (`haiku` ou `sonnet`, effort `low` à `medium`) ; modifications mécaniques à spécification
  fermée (imports, renommages, report d'un motif) et exécution de tests ou de contrôles →
  `sonnet`, effort `low` à `medium`. La conception, les arbitrages, les invariants subtils
  et la relecture finale restent à la session.
- Un sous-agent démarre sans ce prompt : donne-lui les fichiers à lire et les règles qui
  s'appliquent à sa tâche (conventions de code, aucun commit). Vérifie son travail avant de
  t'y fier.
- La réécriture d'historique (`git filter-repo`) et son import restent à la session.

RÈGLES DU DÉCOUPAGE
- Gel fonctionnel : le contrat externe (RARCH §2.3) est intangible ; les références
  `tests/golden/split/` restent vertes, et seules les différences admises par RARCH §2.3
  entrent dans `allowed_changes.yml`, justifiées.
- Renommage franc : aucun module de compatibilité, aucun ré-export d'ancien chemin.
- Si une hypothèse de RARCH est fausse : mets RARCH à jour (dans
  `../tradestat/REFACTORING_ARCHITECTURE.md` : section + journal) et signale-le.

Dépôt `trade-analysis` (clone vide de `qbolliet/trade-analysis`). Sources :
`../tradestat-pre-split` (tag `pre-split`) ; `../armature` (tag `v0.2.0`) ;
`../tradestat` (méthodologie, tag `v0.2.0`). Lis RARCH
(`../tradestat/REFACTORING_ARCHITECTURE.md`, en entier),
`../tradestat-pre-split/refactoring/split-manifest.yml`, ARCH
(`../tradestat-pre-split/PIPELINE_ARCHITECTURE.md` : §2, PD-01 à PD-03, PD-13, PD-14,
PD-24, PD-28, PS-01 à PS-07, §5, §12), `../armature/README.md`, les guides d'intégration de
`../armature/docs/` et `../armature/template/` (forme attendue d'un projet).

OBJECTIF : créer le projet de production à partir de `kedro_pipeline` et de sa
configuration, avec leur historique, renommé `trade_analysis` et branché sur
`armature` et `tradestat` publiés, sans aucun changement du contrat externe.

TRAVAIL
1. Extraction avec historique (RARCH RD-07) : `git filter-repo` sur un clone de `pre-split`
   (dans le scratchpad), en retenant les chemins `project` du manifeste ET leurs anciens
   chemins. Renommage : `kedro_pipeline/` → `trade_analysis/` ; les charts
   `helm/trade-analysis-pipeline/` et `helm/trade-analysis-dashboard/` (créés en R-06)
   gardent leur nom ; le parapluie n'est pas migré. Contrôle l'historique (aucun fichier hors manifeste,
   aucun fichier d'accès). Présente-moi pour relecture le nombre de commits,
   `git log --oneline | head -20`, la liste des chemins retenus et le chemin du clone
   réécrit. N'importe dans `main` qu'après mon accord EXPLICITE donné après cette
   relecture : c'est la seule écriture d'historique permise.
2. Non migrés (RARCH RD-10, RC-05) : `scripts/`, `kedro_pipeline/synthetic/`,
   `config/profiles/`, `config/*/experiments.yml` (si seuls les scripts s'en servent),
   `kubernetes/`, `tests/test_synthetic_*`, section « Monde fictif » de
   `tests/conftest.py`. `config/demo/` EST migré (recette R-12, retiré en K-18).
3. Tests des scripts (ancienne étape 1 de K-18) : chaque `tests/test_scripts_*.py` et
   chaque test de bout en bout de script (`tests/tracking/test_process_baci_hs_e2e.py`,
   `tests/tracking/test_scripts_report_e2e.py`, …) est réécrit sur la fonction d'étape ou
   le nœud Kedro correspondant, AVEC LES MÊMES ASSERTIONS. Donne la table de
   correspondance dans ton rapport.
4. Renommage du paquet : `trade_analysis` partout (imports, `[tool.kedro]
   package_name`, `project_name = "trade-analysis"`, `python -m
   trade_analysis` dans le DAG rendu, docs). Le groupe CLI reste `kedro trade`
   (RARCH RQ-07). Plus aucune mention de `kedro_pipeline` hors historique : dans ARCH,
   ajoute une ligne au journal plutôt que de réécrire les entrées passées.
5. Dépendances : `armature` et `tradestat` par tag git (`[tool.uv.sources]`), `statflows`,
   override `dt-ducklake-manager` actuel, extras ; `uv lock`. Si l'API de `armature` publié
   diffère de ce que le projet attend : corrige dans `../armature` (branche + test), puis
   ARRÊTE-TOI pour me demander une release. Une source `path` éditable ne sert qu'en local,
   jamais commitée (RARCH RS-09).
6. Alignement sur le template : compare avec un projet généré par `../armature/template/`
   avec les réponses du projet (namespace `trade`, …). Adopte la structure du template là où
   elle ne change pas le contrat externe : settings par `project_settings`, CLI par
   `make_cli`, chart backend, `deploy/platform/` (rempli pour `trade-analysis` : Applications
   backend ET frontend, `releaseName` = nom de l'actuelle release Helm, noms des secrets
   `trade-*`, valeurs `cloud` et `demo`). Le chart frontend est propre au projet : le
   template n'en a pas, ce n'est pas un écart. Crée `.copier-answers.yml` pour permettre
   `copier update`.
   Liste les écarts conservés dans une page `docs/` (« écarts au template »).
7. Références : `tests/golden/split/` et `test_split_golden.py` adaptés aux nouveaux
   imports. `allowed_changes.yml` gagne le module de la commande des pods et le nom de
   chart. Verrou : `trade_analysis/methodology_sources.py` et `methodology.lock` ;
   test du verrou vert avec `tradestat` v0.2.0, sans AUCUNE `revision` modifiée.
8. `CLAUDE.md` du projet (RARCH RS-11) : description, frontières avec `tradestat` et
   `armature`, aucune valeur méthodologique en dur, conventions de code, règles
   d'exploitation (verrou méthodologique, `kedro trade invalidate-freshness`,
   `kedro trade render-argo` après tout changement de pipeline, toute colonne de
   restitution par `parameters_serving.yml`, tout contrôle de run par
   `parameters_tracking.yml`), Onyxia pour les prompts 🔌. `README.md` minimal, complété
   par K-18.

CRITÈRES D'ACCEPTATION
- `uv run pytest` complet vert (slow compris), références comprises, seules différences
  admises listées.
- `kedro trade config-check` vert pour base, cloud, demo, test ;
  `kedro trade render-argo --check` ; `armature chart sync --check`.
- `helm template` des préréglages des deux charts, sans cluster, conforme aux références
  `k8s-*` (backend identique aux changements admis près ; frontend identique sur son
  contenu).
- `lint-imports` : le projet importe `armature` et `tradestat`, rien ne l'importe.
- `grep -rnE "kedro_pipeline|from scripts|synthetic" .` : uniquement l'historique justifié.
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants.
````

---

## R-11 — CI, image, chart et documentation du projet

- **Modèle** : Sonnet · **Effort** : medium · **Mode plan** : Non · **Phase** : 2 · **Dépend de** : R-10
- **Dépôt** : `trade-analysis` · **Lancement** : `claude --add-dir ../armature --add-dir ../tradestat-pre-split` depuis `trade-analysis`
- **Après** : M-06

````text
CONVENTIONS DE RÉDACTION DU CODE (à appliquer à tout le code écrit ou modifié)
- Commentaires internes en FRANÇAIS, à formulation nominale (ex. `# Vérification des
  arguments`, pas `# Vérifier les arguments`) ; expliquer le « pourquoi » plutôt que le
  « quoi » quand le code est clair.
- Docstrings en ANGLAIS, selon la convention Google Style : description concise, puis
  `Args:` (noms, types et descriptions), `Returns:` (type et description), `Raises:`
  (exceptions possibles) et `Examples:` (cas d'usage concrets, doctest quand possible).
- Ne cite dans le code, les commentaires et les docstrings aucun identifiant ni paragraphe
  d'un document d'architecture ou de spécification : décris explicitement toute
  l'information utile (règle, motivation, valeurs attendues) à l'endroit où elle sert.

SOUS-AGENTS (économie de tokens)
- Je t'autorise à lancer des sous-agents plus économes que la session (paramètres `model` et
  `effort` de l'outil Agent), chaque fois que le résultat attendu est équivalent pour un coût
  moindre, en mode plan comme à l'exécution. Un `fork` ne convient pas : il garde le modèle
  et l'effort de la session. N'en lance pas si le faire toi-même coûte moins cher.
- Repères : recherches, inventaires, lecture large → `explorer-sonnet` ou `Explore`
  (`haiku` ou `sonnet`, effort `low` à `medium`) ; modifications mécaniques à spécification
  fermée (imports, renommages, report d'un motif) et exécution de tests ou de contrôles →
  `sonnet`, effort `low` à `medium`. La conception, les arbitrages, les invariants subtils
  et la relecture finale restent à la session.
- Un sous-agent démarre sans ce prompt : donne-lui les fichiers à lire et les règles qui
  s'appliquent à sa tâche (conventions de code, aucun commit). Vérifie son travail avant de
  t'y fier.

Dépôt `trade-analysis`. Lis `CLAUDE.md`, RARCH (RD-08, RD-12, RD-16, RS-06, RS-13, RS-15, RR-10 dans
`../tradestat/REFACTORING_ARCHITECTURE.md`), ARCH (`PIPELINE_ARCHITECTURE.md` : PD-15,
PD-17, PS-22, PS-23, PS-25), la page de `../armature/docs` sur l'appel des workflows
réutilisables, et `../tradestat-pre-split/.github/workflows/`.

OBJECTIF : intégration continue, image, chart et documentation du projet publiés depuis ce
dépôt.

TRAVAIL
1. Workflows appelant ceux de `armature` (épinglés au tag) :
   - `ci.yml` : tests sans slow, références, `lint-imports`, `render-argo --check`,
     `config-check`, `armature chart sync --check` ;
   - `image.yml` : image `ghcr.io/qbolliet/trade-analysis`, tags `sha-<court>` et
     branche, `GIT_SHA` ;
   - `helm.yml` : les DEUX charts (`trade-analysis-pipeline`, `trade-analysis-dashboard`) :
     dépendances OCI, lint, préréglages sans cluster, kubeconform, publication OCI sur tag
     (`oci://ghcr.io/qbolliet/charts`) ;
   - `docs.yml` : `armature docs build` (mkdocs + plugin : kedro-viz, configuration,
     catalogue, cadences, valeurs du chart), Pages ;
   - `release-please`.
2. `config/base/argo.yml` (`deployment.image`) et valeurs du chart (`image.repository`)
   pointent vers la nouvelle image ; `allowed_changes.yml` à jour ; `render-argo --check`
   vert.
3. Dockerfile issu du template. Il garde les propriétés de l'image actuelle (compare avec
   `docker/Dockerfile` de `pre-split`) : extras de production (`mlflow`, `reports`,
   `optimal-transport`), extensions DuckDB préinstallées, `postgresql-client` pour les
   sauvegardes, utilisateur 1000. Construction locale si Docker est disponible, sinon dans
   la CI.
4. Liens (RARCH RR-10) : l'ancien dépôt unique s'appelait `qbolliet/trade-analysis`, nom
   repris par le projet. Dans la doc, les valeurs, les descriptions des tableaux de bord et
   des rapports de run, les liens qui visent la méthodologie ou le code d'avant le découpage
   passent à `qbolliet/tradestat` ; ceux de l'image, du site et du dépôt du pipeline restent
   valides. Liste ceux qui doivent rester (historique).
5. `README.md` : badges et liens. Section « Déploiement » : le projet publie une image et
   deux charts ; ce qui tourne sur le cluster est décrit dans `qbolliet/platform`
   (fragment de référence : `deploy/platform/`).

CRITÈRES D'ACCEPTATION
- `uv run pytest -m "not slow"` vert ; `actionlint` vert s'il est disponible.
- Liste des vérifications à faire dans GitHub après le push (M-06).
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants.
````

---

## 🖐 M-06 — Après R-11 : publication et préparation d'Onyxia

1. Relire le diff de R-10 et de R-11, commiter avec les messages proposés, `git push -u origin main`. **Actions** : `ci`, `image`, `helm`, `docs` verts.
   Noter le tag d'image `sha-<court>` du dernier commit (pour R-12).
2. **Packages → trade-analysis → Package settings** : visibilité **Public**. Ce paquet a été
   créé par l'ancien dépôt (aujourd'hui `tradestat`) : lier le paquet au dépôt `trade-analysis`
   et, sous **Manage Actions access**, lui accorder le rôle **Write** pour que `image.yml`
   puisse y pousser. Charts OCI `trade-analysis-pipeline` et `trade-analysis-dashboard` :
   visibilité **Public** (ArgoCD les tire sans identifiants), liés au dépôt. Noter leur
   version publiée (pour P-01).
3. **Pages** : vérifier le site du projet, puis désactiver celui de `tradestat` (M-05).
4. Sur **Onyxia**, dans un service VSCode avec rôle `admin` sur le namespace :
   `git clone https://github.com/qbolliet/trade-analysis.git`,
   `git clone https://github.com/qbolliet/platform.git`,
   `git clone https://github.com/qbolliet/tradestat.git` (RARCH à jour) et
   `git clone --branch pre-split https://github.com/qbolliet/tradestat.git tradestat-pre-split`
   (ancien chart, pour le retour arrière), dans le même dossier parent. Vérifier que
   `kubectl`, `helm` et `uv` sont disponibles ; installer la CLI `argocd` si ArgoCD est
   retenu (M-00b).

---

## P-01 — Dépôt `platform` : amorçage d'ArgoCD, Applications du projet, secrets

- **Modèle** : Opus · **Effort** : high · **Mode plan** : Oui · **Phase** : 3 · **Dépend de** : M-06, M-00b
- **Dépôt** : `platform` (clone vide) · **Lancement** : `claude --add-dir ../trade-analysis --add-dir ../armature --add-dir ../tradestat --add-dir ../tradestat-pre-split` depuis `platform`, en local
- **Après** : M-06b

````text
CONVENTIONS DE RÉDACTION DU CODE (à appliquer à tout le code écrit ou modifié)
- Commentaires internes en FRANÇAIS, à formulation nominale (ex. `# Vérification des
  arguments`, pas `# Vérifier les arguments`) ; expliquer le « pourquoi » plutôt que le
  « quoi » quand le code est clair.
- Docstrings en ANGLAIS, selon la convention Google Style : description concise, puis
  `Args:` (noms, types et descriptions), `Returns:` (type et description), `Raises:`
  (exceptions possibles) et `Examples:` (cas d'usage concrets, doctest quand possible).
- Ne cite dans le code, les commentaires et les docstrings aucun identifiant ni paragraphe
  d'un document d'architecture ou de spécification : décris explicitement toute
  l'information utile (règle, motivation, valeurs attendues) à l'endroit où elle sert.
- Dépôt sans code Python : commentaires des fichiers YAML en français, à formulation
  nominale ; README et runbooks en français.

SOUS-AGENTS (économie de tokens)
- Je t'autorise à lancer des sous-agents plus économes que la session (paramètres `model` et
  `effort` de l'outil Agent), chaque fois que le résultat attendu est équivalent pour un coût
  moindre, en mode plan comme à l'exécution. Un `fork` ne convient pas : il garde le modèle
  et l'effort de la session. N'en lance pas si le faire toi-même coûte moins cher.
- Repères : recherches, inventaires, lecture large → `explorer-sonnet` ou `Explore`
  (`haiku` ou `sonnet`, effort `low` à `medium`) ; modifications mécaniques à spécification
  fermée (imports, renommages, report d'un motif) et exécution de tests ou de contrôles →
  `sonnet`, effort `low` à `medium`. La conception, les arbitrages, les invariants subtils
  et la relecture finale restent à la session.
- Un sous-agent démarre sans ce prompt : donne-lui les fichiers à lire et les règles qui
  s'appliquent à sa tâche (conventions de code, aucun commit). Vérifie son travail avant de
  t'y fier.

Dépôt `platform` (clone vide de `qbolliet/platform`). Lis RARCH
(`../tradestat/REFACTORING_ARCHITECTURE.md` : §2, RC-09, RD-15 à RD-21, RS-10, RS-13,
RS-14, RR-13 à RR-20, RQ-15 à RQ-21 tels que consignés en M-00b), `../armature/docs/`
(contrat plateforme, guide de déploiement par ArgoCD), `../trade-analysis/deploy/platform/`,
`../trade-analysis/helm/*/values-*.yaml`, `../tradestat-pre-split/helm/README.md`
(services Onyxia, secrets, découverte) et `../tradestat-pre-split/helm/trade-analysis/values-onyxia.yaml`.

OBJECTIF : un dépôt `platform` qui décrit ce qui doit tourner sur le cluster pour le projet
`trade-analysis`, prêt pour la bascule R-12, SANS rien appliquer au cluster. Les services
avec état (PostgreSQL, MLflow, Argo Workflows) restent les services Onyxia actuels jusqu'à
P-02 : ils sont seulement RÉFÉRENCÉS (noms de secrets), pas déclarés.

TRAVAIL
1. `bootstrap/` selon M-00b.
   - Si ArgoCD est fourni : `AppProject` et application racine seulement.
   - Sinon : installation namespacée d'ArgoCD (chart `argo-cd` épinglé, valeurs
     commentées : suivi par annotation, pas de ressources cluster-scoped hors CRD
     préinstallées, Ingress Onyxia facultatif), `AppProject` (sources :
     `ghcr.io/qbolliet/charts`, `https://github.com/qbolliet/*` ; destination : le namespace),
     application racine `apps/`.
   - Si ArgoCD est impossible (repli de RARCH RD-20) : à la place, `helmfile.yaml` ou script
     documenté de deux `helm upgrade --install`, valeurs versionnées identiques ; ARRÊTE-TOI
     d'abord pour me le confirmer.
2. `apps/` (application racine) : `trade-analysis-pipeline` et `trade-analysis-dashboard`,
   sources OCI épinglées (versions publiées en M-06), `releaseName` du backend = nom de
   l'actuelle release Helm (lis-le dans les runbooks d'ARCH §5 / §12 ; s'il manque,
   laisse un marqueur `<RELEASE>` et liste-le dans ton rapport), synchronisation MANUELLE
   (pas de `automated`, pas de `prune`), AUCUN finaliseur de suppression en cascade.
3. `projects/trade-analysis/` : `values-pipeline-cloud.yaml`, `values-dashboard-cloud.yaml`
   (tag d'image `<TAG>` à fournir en R-12, noms des secrets `trade-*`, version d'Argo,
   `kedroEnv`, hôte de l'Ingress), et `recette/` HORS application racine : Application
   `trade-analysis-recette` (`kedroEnv=demo`, `workflow.name=trade-pipeline-recette`,
   planifications suspendues, pas de frontend, aucun secret créé par le chart) ; elle seule
   porte le finaliseur de cascade (sa suppression doit nettoyer ce qu'elle a créé).
4. `services/` : dossiers `postgresql/`, `mlflow/`, `argo-workflows/` avec un README qui
   décrit l'état actuel (services Onyxia, secrets) et renvoie à P-02. Aucun manifeste actif.
5. Secrets (RARCH RD-19, RS-14) : `bootstrap/secrets.md` liste chaque secret attendu (nom,
   clés, provenance actuelle) et la commande de création SANS valeur (`--from-env-file`
   d'un fichier local non versionné). Si External Secrets est disponible (M-00b), propose
   plutôt des `ExternalSecret` adossés au Vault, inactifs tant que je n'ai pas validé.
   `.gitignore` exclut tout fichier d'environnement.
6. CI `.github/workflows/ci.yml` : rendu hors ligne de chaque Application (`helm template`
   du chart OCI avec ses valeurs), `kubeconform` (schémas Argo Workflows, ArgoCD,
   CloudNativePG), recherche de valeurs de secrets (motifs de clés, `base64` suspects),
   `yamllint`. Aucun accès au cluster.
7. `README.md` et `docs/` : rôle du dépôt (RD-16), arborescence, amorçage (M-06b), ajout
   d'un projet (report de `deploy/platform/`), montée de version (PR qui change version de
   chart et tag d'image), retour arrière (`git revert` ; retour d'urgence vers Helm décrit
   en R-12), règles (aucun secret, aucune modification hors ArgoCD sauf amorçage).
   `CLAUDE.md` : ces règles, et confirmation obligatoire avant toute commande qui modifie le
   cluster.

CRITÈRES D'ACCEPTATION
- CI locale verte (rendu, `kubeconform`, `yamllint`, recherche de secrets).
- Le rendu de l'Application backend, comparé à `../tradestat-pre-split` (référence
  `k8s-onyxia-cloud.yaml` de `../trade-analysis/tests/golden/split/`), ne diffère que par les
  changements admis de RARCH §2.3.
- Liste des actions de M-06b (commandes exactes d'amorçage et de création des secrets).
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants.
````

---

## 🖐 M-06b — Après P-01 et la révision (V-01 à V-06) : push de `platform`, amorçage

0. Prérequis (révision du 2026-12-09) : `REVISION_PROMPTS.md` exécuté jusqu'à MV-03.
   - Le `<TAG>` d'image de R-12 est celui noté en MV-03, et non plus celui de M-06.
   - Si V-06 a republié les charts, leur nouvelle version est déjà reportée dans
     `platform` (`apps/`, recette).
   - La production embarque alors `armature` v0.3.0 et `dt-ducklake-manager` v0.7.1,
     avec `tradestat` v0.2.0 et `statflows` v0.4.1.
1. Relire le diff de P-01, commiter, `git push -u origin main`, CI verte.
2. Depuis le service VSCode Onyxia, suivre `platform/README.md` :
   - amorçage d'ArgoCD si nécessaire (`bootstrap/`), puis de l'`AppProject` et de
     l'application racine ;
   - création des secrets manquants (aucun pour l'instant normalement : les secrets
     `trade-*` existent déjà) ;
   - vérifier dans ArgoCD que `trade-analysis-pipeline` et `trade-analysis-dashboard`
     apparaissent **OutOfSync** et ne sont **pas** synchronisées : rien ne doit changer sur
     le cluster avant R-12.
3. Noter l'URL d'ArgoCD et le moyen de s'y authentifier (CLI `argocd` ou interface).

---

> **Arrêt ici.** Toute la suite, sauf R-13, est remplacée par `FINALISATION_PROMPTS.md`, à
> partir de 🖐 MF-00. Ne pas exécuter les prompts ci-dessous.

## R-12 🔌 — Recette post-découpage (zéro recalcul) et bascule de la production sous ArgoCD

- **Modèle** : Opus · **Effort** : high · **Mode plan** : Oui · **Phase** : 3 · **Dépend de** : M-06b
- **Dépôt** : `trade-analysis` — **session lancée depuis le service VSCode Onyxia**, `claude --add-dir ../platform --add-dir ../tradestat --add-dir ../tradestat-pre-split`
- **Après** : M-07

````text
CONVENTIONS DE RÉDACTION DU CODE (à appliquer à tout le code écrit ou modifié)
- Commentaires internes en FRANÇAIS, à formulation nominale (ex. `# Vérification des
  arguments`, pas `# Vérifier les arguments`) ; expliquer le « pourquoi » plutôt que le
  « quoi » quand le code est clair.
- Docstrings en ANGLAIS, selon la convention Google Style : description concise, puis
  `Args:` (noms, types et descriptions), `Returns:` (type et description), `Raises:`
  (exceptions possibles) et `Examples:` (cas d'usage concrets, doctest quand possible).
- Ne cite dans le code, les commentaires et les docstrings aucun identifiant ni paragraphe
  d'un document d'architecture ou de spécification : décris explicitement toute
  l'information utile (règle, motivation, valeurs attendues) à l'endroit où elle sert.

SOUS-AGENTS (économie de tokens)
- Je t'autorise à lancer des sous-agents plus économes que la session (paramètres `model` et
  `effort` de l'outil Agent), chaque fois que le résultat attendu est équivalent pour un coût
  moindre, en mode plan comme à l'exécution. Un `fork` ne convient pas : il garde le modèle
  et l'effort de la session. N'en lance pas si le faire toi-même coûte moins cher.
- Repères : recherches, inventaires, lecture large → `explorer-sonnet` ou `Explore`
  (`haiku` ou `sonnet`, effort `low` à `medium`) ; modifications mécaniques à spécification
  fermée (imports, renommages, report d'un motif) et exécution de tests ou de contrôles →
  `sonnet`, effort `low` à `medium`. La conception, les arbitrages, les invariants subtils
  et la relecture finale restent à la session.
- Un sous-agent démarre sans ce prompt : donne-lui les fichiers à lire et les règles qui
  s'appliquent à sa tâche (conventions de code, aucun commit). Vérifie son travail avant de
  t'y fier.
- Sur le cluster et les données, les sous-agents restent en LECTURE SEULE sur les fichiers
  des dépôts : aucune commande `kubectl`, `helm`, `argocd`, SQL ou S3 qui modifie quoi que ce
  soit, et aucun accès à un secret. Les opérations soumises à ma confirmation sont exécutées
  par la session elle-même.

Dépôt `trade-analysis` (modifications possibles aussi dans `../platform`), depuis un
service VSCode Onyxia (accès `kubectl`, `helm`, `argocd` si installé, PostgreSQL, S3,
MLflow, Superset). Lis `CLAUDE.md`, RARCH (§2.3, RD-08, RD-09, RD-17, RD-19, RD-20, RS-05,
RS-10, RS-13, RR-01 à RR-03, RR-13 à RR-17, RR-20 ; fichier
`../tradestat/REFACTORING_ARCHITECTURE.md`), `docs/architecture.md`, `docs/exploitation.md`,
`docs/supervision.md`, `helm/README.md`, `superset/README.md`, `../platform/README.md`,
`../platform/CLAUDE.md`, `../platform/docs/`. `PIPELINE_ARCHITECTURE.md` n'existe plus et
n'est pas rétabli ; au besoin, lis une décision historique en lecture seule par
`git -C ../tradestat-pre-split show f5f06ec^:PIPELINE_ARCHITECTURE.md`.

TAG D'IMAGE : `<TAG>` = `sha-<court>` publié par `image.yml` après la révision (MV-03 de
`../tradestat/REVISION_PROMPTS.md`) ; demande-le s'il manque.

RÈGLES : ne JAMAIS afficher ni recopier la valeur d'un secret (clés seulement). Toute
commande qui modifie le cluster ou les données (`helm …` hors lecture, `kubectl
apply/create/delete/patch/annotate/label`, synchronisation ou suppression d'une Application
ArgoCD, suspension ou reprise d'un `CronWorkflow`, `DROP`, import Superset) est annoncée en
entier et CONFIRMÉE par moi avant exécution. Toute modification de `../platform` passe par
un diff que je relis, commite et pousse moi-même : ArgoCD ne lit que ce qui est poussé.
Rappel : pas de CLI `argo` dans le pod ; on soumet un `Workflow` par `kubectl create -f`
avec `workflowTemplateRef`, `entrypoint` et `activeDeadlineSeconds`.

OBJECTIF : prouver sur le cluster que le nouveau code est équivalent à l'ancien, puis
basculer la production de la release Helm vers les Applications ArgoCD de `platform`
(backend adopté sans changement de nom, frontend recréé), avec la nouvelle image, sans
recalcul ni interruption du pipeline. Si M-00b a conclu au repli sans ArgoCD (RARCH
RD-20), applique la même procédure avec les deux releases Helm de `platform` à la place des
Applications, et signale-le.

ÉTAPES
0. Pré-vol (lecture seule) : release de production (`helm list`, `helm history`,
   `helm get values`, `helm get manifest`, sauvegardés dans le scratchpad) ; liste des
   enregistrements de release (`kubectl get secret -l owner=helm,name=<release>`, noms
   seulement) ; image et tag en cours ; état des `CronWorkflow` et dernières exécutions ;
   prochaine exécution planifiée (fenêtre de bascule) ; secrets `trade-*` (clés) ; MLflow
   joignable ; ArgoCD opérationnel, application racine synchronisée, Applications du projet
   présentes et NON synchronisées ; charts OCI accessibles.
1. Comparaison statique : rendu des deux charts avec les valeurs de `../platform` et
   `image.tag=<TAG>`, comparé au manifeste sauvegardé ressource par ressource ; puis diff
   ArgoCD de `trade-analysis-pipeline` (`argocd app diff` ou interface). Seules les
   différences admises (RARCH §2.3 ; `../tradestat/REVISION_ARCHITECTURE.md` VD-12 :
   label `helm.sh/chart` si les charts ont été republiés) sur le backend. Toute autre différence : ARRÊT et
   correction dans le dépôt concerné.
2. Recette (après confirmation) : `kubectl apply` de
   `../platform/projects/trade-analysis/recette/` (avec `<TAG>`), synchronisation. Soumission
   d'un `daily` puis d'un `weekly` (`workflowTemplateRef: trade-pipeline-recette`).
   Critères (RARCH RD-08) :
   - toutes les tâches `Succeeded` ;
   - `freshness/units_planned` nul sur partenaires, BACI, réseau, synthèse et cohérence,
     ou expliqué uniquement par des données réellement nouvelles depuis K-17d, à démontrer
     par les registres ;
   - mêmes expériences MLflow demo, rapports de run lisibles ;
   - objets picklés relus ou régénérés sans erreur (RARCH RR-03) ;
   - pré-vol `PreSync` exécuté et réussi.
3. Retour arrière testé sur la recette : `targetRevision` de l'Application de recette
   pointé sur l'ANCIEN chart (`../tradestat-pre-split/helm/trade-analysis` par chemin git au
   tag `pre-split`, ancienne image), synchronisation, contrôle des ressources, puis retour
   sur le nouveau chart. Teste aussi la procédure d'urgence vers Helm sur la recette
   (suppression de l'Application SANS cascade, `helm install` de l'ancien chart sur les
   mêmes ressources), consigne les commandes exactes. Puis suppression de la recette (avec
   cascade, après confirmation), en vérifiant AVANT qu'elle ne possède aucune ressource
   partagée (secrets, compte de service, ConfigMaps hors recette).
4. Bascule (après confirmation, dans la fenêtre) :
   a. suspension des `CronWorkflow` de production ;
   b. sauvegarde des enregistrements de la release Helm (YAML dans le scratchpad, à
      conserver hors du dépôt), puis suppression de ces seuls enregistrements, SANS
      `helm uninstall` : les ressources restent en place ;
   c. synchronisation de `trade-analysis-pipeline` : adoption des ressources du backend,
      nouvelle image ; vérification : mêmes noms, mêmes specs aux changements admis près ;
   d. suppression des ressources de l'ancien Superset (liste tirée du manifeste
      sauvegardé, sous-chart `dashboard` et Superset, à me montrer avant), puis
      synchronisation de `trade-analysis-dashboard` : nouveau Superset, Job d'import
      (`PostSync`) réussi, tableau de bord ouvert sur le schéma de production ;
   e. reprise des `CronWorkflow` ;
   f. diff dans `../platform` passant les deux Applications en `automated` + `selfHeal` +
      `prune` (toujours sans finaliseur de cascade) : je relis, commite et pousse.
5. Premières exécutions `cloud` (planifiées, ou soumises après confirmation) : `daily` et
   `weekly` réussies ; unités planifiées seulement pour des données nouvelles ; runs dans
   les mêmes expériences MLflow avec `health: ok` ; maintenance réussie. Vérifie qu'aucun
   écart (`OutOfSync`) ne subsiste dans ArgoCD.
6. Runbooks, avec les commandes EXACTES, dans `docs/exploitation.md` (déploiement = PR dans
   `platform`, changement d'image, retour arrière = `git revert` dans `platform`, retour
   d'urgence vers Helm, opérations réalisées), `helm/README.md`, `../platform/README.md` et
   `../platform/docs/retour-arriere.md`. Journal de RARCH : bascule réalisée, date, tag.

CRITÈRES D'ACCEPTATION
- Recette demo sans recalcul (ou écarts expliqués) ; retour arrière testé (ArgoCD et
  urgence Helm) ; bascule réalisée ; une exécution réussie de chaque cadence en `cloud`.
- Plus aucun enregistrement de release Helm actif pour la production (sauvegarde
  conservée) ; Applications `Synced` / `Healthy`.
- Aucun objet de recette restant sur le cluster.
- Rapport final : tableau des tâches (durée, ressources maximales), écarts constatés,
  décisions, questions restantes.
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même. Si une correction du dépôt est
  nécessaire pour publier une nouvelle image, ARRÊTE-TOI : je relis, je commite et je pousse,
  puis je te donne le nouveau tag.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants.
````

---

## 🖐 M-07 — Après R-12 : surveillance

Pendant une semaine (sept `daily`, deux `weekly`) : tag `health` des runs MLflow, durées
comparables à celles relevées en K-17d, aucune unité planifiée hors données nouvelles,
tableau de bord à jour, Applications ArgoCD `Synced` / `Healthy`. En cas d'anomalie :
`git revert` dans `platform`, ou retour d'urgence vers Helm, selon le runbook de R-12. Garder
les anciens tags de l'image `ghcr.io/qbolliet/trade-analysis` dans GHCR (retour arrière).

---

# Phase 6 — Correction du SMAA en production (révision du 2026-12-09)

Après M-07, pendant l'attente des données réelles complètes (M-08), qui peut durer des
semaines. Décision : VARCH (`../tradestat/REVISION_ARCHITECTURE.md`) VD-08.
- La restructuration des dépendances, prévue ici dans la première version de ce plan, a été
  avancée avant la bascule (V-04 à V-06 de `REVISION_PROMPTS.md`).
- Ne reste ici que l'adoption du SMAA corrigé. Elle change des valeurs par construction et
  ne pouvait donc pas entrer dans la recette « zéro recalcul » de R-12. Elle ne recalcule
  que la production, sans recette demo.

## E-04 🔌 — `trade-analysis` : SMAA corrigé, recalcul ciblé

- **Modèle** : Opus · **Effort** : high · **Mode plan** : Oui · **Phase** : 6 · **Dépend de** : M-07
- **Dépôt** : `trade-analysis`, branche `feat/smaa-small-groups` — **session lancée depuis le service VSCode Onyxia** (lecture des registres et de MLflow), `claude --add-dir ../tradestat --add-dir ../platform`
- **Après** : ME-04

````text
CONVENTIONS DE RÉDACTION DU CODE (à appliquer à tout le code écrit ou modifié)
- Commentaires internes en FRANÇAIS, à formulation nominale (ex. `# Vérification des
  arguments`, pas `# Vérifier les arguments`) ; expliquer le « pourquoi » plutôt que le
  « quoi » quand le code est clair.
- Docstrings en ANGLAIS, selon la convention Google Style : description concise, puis
  `Args:` (noms, types et descriptions), `Returns:` (type et description), `Raises:`
  (exceptions possibles) et `Examples:` (cas d'usage concrets, doctest quand possible).
- Ne cite dans le code, les commentaires et les docstrings aucun identifiant ni paragraphe
  d'un document d'architecture ou de spécification : décris explicitement toute
  l'information utile (règle, motivation, valeurs attendues) à l'endroit où elle sert.

SOUS-AGENTS (économie de tokens)
- Je t'autorise à lancer des sous-agents plus économes que la session (paramètres `model` et
  `effort` de l'outil Agent), chaque fois que le résultat attendu est équivalent pour un coût
  moindre, en mode plan comme à l'exécution. Un `fork` ne convient pas : il garde le modèle
  et l'effort de la session. N'en lance pas si le faire toi-même coûte moins cher.
- Repères : recherches, inventaires, lecture large → `explorer-sonnet` ou `Explore`
  (`haiku` ou `sonnet`, effort `low` à `medium`) ; modifications mécaniques à spécification
  fermée (imports, renommages, report d'un motif) et exécution de tests ou de contrôles →
  `sonnet`, effort `low` à `medium`. La conception, les arbitrages, les invariants subtils
  et la relecture finale restent à la session.
- Un sous-agent démarre sans ce prompt : donne-lui les fichiers à lire et les règles qui
  s'appliquent à sa tâche (conventions de code, aucun commit). Vérifie son travail avant de
  t'y fier.
- Sur le cluster et les données, les sous-agents restent en LECTURE SEULE sur les fichiers
  des dépôts : aucune commande `kubectl`, `helm`, `argocd`, SQL ou S3 qui modifie quoi que ce
  soit, et aucun accès à un secret. Les opérations soumises à ma confirmation sont exécutées
  par la session elle-même.

Dépôt `trade-analysis`, depuis un service VSCode Onyxia. Lis `CLAUDE.md` (verrou
méthodologique : `--bump` / `--accept`), `docs/exploitation.md` (« Corriger une formule »,
« Recalculer un périmètre restreint »), `config/base/parameters_synthesis.yml`,
`trade_analysis/methodology_sources.py`, `methodology.lock`,
`../tradestat/REVISION_ARCHITECTURE.md` (VC-03, VD-08 et sa note d'adoption écrite par
V-02), `../tradestat/CHANGELOG.md` et `../tradestat/docs/` (méthode SMAA).

RÈGLES : ne JAMAIS afficher ni recopier la valeur d'un secret. Sur le cluster et les
données : LECTURE SEULE, sauf opération annoncée en entier et CONFIRMÉE par moi. Tout
déploiement passe par un diff de `../platform` que je relis, commite et pousse.

OBJECTIF : adopter `tradestat` v0.3.0 (configuration de synthèse validée, SMAA corrigé,
imports DuckLake depuis `dt-ducklake-manager`) avec `statflows` v0.5.0, et recalculer
EXACTEMENT ce que la correction
touche, en connaissant son coût à l'avance.

TRAVAIL
1. Dépendances `tradestat` v0.3.0 (ou dernière v0.3.x) et `statflows` v0.5.0 (ou
   dernière v0.5.x), `uv lock`. `statflows` v0.5.0 n'a plus `statflows.storage.ducklake` :
   vérifie qu'aucun import de ce module ne subsiste dans le projet. Nouvelles clés de
   `parameters_synthesis.yml`
   selon la note d'adoption : propose les valeurs, et JE DÉCIDE. `config-check` à jour.
2. Verrou méthodologique et empreintes, selon la note d'adoption de VD-08 :
   a. `trade_analysis/methodology_sources.py` : ajout de `tradestat.trade.aggregation.diagnostics`
      aux sources de `synthesis`. Ce module contient le calcul SMAA
      (`smaa_rank_acceptability`, `smaa_effective_depth`) mais ne figure aujourd'hui que dans
      les sources de `coherence` : une modification de ce code ne serait pas signalée par le
      verrou de la synthèse. Lock régénéré, test du verrou vert ;
   b. `method_fingerprint_params` (`steps/synthesis.py`) : digestion de `smaa_top_share` pour
      la méthode SMAA, à côté de `smaa_k`. Indispensable : c'est ce changement d'empreinte qui
      replanifie la méthode SMAA, puis le consensus, et rien d'autre ;
   c. `--accept synthesis` : le nom `synthesis` couvre toutes les méthodes et le consensus,
      donc un `--bump` recalculerait toute la synthèse, Kantorovich compris. `--bump coherence`
      (statistique renommée, à coût égal). Si tu proposes un autre arbitrage, chiffre-le et
      JE DÉCIDE. Justifie chaque cas.
3. Estimation du recalcul (lecture seule) : unités replanifiées par étape (fonctions de
   planification du projet, registres de fraîcheur), durées attendues d'après les runs
   MLflow de production. Fenêtre proposée (prochain `weekly`, ou exécution soumise).
4. Références du découpage : entrées `allowed_changes.yml` limitées aux empreintes et aux
   `revision` concernées, avec la justification « correction de méthodologie après la
   bascule ».
5. Déploiement (après confirmation) : diff `../platform` (étiquette d'image) ; je pousse ;
   exécution suivie. Vérifications en lecture seule : plus aucun score SMAA constant sur un
   groupe accepté (requête SQL sur le catalogue de résultats) ; consensus et cohérence
   recalculés ; aucune autre étape replanifiée ; tableau de bord à jour.
6. `docs/exploitation.md` : opération consignée (date, volumes, durées). Journal de VARCH.

CRITÈRES D'ACCEPTATION
- Tests verts (références comprises, seules différences admises) ; verrou cohérent.
- `tradestat.trade.aggregation.diagnostics` figure dans les sources de `synthesis`
  (`methodology_sources.py` et `methodology.lock`) ; `smaa_top_share` entre dans l'empreinte
  de la méthode SMAA.
- Estimation présentée AVANT déploiement ; recalcul limité au périmètre annoncé ;
  vérifications SQL rapportées.
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants.
````

---

## 🖐 ME-04 — Après E-04 : surveillance

Une semaine : `health: ok`, unités planifiées seulement pour des données nouvelles après le
recalcul, tableau de bord cohérent. Retour arrière : `git revert` dans `platform`, et
`methodology.lock` d'avant si les valeurs doivent être restaurées (recalcul inverse,
consigné).

---

## 🖐 M-08 — Avant K-17b

1. **Données réelles complètes** (ARCH PQ-20) : rattrapage Comtrade terminé (ce délai peut
   se compter en semaines).
2. Présentation passée : le tableau de bord `demo_dashboard` n'est plus nécessaire.
3. Service VSCode Onyxia avec `trade-analysis` et `tradestat-pre-split` clonés
   (M-06).

---

## K-17b 🔌 — Retrait des données de démonstration et fictives sur le cluster (réécrit)

- **Modèle** : Sonnet · **Effort** : high · **Mode plan** : Oui · **Phase** : 4 · **Dépend de** : M-08 (production basculée et surveillée, données réelles complètes)
- **Dépôt** : `trade-analysis` — **session lancée depuis le service VSCode Onyxia**, `claude --add-dir ../tradestat-pre-split`. **Toutes les suppressions sont irréversibles.**
- **Changements par rapport à la version de `PIPELINE_PROMPTS.md`** : dépôt et chemins
  (`trade-analysis`, fabrique de connecteur `armature.ducklake.build_connector`, code
  fictif lu au tag `pre-split`), soumission par `kubectl create` (pas de CLI `argo`),
  contrôle de l'absence de l'Application de recette de R-12, conservation de l'ancienne
  image ; Superset recréé par l'Application frontend en R-12.

````text
CONVENTIONS DE RÉDACTION DU CODE (à appliquer à tout le code écrit ou modifié)
- Commentaires internes en FRANÇAIS, à formulation nominale (ex. `# Vérification des
  arguments`, pas `# Vérifier les arguments`) ; expliquer le « pourquoi » plutôt que le
  « quoi » quand le code est clair.
- Docstrings en ANGLAIS, selon la convention Google Style : description concise, puis
  `Args:` (noms, types et descriptions), `Returns:` (type et description), `Raises:`
  (exceptions possibles) et `Examples:` (cas d'usage concrets, doctest quand possible).
- Ne cite dans le code, les commentaires et les docstrings aucun identifiant ni paragraphe
  d'un document d'architecture ou de spécification : décris explicitement toute
  l'information utile (règle, motivation, valeurs attendues) à l'endroit où elle sert.

SOUS-AGENTS (économie de tokens)
- Je t'autorise à lancer des sous-agents plus économes que la session (paramètres `model` et
  `effort` de l'outil Agent), chaque fois que le résultat attendu est équivalent pour un coût
  moindre, en mode plan comme à l'exécution. Un `fork` ne convient pas : il garde le modèle
  et l'effort de la session. N'en lance pas si le faire toi-même coûte moins cher.
- Repères : recherches, inventaires, lecture large → `explorer-sonnet` ou `Explore`
  (`haiku` ou `sonnet`, effort `low` à `medium`) ; modifications mécaniques à spécification
  fermée (imports, renommages, report d'un motif) et exécution de tests ou de contrôles →
  `sonnet`, effort `low` à `medium`. La conception, les arbitrages, les invariants subtils
  et la relecture finale restent à la session.
- Un sous-agent démarre sans ce prompt : donne-lui les fichiers à lire et les règles qui
  s'appliquent à sa tâche (conventions de code, aucun commit). Vérifie son travail avant de
  t'y fier.
- Sur le cluster et les données, les sous-agents restent en LECTURE SEULE sur les fichiers
  des dépôts : aucune commande `kubectl`, `helm`, `argocd`, SQL ou S3 qui modifie quoi que ce
  soit, et aucun accès à un secret. Les opérations soumises à ma confirmation sont exécutées
  par la session elle-même.

Dépôt `trade-analysis`. Lis `CLAUDE.md`, `docs/exploitation.md`, `docs/supervision.md`,
`docs/dashboards.md`. `PIPELINE_ARCHITECTURE.md` (ARCH) n'existe plus et n'est pas rétabli :
lis en LECTURE SEULE ses décisions historiques PD-24 (en entier), PQ-20, PR-22, PR-01,
PD-16, PD-19, PS-04.4, PS-30.5 par
`git -C ../tradestat-pre-split show f5f06ec^:PIPELINE_ARCHITECTURE.md`. Lis `config/demo/`
(dont `catalog.yml`) et, pour savoir ce qui a pu être écrit par le monde
fictif, le code retiré lors du découpage, lisible au tag `pre-split` :
`../tradestat-pre-split/kedro_pipeline/synthetic/`,
`../tradestat-pre-split/scripts/{seed_synthetic_comtrade,complete_synthetic_comext}.py`,
`../tradestat-pre-split/config/profiles/demo/synthetic.yaml`,
`../tradestat-pre-split/kubernetes/transition/README.md` (section « Données
fictives »). Connexion aux catalogues : `armature.ducklake.build_connector` (identifiants lus
dans l'environnement, chargés depuis les secrets `trade-*` sans être affichés).

CONTEXTE : pendant la phase 0, le profil `demo` a pu être alimenté par un monde simulé
(données FICTIVES, sans valeur statistique) mêlé aux vraies données, dans des catalogues et
schémas préfixés `demo_`, des préfixes S3 `trade/demo/` et des expériences MLflow `demo-`.
La recette du découpage (R-12) a de nouveau exécuté le profil `demo`. Je veux ne conserver
que le pipeline de production sur les données réelles complètes.

OBJECTIF : inventorier, puis supprimer sur le cluster tout ce qui appartient au demo et aux
données fictives, en prouvant que la production n'a pas été touchée ni contaminée.

RÈGLES
- Ne JAMAIS afficher ni recopier la valeur d'un secret.
- Étapes 0 à 2 en LECTURE SEULE. Aucune suppression avant ma confirmation EXPLICITE, objet
  par objet (une confirmation de catégorie ne vaut pas pour l'objet suivant).
- Ne supprime jamais un objet dont le nom ne commence pas par `demo` / `demo_` / `demo-`,
  ou qui ne se trouve pas sous `trade/demo/` : en cas de doute, ARRÊTE-TOI et demande.
- Une commande de suppression est affichée en entier, avec sa cible exacte, avant
  exécution.
- Pas de CLI `argo` : soumission par `kubectl create -f` d'un `Workflow`
  (`workflowTemplateRef: {name: trade-pipeline}`, `entrypoint`, `activeDeadlineSeconds`).
- Ne supprime PAS les anciens tags de l'image `ghcr.io/qbolliet/trade-analysis` (retour
  arrière).

ÉTAPE 0 — PRÉCONDITION « DONNÉES RÉELLES COMPLÈTES » (PQ-20). Rapporte, puis ARRÊTE-TOI si un
critère n'est pas rempli (et ne supprime alors RIEN).
- Comext et Comtrade de production : part des requêtes planifiées présentes au registre
  (Comext : toutes ; Comtrade : `COMPLETENESS.MIN_SHARE` atteint sur toutes les années de
  `ANALYSIS_START_YEAR.comtrade` à l'année complète la plus récente), calculée avec les
  fonctions de planification du projet, sans aucune requête vers les API.
- Au moins une exécution `daily` et une `weekly` de production (env `cloud`) réussies
  depuis la bascule (`kubectl get wf`, rapport de run MLflow des expériences de production,
  `health: ok`).
- Application de recette `trade-analysis-recette` (R-12) et ses ressources absentes
  (`kubectl get applications`, `kubectl get workflowtemplate`).
- Tableau de bord recetté sur les schémas de PRODUCTION (`dashboard`, PS-30.5) :
  demande-moi de confirmer que je l'ai validé et que ses datasets ne pointent plus sur
  `demo_dashboard`.

ÉTAPE 1 — INVENTAIRE (lecture seule). Produis un tableau : type, nom exact, taille ou nombre
d'objets, rôle, marqué fictif (oui / non / inconnu).
- PostgreSQL : bases dont le nom commence par `demo_` (catalogues DuckLake) ; dans les
  catalogues PARTAGÉS (`vulnerabilities`, `serving`, …), schémas commençant par `demo_`.
  Liste aussi les bases et schémas de PRODUCTION (sans les modifier) pour l'étape 2.
- S3 : préfixe `trade/demo/`, avec comptage d'objets et taille par sous-préfixe (données
  DuckLake, registres de téléchargement, de traitement et de calcul, curseurs, `work/`,
  cache de structures). Vérifie que rien sous `trade/datasets/` ou `trade/…` hors `demo`
  n'est concerné.
- MLflow : expériences dont le nom commence par `demo-` (avec leur nombre de runs).
- Superset : tableau de bord, graphiques et datasets propres au demo. La CONNEXION DuckDB au
  catalogue `serving` est partagée avec la production : ne pas la supprimer.
- Argo / Kubernetes : `WorkflowTemplate` et `CronWorkflow` de transition
  (`trade-pipeline-transition*`) s'ils existent encore, workflows et pods
  `trade-transition-*` ou `trade-pipeline-recette*` restants.
- Registres : parcours de TOUS les registres de production (téléchargements, traitement
  BACI, calcul) à la recherche de la clé `"synthetic": true` (PD-24 point 3). Compte des
  entrées marquées par registre, demo et production séparés.

ÉTAPE 2 — CONTRÔLE DE NON-CONTAMINATION ET INSTANTANÉ DE RÉFÉRENCE (lecture seule)
- Aucun registre de production ne contient d'entrée marquée `synthetic`, et aucune base ou
  aucun schéma de production n'a reçu d'écriture issue des scripts fictifs. Cherche, dans
  les snapshots DuckLake de production, des écritures antérieures à la mise en production
  et attribuables au workflow de transition. Au moindre doute : RAPPORTE et ARRÊTE-TOI. Si
  une contamination est trouvée, ne supprime rien : propose un plan de correction (recalcul
  des schémas concernés par `force-steps`, `kedro trade invalidate-freshness`) et attends ma
  décision.
- Relevé de référence de la PRODUCTION, à comparer après : pour chaque catalogue,
  identifiant du snapshot courant et nombre de fichiers de données ; taille et nombre
  d'objets des préfixes S3 de production ; liste des expériences MLflow de production.

ÉTAPE 3 — PRÉSENTATION ET CONFIRMATION
Montre-moi l'inventaire (étape 1), le résultat de l'étape 2 et l'ordre de suppression
proposé. Attends ma confirmation objet par objet.

ÉTAPE 4 — SUPPRESSION (après confirmation, dans cet ordre)
1. Argo : suspendre puis supprimer le `CronWorkflow` de transition s'il existe encore ;
   supprimer le `WorkflowTemplate` de transition et les workflows / pods restants.
2. Superset : supprimer le tableau de bord, les graphiques et les datasets du demo (API ou
   interface), s'ils existent encore dans le Superset recréé en R-12. Le tableau de bord
   de production est importé par le Job du chart frontend avec le schéma `dashboard` ;
   conserver la connexion partagée. Si l'export versionné contient encore des éléments du
   demo, propose la modification du chart plutôt qu'une suppression manuelle (ArgoCD
   réimporterait l'export).
3. Catalogue `serving` : `DROP SCHEMA demo_dashboard CASCADE` (de même pour tout autre
   schéma `demo_*` d'un catalogue PARTAGÉ), par la fabrique de connecteur, en une seule
   transaction.
4. PostgreSQL : bases des catalogues `demo_*` (métadonnées DuckLake). Supprimer la base
   laisse les fichiers Parquet, traités à l'étape 5.
5. S3 : suppression du préfixe `trade/demo/` UNIQUEMENT (liste d'abord, compte affiché,
   puis suppression par lots) ; jamais un préfixe parent.
6. MLflow : suppression des expériences `demo-*` (elles passent en `deleted`). Demande-moi
   si je veux la purge définitive côté serveur (`mlflow gc`, opération séparée).

ÉTAPE 5 — VÉRIFICATION
- Aucun objet `demo` ne subsiste : l'inventaire de l'étape 1, refait, est vide.
- La PRODUCTION est inchangée : comparaison avec le relevé de l'étape 2 (snapshots,
  fichiers, tailles, expériences MLflow). Toute différence est expliquée (exécution
  planifiée intervenue entre-temps) ou signalée.
- Une exécution `daily` de production, soumise après ma confirmation, réussit, et le
  tableau de bord de production s'ouvre avec des données réelles.
- Consigne l'opération dans `docs/exploitation.md` (opération réalisée, date, critères de
  complétude constatés) et dans le journal de `../tradestat/REFACTORING_ARCHITECTURE.md`
  (retrait des données de démonstration, date).

CRITÈRES D'ACCEPTATION
- L'étape 0 est documentée (critères de complétude mesurés) ; sinon, aucune suppression n'a
  eu lieu.
- Inventaire final vide pour `demo` ; production inchangée (comparaison consignée) ; aucun
  registre de production marqué `synthetic`.
- Rapport final : ce qui a été supprimé (nom, taille), ce qui a été refusé ou reporté, le
  relevé avant / après de la production, et le rappel que K-18 peut désormais être lancé.
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants.
````

---

## P-02 🔌 — Services partagés sous `platform` : PostgreSQL CloudNativePG, MLflow, Argo Workflows

- **Modèle** : Opus · **Effort** : high · **Mode plan** : Oui · **Phase** : 4 · **Dépend de** : K-17b (moins de données à migrer : le demo est supprimé)
- **Dépôt** : `platform` — **session lancée depuis le service VSCode Onyxia**, `claude --add-dir ../trade-analysis --add-dir ../armature --add-dir ../tradestat`
- **Après** : M-10

````text
CONVENTIONS DE RÉDACTION DU CODE (à appliquer à tout le code écrit ou modifié)
- Commentaires internes en FRANÇAIS, à formulation nominale (ex. `# Vérification des
  arguments`, pas `# Vérifier les arguments`) ; expliquer le « pourquoi » plutôt que le
  « quoi » quand le code est clair.
- Docstrings en ANGLAIS, selon la convention Google Style : description concise, puis
  `Args:` (noms, types et descriptions), `Returns:` (type et description), `Raises:`
  (exceptions possibles) et `Examples:` (cas d'usage concrets, doctest quand possible).
- Ne cite dans le code, les commentaires et les docstrings aucun identifiant ni paragraphe
  d'un document d'architecture ou de spécification : décris explicitement toute
  l'information utile (règle, motivation, valeurs attendues) à l'endroit où elle sert.
- Dépôt sans code Python : commentaires des fichiers YAML en français, à formulation
  nominale.

SOUS-AGENTS (économie de tokens)
- Je t'autorise à lancer des sous-agents plus économes que la session (paramètres `model` et
  `effort` de l'outil Agent), chaque fois que le résultat attendu est équivalent pour un coût
  moindre, en mode plan comme à l'exécution. Un `fork` ne convient pas : il garde le modèle
  et l'effort de la session. N'en lance pas si le faire toi-même coûte moins cher.
- Repères : recherches, inventaires, lecture large → `explorer-sonnet` ou `Explore`
  (`haiku` ou `sonnet`, effort `low` à `medium`) ; modifications mécaniques à spécification
  fermée (imports, renommages, report d'un motif) et exécution de tests ou de contrôles →
  `sonnet`, effort `low` à `medium`. La conception, les arbitrages, les invariants subtils
  et la relecture finale restent à la session.
- Un sous-agent démarre sans ce prompt : donne-lui les fichiers à lire et les règles qui
  s'appliquent à sa tâche (conventions de code, aucun commit). Vérifie son travail avant de
  t'y fier.
- Sur le cluster et les données, les sous-agents restent en LECTURE SEULE sur les fichiers
  des dépôts : aucune commande `kubectl`, `helm`, `argocd`, SQL ou S3 qui modifie quoi que ce
  soit, et aucun accès à un secret. Les opérations soumises à ma confirmation sont exécutées
  par la session elle-même.

Dépôt `platform`, depuis un service VSCode Onyxia. Lis `CLAUDE.md`, `README.md`, RARCH
(`../tradestat/REFACTORING_ARCHITECTURE.md` : RC-09, RD-16 à RD-19, RS-13, RS-14, RR-16,
RR-18, RR-19, RQ-17, RQ-18 et les constats de M-00b), `../trade-analysis/CLAUDE.md`,
`../trade-analysis/docs/exploitation.md` (déploiement, maintenance PostgreSQL / DuckLake),
`../tradestat-pre-split/helm/README.md` (services Onyxia), la page « Contrat plateforme »
d'`../armature/docs/`.

RÈGLES : ne JAMAIS afficher ni recopier la valeur d'un secret. Toute commande qui modifie le
cluster ou les données (création de base, restauration, `kubectl apply/delete/patch`,
synchronisation ArgoCD, suspension ou reprise d'un `CronWorkflow`, suppression d'un service
Onyxia) est annoncée en entier et CONFIRMÉE par moi. Les manifestes sont poussés par moi
avant toute synchronisation. Les anciens services Onyxia ne sont JAMAIS supprimés dans ce
prompt (M-10).

OBJECTIF : remplacer les services lancés depuis l'interface d'Onyxia par des services
déclarés dans `platform` et réconciliés par ArgoCD, mutualisables entre projets, sans perte
de données ni recalcul.

ÉTAPES
0. Pré-vol (lecture seule) : inventaire des services Onyxia (releases, versions, volumes,
   bases, tailles, rôles), des secrets de découverte et `trade-*` (clés), de la version de
   l'opérateur CloudNativePG et de ses CRD ; dernières exécutions réussies ; relevé de
   référence : pour chaque catalogue DuckLake, snapshot courant et nombre de fichiers ;
   pour MLflow, expériences et nombre de runs.
1. Manifestes (diff relu et poussé par moi, Applications en synchronisation manuelle) :
   - `services/postgresql/` : `Cluster` CloudNativePG (version de PostgreSQL identique ou
     supérieure à l'actuelle, stockage dimensionné sur le relevé), sauvegarde continue vers
     S3 (`barmanObjectStore` ou greffon selon la version, secret d'amorçage),
     `ScheduledBackup` quotidien, rôles gérés (`trade` écriture, `trade_reader` lecture,
     `mlflow`), bases (CRD `Database` si disponible, sinon Job SQL idempotent en hook
     `PostSync`) aux NOMS ACTUELS des catalogues ;
   - `services/mlflow/` : chart MLflow épinglé (version de serveur ≥ actuelle), métadonnées
     dans la base `mlflow`, artefacts sur le même stockage S3 qu'aujourd'hui (aucun
     déplacement d'artefact), authentification équivalente, Service interne stable ;
   - `services/argo-workflows/` : seulement si M-00b l'a permis ; sinon README expliquant
     pourquoi le service Onyxia est conservé ;
   - Applications correspondantes, `selfHeal` mais SANS `prune` ni finaliseur de cascade ;
   - CI de `platform` verte.
2. Création des nouveaux services (après confirmation) et vérification de leur santé, du
   premier `Backup` réussi et d'une restauration d'essai dans un `Cluster` temporaire
   (puis supprimé).
3. Migration dans une fenêtre sans exécution (après confirmation) : suspension des
   `CronWorkflow` ; `pg_dump` / `pg_restore` de chaque base de catalogue et de la base
   MLflow vers le nouveau cluster (format personnalisé, rôles propriétaires remappés) ;
   relevé de l'étape 0 refait sur les nouvelles bases : identique.
4. Bascule des références : nouveaux secrets (générés par l'opérateur pour PostgreSQL,
   MLflow) ; diff dans `projects/trade-analysis/` pour que le backend et le frontend les
   référencent (noms de secrets ou valeurs, selon le contrat plateforme) ; le frontend lit
   désormais par `trade_reader`. Je relis, pousse ; synchronisation ; reprise des
   `CronWorkflow`.
5. Vérification : une exécution `daily` (soumise après confirmation) réussit SANS unité
   planifiée hors données nouvelles (les registres de fraîcheur sur S3 n'ont pas bougé ;
   les catalogues sont identiques) ; runs MLflow dans les mêmes expériences, historique
   visible ; tableau de bord ouvert ; aucune application `OutOfSync`.
6. Documentation : README des services, runbooks (sauvegarde, restauration à un instant
   donné, ajout d'un projet : base, rôles, secrets), `docs/exploitation.md` de
   `../trade-analysis`, journal de RARCH. Liste des anciens services à arrêter en M-10, avec
   la sauvegarde finale à faire avant.

CRITÈRES D'ACCEPTATION
- Relevés avant / après identiques (catalogues, MLflow) ; exécution `daily` sans recalcul ;
  sauvegarde et restauration d'essai réussies ; Applications `Synced` / `Healthy`.
- Aucun ancien service supprimé ; procédure de retour (re-pointer les secrets vers les
  services Onyxia) écrite et testée sur le frontend au minimum.
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants.
````

---

## 🖐 M-10 — Après P-02 : surveillance, arrêt des anciens services

1. Une semaine (sept `daily`, deux `weekly`) sur les services de `platform` : `health: ok`,
   sauvegardes quotidiennes réussies, aucune unité planifiée hors données nouvelles.
2. Sauvegarde finale des anciennes bases (dump conservé sur S3), puis arrêt des services
   Onyxia PostgreSQL, MLflow (et Argo Workflows s'il a été remplacé) depuis l'interface
   d'Onyxia.
3. Les secrets de découverte d'Onyxia disparaissent avec eux : vérifier qu'aucun chart ne
   les référence plus (`discovery.enabled` faux partout).

---

## K-18 — Nettoyage final des quatre dépôts (réécrit)

- **Modèle** : Sonnet · **Effort** : high · **Mode plan** : Oui · **Phase** : 4 · **Dépend de** : M-10
- **Dépôt** : `trade-analysis` (principal) · **Lancement** : `claude --add-dir ../tradestat --add-dir ../armature --add-dir ../platform` depuis `trade-analysis`, en local
- **Changements par rapport à la version de `PIPELINE_PROMPTS.md`** : la suppression des
  scripts, du code fictif, de `kubernetes/` et des profils `config/profiles/` est déjà
  faite par le découpage (non migrés), et les tests de scripts ont été réécrits en R-10. Il
  reste l'environnement `demo`, la documentation des quatre dépôts, l'archivage des
  documents de conception et le retrait des références de découpage.
- **Révision du 2026-12-09** : ARCH et `PIPELINE_PROMPTS.md` ne sont pas rétablis (la
  documentation du projet en tient lieu) ; `REVISION_*.md` sont archivés avec
  `REFACTORING_*.md` ; dans `tradestat`, le contrôle d'API (`tests/golden/api-tradestat.json`,
  `tools/api_snapshot.py`) et le site de documentation sont **conservés** ; dans
  `trade-analysis`, `refactoring/` part avec `tests/golden/split/`.
- **Après** : M-09

````text
CONVENTIONS DE RÉDACTION DU CODE (à appliquer à tout le code écrit ou modifié)
- Commentaires internes en FRANÇAIS, à formulation nominale (ex. `# Vérification des
  arguments`, pas `# Vérifier les arguments`) ; expliquer le « pourquoi » plutôt que le
  « quoi » quand le code est clair.
- Docstrings en ANGLAIS, selon la convention Google Style : description concise, puis
  `Args:` (noms, types et descriptions), `Returns:` (type et description), `Raises:`
  (exceptions possibles) et `Examples:` (cas d'usage concrets, doctest quand possible).
- Ne cite dans le code, les commentaires et les docstrings aucun identifiant ni paragraphe
  d'un document d'architecture ou de spécification : décris explicitement toute
  l'information utile (règle, motivation, valeurs attendues) à l'endroit où elle sert.

SOUS-AGENTS (économie de tokens)
- Je t'autorise à lancer des sous-agents plus économes que la session (paramètres `model` et
  `effort` de l'outil Agent), chaque fois que le résultat attendu est équivalent pour un coût
  moindre, en mode plan comme à l'exécution. Un `fork` ne convient pas : il garde le modèle
  et l'effort de la session. N'en lance pas si le faire toi-même coûte moins cher.
- Repères : recherches, inventaires, lecture large → `explorer-sonnet` ou `Explore`
  (`haiku` ou `sonnet`, effort `low` à `medium`) ; modifications mécaniques à spécification
  fermée (imports, renommages, report d'un motif) et exécution de tests ou de contrôles →
  `sonnet`, effort `low` à `medium`. La conception, les arbitrages, les invariants subtils
  et la relecture finale restent à la session.
- Un sous-agent démarre sans ce prompt : donne-lui les fichiers à lire et les règles qui
  s'appliquent à sa tâche (conventions de code, aucun commit). Vérifie son travail avant de
  t'y fier.

Dépôt principal `trade-analysis` ; dépôts frères modifiés : `../tradestat`,
`../armature` et `../platform`. Lis les `CLAUDE.md` et `README.md` des quatre dépôts,
`docs/` du projet, `../tradestat/REFACTORING_ARCHITECTURE.md` (RARCH, en entier) et
`../tradestat/REVISION_ARCHITECTURE.md` (VARCH). `PIPELINE_ARCHITECTURE.md` et
`PIPELINE_PROMPTS.md` n'existent plus et ne sont pas rétablis.

OBJECTIF : laisser les quatre dépôts dans un état final cohérent après la migration Kedro et
le découpage : plus aucun environnement `demo`, plus aucune référence au code fictif ni aux
scripts, documentation à jour, documents de conception archivés. AVANT toute suppression,
vérifie avec moi que K-17b a été exécuté (données demo supprimées, production vérifiée) et
que la présentation est passée ; demande-le explicitement. Sans confirmation, marque les
fichiers obsolètes au lieu de les supprimer.

TRAVAIL
1. `trade-analysis`, environnement demo.
   - À retirer : `config/demo/` ; `demo` de `workflow.chart_environments` (`argo.yml`) ;
     `helm/trade-analysis-pipeline/files/dag-demo.yaml`, les `values-demo.yaml` des deux
     charts ; dans `../platform`, `projects/trade-analysis/recette/` et toute valeur demo ;
     références `demo_*` dans les paramètres.
   - Gardes d'écriture `demo` devenues sans objet : vérifie d'abord qu'aucune ne protège la
     production avant de la retirer.
   - Mentions de `demo` dans le code, la CI, la doc, `helm/README.md`, `superset/README.md`.
     Un export Superset de démonstration remplacé par l'export de production est supprimé ;
     sinon, il est conservé. `config/test/` est conservé.
   - Références de découpage (`tests/golden/split/`) : le découpage est terminé. Propose de
     retirer le test des références au profit des tests ordinaires (ou de n'en garder que
     le contrat externe de `cloud` comme test de régression), puis applique après mon
     accord. Avec elles partent `refactoring/` (manifeste, `update_golden.py` et le
     téléchargement des archives Helm `--helm-deps`) et le job de CI des références
     Kubernetes. Toute référence Kubernetes conservée normalise la version de chart du
     label `helm.sh/chart` : release-please la montera en E-05.
2. `trade-analysis`, documentation.
   - `README.md` :
     - structure : `trade_analysis/`, `config/` Kedro, `helm/trade-analysis-pipeline/`
       (backend), `helm/trade-analysis-dashboard/` et `superset/` (frontend),
       `deploy/platform/`, dépendances `armature` et `tradestat` ;
     - exécution locale : `python -m trade_analysis --env local --pipeline <nom>
       --nodes <nœud>` ;
     - production : déploiement par `platform` (ArgoCD), Argo et ses deux cadences, MLflow
       pour la supervision (un rapport de contrôle par run), Superset (lecture DuckDB du
       catalogue `serving` par le rôle de lecture) ;
     - configuration : environnements base / local / cloud / test, forçage, cadences ;
     - maintenance, lien vers la documentation.
   - `CLAUDE.md` : vérifie les règles posées en R-10.
   - `docs/architecture.md`, `docs/exploitation.md` : état final (déploiement par
     `platform`, services déclarés, plus de demo), retrait du code fictif daté.
   - Archivage : `../tradestat/REFACTORING_ARCHITECTURE.md`,
     `../tradestat/REFACTORING_PROMPTS.md`, `../tradestat/REVISION_ARCHITECTURE.md` et
     `../tradestat/REVISION_PROMPTS.md` sont déplacés dans `docs/history/` (hors navigation
     du site, ou dans une section « Historique »). RARCH reçoit le statut « réalisé » et la
     date ; VARCH, le statut « phases 6 et 7 en cours ». Les liens internes sont corrigés.
3. `tradestat` : suppression de `refactoring/` et des documents archivés dans le projet
   (`REFACTORING_*.md`, `REVISION_*.md`). **Conservés** : `tests/golden/api-tradestat.json`
   et `tools/api_snapshot.py` (contrôle permanent de l'API publique, appelé par la CI) ; le
   site de documentation (`mkdocs.yml`, `docs/`). Vérification de `README.md` et
   `CLAUDE.md` : aucune mention du pipeline hors renvoi aux autres dépôts.
4. `armature` : aucune mention propre au projet commerce (dont `demo`), aucune référence à
   `tradestat` hors historique ; la doc cite le projet comme exemple de déploiement en
   production.
   `platform` : README et runbooks à jour de l'état final (services déclarés, projets,
   anciens services Onyxia arrêtés), aucune référence au demo ni à la recette.
5. Vérifications dans chaque dépôt : `uv run pytest` complet et `lint-imports`.
   - Projet : `kedro trade render-argo --check`, `kedro trade config-check` (base, cloud,
     test), `armature chart sync --check`, `helm template` des préréglages des deux
     charts, `mkdocs build --strict`.
   - `armature` : smoke test du template.
   - `tradestat` : comparaison de la référence d'API, `mkdocs build --strict`.
   - `platform` : CI (rendu hors ligne, `kubeconform`, recherche de secrets).

CRITÈRES D'ACCEPTATION
- Aucune référence morte dans les quatre dépôts (`grep -rn`) à `scripts/`, `kedro_pipeline`,
  `config/demo`, `config/profiles`, `config/datasets/`, `kubernetes/transition`,
  `*_CONFIG_PATH`, `macroforecast`, `tradekit`, `helm/trade-analysis/` (parapluie),
  `trade-dashboard`, `trade-pipeline` (en tant que chart).
- `grep -rniE "synthetic|fictif|demo_|SYNTHETIC_CONFIG_PATH|comtrade-mode|eurostat-mode"` ne
  renvoie que des occurrences justifiées, à lister (ex. documents archivés dans
  `docs/history/`, nœud `compute_synthetic_scores` et terme métier « synthetic scores »,
  colonne `is_provisional` si elle sert la production).
- Tous les contrôles de l'étape 5 sont verts.
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants.
````

---

## 🖐 M-09 — Après K-18 : fin de parcours

1. Dans chacun des quatre dépôts : relecture du diff, commit avec les messages proposés par K-18 sur une branche, PR, CI verte, fusion. Fusionner
   ensuite les PR de release-please (versions de correctif).
2. `git worktree remove ../tradestat-pre-split` (le tag `pre-split` reste sur GitHub).
3. GitHub : descriptions et sujets (*topics*) des quatre dépôts, lien croisé dans les README.

---

# Phase 7 — Alignement sur le template et exposition des résultats (révision du 2026-12-09)

Après M-09. Décisions : VARCH (`../tradestat/REVISION_ARCHITECTURE.md`) VD-03 à VD-07,
VD-10. E-05 (alignement) est indépendant de l'exposition. E-06 et E-07 peuvent tourner en
parallèle. Superset reste en service pendant toute la phase ; son retrait (E-10) est
facultatif et suit la recette du portail.

## E-05 — Alignement sur le template après le découpage

- **Modèle** : Sonnet · **Effort** : high · **Mode plan** : Oui · **Phase** : 7 · **Dépend de** : M-09
- **Dépôt** : `trade-analysis` ; dépôt frère modifié : `../platform` (documentation) · **Lancement** : `claude --add-dir ../armature --add-dir ../platform` depuis `trade-analysis`, en local
- **Après** : ME-05

````text
CONVENTIONS DE RÉDACTION DU CODE (à appliquer à tout le code écrit ou modifié)
- Commentaires internes en FRANÇAIS, à formulation nominale (ex. `# Vérification des
  arguments`, pas `# Vérifier les arguments`) ; expliquer le « pourquoi » plutôt que le
  « quoi » quand le code est clair.
- Docstrings en ANGLAIS, selon la convention Google Style : description concise, puis
  `Args:` (noms, types et descriptions), `Returns:` (type et description), `Raises:`
  (exceptions possibles) et `Examples:` (cas d'usage concrets, doctest quand possible).
- Ne cite dans le code, les commentaires et les docstrings aucun identifiant ni paragraphe
  d'un document d'architecture ou de spécification : décris explicitement toute
  l'information utile (règle, motivation, valeurs attendues) à l'endroit où elle sert.

SOUS-AGENTS (économie de tokens)
- Je t'autorise à lancer des sous-agents plus économes que la session (paramètres `model` et
  `effort` de l'outil Agent), chaque fois que le résultat attendu est équivalent pour un coût
  moindre, en mode plan comme à l'exécution. Un `fork` ne convient pas : il garde le modèle
  et l'effort de la session. N'en lance pas si le faire toi-même coûte moins cher.
- Repères : recherches, inventaires, lecture large → `explorer-sonnet` ou `Explore`
  (`haiku` ou `sonnet`, effort `low` à `medium`) ; modifications mécaniques à spécification
  fermée (imports, renommages, report d'un motif) et exécution de tests ou de contrôles →
  `sonnet`, effort `low` à `medium`. La conception, les arbitrages, les invariants subtils
  et la relecture finale restent à la session.
- Un sous-agent démarre sans ce prompt : donne-lui les fichiers à lire et les règles qui
  s'appliquent à sa tâche (conventions de code, aucun commit). Vérifie son travail avant de
  t'y fier.

Dépôt `trade-analysis`. Lis `CLAUDE.md`, `docs/template-deviations.md`,
`.copier-answers.yml`, `.release-please-config.json`, `.github/workflows/helm.yml`,
`../armature/template/` (forme attendue, workflows), `../armature/.release-please-config.json`
(montée de version d'un `Chart.yaml` par `extra-files`), `../tradestat/REVISION_ARCHITECTURE.md`
(VC-08, VC-13, VD-01, VD-10), `../platform/docs/montee-de-version.md`.

CONTEXTE : les références du découpage ont été retirées en K-18. Les écarts au template que
seule la référence d'API du projet justifiait peuvent donc être résorbés. Le contrat externe
de la production (catalogues, registres, expériences MLflow, ressources Argo et Kubernetes,
secrets) reste intangible.

TRAVAIL
1. `copier update` à blanc (scratchpad) pour lister les évolutions du template depuis
   l'étiquette de `.copier-answers.yml`. Adopte celles qui ne touchent pas le contrat
   externe ; justifie chaque refus dans `docs/template-deviations.md`.
2. Cadences : constante `CADENCES` et forme du registre des pipelines du template, à la
   place de `CADENCE_DAILY` / `CADENCE_WEEKLY` / `BUSINESS_PIPELINES`, si le DAG rendu reste
   identique (`render-argo --check`). Sinon, ARRÊTE-TOI et explique.
3. Versions des charts (VD-10) : release-please monte la version des deux `Chart.yaml`
   (`extra-files`, marqueurs `x-release-please-version`) ; publication sur l'étiquette de
   release `v*`, avec `tag-prefix: v` (fin des étiquettes `charts-v*`, comme le template) ;
   versions alignées sur celle du projet à la prochaine release. Toute référence Kubernetes
   restante normalise la version du label `helm.sh/chart`. Runbook de montée de version
   (`docs/exploitation.md`, `../platform/docs/montee-de-version.md`) : chaque release = PR
   dans `platform` qui monte la version des deux charts et l'étiquette d'image.
4. `docs/template-deviations.md` : tableau des écarts mis à jour.

CRITÈRES D'ACCEPTATION
- `uv run pytest` complet vert ; `lint-imports` ; `ruff check` ; `kedro trade
  render-argo --check` (DAG identique) ; `kedro trade config-check` (base, cloud, test) ;
  `armature chart sync --check` ; `helm template` des préréglages ; `mkdocs build --strict` ;
  `actionlint`.
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants. Messages séparés par dépôt.
````

---

## 🖐 ME-05 — Après E-05 : releases et montée de version

1. `trade-analysis` : PR, fusion, release-please. Vérifier que les deux charts sont publiés
   à la version de la release (garde verte), noter l'étiquette d'image.
2. `platform` : PR de montée de version (charts et image), CI, fusion, synchronisation ;
   surveiller le `daily` suivant.

---

## E-06 — `armature` : publication de service au contrat de données, fragment d'exposition

- **Modèle** : Opus · **Effort** : high · **Mode plan** : Oui · **Phase** : 7 · **Dépend de** : M-09
- **Dépôt** : `armature`, branche `feat/dataset-contract` · **Lancement** : `claude --add-dir ../dashboard-template-database --add-dir ../dashboard-template-api --add-dir ../trade-analysis --add-dir ../platform` depuis `armature`, en local
- **Après** : ME-06

````text
CONVENTIONS DE RÉDACTION DU CODE (à appliquer à tout le code écrit ou modifié)
- Commentaires internes en FRANÇAIS, à formulation nominale (ex. `# Vérification des
  arguments`, pas `# Vérifier les arguments`) ; expliquer le « pourquoi » plutôt que le
  « quoi » quand le code est clair.
- Docstrings en ANGLAIS, selon la convention Google Style : description concise, puis
  `Args:` (noms, types et descriptions), `Returns:` (type et description), `Raises:`
  (exceptions possibles) et `Examples:` (cas d'usage concrets, doctest quand possible).
- Ne cite dans le code, les commentaires et les docstrings aucun identifiant ni paragraphe
  d'un document d'architecture ou de spécification : décris explicitement toute
  l'information utile (règle, motivation, valeurs attendues) à l'endroit où elle sert.

SOUS-AGENTS (économie de tokens)
- Je t'autorise à lancer des sous-agents plus économes que la session (paramètres `model` et
  `effort` de l'outil Agent), chaque fois que le résultat attendu est équivalent pour un coût
  moindre, en mode plan comme à l'exécution. Un `fork` ne convient pas : il garde le modèle
  et l'effort de la session. N'en lance pas si le faire toi-même coûte moins cher.
- Repères : recherches, inventaires, lecture large → `explorer-sonnet` ou `Explore`
  (`haiku` ou `sonnet`, effort `low` à `medium`) ; modifications mécaniques à spécification
  fermée (imports, renommages, report d'un motif) et exécution de tests ou de contrôles →
  `sonnet`, effort `low` à `medium`. La conception, les arbitrages, les invariants subtils
  et la relecture finale restent à la session.
- Un sous-agent démarre sans ce prompt : donne-lui les fichiers à lire et les règles qui
  s'appliquent à sa tâche (conventions de code, aucun commit). Vérifie son travail avant de
  t'y fier.

Dépôt `armature`. Lis `CLAUDE.md`, `docs/` (concepts, contrat plateforme),
`armature/serving/`, `armature/steps/serving.py`, `armature/kedro/config_check.py`,
`template/` (service, `deploy/platform/`), `../tradestat/REVISION_ARCHITECTURE.md`
(« Couplages constatés », VD-03, VD-04, VD-05). Contrat de données :
`../dashboard-template-database/docs/{index,schema,architecture}.md` et
`dt_ducklake_manager/schema/`, `operations/`. Côté lecture :
`../dashboard-template-api/README.md`, `config/database.yaml` (catalogues, versions de schéma
prises en charge, fraîcheur), `helm/dashboard-template-api/values.yaml` (`catalogs`). En
lecture seule : `../trade-analysis/config/base/parameters_serving.yml`,
`../trade-analysis/deploy/platform/`.

OBJECTIF (VD-04, VD-05) : tout projet `armature` peut publier ses résultats au contrat de
`dt-ducklake-manager`, et donc être lu par l'API GraphQL sans code d'intégration. Le
fragment de configuration de l'API est dérivé de la configuration du projet, pas saisi à
la main.

TRAVAIL
1. Mode de publication « jeu de données au contrat » dans l'étape de service, à côté des
   tables plates (inchangées) :
   - chaque jeu exposé devient un schéma `fact_table` + `metadata` + `dataset_metadata`,
     écrit par `dt-ducklake-manager` ;
   - le projet déclare ses jeux dans ses paramètres de service (nom de la section à
     proposer) : requête ou table source, clé primaire, colonnes et leurs métadonnées
     (libellés FR / EN, unité, format, famille, hiérarchie, lien code → libellé,
     description), métadonnées du jeu (titre, description, source) ;
   - `config-check` vérifie les déclarations statiques ; la publication vérifie que les
     colonnes produites correspondent à la déclaration.
2. Atomicité : établis en mode plan ce que DuckLake et `dt-ducklake-manager` permettent
   (transaction sur plusieurs schémas, schéma intermédiaire puis bascule…). Garantie
   retenue : l'API ne lit jamais un jeu à moitié publié. `dataset_metadata.updated_at`
   avance à chaque publication réussie (rechargement de l'API). Tests sur catalogue
   fichier fictif.
3. Conformité : un test relit chaque jeu publié avec les contrôles de `dt-ducklake-manager`
   (auditeur, version de schéma prise en charge par l'API).
4. Fragment d'exposition : commande `armature platform fragment` (ou extension de
   `armature chart sync`) qui écrit `deploy/platform/values-api.yaml`. Il contient
   seulement les entrées `catalogs.<nom>` du projet (type `postgres`, hôte, base, chemin des
   données, secret du rôle de lecture aux clés `username` / `password`), dérivées de la
   configuration. Mode `--check` pour la CI.
5. Template : un jeu exposé d'exemple, le fragment généré, contrôle en CI ; documentation
   (« Exposer ses résultats »).

CRITÈRES D'ACCEPTATION
- `uv run pytest` complet vert ; `lint-imports` ; smoke test du template ; aucun changement
  des tables plates existantes (tests existants inchangés).
- Un jeu publié par un projet généré est conforme (auditeur) et décrit par un fragment
  valide pour le chart de l'API (`helm template` du chart de l'API avec ce fragment, si le
  chart est accessible hors ligne).
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants.
````

---

## E-07 — API GraphQL : secrets par catalogue, branchement des projets

- **Modèle** : Sonnet · **Effort** : high · **Mode plan** : Oui · **Phase** : 7 · **Dépend de** : M-09 (parallèle à E-06)
- **Dépôt** : `dashboard-template-api` · **Lancement** : `claude --add-dir ../armature --add-dir ../platform` depuis `dashboard-template-api`, en local
- **Après** : ME-06

````text
CONVENTIONS DE RÉDACTION DU CODE
- Celles du `CLAUDE.md` de ce dépôt (TypeScript), avec commentaires internes en FRANÇAIS à
  formulation nominale.
- Ne cite dans le code, les commentaires et la documentation aucun identifiant ni paragraphe
  d'un document d'architecture ou de spécification : décris explicitement toute
  l'information utile à l'endroit où elle sert.

SOUS-AGENTS (économie de tokens)
- Je t'autorise à lancer des sous-agents plus économes que la session (paramètres `model` et
  `effort` de l'outil Agent), chaque fois que le résultat attendu est équivalent pour un coût
  moindre, en mode plan comme à l'exécution. Un `fork` ne convient pas : il garde le modèle
  et l'effort de la session. N'en lance pas si le faire toi-même coûte moins cher.
- Repères : recherches, inventaires, lecture large → `explorer-sonnet` ou `Explore`
  (`haiku` ou `sonnet`, effort `low` à `medium`) ; modifications mécaniques à spécification
  fermée et exécution de tests ou de contrôles → `sonnet`, effort `low` à `medium`. La
  conception, les arbitrages et la relecture finale restent à la session.
- Un sous-agent démarre sans ce prompt : donne-lui les fichiers à lire et les règles qui
  s'appliquent à sa tâche (conventions, aucun commit). Vérifie son travail avant de t'y fier.

Dépôt `dashboard-template-api`. Lis `CLAUDE.md`, `README.md`, `config/database.yaml`,
`helm/dashboard-template-api/` (valeurs, gabarits du ConfigMap, du Secret et du
Deployment), la documentation de déploiement, `../tradestat/REVISION_ARCHITECTURE.md`
(« Couplages constatés », VD-05), `../platform/README.md`, `../platform/CLAUDE.md`.

OBJECTIF (VD-05) : brancher un projet = déposer un fichier de valeurs. Chaque catalogue
PostgreSQL lit ses identifiants dans le secret de SON rôle de lecture (forme des secrets
générés par CloudNativePG : clés `username` / `password`), et plusieurs fichiers de valeurs
se fusionnent sans conflit.

TRAVAIL
1. Chart : `catalogs.<nom>.postgres.existingSecret` avec `userKey` / `passwordKey`
   (`username` / `password` par défaut). Les variables `<NOM>_PG_USER` /
   `<NOM>_PG_PASSWORD` viennent de ce secret (`secretKeyRef`). Le mode actuel
   (`secrets.postgresCatalogs`) reste valable ; les deux modes sont exclusifs par catalogue,
   et le rendu échoue clairement si les deux sont renseignés.
2. Lecture S3 des données : même principe si un catalogue a ses propres identifiants
   (facultatif ; à défaut, identifiants globaux actuels).
3. Tests de rendu (outil déjà utilisé par le dépôt, sinon `helm template` + assertions) :
   un, deux et trois fichiers de valeurs fusionnés ; secret par catalogue ; conflit refusé.
4. Documentation : « Brancher un projet `armature` » (fragment
   `deploy/platform/values-api.yaml` d'un projet, liste `valueFiles` de l'Application dans
   `platform`, rôle de lecture, schémas découverts automatiquement) ; version du chart
   montée ; publication OCI selon le workflow existant.

CRITÈRES D'ACCEPTATION
- Tests et lint du dépôt verts ; rendu du chart vert dans les cas du point 3 ; valeurs par
  défaut : rendu inchangé.
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants.
````

---

## 🖐 ME-06 — Après E-06 et E-07 : releases, dépôt `portal`, domaine

1. `armature` : PR, fusion, release `v0.4.0`. `dashboard-template-api` : PR, fusion,
   release (image et chart publiés, chart OCI public).
2. Créer le dépôt **`portal`** depuis `dashboard-template-frontend` par **Use this template**
   (pas de fork), le cloner à côté des autres. Paquets GHCR du portail publics après la
   première publication.
3. Choisir les noms d'hôte de l'API et du portail sur Onyxia (VQ-04) et les noter pour P-03.

---

## E-08 — `trade-analysis` : exposition des résultats au contrat

- **Modèle** : Sonnet · **Effort** : high · **Mode plan** : Oui · **Phase** : 7 · **Dépend de** : ME-05, ME-06
- **Dépôt** : `trade-analysis`, branche `feat/expose-datasets` ; diff préparé dans `../platform` · **Lancement** : `claude --add-dir ../armature --add-dir ../platform --add-dir ../dashboard-template-api --add-dir ../tradestat` depuis `trade-analysis`, en local
- **Après** : ME-07

````text
CONVENTIONS DE RÉDACTION DU CODE (à appliquer à tout le code écrit ou modifié)
- Commentaires internes en FRANÇAIS, à formulation nominale (ex. `# Vérification des
  arguments`, pas `# Vérifier les arguments`) ; expliquer le « pourquoi » plutôt que le
  « quoi » quand le code est clair.
- Docstrings en ANGLAIS, selon la convention Google Style : description concise, puis
  `Args:` (noms, types et descriptions), `Returns:` (type et description), `Raises:`
  (exceptions possibles) et `Examples:` (cas d'usage concrets, doctest quand possible).
- Ne cite dans le code, les commentaires et les docstrings aucun identifiant ni paragraphe
  d'un document d'architecture ou de spécification : décris explicitement toute
  l'information utile (règle, motivation, valeurs attendues) à l'endroit où elle sert.

SOUS-AGENTS (économie de tokens)
- Je t'autorise à lancer des sous-agents plus économes que la session (paramètres `model` et
  `effort` de l'outil Agent), chaque fois que le résultat attendu est équivalent pour un coût
  moindre, en mode plan comme à l'exécution. Un `fork` ne convient pas : il garde le modèle
  et l'effort de la session. N'en lance pas si le faire toi-même coûte moins cher.
- Repères : recherches, inventaires, lecture large → `explorer-sonnet` ou `Explore`
  (`haiku` ou `sonnet`, effort `low` à `medium`) ; modifications mécaniques à spécification
  fermée (imports, renommages, report d'un motif) et exécution de tests ou de contrôles →
  `sonnet`, effort `low` à `medium`. La conception, les arbitrages, les invariants subtils
  et la relecture finale restent à la session.
- Un sous-agent démarre sans ce prompt : donne-lui les fichiers à lire et les règles qui
  s'appliquent à sa tâche (conventions de code, aucun commit). Vérifie son travail avant de
  t'y fier.

Dépôt `trade-analysis`. Lis `CLAUDE.md`, `config/base/parameters_serving.yml`, le SQL de
service, `superset/README.md` (ce que montre le tableau de bord), `docs/dashboards.md`,
`deploy/platform/` (rôles, bases), `../armature/CHANGELOG.md` (v0.4.0) et sa page
« Exposer ses résultats », `../dashboard-template-api/` (documentation « Brancher un projet
`armature` »), `../tradestat/REVISION_ARCHITECTURE.md` (VD-03 à VD-06).

OBJECTIF : les résultats du projet sont publiés au contrat de données, à côté des tables de
Superset (inchangées), et le fragment d'exposition est prêt pour `platform`.

TRAVAIL
1. En mode plan, propose la liste des jeux exposés (scores de synthèse par niveau,
   métriques partenaires et réseau, flux redressés agrégés…), avec pour chacun : source,
   clé, colonnes, libellés FR / EN, unités, hiérarchies (pays → région, produit SH6 → SH2),
   liens code → libellé, et le nom de schéma dans le catalogue de service. JE VALIDE la
   liste et les libellés.
2. Déclarations dans les paramètres de service ; dépendance `armature` v0.4.0 ; publication
   à la cadence existante (aucune nouvelle cadence).
3. Rôle de lecture : droits sur les nouveaux schémas (`deploy/platform/roles.yaml` et
   manifestes de `platform` qui en dérivent).
4. `deploy/platform/values-api.yaml` généré par `armature`, contrôlé en CI ; copie préparée
   dans `../platform/projects/trade-analysis/values-api.yaml` (inactive jusqu'à P-03).
5. Tests en environnement `test` : jeux conformes (auditeur), tables de Superset
   identiques ; `docs/dashboards.md` : section « API ».

CRITÈRES D'ACCEPTATION
- `uv run pytest` complet vert ; `config-check` ; `render-argo --check` ; `armature chart
  sync --check` ; contrôle du fragment ; `mkdocs build --strict`.
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants. Messages séparés pour
  `../platform`.
````

---

## E-09 — Portail : instance du template frontend

- **Modèle** : Sonnet · **Effort** : high · **Mode plan** : Oui · **Phase** : 7 · **Dépend de** : ME-06
- **Dépôt** : `portal` (créé en ME-06) · **Lancement** : `claude --add-dir ../dashboard-template-frontend --add-dir ../dashboard-template-api --add-dir ../trade-analysis --add-dir ../armature` depuis `portal`, en local
- **Après** : ME-07

````text
CONVENTIONS DE RÉDACTION DU CODE
- Celles du `CLAUDE.md` et d'`AGENTS.md` hérités du template (TypeScript, Next.js), avec
  commentaires internes en FRANÇAIS à formulation nominale.
- Ne cite dans le code, les commentaires et la documentation aucun identifiant ni paragraphe
  d'un document d'architecture ou de spécification : décris explicitement toute
  l'information utile à l'endroit où elle sert.

SOUS-AGENTS (économie de tokens)
- Je t'autorise à lancer des sous-agents plus économes que la session (paramètres `model` et
  `effort` de l'outil Agent), chaque fois que le résultat attendu est équivalent pour un coût
  moindre, en mode plan comme à l'exécution. Un `fork` ne convient pas : il garde le modèle
  et l'effort de la session. N'en lance pas si le faire toi-même coûte moins cher.
- Repères : recherches, inventaires, lecture large → `explorer-sonnet` ou `Explore`
  (`haiku` ou `sonnet`, effort `low` à `medium`) ; modifications mécaniques à spécification
  fermée et exécution de tests ou de contrôles → `sonnet`, effort `low` à `medium`. La
  conception, les arbitrages et la relecture finale restent à la session.
- Un sous-agent démarre sans ce prompt : donne-lui les fichiers à lire et les règles qui
  s'appliquent à sa tâche (conventions, aucun commit). Vérifie son travail avant de t'y fier.

Dépôt `portal`, instance du template `dashboard-template-frontend`. Lis `CLAUDE.md`,
`AGENTS.md`, `README.md`, `DESIGN_SYSTEM.md`, `config/` (manifeste, contenus, schéma),
la documentation du template (installation, branchement de l'API GraphQL, pages du
manifeste), `../dashboard-template-api/schema.graphql` et sa documentation,
`../trade-analysis/docs/dashboards.md` (jeux exposés en E-08),
`../tradestat/REVISION_ARCHITECTURE.md` (VD-06, VQ-03). La compétence
`dashboard-api-client` est disponible pour les requêtes et les composants.

OBJECTIF : un portail multi-projets, dont la première section présente les vulnérabilités du
commerce international à partir de l'API, et déployable sur le cluster par `platform`.

TRAVAIL
1. Identité du site (titre, langues, accueil) et une section « Commerce international —
   vulnérabilités » : pages de la navigation construites sur les jeux exposés en E-08
   (tableaux, graphiques, filtres, export), aux libellés lus dans les métadonnées.
2. Configuration d'exécution : l'export statique inline l'URL de l'API à la construction.
   Propose en mode plan, puis applique : une image unique configurée au démarrage (fichier de
   configuration servi depuis un ConfigMap) plutôt qu'une image par environnement.
3. Image (serveur statique non privilégié) et chart Helm minimal (Deployment, Service,
   Ingress, ConfigMap de configuration) ; workflows de publication (image `sha-…`, chart
   OCI sur étiquette de release, avec la garde de version du workflow réutilisable
   d'`armature` si elle s'applique).
4. VQ-03 : évalue la génération de la navigation d'un projet à partir de ses
   `dataset_metadata` (script de construction qui interroge l'API). Rapporte, sans
   l'appliquer.
5. README : comment ajouter la section d'un nouveau projet.

CRITÈRES D'ACCEPTATION
- Vérifications du template (lint, tests, e2e si disponibles) vertes ; image construite ;
  `helm template` du chart ; pages vérifiées contre une API locale branchée sur un catalogue
  fichier fictif au contrat.
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants.
````

---

## 🖐 ME-07 — Après E-08 et E-09 : releases

1. `trade-analysis` : PR, fusion, release ; PR `platform` de montée de version (image,
   charts, droits du rôle de lecture), fusion, synchronisation ; après la première
   publication, vérifier la présence des schémas exposés (lecture seule).
2. `portal` : PR, fusion, release ; image et chart publics ; noter leurs versions pour P-03.

---

## P-03 🔌 — `platform` : API GraphQL et portail sous ArgoCD

- **Modèle** : Opus · **Effort** : high · **Mode plan** : Oui · **Phase** : 7 · **Dépend de** : ME-07
- **Dépôt** : `platform` — **session lancée depuis le service VSCode Onyxia**, `claude --add-dir ../trade-analysis --add-dir ../dashboard-template-api --add-dir ../portal --add-dir ../armature`
- **Après** : ME-08

````text
CONVENTIONS DE RÉDACTION (dépôt sans code Python)
- Commentaires des fichiers YAML en français, à formulation nominale ; README et runbooks en
  français.
- Ne cite dans les fichiers aucun identifiant ni paragraphe d'un document d'architecture ou
  de spécification : décris explicitement toute l'information utile à l'endroit où elle
  sert.

SOUS-AGENTS (économie de tokens)
- Je t'autorise à lancer des sous-agents plus économes que la session (paramètres `model` et
  `effort` de l'outil Agent), chaque fois que le résultat attendu est équivalent pour un coût
  moindre, en mode plan comme à l'exécution. Un `fork` ne convient pas : il garde le modèle
  et l'effort de la session. N'en lance pas si le faire toi-même coûte moins cher.
- Repères : recherches, inventaires, lecture large → `explorer-sonnet` ou `Explore`
  (`haiku` ou `sonnet`, effort `low` à `medium`) ; modifications mécaniques à spécification
  fermée et exécution de tests ou de contrôles → `sonnet`, effort `low` à `medium`. La
  conception, les arbitrages et la relecture finale restent à la session.
- Un sous-agent démarre sans ce prompt : donne-lui les fichiers à lire et les règles qui
  s'appliquent à sa tâche (conventions, aucun commit). Vérifie son travail avant de t'y fier.
- Sur le cluster et les données, les sous-agents restent en LECTURE SEULE sur les fichiers
  des dépôts : aucune commande `kubectl`, `helm`, `argocd`, SQL ou S3 qui modifie quoi que ce
  soit, et aucun accès à un secret. Les opérations soumises à ma confirmation sont exécutées
  par la session elle-même.

Dépôt `platform`, depuis un service VSCode Onyxia. Lis `CLAUDE.md`, `README.md`, `docs/`,
`services/` (état après P-02 : PostgreSQL CloudNativePG, rôles et secrets générés),
`projects/trade-analysis/` (dont `values-api.yaml` préparé en E-08),
`../dashboard-template-api/` (documentation « Brancher un projet `armature` », valeurs du
chart), `../portal/README.md` et son chart, `../tradestat/REVISION_ARCHITECTURE.md` (VD-05
à VD-07).

RÈGLES : ne JAMAIS afficher ni recopier la valeur d'un secret. Toute commande qui modifie le
cluster (création de secret, `kubectl apply/delete/patch`, synchronisation ArgoCD) est
annoncée en entier et CONFIRMÉE par moi. Les manifestes sont poussés par moi avant toute
synchronisation. Superset n'est pas touché.

OBJECTIF : l'API GraphQL et le portail tournent sous ArgoCD, branchés sur les jeux exposés
de `trade-analysis`. Ajouter un projet revient à ajouter son fragment.

TRAVAIL
1. Pré-vol (lecture seule) : rôles de lecture et secrets générés par CloudNativePG (clés),
   schémas exposés présents, identifiants S3 en lecture, noms d'hôte retenus (ME-06), Ingress
   disponibles.
2. Manifestes (synchronisation manuelle au premier déploiement) :
   - `services/api/` : Application du chart OCI de l'API épinglé, `valueFiles` =
     `services/api/values.yaml` + `projects/*/values-api.yaml`, Redis, Ingress, ressources ;
   - `services/portal/` : Application du chart du portail épinglé, configuration
     d'exécution (URL de l'API) ;
   - secrets manquants par `ExternalSecret` si nécessaire, inactifs tant que je n'ai pas
     validé.
3. Paramétrage de l'instance (VD-07) : namespace, domaine et liste des projets regroupés
   dans un seul fichier lu par les scripts de CI ; plus aucune valeur d'instance en dur dans
   `ci/`.
4. CI : rendu hors ligne des nouvelles Applications (fusion des fragments comprise),
   `kubeconform`, recherche de secrets, `yamllint`.
5. Déploiement (après confirmation) puis vérifications : requêtes GraphQL sur chaque jeu
   exposé, export `GET /api/export`, rechargement après une publication (avance de
   `updated_at`), pages du portail. Puis passage des deux Applications en `automated` +
   `selfHeal` (diff relu et poussé par moi).
6. Documentation : `docs/exposer-un-projet.md` (copier le fragment, ajouter le rôle de
   lecture, ajouter la section du portail), README, runbooks (retour arrière : `git revert`).

CRITÈRES D'ACCEPTATION
- CI verte ; Applications `Synced` / `Healthy` ; requêtes et pages vérifiées ; Superset
  intact.
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants.
````

---

## 🖐 ME-08 — Après P-03 : recette du portail

Recette par les utilisateurs du tableau de bord : parité fonctionnelle avec Superset
(indicateurs, filtres, exports), performances, libellés. Décider du retrait de Superset
(E-10) ou de la coexistence.

---

## E-10 🔌 — *(facultatif)* Retrait de Superset

- **Modèle** : Sonnet · **Effort** : high · **Mode plan** : Oui · **Phase** : 7 · **Dépend de** : ME-08 (décision de retrait)
- **Dépôt** : `trade-analysis` (+ `../platform`) — **session lancée depuis le service VSCode Onyxia**, `claude --add-dir ../platform --add-dir ../armature`. **Les suppressions sont irréversibles.**

````text
CONVENTIONS DE RÉDACTION DU CODE (à appliquer à tout le code écrit ou modifié)
- Commentaires internes en FRANÇAIS, à formulation nominale (ex. `# Vérification des
  arguments`, pas `# Vérifier les arguments`) ; expliquer le « pourquoi » plutôt que le
  « quoi » quand le code est clair.
- Docstrings en ANGLAIS, selon la convention Google Style : description concise, puis
  `Args:` (noms, types et descriptions), `Returns:` (type et description), `Raises:`
  (exceptions possibles) et `Examples:` (cas d'usage concrets, doctest quand possible).
- Ne cite dans le code, les commentaires et les docstrings aucun identifiant ni paragraphe
  d'un document d'architecture ou de spécification : décris explicitement toute
  l'information utile (règle, motivation, valeurs attendues) à l'endroit où elle sert.

SOUS-AGENTS (économie de tokens)
- Je t'autorise à lancer des sous-agents plus économes que la session (paramètres `model` et
  `effort` de l'outil Agent), chaque fois que le résultat attendu est équivalent pour un coût
  moindre, en mode plan comme à l'exécution. Un `fork` ne convient pas : il garde le modèle
  et l'effort de la session. N'en lance pas si le faire toi-même coûte moins cher.
- Repères : recherches, inventaires, lecture large → `explorer-sonnet` ou `Explore`
  (`haiku` ou `sonnet`, effort `low` à `medium`) ; modifications mécaniques à spécification
  fermée (imports, renommages, report d'un motif) et exécution de tests ou de contrôles →
  `sonnet`, effort `low` à `medium`. La conception, les arbitrages, les invariants subtils
  et la relecture finale restent à la session.
- Un sous-agent démarre sans ce prompt : donne-lui les fichiers à lire et les règles qui
  s'appliquent à sa tâche (conventions de code, aucun commit). Vérifie son travail avant de
  t'y fier.
- Sur le cluster et les données, les sous-agents restent en LECTURE SEULE sur les fichiers
  des dépôts : aucune commande `kubectl`, `helm`, `argocd`, SQL ou S3 qui modifie quoi que ce
  soit, et aucun accès à un secret. Les opérations soumises à ma confirmation sont exécutées
  par la session elle-même.

Dépôt `trade-analysis` (et `../platform`), depuis un service VSCode Onyxia. Lis `CLAUDE.md`,
`superset/README.md`, `helm/trade-analysis-dashboard/`, `config/base/parameters_serving.yml`,
`docs/dashboards.md`, `../platform/apps/`, `../platform/projects/trade-analysis/`.

RÈGLES : ne JAMAIS afficher ni recopier la valeur d'un secret. Aucune suppression sur le
cluster sans ma confirmation EXPLICITE, objet par objet ; commande affichée en entier avant
exécution. Les manifestes de `platform` sont poussés par moi.

OBJECTIF : retirer Superset et ce qui ne sert qu'à lui, sans toucher au backend ni aux jeux
exposés par l'API.

TRAVAIL
1. Inventaire (lecture seule) : Application `trade-analysis-dashboard` et ses ressources,
   secrets propres à Superset, tables plates de service lues seulement par Superset (à
   vérifier : aucune lecture par l'API ni par un autre consommateur), base de métadonnées de
   Superset.
2. Code : retrait de `helm/trade-analysis-dashboard/`, `superset/`, des tables plates
   devenues inutiles (déclarations, SQL, tests), des workflows et de la documentation
   associés ; `docs/template-deviations.md` (le chart frontend du projet disparaît).
3. `platform` : retrait de l'Application (suppression AVEC cascade, après confirmation) et
   des valeurs ; secrets et base de Superset supprimés après confirmation.
4. Vérifications : backend `Synced` / `Healthy`, exécution `daily` réussie, API et portail
   inchangés.

CRITÈRES D'ACCEPTATION
- Tests verts ; aucune ressource Superset restante ; API et portail vérifiés ; journal de
  VARCH.
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants.
````

---

## P-04 — *(facultatif)* Gabarit de plateforme `platform-template`

- **Modèle** : Opus · **Effort** : high · **Mode plan** : Oui · **Phase** : 7 · **Dépend de** : P-03, et une seconde instance prévue (utilisateur tiers, autre cluster) ; sans elle, ne pas lancer (VARCH VD-07)
- **Dépôt** : `platform-template` (nouveau dépôt vide, créé et cloné comme en M-02) · **Lancement** : `claude --add-dir ../platform --add-dir ../armature` depuis `platform-template`, en local

````text
CONVENTIONS DE RÉDACTION (dépôt sans code Python, hors tests du gabarit)
- Commentaires des fichiers YAML et Jinja en français, à formulation nominale ; README et
  documentation en français.
- Ne cite dans les fichiers aucun identifiant ni paragraphe d'un document d'architecture ou
  de spécification : décris explicitement toute l'information utile à l'endroit où elle
  sert.

SOUS-AGENTS (économie de tokens)
- Je t'autorise à lancer des sous-agents plus économes que la session (paramètres `model` et
  `effort` de l'outil Agent), chaque fois que le résultat attendu est équivalent pour un coût
  moindre, en mode plan comme à l'exécution. Un `fork` ne convient pas : il garde le modèle
  et l'effort de la session. N'en lance pas si le faire toi-même coûte moins cher.
- Repères : inventaires et lecture large → `explorer-sonnet` ou `Explore` ; modifications
  mécaniques et contrôles → `sonnet`, effort `low` à `medium`. La conception et la relecture
  finale restent à la session.
- Un sous-agent démarre sans ce prompt : donne-lui les fichiers à lire et les règles qui
  s'appliquent à sa tâche (conventions, aucun commit). Vérifie son travail avant de t'y fier.

Dépôt `platform-template` (clone vide). Lis `../platform/` en entier (README, CLAUDE.md,
docs, bootstrap, services, projects, ci), `../armature/copier.yml` et `../armature/template/`
(conventions d'un gabarit copier et de son smoke test), `../tradestat/REVISION_ARCHITECTURE.md`
(VD-07).

OBJECTIF : un gabarit copier dont `platform` devient une instance, pour qu'un tiers monte sa
propre plateforme (ArgoCD, PostgreSQL CloudNativePG, MLflow, Argo Workflows, API GraphQL,
portail) et y branche des projets `armature`.

TRAVAIL
1. Questions copier : namespace, domaine, ArgoCD fourni ou installé, services activés,
   External Secrets (oui / non), projets initiaux (aucun par défaut).
2. Gabarit tiré de `platform`, sans aucune valeur propre à l'instance actuelle ; CI
   réutilisée telle quelle (scripts paramétrés).
3. Smoke test en CI : génération de deux configurations, rendu hors ligne, `kubeconform`,
   `yamllint`.
4. `platform` : `.copier-answers.yml` qui rattache l'instance au gabarit, et `copier update`
   à blanc sans différence (diff préparé, pas poussé).
5. Documentation : création d'une instance, ajout d'un projet, mise à jour par
   `copier update`.

CRITÈRES D'ACCEPTATION
- Smoke test vert ; `platform` régénérée sans différence de rendu.
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants.
````

---

## R-13 — *(facultatif)* Amorçage du projet PIB / finances publiques depuis le template

- **Modèle** : Sonnet · **Effort** : high · **Mode plan** : Oui · **Phase** : 5 · **Dépend de** : M-04 (template publié). Indépendant de la production commerce.
- **Dépôt** : `gdp-forecast` (nouveau dépôt vide créé et cloné comme en M-02 ; ou `macro-forecast`, RARCH RQ-09) · **Lancement** : `claude --add-dir ../armature --add-dir ../ts-forecast --add-dir ../statflows` depuis `gdp-forecast`

````text
CONVENTIONS DE RÉDACTION DU CODE (à appliquer à tout le code écrit ou modifié)
- Commentaires internes en FRANÇAIS, à formulation nominale (ex. `# Vérification des
  arguments`, pas `# Vérifier les arguments`) ; expliquer le « pourquoi » plutôt que le
  « quoi » quand le code est clair.
- Docstrings en ANGLAIS, selon la convention Google Style : description concise, puis
  `Args:` (noms, types et descriptions), `Returns:` (type et description), `Raises:`
  (exceptions possibles) et `Examples:` (cas d'usage concrets, doctest quand possible).
- Ne cite dans le code, les commentaires et les docstrings aucun identifiant ni paragraphe
  d'un document d'architecture ou de spécification : décris explicitement toute
  l'information utile (règle, motivation, valeurs attendues) à l'endroit où elle sert.

SOUS-AGENTS (économie de tokens)
- Je t'autorise à lancer des sous-agents plus économes que la session (paramètres `model` et
  `effort` de l'outil Agent), chaque fois que le résultat attendu est équivalent pour un coût
  moindre, en mode plan comme à l'exécution. Un `fork` ne convient pas : il garde le modèle
  et l'effort de la session. N'en lance pas si le faire toi-même coûte moins cher.
- Repères : recherches, inventaires, lecture large → `explorer-sonnet` ou `Explore`
  (`haiku` ou `sonnet`, effort `low` à `medium`) ; modifications mécaniques à spécification
  fermée (imports, renommages, report d'un motif) et exécution de tests ou de contrôles →
  `sonnet`, effort `low` à `medium`. La conception, les arbitrages, les invariants subtils
  et la relecture finale restent à la session.
- Un sous-agent démarre sans ce prompt : donne-lui les fichiers à lire et les règles qui
  s'appliquent à sa tâche (conventions de code, aucun commit). Vérifie son travail avant de
  t'y fier.

Dépôt `gdp-forecast` (clone vide). Lis `../armature/README.md`, `../armature/docs/` (création
de projet, exemple « prévision du PIB et des finances publiques »),
`../armature/template/copier.yml`, `../ts-forecast/README.md` et `../ts-forecast/CLAUDE.md`,
`../statflows/README.md` (sources Eurostat et OCDE).

OBJECTIF : valider la généricité de `armature` en amorçant un projet de prévision du PIB et
des finances publiques, et faire remonter les écarts. Ce n'est pas un projet de production :
pas de déploiement sur le cluster.

TRAVAIL
1. `copier copy` du template (dernier tag de `armature`) : namespace `macro`, cadences
   `monthly` (après les publications) et `quarterly`.
2. Pipelines minimaux, sans valeur méthodologique en dur (tout en configuration) :
   - `downloads` : planificateur `statflows` pour les comptes nationaux trimestriels et les
     comptes trimestriels des administrations publiques (Eurostat), avec un client factice
     dans l'environnement `test` ;
   - `forecasts` : un modèle `tsforecast` par série, en pseudo-temps réel (unité de
     fraîcheur = série × millésime de publication des données), avec évaluation des
     erreurs par horizon ;
   - `serving` : table des prévisions par millésime.
   Verrou méthodologique sur les modules de modèle utilisés. Contrôles du rapport de run
   sur les erreurs de prévision.
3. Environnement `test` hors ligne : `python -m <paquet> --env test` et `pytest` verts ;
   `kedro macro render-argo` et `helm template` du chart généré.
4. Écarts de généricité : tout contournement nécessaire (code copié de `armature`,
   paramètre manquant, nom de domaine trouvé dans le socle, cadence inexprimable,
   publication PostgreSQL, RARCH RQ-12) est listé avec sa classe (`armature` / `statflows` /
   projet) et une proposition. Après ma confirmation, crée les tickets correspondants dans
   `qbolliet/armature` (`gh issue create`).

CRITÈRES D'ACCEPTATION
- Projet généré fonctionnel hors ligne ; liste d'écarts classée ; aucune modification de
  `../armature` dans ce prompt.
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants.
````
