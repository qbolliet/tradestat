# Révision après relecture — anomalies, frontières des briques et exposition des résultats

> **Statut** : référence de conception, rédigée le 2026-12-09, après P-01 de
> `REFACTORING_PROMPTS.md` et **avant M-06b** (amorçage de `platform` sur Onyxia).
>
> **Compagnon** : `REVISION_PROMPTS.md` (prompts V-01 à V-06, à exécuter avant M-06b, dont
> la restructuration des dépendances). Les prompts à exécuter **après** M-06b (E-04 à E-10,
> P-03, P-04) sont insérés directement dans `REFACTORING_PROMPTS.md`. Ce document (ci-après « VARCH ») complète
> `REFACTORING_ARCHITECTURE.md` (« RARCH »), qui reste la référence du découpage.
>
> Identifiants : `VC-xx` constats, `VD-xx` décisions, `VQ-xx` questions ouvertes (avec
> l'hypothèse retenue par défaut).

### Journal des révisions

| Date | Changement | Sections touchées |
|---|---|---|
| 2026-12-09 | Version initiale | — |
| 2026-12-09 | **E-04 précisé** : ajout de `tradestat.trade.aggregation.diagnostics` aux sources de `synthesis` dans le verrou méthodologique, et empreinte de `smaa_top_share` pour la méthode SMAA. Le `--bump` / `--accept` est aligné sur la note d'adoption | VD-08 ; `REFACTORING_PROMPTS.md` (E-04) |
| 2026-12-09 | **Correction du SMAA écrite (V-02)** : profondeur relative au groupe, plafond facultatif, garde « score constant », cône sans état ajusté, statistique `smaa_confidence_share`. Note d'adoption pour E-04 | VD-08 |
| 2026-12-09 | **Restructuration des dépendances avancée avant M-06b**, pour ne faire qu'une recette demo sur le cluster (elle est lente). Les anciens E-01, E-02 et E-03 deviennent V-04, V-05 et V-06 de `REVISION_PROMPTS.md`. L'ancien V-04 (Python, garde des charts dans `armature`) est fusionné dans V-05, et l'ancien V-05 (hygiène de `trade-analysis`) dans V-06. Une seule release par dépôt : `dt-ducklake-manager` v0.7.1, `statflows` v0.5.0, `tradestat` v0.3.0, `armature` v0.3.0. Le SMAA corrigé (E-04) reste après la bascule : il recalcule la synthèse par construction. La phase 6 de `REFACTORING_PROMPTS.md` se réduit à E-04 | VC-01, VC-06, VC-12, VC-14, VD-10, VD-12, §4, VQ-01, VQ-05 |
| 2026-12-11 | **Pas d'alias dans `statflows`** : `statflows.storage.ducklake` est supprimé dans v0.5.0. La production garde `statflows` v0.4.1 (compatible avec `dt-ducklake-manager` v0.7.1) tant qu'elle exécute `tradestat` v0.2.0, et adopte v0.5.0 avec `tradestat` v0.3.0 en E-04. E-05 ne retire plus d'alias | VD-01, VD-02, VD-12, VQ-02 ; `REVISION_PROMPTS.md` (V-04 à V-06) ; `REFACTORING_PROMPTS.md` (M-06b, E-04, E-05, ME-05) |
| 2026-12-11 | **VQ-05 examiné en V-04** : `tradestat.storage` n'utilise plus de `statflows` que `S3Connection` ; `statflows[s3]` conservé, option de composition directe sur `boto3` consignée | VQ-05 |

## Sommaire

1. [Constats de la relecture](#1-constats-de-la-relecture)
2. [Cible : une brique par responsabilité](#2-cible--une-brique-par-responsabilité)
3. [Décisions](#3-décisions)
4. [Ordonnancement](#4-ordonnancement)
5. [Questions ouvertes](#5-questions-ouvertes)

---

## 1. Constats de la relecture

État vérifié le 2026-12-09 dans les six dépôts locaux (`tradestat`, `trade-analysis`,
`armature`, `platform`, `statflows`, `dashboard-template-database`).

| # | Point relevé | État constaté | Suite |
|---|---|---|---|
| VC-01 | Python 3.14 autorisé alors que les références d'API sont calculées en 3.13 | **Confirmé** : `requires-python = ">=3.13,<3.15"` dans `tradestat`, `armature`, `trade-analysis` et le template (`pyproject.toml.jinja`). CI, image et `.python-version` en 3.13 | VD-09 ; V-01, V-05, V-06 |
| VC-02 | `SynthesisConfig()` par défaut inutilisable | **Confirmé** (reproduit) : `run_synthesis(df, SynthesisConfig())` lève `ValueError: Method 'kantorovich' asks for the metric(s) ['WORLD_HHI'], absent from the configured metrics ['HHI', 'CDI2', 'CDI3']`. La production n'est pas touchée : elle fournit ses propres `metric_columns`, qui contiennent `WORLD_HHI` | V-01 |
| VC-03 | SMAA ne classe rien sur les petits groupes | **Confirmé** (reproduit) : `SmaaScorer(k=50)` sur 40 lignes ne renvoie que des 1. La production y est exposée : `min_group_size: 30` et `smaa_k: 50` dans `parameters_synthesis.yml`, donc tout groupe de 30 à 50 unités reçoit un score SMAA constant. Cela touche aussi les consensus et la statistique de cohérence `smaa_confidence_top50_share` | VD-08 ; V-02 puis E-04 |
| VC-04 | Exemples de `tradestat/storage/` en échec | **Confirmé** : 9 doctests sur 10 échouent (`pytest --doctest-modules tradestat/storage`). Les doctests ne sont exécutés ni par `pytest` (`testpaths = ["tests"]`) ni par la CI. L'exemple de `save_local` écrit `output.parquet` dans le dossier courant | V-01 |
| VC-05 | `mkdocs build` de `trade-analysis` en échec (inclusion de `PIPELINE_ARCHITECTURE.md`) | **Résolu par R-11** : plus aucune inclusion ; `mkdocs build --strict` passe (68 s, avertissements kedro-viz seulement). En revanche, **R-12, K-17b, P-02 et K-18 citent encore** `PIPELINE_ARCHITECTURE.md` (« ARCH ») et `PIPELINE_PROMPTS.md`, qui n'existent pas | citations remplacées dans `REFACTORING_PROMPTS.md` le 2026-12-09 |
| VC-06 | Trois avertissements ruff dans `trade-analysis` | **Confirmé** : F821 `tests/test_baci_steps.py:288` (nom `df` non défini dans une lambda : à examiner, le test peut ne pas mesurer ce qu'il annonce), F841 `trade_analysis/steps/coherence.py:710`, E731 `tests/test_superset_bundle.py:299`. Aucun n'est fonctionnel : le gel n'interdit pas de les corriger. `tradestat` n'a **aucune** configuration ruff : avec les règles d'`armature` (`E4,E7,E9,F`), 27 avertissements (16 F401, 10 E402, 1 F541) | V-01, V-06 |
| VC-07 | Secret `comtrade-api-credentials` sans préfixe `trade-` | **Consigné, sans suite** : c'est le nom que lit la production (contrat), documenté comme exception dans `platform/bootstrap/secrets.md` et `docs/template-deviations.md` | — |
| VC-08 | `CADENCES` du template non adopté | **Consigné** dans `docs/template-deviations.md`. Adoption possible une fois les références du découpage retirées (K-18) | E-05 |
| VC-09 | Les deux Applications utilisent `releaseName: trade` | **Résolu** : backend `trade` (nom de l'actuelle release, adoptée sans renommage), frontend `trade-dashboard` | — |
| VC-10 | Archives Helm téléchargées par `refactoring/update_golden.py --helm-deps`, tests ignorés sans elles | **Exact** : dette temporaire qui disparaît avec les références du découpage (K-18) | K-18 amendé |
| VC-11 | Occurrences restantes de `kedro_pipeline`, `from scripts`, `synthetic` | **Justifiées** (liste de la relecture). K-18 refait la recherche | K-18 |
| VC-12 | Aucun contrôle entre étiquette `charts-v*` et version des `Chart.yaml` | **Confirmé** : `helm.yml` publie sur toute étiquette `charts-v*` sans comparer. Les deux charts sont en `0.1.0` | VD-10 ; V-05, V-06 |
| VC-13 | Versions des charts hors release-please | **Confirmé** : `armature` monte déjà la version de sa bibliothèque Helm par release-please (`extra-files`) ; `trade-analysis` non. Le label `helm.sh/chart: trade-analysis-pipeline-0.1.0` figure dans les références `k8s-*` | VD-10 ; E-05 |
| VC-14 | Copies obsolètes des documents de refonte | **Nouveau** : `trade-analysis/REFACTORING_ARCHITECTURE.md` et `REFACTORING_PROMPTS.md`, importés par l'historique en R-10, sont suivis. La copie de RARCH n'a pas la ligne de journal de R-10. Les copies de référence sont celles de `tradestat` | V-06 |
| VC-15 | `refactoring/` et `tests/golden/` dans `tradestat` | `refactoring/` est **supprimé par K-18** (étape 3). `tests/golden/api-tradestat.json` n'est **pas** une référence du découpage : c'est le contrôle d'API publique de `CLAUDE.md` et de la CI. **Il est conservé**. Côté projet, `tests/golden/split/` et `refactoring/` (6 fichiers) sont retirés par K-18 | K-18 amendé |
| VC-16 | Site de documentation de `tradestat` | Pages désactivées en M-05 / M-06 ; aucun `mkdocs.yml`. `docs/methodologie.md` (665 lignes) est complet mais pas publié | VD-11 ; V-03 |
| VC-17 | Commit R-10 de `tradestat` non poussé | `refacto/tradestat-only` a un commit d'avance sur `origin` (`0668bae`) ; `main` porte la release v0.2.0 | MV-00 |

### Couplages constatés entre briques

- `armature` importe de `statflows` :
  - le **stockage JSON local / S3** (`statflows.storage.json.Loader` / `Saver`,
    `statflows.core.registry.sanitize_shard`), pour les registres de fraîcheur ;
  - les **utilitaires de tables DuckLake** (`statflows.storage.ducklake.tables` :
    `write_dataframe`, `fact_table_exists`, `current_snapshot`, `changes_since`) ;
  - l'**orchestrateur de téléchargement** (`ClientFactory`, `download_updates`,
    `QueryReport`), pour l'étape générique `armature.steps.downloads` et un dataset Kedro.
- `statflows`, `dt-ducklake-manager` et `psycopg2` sont des dépendances **obligatoires**
  d'`armature`. DuckLake irrigue `kedro/datasets.py`, `kedro/config_check.py`,
  `kedro/nodes.py`, `kedro/invalidation.py`, `serving/`, `steps/{downloads,serving,maintenance}.py`
  et le pré-vol du chart. Le cœur de la fraîcheur (`freshness/fingerprint.py`,
  `decision.py`, `force.py`) n'en dépend pas.
- `tradestat` importe aussi `statflows.storage.ducklake.tables` (`vulnerabilities/runner.py`)
  et `statflows.storage.S3Connection` (`storage/s3/`).
- Les **tables de service** publiées par `armature.steps.serving` sont des tables plates,
  faites pour Superset (`CREATE OR REPLACE TABLE … AS SELECT`). Elles ne suivent **pas** le
  contrat de `dt-ducklake-manager` (`fact_table` + `metadata` + `dataset_metadata`, version
  de schéma). Or l'API GraphQL (`dashboard-template-api`) exige ce contrat : elle refuse un
  schéma sans `dataset_metadata` ou d'une version non prise en charge
  (`SUPPORTED_SCHEMA_VERSIONS`). **Aujourd'hui, aucune sortie de `trade-analysis` n'est
  donc lisible par l'API.**
- Le chart de l'API déclare déjà ses catalogues dans une **table** `catalogs.<nom>` (fusion
  naturelle de plusieurs fichiers de valeurs). Mais les identifiants PostgreSQL passent par
  un **unique** secret aux clés `<NOM>_PG_USER` / `<NOM>_PG_PASSWORD`, qui ne correspond pas
  aux secrets que génère CloudNativePG (un secret par rôle, clés `username` / `password`).
- Le frontend (`dashboard-template-frontend`) est un export statique Next.js : manifeste
  `config/site.config.json` et contenus inlinés **à la construction**. Il est publié sur
  GitHub Pages, sans image ni chart.

---

## 2. Cible : une brique par responsabilité

```mermaid
flowchart TB
  subgraph Méthodologies["Méthodologies (bibliothèques pures)"]
    tradestat
    tsforecast["ts-forecast"]
  end
  subgraph Données["Contrat de données"]
    dtdm["dt-ducklake-manager<br/>contrat de schéma + utilitaires de tables DuckLake"]
  end
  acq["statflows<br/>acquisition (clients SDMX, orchestrateur)"]
  subgraph Socle["armature (socle backend)"]
    core["cœur : fraîcheur, Kedro, suivi, Argo, Helm, docs"]
    xduck["extra ducklake : tables, curseurs, service, maintenance"]
    xdl["extra downloads : étape de téléchargement"]
  end
  subgraph Projets["Projets (générés par le template)"]
    ta["trade-analysis"]
    gdp["gdp-forecast"]
  end
  subgraph Exposition
    api["dashboard-template-api<br/>(image générique, configurée)"]
    portal["portail<br/>(instance du template frontend)"]
  end
  platform["platform (GitOps : services, projets, exposition)"]

  acq --> dtdm
  xduck --> dtdm
  xdl --> acq
  core --- xduck
  core --- xdl
  ta --> Socle
  ta --> tradestat
  gdp --> Socle
  gdp --> tsforecast
  api -->|lit le contrat| dtdm
  portal --> api
  platform -.déploie.-> ta
  platform -.déploie.-> gdp
  platform -.déploie.-> api
  platform -.déploie.-> portal
```

| Brique | Responsabilité | Ne doit pas contenir |
|---|---|---|
| `tradestat`, `ts-forecast`… | méthodologie, testable hors ligne | orchestration, déploiement, choix de base |
| `statflows` | acquisition : clients SDMX, limitation de débit, orchestrateur de téléchargement incrémental, registre des téléchargements | utilitaires DuckLake génériques |
| `dt-ducklake-manager` | **contrat de données** (schéma `fact_table` / `metadata` / `dataset_metadata`, version) et utilitaires de tables DuckLake (écriture idempotente, existence, snapshot courant, flux de changements) | notion SDMX ou statistique |
| `armature` | socle de production d'un pipeline Kedro : fraîcheur, suivi, rendu Argo, chart backend, site. DuckLake et téléchargement en **extras** | domaine métier, frontend |
| projets | configuration, étapes et déclarations du domaine ; fragment `deploy/platform/` | code générique |
| `dashboard-template-api` | lecture seule de tout catalogue au contrat ; image unique, configurée par valeurs | connaissance d'un projet |
| portail | présentation multi-projets | logique de calcul |
| `platform` | ce qui tourne sur le cluster : services partagés, Applications des projets, exposition | code |

---

## 3. Décisions

### VD-01 — Les utilitaires de tables DuckLake vont dans `dt-ducklake-manager`

**Constat.** `statflows.storage.ducklake.tables` (667 lignes) ne contient rien de propre à
l'acquisition : création puis mise à jour idempotente de la table de faits, existence,
snapshot courant, lecture du flux de changements. Trois consommateurs (`statflows`,
`armature`, `tradestat`) l'importent. C'est la cause principale de la dépendance
d'`armature` à `statflows`.

**Décision.** Ces fonctions (`write_dataframe`, `write_dataframe_with_report`,
`WriteResult`, `fact_table_exists`, `current_snapshot`, `changes_since`, `TableChanges`,
`FACT_TABLE`) passent dans `dt-ducklake-manager`. Les valeurs propres au SDMX (colonne
temporelle `TIME_PERIOD`) y deviennent des **arguments**. `statflows` les importe de
`dt-ducklake-manager` et **supprime son sous-paquet `statflows.storage.ducklake`, sans
alias** (décision du 2026-12-11 : la bibliothèque n'a pas d'utilisateur hors de ces dépôts).

**Conséquence pour la production.** `tradestat` v0.2.0 importe
`statflows.storage.ducklake.tables` au chargement de `trade/vulnerabilities/runner.py` : il
ne fonctionne pas avec `statflows` v0.5.0. Tant qu'elle exécute `tradestat` v0.2.0,
`trade-analysis` reste donc sur `statflows` v0.4.1, qui fonctionne avec
`dt-ducklake-manager` v0.7.1 (suite `-m "not slow"` verte, références du découpage
comprises, vérifiée en V-04 avec v0.7.0, dont v0.7.1 ne change aucun code exécuté). `statflows` v0.5.0 est adopté avec `tradestat` v0.3.0, en
E-04. `armature` v0.2.0 importe aussi ce module : il n'est compatible qu'avec `statflows`
v0.4.1, et `armature` v0.3.0 (V-05) importe ses utilitaires de `dt-ducklake-manager`.

**Pourquoi pas tout `statflows.storage`.** Le stockage JSON local / S3 (`Loader`, `Saver`,
`S3Connection`) ne relève pas de DuckLake. Le déplacer dans `dt-ducklake-manager` ferait de
cette bibliothèque un fourre-tout (voir VD-02).

### VD-02 — `armature` : cœur sans base imposée, DuckLake et téléchargement en extras

**Avis sur la proposition.** Elle est **souhaitable**, avec une nuance. `armature` doit
pouvoir porter un pipeline sans DuckLake (règles métier sur fichiers, prévision écrite dans
PostgreSQL ou en Parquet). Mais il ne faut **pas** construire maintenant une abstraction
générale de base de données. Le protocole de curseurs incrémentaux repose sur les
snapshots et le flux de changements de DuckLake, sans équivalent direct ailleurs. Une
abstraction écrite sans second cas réel serait fausse. Le second moteur viendra avec le
premier projet qui en a besoin. Le cœur doit seulement fonctionner sans DuckLake, la
fraîcheur retombant alors sur les seules empreintes.

**Décision.**
- **Cœur** (dépendances obligatoires) : `kedro`, `argo-kedro`, `click`, `pyyaml`, `pandas`,
  `narwhals`, `joblib`, `threadpoolctl`, `boto3`. Modules : `freshness/`, `tracking/`,
  `kedro/` (hors datasets DuckLake), `deploy/`, `docs_site/`, `steps/result.py`,
  `methodology.py`, `parallel.py`.
- **Extra `ducklake`** : `dt-ducklake-manager`, `duckdb`, `psycopg2`, `pytz`. Modules :
  `ducklake/`, `serving/`, `steps/serving.py`, `steps/maintenance.py`, datasets Kedro
  DuckLake, contrôles de configuration DuckLake.
- **Extra `downloads`** : `statflows` (sans son extra `ducklake`), borne inférieure
  0.4.1 pour que `trade-analysis` garde v0.4.1 jusqu'à E-04 (voir VD-01). Modules :
  `steps/downloads.py`, dataset Kedro des clients. Il requiert aussi `ducklake` tant que
  l'orchestrateur écrit dans DuckLake.
- **Registres de fraîcheur** : petit stockage JSON local / S3 propre à `armature` (le
  registre est un concept du socle ; `boto3` est déjà une dépendance), **au format et aux
  chemins identiques** à ceux d'aujourd'hui : aucun registre de production n'est réécrit.
  `sanitize_shard` est repris à l'identique, et un test de compatibilité le compare à
  `statflows`.
- Imports paresseux et `ImportError` explicite, qui nomme l'extra à installer (règle déjà
  appliquée par `tradestat`). Contrat `import-linter` : le cœur n'importe ni
  `armature.ducklake`, ni `armature.serving`, ni `statflows`, ni `dt_ducklake_manager`. Job
  de CI « cœur sans extra ».
- Template : question copier `storage` (`ducklake` | `none`) et `downloads` (oui / non).

Résultat : `statflows` n'est plus une dépendance du socle, mais de l'extra `downloads`.

### VD-03 — Le contrat de données est celui de `dt-ducklake-manager`

**Décision.** Le contrat entre production et exposition est le schéma de
`dt-ducklake-manager` (`fact_table`, `metadata` par colonne : libellé, type, clé, hiérarchie,
lien code → libellé, unité, format, famille, description ; `dataset_metadata` : titre,
description, source, date de mise à jour, version de schéma). `dt-ducklake-manager` en est
le propriétaire. `armature` l'écrit, l'API le lit, et le frontend s'appuie sur ses
métadonnées.

### VD-04 — Publication de service « au contrat » dans `armature`

**Décision.** `armature.steps.serving` gagne un second mode de publication, le jeu de
données au contrat. Chaque table exposée devient un schéma `fact_table` + `metadata` +
`dataset_metadata`, écrit par `dt-ducklake-manager`. Les métadonnées des colonnes sont
**déclarées par le projet** dans ses paramètres de service et vérifiées par
`config-check`. `dataset_metadata.updated_at` avance à chaque publication : l'API recharge
alors d'elle-même. Les tables plates de Superset restent publiées tant que Superset
existe. Les deux modes coexistent et lisent les mêmes sources.

Effet : tout projet `armature` devient lisible par l'API **sans code d'intégration**.

### VD-05 — Exposition sans configuration en double : un fragment par projet

**Constat.** Il faut aujourd'hui renseigner à la main, pour chaque brique, le nom du
catalogue, la base PostgreSQL, le chemin des données, les schémas et les identifiants.
Pourtant, le projet connaît déjà tout cela (paramètres de service, valeurs de plateforme).

**Décision (« convention plutôt que configuration »).**
1. **Noms dérivés** : le catalogue exposé porte le nom de la base DuckLake du projet. Les
   identifiants viennent du secret du rôle de lecture du projet, généré par CloudNativePG
   (P-02), aux clés standard `username` / `password`.
2. **Chart de l'API** : chaque catalogue peut référencer son propre secret
   (`catalogs.<nom>.postgres.existingSecret`, clés configurables, `username` / `password`
   par défaut), au lieu d'un secret unique aux clés préfixées.
3. **Fragment du projet** : le template (et `trade-analysis`) produit
   `deploy/platform/values-api.yaml`. Il contient seulement les entrées `catalogs.<nom>` du
   projet, **dérivées de sa configuration** par une commande d'`armature`
   (`armature platform fragment`, ou ajout à `armature chart sync`), et vérifié en CI.
4. **Agrégation dans `platform`** : l'Application de l'API liste les fichiers
   `projects/*/values-api.yaml`. Helm fusionne les tables. Ajouter un projet revient à
   recopier son fragment et à ajouter une ligne `valueFiles`.
5. **Schémas** : liste blanche vide, donc découverte automatique des schémas conformes par
   l'API (comportement existant).

### VD-06 — Frontend : un portail, instance du template, alimenté par les métadonnées

**Constat.** Le template frontend s'instancie par « Use this template ». Son manifeste est
inliné à la construction, donc une image générique ne peut pas être configurée par
`platform` sans reconstruction.

**Décision.**
- **Court terme** : un dépôt d'instance **`portal`**, créé depuis le template. Il porte le
  manifeste du site, une section de navigation par projet et les pages de contenu. Il
  publie une image (serveur statique) et un chart, que `platform` déploie à côté de l'API.
  L'instance est justifiée ici, alors qu'elle ne l'est pas pour l'API : le contenu
  éditorial lui est propre.
- **Moyen terme (VQ-03)** : générer la navigation de chaque projet à partir des
  `dataset_metadata` exposés par l'API, au moyen d'un script de construction qui interroge
  l'API. Le manifeste ne garde alors que l'identité du site et l'ordre des sections.
- Superset reste en place jusqu'à la recette du portail, puis il est retiré (E-10,
  facultatif).

### VD-07 — `platform` : pas de dépôt gabarit tout de suite

**Avis.** Aujourd'hui, il n'y a **pas assez de matière** pour un couple gabarit /
instance. `platform` est une instance unique : quelques manifestes d'amorçage, une
`AppProject`, une application racine, trois scripts de CI, et des services encore au stade
de README. Un gabarit extrait maintenant figerait une forme qui va changer en P-02
(services déclarés) et en P-03 (exposition). La réutilisation passe déjà par les bons
endroits : le fragment `deploy/platform/` que génère le template `armature`, l'image
générique de l'API et le template frontend.

**Décision.** Rendre `platform` **paramétrable sans le dupliquer** : namespace, domaine et
liste des projets regroupés dans un seul fichier, scripts de CI sans valeur en dur. Un
gabarit `platform-template` (copier, comme `armature`) ne sera extrait (P-04, facultatif)
qu'après P-02 et P-03, **et** dès qu'une seconde instance est prévue (utilisateur tiers,
autre cluster). Ses réponses seront le namespace, le domaine, les services activés et les
projets.

### VD-08 — Correction du SMAA = changement de méthodologie, adopté après la bascule

**Décision.** La correction est écrite dans `tradestat` avant M-06b (V-02, version
mineure). La production ne l'adopte qu'**après** la bascule et sa semaine de surveillance
(E-04). Elle passe par une montée de `revision` des empreintes concernées (SMAA, consensus,
statistique de cohérence associée) et par un recalcul ciblé et chiffré à l'avance. Le gel
fonctionnel de RARCH RD-14 est ainsi respecté jusqu'à R-12.

**Orientation de la correction** (à confirmer en mode plan dans V-02) : profondeur du
facteur de confiance **relative à la taille du groupe**, avec un plafond absolu facultatif.
La configuration refuse toute combinaison qui rend le score constant (profondeur effective
≥ taille du groupe). Les autres méthodes passent au même contrôle de dégénérescence.

**Retenu (V-02).**

- **Profondeur relative au groupe.** Sur $n$ unités, la tête compte
  `k_eff = max(1, min(ceil(top_share · n), k, n − 1))` (`smaa_effective_depth`).
  - Le paramètre `top_share` est nouveau (`SmaaScorer`, et `smaa_top_share` dans
    `SynthesisConfig`, défaut 0,1).
  - `k` / `smaa_k` est conservé avec le sens de **plafond** (défaut 50, `None` = sans
    plafond). Aucun paramètre n'est retiré.
  - La borne $n-1$ laisse au moins une unité hors de tête à chaque tirage : les facteurs ont
    pour somme `k_eff` < n et ne peuvent plus tous valoir 1.
  - Le facteur est calculé sur des comptes entiers. Avant, la somme de fractions flottantes
    scindait le score « constant » en `0.9999999999999999` et `1.0` ; les rangs SMAA d'un
    groupe de 30 à 50 unités étaient donc du **bruit**, pas des ex æquo.
- **Diagnostic** (données fictives, $d = 6$, 2 000 tirages) :

  | Profondeur | n | Valeurs distinctes | Part = 1 | Part ≥ 0,5 |
  |---|---|---|---|---|
  | k = 50 (actuel) | 30, 49, 50 | 1 | 0,80 à 1,00 | 1,00 |
  | k = 50 (actuel) | 51 / 55 / 100 / 500 | 12 / 20 / 79 / 183 | 0,76 / 0,58 / 0,10 / 0 | 0,98 / 0,93 / 0,50 / 0,07 |
  | ⌈0,1·n⌉ | 30 / 100 / 500 | 14 / 36 / 168 | 0 | 0,07 / 0,09 / 0,09 |
  | ⌈0,2·n⌉ | 30 / 100 / 500 | 21 / 57 / 253 | ≤ 0,03 | 0,20 / 0,22 / 0,18 |

  - Sur 40 lignes avec `SynthesisConfig()` (niveau `by_product`, avec et sans SMAA), le SMAA
    actuel change 15 rangs Borda et 9 rangs Copeland.
  - Il abaisse `kendall_w` des méthodes de 0,90 à 0,78.
  - Il donne `smaa_confidence_top50_share = 1`.
- **Même classe de défaut, corrigée.**
  - Toute méthode dont les scores sont tous égaux sur un groupe est sautée
    (`skipped_constant_score`) et sort du consensus de ce groupe. C'est le cas de Pareto
    sans dominance, de BoD à 1 partout, ou de métriques constantes.
  - `cone_quantile` est déclaré sans état ajusté : son intervalle bootstrap avait toujours
    une largeur nulle.
  - La configuration refuse :
    - un bootstrap sur une méthode sans état et `bootstrap_n < 2` ;
    - `bootstrap_ci` hors de ]0, 1[ ;
    - `min_group_size < 2` déclaré par une méthode ;
    - une profondeur SMAA hors domaine ;
    - `smaa_n_draws < 1` et `consensus_top_n < 1`.
- **Limites documentées, non corrigées.**
  - `consensus_top_n` supérieur à la taille du groupe n'est pas dégénéré : la résolution est
    alors exacte sur tout le groupe.
  - Kantorovich : aucun cas constant, au moins 500 lignes.
  - L'intervalle bootstrap de SMAA n'est pas dégénéré, car la normalisation est réestimée.
  - Deux lignes identiques sont départagées par leur ordre dans un tirage SMAA.
- **Statistique de cohérence.** Elle est renommée `smaa_confidence_share`, sans profondeur
  dans le nom. Lecture : elle vaut au plus `2 · k_eff / n`, soit environ `2 · top_share`.

**Note d'adoption pour la production (E-04).**

- **Verrou et empreintes** (`trade_analysis/methodology_sources.py`, `methodology.lock`,
  `steps/synthesis.py`).
  - Le nom `synthesis` couvre toutes les méthodes **et** le consensus :
    `revised("synthesis", …)` entre dans l'empreinte de chaque méthode et dans celle du
    consensus. Un `--bump synthesis` recalculerait donc **toute** la synthèse (quinze
    méthodes, Kantorovich compris), ce qui n'est pas un recalcul ciblé.
  - Recommandation : `--accept synthesis`. Le code des autres méthodes n'est pas modifié,
    hors garde et cône, voir plus bas. Le recalcul ciblé vient de l'**empreinte de paramètres**
    de la méthode `smaa`.
  - `method_fingerprint_params` doit digérer `smaa_top_share` à côté de `smaa_k`. C'est
    **indispensable** : sans cela, l'empreinte SMAA est inchangée et rien n'est replanifié.
  - Les valeurs `top_share` et `k` passées dans les `params` d'une méthode sont déjà
    digérées.
  - Le consensus suit, puisque `expand_synthesis_names` le rend périmé dès qu'une méthode
    l'est.
  - `coherence` : `--bump`. La statistique est renommée et `diagnostics.py` est modifié. Le
    coût est le même qu'un `--accept`, puisque tout contexte dont la synthèse a été
    recalculée est recalculé par la cohérence.
  - **Lacune à combler** : `tradestat.trade.aggregation.diagnostics`, qui contient
    `smaa_rank_acceptability` et `smaa_effective_depth`, figure dans les sources de
    `coherence` mais pas dans celles de `synthesis`, dont dépendent pourtant les valeurs du
    SMAA. Il faut l'ajouter. C'est fait en E-04, étape 2 (`REFACTORING_PROMPTS.md`), avec
    l'empreinte de `smaa_top_share`. Ces deux points figurent aussi dans ses critères
    d'acceptation.
  - Garde « score constant » et cône sans état : aucun effet attendu en production.
    - Plancher de 30 : aucun groupe constant n'a été observé à n = 30 sur données fictives.
    - `bootstrap_methods` de production : `critic_sum` et `auto_sum`, toutes deux à état
      ajusté.
    - À vérifier par requête SQL : aucun groupe accepté (méthode × niveau × groupe, n ≥ 2)
      à une seule valeur de score. Une méthode trouvée constante serait invalidée seule
      (`invalidate-freshness --step synthesis --metrics <méthode>`).
- **Clés de `parameters_synthesis.yml`** (valeurs à décider) :
  - `smaa_top_share`, nouvelle clé :
    - 0,1 (dix premiers pour cent) : tête de 3 à 5 unités sur les groupes de 30 à 50 ;
      part ≥ 0,5 d'environ 7 à 9 % ;
    - 0,2 : tête de 6 à 10 unités ; part ≥ 0,5 d'environ 16 à 22 %.
    - Sans clé, le défaut de `tradestat` (0,1) s'applique. Il vaut mieux l'écrire, pour que
      l'empreinte reflète un choix.
  - `smaa_k` : il devient le plafond.
    - 50 (conseillé) garde la lecture « dans les 50 premières » et la profondeur actuelle sur
      les groupes de plus de 500 unités (à 0,1) ou de plus de 250 (à 0,2), dont le niveau
      `global`.
    - `null` porterait la mémoire SMAA du niveau global à O(n² · top_share).
  - `smaa_n_draws`, `consensus_top_n`, `bootstrap_n` et `bootstrap_methods` de production
    passent la nouvelle validation sans changement.
- **Périmètre du recalcul.**
  - Méthode `smaa` et pseudo-méthodes `consensus_borda` / `consensus_copeland`, sur **tous**
    les contextes et les trois niveaux.
  - Les groupes qui gardent la même profondeur, comme les grands groupes au plafond, sont
    recalculés aussi : l'empreinte est par contexte. Leurs valeurs ne changent qu'au
    départage exact des ex æquo.
  - Puis la cohérence de ces contextes : les lignes `smaa_confidence_top50_share` doivent
    être remplacées par `smaa_confidence_share`. À vérifier : le remplacement par contexte
    de la table `synthesis_diagnostics` supprime bien l'ancien nom.
  - Aucune autre méthode, aucune étape amont (métriques, BACI), aucun bootstrap
    supplémentaire.

### VD-09 — Python 3.13 seulement, jusqu'à des références d'API indépendantes de la version

**Décision.** `requires-python = ">=3.13,<3.14"` dans `tradestat`, `armature`, le template
et `trade-analysis`, avec `uv.lock` régénéré. L'image, la CI et les références sont en 3.13.
L'ouverture à 3.14 fera l'objet d'une décision distincte, avec une matrice de CI et des
références d'API normalisées.

### VD-10 — Version des charts : garde immédiate, release-please après K-18

**Décision.**
- **Avant la bascule (V-05, V-06)** : le workflow réutilisable `reusable-helm.yml` d'`armature`
  reçoit une entrée `tag-prefix`. À la publication, chaque chart publié doit avoir la
  version de l'étiquette sans son préfixe, sinon le workflow échoue avant l'empaquetage.
  `trade-analysis` passe `charts-v`. Les deux charts sont donc versionnés ensemble, et une
  étiquette n'est jamais réutilisée (règle écrite dans le runbook de montée de version de
  `platform`).
- **Après K-18 (E-05)** : release-please monte la version des deux `Chart.yaml` du projet
  (`extra-files`, comme `armature` pour sa bibliothèque), avec publication sur l'étiquette
  de release, comme le template. Le coût relevé (label `helm.sh/chart` dans les références
  `k8s-*`) disparaît avec le retrait des références du découpage en K-18. Si une
  référence Kubernetes est gardée, sa version de chart est normalisée.

### VD-11 — Site de documentation de `tradestat`

**Décision.** `tradestat` publie de nouveau un site, distinct de l'ancien site du pipeline
(désormais celui de `trade-analysis`) : mkdocs-material + mkdocstrings (même configuration
que `statflows`). Il contient :
- les pages de méthodologie, tirées de `docs/methodologie.md` et découpées par brique
  (redressement BACI, métriques partenaires et réseau, synthèse multicritère, cohérence,
  références) ;
- un guide d'usage ;
- la référence de l'API, générée depuis les docstrings.

La source reste unique : les pages de `docs/` remplacent `methodologie.md`, sans copie. Les
documents retirés par `f5f06ec` ne sont ni rétablis ni cités. Publication par GitHub Pages
(`mkdocs gh-deploy`), construction stricte sur chaque PR.

### VD-12 — Ce que la révision ne change pas

Contrat externe de la production, noms de secrets (VC-07), noms de release (VC-09) et gel
fonctionnel jusqu'à R-12 : **aucune valeur calculée ne change avant la bascule**.

Avant M-06b, `trade-analysis` change seulement de **dépendances techniques** (V-06) :
- `armature` v0.3.0 (avec extras), `dt-ducklake-manager` v0.7.1 ;
- `tradestat` reste en v0.2.0, donc aucune méthodologie ne change ;
- `statflows` reste en v0.4.1 : v0.5.0 n'a plus le module que `tradestat` v0.2.0 importe
  (VD-01). Il monte avec `tradestat` v0.3.0, en E-04 ;
- l'absence d'effet se prouve hors ligne par les références du découpage, encore présentes
  (contrat externe, empreintes, DAG, SQL de service, rendu Kubernetes), avant d'être
  vérifiée sur le cluster par la recette de R-12.

Seuls changements admis :
- chemins de modules des paquets ;
- label `helm.sh/chart`, si les charts doivent être republiés pour leur dépendance à la
  bibliothèque `armature-pipeline` 0.3.0. Le rendu est alors identique et les deux charts
  sont publiés ensemble sous une nouvelle version.

La nouvelle étiquette d'image (et la version des charts, le cas échéant) est celle que R-12
déploie.

---

## 4. Ordonnancement

| Quand | Prompts | Motif |
|---|---|---|
| Avant M-06b (`REVISION_PROMPTS.md`) | V-01 à V-06 | correctifs de `tradestat` (publiés, mais la production garde v0.2.0) ; utilitaires DuckLake dans `dt-ducklake-manager` ; `armature` sans base imposée ; adoption par `trade-analysis` de ces dépendances, sans changement de valeur. **Une seule recette demo** (R-12) valide la structure définitive. |
| Après M-07, en attendant M-08 (`REFACTORING_PROMPTS.md`, phase 6) | E-04 | adoption du SMAA corrigé : recalcul voulu de la synthèse, sur la production seule (pas de recette demo) |
| Après M-09 (phase 7) | E-05 à E-10, P-03, P-04 | exposition par l'API et le portail ; alignement sur le template ; retrait de Superset et gabarit de plateforme facultatifs |

**Pourquoi la restructuration passe avant la bascule.** La recette demo de R-12 est longue.
Restructurer après elle imposerait un second déploiement de vérification. Avant elle, la
non-régression se prouve hors ligne, par les références du découpage, puis une seule fois sur
le cluster.

**Pourquoi le SMAA corrigé passe après.** Il change des valeurs par construction. Dans la
recette, il ferait échouer le critère « zéro recalcul » et allongerait encore l'exécution
demo. Après la bascule, il ne recalcule que la production, sur un périmètre chiffré à
l'avance.

Le détail des dépendances est dans les tableaux des deux fichiers de prompts.

---

## 5. Questions ouvertes

| # | Question | Hypothèse retenue par défaut |
|---|---|---|
| VQ-01 | Nom du module d'accueil dans `dt-ducklake-manager` | `dt_ducklake_manager.tables`, tranché en mode plan de V-04 |
| VQ-02 | Durée de vie de l'alias de `statflows` | tranché le 2026-12-11 : aucun alias, `statflows.storage.ducklake` supprimé dans v0.5.0 ; la production garde `statflows` v0.4.1 jusqu'à E-04 (VD-01) |
| VQ-03 | Navigation du portail générée depuis les métadonnées | évaluée après P-03, dans le dépôt `portal` |
| VQ-04 | Domaine et Ingress de l'API et du portail sur Onyxia | à fournir avant P-03 (ME-05) |
| VQ-05 | Rôle résiduel de `tradestat.storage` (lecture `.xls` / `.parquet` sur S3) | conservé : utilisé par deux étapes du projet. Dépendance à `statflows[s3]` examinée en V-04 et conservée (détail ci-dessous) |
| VQ-06 | Ouverture à Python 3.14 | après la fin du parcours, avec matrice de CI |

### VQ-05 — Examen de V-04 : `tradestat.storage` et `statflows`

**Ce que `tradestat.storage` utilise encore de `statflows`.** Uniquement la connexion S3 :
`S3Loader` (`storage/s3/loader.py`) et `S3Saver` (`storage/s3/saver.py`) héritent de
`statflows.storage.S3Connection`. Cette classe ouvre la session `boto3` / `s3fs` à partir des
variables `AWS_*` (extra `s3` de `statflows`). Depuis V-04, plus rien de DuckLake ne passe par
`statflows` : les utilitaires de tables viennent de `dt_ducklake_manager.tables` (extra
`ducklake` de `tradestat`).

**`statflows` reste une dépendance de toute façon.** `trade/processing/classification.py`
importe `statflows.sources.unsd` (`vintage_year`, `PARAMETERS`, `normalise_codes`) pour les
nomenclatures. Retirer la connexion S3 ne supprimerait donc pas la dépendance, seulement
l'extra `s3`.

**Décision.** `statflows[s3]` est conservé : la connexion est partagée avec les autres
consommateurs, et la dupliquer n'apporte rien tant que `statflows` est requis.

**Option ultérieure, non planifiée.** Si l'on veut que les classes publiques de
`tradestat.storage` ne dérivent plus d'une classe de `statflows`, composer directement avec
`boto3` / `s3fs` dans `tradestat.storage` (une soixantaine de lignes : lecture des `AWS_*`,
client, système de fichiers). Conséquences : la référence d'API de `tradestat` change (bases
de classes de `S3Loader` / `S3Saver`) et la dépendance à `statflows` perd son extra `s3`.
