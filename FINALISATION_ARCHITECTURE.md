# Finalisation : décisions

> Compagnon de **`FINALISATION_PROMPTS.md`**. Ce document (« FARCH ») remplace, pour tout ce
> qui suit M-06b, l'ordonnancement de `REFACTORING_ARCHITECTURE.md` (« RARCH ») et de
> `REVISION_ARCHITECTURE.md` (« VARCH »). Les décisions de cible (répartition des dépôts,
> contrat de données, GitOps) restent valables, sauf mention contraire ici.
>
> Rédigé le 2026-12-16, après le point 2 de M-06b ; réordonné le 2026-12-17.

### Journal

| Date | Changement |
|---|---|
| 2026-12-16 | Version initiale : arriver au plus vite à la production |
| 2026-12-17 | Nouvelle priorité : l'ordre le plus logique, pas le plus rapide. Production lancée une seule fois, après la recette et les relectures (FD-05). `demo` devient un environnement permanent et isolé (FD-06). Contrat commun entre `armature` et `platform` (FD-07), API et portail facultatifs (FD-08), instance reconfigurable en un fichier (FD-09), GitLab comme second déploiement (FD-10). `armature` est déclaré définitif sans attendre le projet PIB (FD-11) |
| 2026-12-17 | MF-00 fait : quota Comtrade connu, choisi par abonnement (FD-13) ; `tradestat` relu |
| 2026-12-17 | F-01 et MF-01 faits : `statflows` v0.6.0 (abonnement choisi par l'argument `subscription`), diff relu |
| 2026-12-19 | F-08 fait : PostgreSQL 17 (CloudNativePG), MLflow 3.17.2 et contrôleur Argo Workflows réconciliés par ArgoCD, catalogues `demo_*` copiés, restauration essayée. Rapport et actions avant la recette : MF-08 de `FINALISATION_PROMPTS.md`. Nouveau risque FR-10, nouvelle question FQ-06 |

## 1. Objectif

| Dépôt | Rôle à terme |
|---|---|
| `statflows`, `dt-ducklake-manager`, `armature`, `platform` | réutilisables pour d'autres projets (prévision du PIB, finances publiques…) et par d'autres utilisateurs |
| `tradestat`, `trade-analysis` | détection des imports vulnérables |
| `dashboard-template-api`, `dashboard-template-frontend` | restitution commune habituelle, **sans être imposée** par `armature` ni par `platform` |
| `portal` | instance du template frontend : une section par projet, le commerce d'abord |
| Superset | propre au commerce, conservé ; déployé à terme depuis GitLab |

GitHub reste la source et garde une chaîne complète et fonctionnelle. GitLab sert à déployer
dans un nouvel environnement.

## 2. Constats

| # | Constat | Source | Conséquence |
|---|---|---|---|
| FC-01 | Rien n'est en production, et le tableau de bord n'a aucun utilisateur. RARCH et `PIPELINE_ARCHITECTURE.md` supposaient l'inverse | indiqué le 2026-12-16 ; vérifié en F-08, étape 0 | ni adoption de la release Helm, ni « zéro recalcul » en production, ni retour d'urgence vers Helm, ni semaines de surveillance |
| FC-02 | Le téléchargement est le seul délai incompressible. Comtrade : environ 540 lots par année × 32 années, soit au moins 17 000 appels. Avec la clé premium institutionnelle, pas de limite par jour : restent l'appel par seconde appliqué par `statflows` (au moins 5 h d'appels cumulés) et la durée des réponses, non mesurée. Avec la clé gratuite : au moins 35 jours. Comext : une requête par produit et par déclarant, 18 000 par jour au plus | `parameters_comtrade.yml`, `parameters_eurostat.yml`, `statflows/parameters/*.json`, FD-13 | durée du rattrapage à mesurer en F-05, années récentes d'abord |
| FC-03 | **Un quota Comtrade journalier bloque le `daily`** (clé gratuite ou premium individuelle) : les appels consommés, le limiteur de `statflows` dort près de 24 h à l'intérieur d'une requête, alors que `MAX_RUNTIME` n'est contrôlé qu'entre deux requêtes. Le workflow atteindrait son délai de 23 h. La clé institutionnelle n'y est plus exposée une fois son abonnement déclaré | `statflows/core/rate_limiter.py`, `core/download.py`, `files/dag-cloud.yaml` | correctif maintenu avant la production (F-01) : la bibliothèque sert d'autres clés |
| FC-04 | Le quota appliqué (500 appels par jour, 100 000 lignes par appel) est celui de la clé gratuite, alors que le projet utilise la clé premium institutionnelle (illimité, 250 000) | `config/base/credentials.yml`, `statflows/parameters/comtrade.json`, MF-00 | abonnement choisi par l'appelant (FD-13) |
| FC-05 | Une requête Comext ne porte qu'un produit, faute de mesure. Le registre sait déjà lire une requête à plusieurs produits | `steps/downloads.py`, `io/registry_views.py` | mesurer et activer les lots avant le premier téléchargement de production : les changer ensuite ferait tout redemander |
| FC-06 | Relancer deux fois de suite `weekly` ne prouve rien : synthèse et cohérence sautent à moins de 6 jours d'intervalle, une révision BACI à moins de 7, la maintenance lourde ne tourne que le dimanche | `parameters_{baci,synthesis,maintenance}.yml` | intervalles neutralisés par `extra-params` pendant la recette |
| FC-07 | `pg_dump` refuse un serveur plus récent que lui, et l'image n'épingle pas sa version | `docker/Dockerfile` | version majeure du nouveau PostgreSQL inférieure ou égale à celle du client |
| FC-08 | `qb-templatization` du template frontend a 140 commits d'avance sur `main`, et « Use this template » part de `main` | GitHub | fusion avant de créer `portal` |
| FC-09 | **`armature` et `platform` ne s'emboîtent pas.** Le template range un projet dans `apps/<projet>/` et `postgres/databases/`, avec une Application du projet ArgoCD `default`, dans le namespace `argocd`, synchronisée automatiquement. `platform` attend `apps/<projet>-<composant>.yaml`, `projects/<projet>/`, `services/postgresql/`, le projet `platform` et le namespace de l'instance | `armature/docs/guides/declare-platform.md`, `armature/template/deploy/platform/`, `platform/docs/ajout-projet.md` | chaque projet serait réécrit à la main : contrat commun (FD-07) |
| FC-10 | **Changer de namespace imposerait de modifier une trentaine de lignes et de reconstruire l'image.** Le bucket est écrit en dur dans `config/base/` et `config/demo/`, embarqués dans l'image ; le namespace, le domaine et le compte GitHub sont répétés dans les manifestes, scripts et runbooks de `platform` | `trade-analysis/config/**`, `platform/{apps,bootstrap,ci,projects}` | instance décrite en un seul fichier (FD-09) |
| FC-11 | `demo` écrit dans le même catalogue `serving` que la production | `trade-analysis/config/demo/catalog.yml` | à isoler avant de rendre `demo` permanent (FD-06) |
| FC-12 | L'application racine d'ArgoCD suit déjà le dossier `apps/` de la branche `main`, en synchronisation automatique | `platform/bootstrap/root-application.yaml` | fusionner une réorganisation d'`apps/` agit aussitôt sur le cluster : l'ancien dossier reste en place jusqu'à F-08 |

## 3. Décisions

### FD-01 — Installer la production, au lieu de la basculer

Il n'y a rien à adopter. L'ancienne release Helm est désinstallée, et la production démarre
directement sous ArgoCD. Le seul retour arrière est `git revert` dans `platform`.

**Garde-fou.** F-08 commence par un inventaire en lecture seule. S'il trouve des données brutes
de production déjà téléchargées, elles sont migrées : elles représentent des jours de quota.

### FD-02 — Les services définitifs avant la recette

PostgreSQL (CloudNativePG), MLflow et Argo Workflows sont déclarés dans `platform` avant la
recette. Elle éprouve donc exactement ce que la production utilisera, sans migration ultérieure.

### FD-03 — Tout ce qui change une valeur entre avant la recette

`tradestat` v0.3.0 (SMAA corrigé) et les réglages de téléchargement entrent dans la version
recettée. Les données `demo`, calculées par l'ancienne version, prouvent au passage que le
recalcul ciblé fonctionne.

### FD-04 — Une recette d'une journée remplace les semaines de surveillance

Deux passes `daily` puis `weekly` sur `demo`, avec un nombre d'unités attendu **écrit avant**
chaque passe.

| Ce que la semaine devait montrer | Preuve en un jour |
|---|---|
| Rien n'est recalculé sans raison | passe 1 : seuls SMAA, consensus et cohérence sont replanifiés |
| Une donnée révisée est propagée, et elle seule | passe 2 : un petit périmètre invalidé à la main est recalculé ; tout le reste est à zéro |
| La cadence hebdomadaire fonctionne | intervalles minimaux mis à 0 par `extra-params`, sans toucher à la configuration |
| La maintenance du dimanche et la sauvegarde fonctionnent | jour de maintenance forcé au jour courant |
| Les données survivent à un incident | sauvegarde CloudNativePG restaurée dans un cluster temporaire |
| Un téléchargement long s'arrête proprement | tests hors ligne de F-01 (quota), puis première nuit de production (`MAX_RUNTIME`) |

**Non couvert, et accepté** : une dérive lente, les volumes réels de BACI et de la synthèse, le
comportement des API sur plusieurs jours. Quelques contrôles courts en tâche de fond y répondent,
sans bloquer aucune étape.

### FD-05 — Un seul lancement de la production, après les relectures

Ordre : code définitif → services → recette → relectures → production → portail.

- La recette porte sur la version finale : pipeline, Superset **et** API. Rien ne change entre
  la recette et la production, sauf correction issue d'une relecture.
- Une correction trouvée en relisant `tradestat` ou `trade-analysis` ne coûte alors aucun
  recalcul de production.
- Contrepartie acceptée : l'historique Comtrade complet arrive plus tard (FC-02).

### FD-06 — `demo` devient l'environnement de recette permanent

Il n'est plus retiré. Il sert à recetter chaque nouvelle version importante et le futur
déploiement GitLab. Il reçoit son **propre catalogue de service** (`demo_serving`) : il ne
partage plus aucune base, aucun registre ni aucun préfixe S3 avec la production. Au repos, ses
planifications sont suspendues. Il ne porte aucune donnée fictive.

### FD-07 — Un contrat commun : le dossier d'un projet se copie tel quel

Le dossier `deploy/platform/` d'un projet se copie **sans aucune modification** dans
`platform/projects/<projet>/`.

- **Le projet** déclare ce qu'il est : composants (charts, releases), environnements, bases,
  rôles, secrets attendus, exposition éventuelle. Aucune valeur de l'instance n'y figure.
- **`platform`** fournit ce qui dépend de l'instance (namespace, domaine, bucket, registre, dépôt
  git) et en déduit les Applications.
- Le format est versionné et décrit par un schéma. `platform` le conçoit (F-02), `armature` le
  génère et le contrôle (F-04).

Aucun des deux dépôts ne dépend de l'autre : un projet `armature` se déploie toujours par Helm ou
par un autre ArgoCD, et `platform` accepte un projet qui n'utilise pas `armature` dès lors que
son dossier respecte le format.

### FD-08 — API et portail facultatifs

- **`armature`** : le template demande s'il faut exposer les résultats à l'API GraphQL (non par
  défaut). Le mode de publication « au contrat de données » est une fonction de la bibliothèque,
  utilisable par n'importe quel lecteur ; les tables plates restent le mode par défaut.
- **`platform`** : chaque service (PostgreSQL, MLflow, Argo Workflows, API, portail) s'active ou
  non. Un service désactivé peut être fourni de l'extérieur, par son adresse et son secret. Un
  projet peut apporter son propre frontend, comme `trade-analysis` avec Superset.

### FD-09 — Une instance de plateforme = un fichier

Namespace, domaine, dépôt git, registres, bucket, point d'accès S3, services, projets et
environnements activés sont réunis dans un fichier par instance. L'image d'un projet ne contient
plus ni bucket ni namespace : ils lui parviennent au déploiement.

Changer de namespace = changer ce fichier, recréer les secrets, puis déplacer les données (dump
des bases et copie S3), ou repartir de zéro.

**Effet** : un tiers réutilise `platform` en copiant le dépôt et en écrivant son fichier
d'instance. Le gabarit `platform-template` (P-04) n'a plus d'objet.

### FD-10 — GitLab : un second déploiement, pas un second développement

GitHub reste la source : code, CI, releases, images et charts. GitLab reçoit des miroirs et
déploie une **autre instance** décrite dans `platform`, à partir des mêmes artefacts publiés.
La CI n'est donc pas réécrite. Elle ne le serait que si l'environnement GitLab ne pouvait pas
lire `ghcr.io`. Cette étape vient après F-12 ; F-02 la prépare et la vérifie par une seconde
instance fictive en CI.

**Règle** : une base et ses fichiers S3 n'ont jamais deux pipelines qui écrivent. Dans le même
namespace, l'instance GitLab ne déploie que Superset, en lecture seule sur le catalogue de
production. Dans un autre namespace, elle peut porter un déploiement complet avec ses données.

### FD-11 — `armature` définitif sans attendre le projet PIB

Le projet PIB n'aura pas de pipeline avant un certain temps. `armature` est donc déclaré
définitif après son usage par `trade-analysis` et après un essai de bout en bout : un projet
généré par le template entre dans `platform` sans retouche. Un manque découvert plus tard par le
projet PIB donnera lieu à une version mineure, ce qui est normal.

### FD-12 — Une relecture par dépôt, quand il ne bougera plus

Les relectures sont groupées entre la recette et la production (MF-09), sauf `tradestat`, à
relire dès maintenant, puis `platform` et `portal`, à la fin. `statflows`, déjà relu, reçoit un
correctif (FC-03) dont seul le diff est à relire.

### FD-13 — Limites Comtrade choisies par abonnement

| Abonnement | Appels par jour | Enregistrements par appel |
|---|---|---|
| `free` | 500 | 100 000 |
| `premium_individual` | 5 000 | 250 000 |
| `premium_institutional` | illimité | 250 000 |

`statflows` déclare ces niveaux sous un nom, et l'appelant en choisit un par un seul argument,
à côté de la clé (`clients.comtrade` dans `trade-analysis`). Défaut : `free`, le seul niveau sans
risque, car un plafond déclaré plus haut que celui de la clé ferait accepter comme complètes des
réponses tronquées.

## 4. Correspondance avec l'ancien plan

| Ancien | Devient |
|---|---|
| M-06b, point 3 | MF-00 |
| R-12 | F-09 et F-10, sans adoption ni retour Helm |
| M-07, ME-04, M-10 (trois semaines de surveillance) | recette d'un jour (F-09) et contrôles non bloquants (MF-10) |
| E-04 | F-05 |
| M-08 (données complètes) | supprimé : `demo` reste |
| K-17b | supprimé : `demo` reste ; arrêt des anciens services en F-10 |
| P-02 | F-08, avant la recette |
| K-18, E-05 | F-06 (projet), F-12 (documents) |
| E-06 / E-07 / E-08 / E-09 | F-04 / F-03 / F-07 / F-11 |
| P-03 | F-08 et F-09 (API), F-11 (portail) |
| E-10 (retrait de Superset) | **abandonné** : Superset est conservé |
| P-04 (`platform-template`) | **sans objet** : FD-09 |
| R-13 (projet PIB) | inchangé dans `REFACTORING_PROMPTS.md`, quand le projet sera prêt |

## 5. Risques

| ID | Risque | Parade |
|---|---|---|
| FR-01 | L'inventaire trouve une production réelle | F-08 s'arrête après l'étape 0 et demande une décision |
| FR-02 | Registre S3 et catalogue désaccordés : un registre conservé sur une base vide fait croire que tout est calculé | un catalogue et ses registres sont gardés ou supprimés **ensemble** |
| FR-03 | Deux instances PostgreSQL pointant sur les mêmes fichiers S3 : la maintenance de l'une supprime des fichiers lus par l'autre | anciennes planifications suspendues avant la copie, jamais relancées ; règle de FD-10 pour GitLab |
| FR-04 | Lots Comext aux résultats différents des requêtes unitaires | égalité vérifiée en F-05 sur un échantillon, puis en recette : aucun partenaire replanifié |
| FR-05 | La réorganisation de `platform` casse l'application racine en service (FC-12) | ancien dossier `apps/` intact jusqu'à F-08, qui remplace la racine sous contrôle |
| FR-06 | Rendre le bucket configurable change une empreinte, donc tout recalcule | F-06 : empreintes identiques avant et après, vérifiées par test |
| FR-07 | La généricité d'`armature` n'est prouvée que par un seul projet réel | accepté (FD-11) |
| FR-08 | Correction de formule après le lancement de la production | relire `tradestat` avant F-10 ; après, une correction passe par le verrou méthodologique |
| FR-09 | Abonnement Comtrade déclaré au-dessus de celui de la clé : réponses tronquées sans subdivision, donc des données manquantes sans erreur | défaut `free` ; garde-fou et test en F-01 |
| FR-10 | L'opérateur CloudNativePG, commun au cluster, passe en 1.31.0, qui supprime `spec.backup.barmanObjectStore` : la sauvegarde de PostgreSQL s'arrête, sans action du projet | droits sur `objectstores.barmancloud.cnpg.io` demandés aux administrateurs (MF-08), passage au plugin dès leur obtention ; état de l'archivage contrôlé au pré-vol de F-09 et de F-10 |

## 6. Questions ouvertes

| # | Question | Défaut retenu |
|---|---|---|
| FQ-01 | Quota réel de la clé Comtrade premium | **répondu** (MF-00) : appels illimités, 250 000 enregistrements par appel (FD-13) |
| FQ-02 | `smaa_top_share` et `smaa_k` | 0,1 et 50 (VARCH VD-08), à confirmer en F-05 |
| FQ-03 | Noms d'hôte de l'API et du portail | **répondu** (MF-04) : `dashboard-api` et `dashboard-portal` |
| FQ-04 | Superset sur l'instance GitHub en attendant GitLab | déployé, puis désactivé d'une ligne quand GitLab prendra le relais |
| FQ-05 | Instance GitLab : même namespace (Superset seul) ou autre namespace (déploiement complet) | à décider après F-12 ; les deux sont possibles |
| FQ-06 | Interface web Argo Workflows sur l'instance `ssp-cloud` | contrôleur seul ; l'interface s'ajoute d'une ligne (`services.argo-workflows.host`), connexion par jeton Kubernetes (MF-08, point 4) |
