# Prompts de finalisation : de M-06b à la version définitive

> Remplace **tout ce qui suit le point 2 de M-06b** dans `REFACTORING_PROMPTS.md`. Seul R-13
> (projet PIB et finances publiques) reste à y prendre, quand ce projet sera prêt. Décisions et
> motifs : `FINALISATION_ARCHITECTURE.md` (« FARCH »). Les documents précédents (« RARCH »,
> « VARCH ») restent la référence de la cible.
>
> Rédigé le 2026-12-16, réordonné le 2026-12-17. Hypothèse de départ : **rien n'est en
> production et le tableau de bord n'a aucun utilisateur**. F-08 la vérifie avant toute
> modification du cluster.

## L'essentiel

- **Ordre logique** : code définitif, puis services, recette, relectures, production, portail.
- **Aucune semaine d'attente.** Une recette d'une journée (F-09) remplace les semaines de
  surveillance. Elle porte sur la version finale : pipeline, Superset et API.
- **La production est lancée une seule fois** (F-10), après vos relectures.
- **`armature` et `platform` partagent un contrat** : le dossier de déploiement d'un projet se
  copie dans `platform` sans retouche. L'API et le portail sont facultatifs.
- **Une instance = un fichier** : namespace, domaine, bucket et registres se changent à un seul
  endroit.
- **Seul délai incompressible : les téléchargements**, après F-10. La clé Comtrade premium
  institutionnelle n'a pas de limite d'appels par jour : le délai de 1994-2025 dépend de la
  cadence d'appel et de la durée des réponses, à mesurer en F-05. Deux leviers : la taille des
  lots Comtrade et les lots de produits Comext (F-05).

## Mode d'emploi

1. Respecter les dépendances du tableau et les **actions manuelles** 🖐. Des prompts de dépôts
   différents peuvent tourner en parallèle ; **jamais deux sessions sur le même dépôt**.
2. Avant de coller un prompt : `/model`, `/effort`, puis `Shift+Tab` jusqu'à « plan mode »
   quand c'est indiqué. Relire et valider le plan.
3. Lancer la session **depuis le dossier du dépôt indiqué**, avec la commande « Lancement ».
4. **Aucune session ne commite.** Relire le diff, lancer les tests, commiter avec le message
   proposé.
5. 🔌 : session lancée **depuis le service VSCode Onyxia**. Commencer par `git pull` dans les
   dépôts clonés. Les autres se lancent en local.
6. 📖 : le dépôt est dans sa version définitive, il peut être relu.
7. Une hypothèse de FARCH se révèle fausse : la session met FARCH à jour et le signale.

## Vue d'ensemble

| ID | Titre | Dépôt de la session | Modèle | Effort | Mode plan | Dépend de |
|---|---|---|---|---|---|---|
| ✅ MF-00 | Fin de M-06b, quota Comtrade, branches (fait le 2026-12-17) | — | — | — | — | M-06b (points 1 et 2) |
| ✅ | **`tradestat`** (v0.3.0) relu le 2026-12-17 | — | — | — | — | — |
| ✅ F-01 | `statflows` : arrêt propre sur quota épuisé, quota configurable (fait le 2026-12-17) | **statflows** | Sonnet | high | **Oui** | MF-00 |
| ✅ MF-01 | Release `statflows` v0.6.0, diff relu (fait le 2026-12-17) | — | — | — | — | F-01 |
| F-02 | `platform` : instance en un fichier, contrat de projet, services facultatifs | **platform** | **Opus** | high | **Oui** | MF-00 (parallèle à F-01) |
| F-03 | API GraphQL : secrets par catalogue | **dashboard-template-api** | Sonnet | high | **Oui** | MF-00 (parallèle) |
| F-04 | `armature` : fragment conforme au contrat, exposition facultative | **armature** (+ `platform`) | **Opus** | high | **Oui** | MF-01, F-02 |
| 🖐 MF-04 | Releases `armature` et API (fait, API v0.6.0), noms d'hôte (fait) | — | — | — | — | F-03, F-04 |
| F-05 | `trade-analysis` : méthode et téléchargements définitifs | **trade-analysis** | **Opus** | high | **Oui** | MF-01 (parallèle à F-02, F-03, F-04) |
| F-06 | `trade-analysis` : `demo` isolé, instance configurable, alignement | **trade-analysis** | **Opus** | high | **Oui** | F-05, MF-04 |
| F-07 | `trade-analysis` : exposition des résultats au contrat | **trade-analysis** | Sonnet | high | **Oui** | F-06 |
| 🖐 MF-07 | Release `trade-analysis` | — | — | — | — | F-07 |
| ✅ F-08 🔌 | `platform` : services définitifs (PostgreSQL, MLflow, Argo Workflows) (fait le 2026-12-19) | **platform** | **Opus** | high | **Oui** | MF-04 (parallèle à F-05, F-06, F-07) |
| 🖐 MF-08 | Rapport de F-08, PR `platform`, demande aux administrateurs, décisions | — | — | — | — | F-08 |
| F-09 🔌 | **Recette d'une journée** : pipeline, Superset, API | **platform** (+ `trade-analysis`) | **Opus** | high | **Oui** | MF-07, MF-08 |
| 🖐 MF-09 | 📖 **`armature`**, **`trade-analysis`**, **`dashboard-template-api`** | — | — | — | — | F-09 |
| F-10 🔌 | 🎯 **Lancement de la production**, arrêt des anciens services | **platform** | **Opus** | high | **Oui** | MF-09, relecture de `tradestat` |
| 🖐 MF-10 | Contrôle du lendemain ; template frontend fusionné, dépôt `portal` | — | — | — | — | F-10 |
| F-11 | Portail : instance du template frontend | **portal** (+ `platform`) | Sonnet | high | **Oui** | MF-10 |
| 🖐 MF-11 | Déploiement du portail ; 📖 **`platform`**, 📖 **`portal`** | — | — | — | — | F-11 |
| F-12 | Clôture : documents archivés | **trade-analysis** (+ `tradestat`) | Sonnet | medium | Non | MF-11 |
| 🖐 MF-12 | Derniers commits, nettoyage local | — | — | — | — | F-12 |

```mermaid
flowchart LR
  MF00((MF-00)) --> F01[F-01 statflows] --> MF01((MF-01))
  MF00 --> F02[F-02 platform] --> F04[F-04 armature] --> MF04((MF-04))
  MF01 --> F04
  MF00 --> F03[F-03 API] --> MF04
  MF01 --> F05[F-05 méthode, téléchargements] --> F06[F-06 demo, instance] --> F07[F-07 exposition] --> MF07((MF-07))
  MF04 --> F06
  MF04 --> F08[F-08 🔌 services] --> MF08((MF-08)) --> F09[F-09 🔌 recette]
  MF07 --> F09 --> MF09((📖 MF-09)) --> F10[F-10 🔌 🎯 production] --> MF10((MF-10))
  MF10 --> F11[F-11 portail] --> MF11((📖 MF-11)) --> F12[F-12 clôture] --> MF12((MF-12))
```

**Choix des modèles.** **Opus** quand une valeur calculée change (F-05), quand une interface
réutilisée se conçoit (F-02, F-04), quand une erreur ferait tout recalculer (F-06) ou quand la
session agit sur le cluster (F-08 à F-10). **Sonnet** quand la spécification est fermée.

## 📖 Quand relire chaque dépôt

| Dépôt | Quand | Version | Ensuite |
|---|---|---|---|
| `dt-ducklake-manager` | déjà relu | v0.7.1 | plus aucun changement |
| `statflows` | déjà relu, diff de F-01 compris (2026-12-17) | v0.6.0 | plus aucun changement |
| `tradestat` | déjà relu (2026-12-17) | v0.3.0 | F-12 ne retire que les documents de travail (`REFACTORING_*`, `REVISION_*`, `FINALISATION_*`, `refactoring/`) |
| `armature` | **MF-09** | release de MF-04 (ou correctif) | plus aucun changement, jusqu'au projet PIB |
| `dashboard-template-api` | **MF-09** | v0.6.0 (MF-04, ou correctif) | plus aucun changement |
| `trade-analysis` | **MF-09** | release de MF-07 (ou correctif) | F-12 n'y ajoute que `docs/history/` |
| `platform` | **MF-11** | `main` | montées de version, nouveaux projets, nouvelles instances |
| `portal` | **MF-11** | release de MF-11 | contenus éditoriaux, nouvelles sections |

Une correction trouvée en relisant suit le circuit normal : PR, release, montée de version dans
`trade-analysis` puis dans `platform`. Si elle change une valeur calculée, rejouer la passe
`weekly` de la recette sur `demo` avant F-10.

---

## ✅ MF-00 — Fin de M-06b, quota Comtrade, branches (fait le 2026-12-17)

1. **ArgoCD** : accès à <https://user-qbollietdgddi-argo-cd.user.lab.sspcloud.fr> vérifié, par
   l'interface et par la CLI, avec un utilisateur et un mot de passe. Depuis Onyxia, ils seront
   lus dans un Secret (MF-04, point 4).
2. **Quota Comtrade** :

   | Abonnement | Appels par jour | Enregistrements par appel |
   |---|---|---|
   | gratuit | 500 | 100 000 |
   | premium individuel | 5 000 | 250 000 |
   | premium institutionnel | illimité | 250 000 |

   Clés détenues : gratuite et premium institutionnelle. Le projet utilise la seconde. Le niveau
   doit rester au choix de chaque utilisateur, selon sa clé (F-01).
3. **Documents** commités sur `main`.
4. **Branches** créées depuis `main` et poussées : `statflows` `fix/quota-stop` ; `platform`
   `feat/instance-config` ; `dashboard-template-api` `feat/catalog-secrets` ; `armature`
   `feat/platform-contract` ; `trade-analysis` `feat/production-start`.
5. **`tradestat`** relu.

---

## ✅ F-01 — `statflows` : arrêt propre sur quota épuisé, quota configurable (fait le 2026-12-17)

- **Modèle** : Sonnet · **Effort** : high · **Mode plan** : Oui · **Dépend de** : MF-00
- **Dépôt** : `statflows`, branche `fix/quota-stop` · **Lancement** : `claude --add-dir ../trade-analysis --add-dir ../armature --add-dir ../tradestat` depuis `statflows`, en local
- **Après** : MF-01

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

Dépôt `statflows`. Lis `CLAUDE.md`, `statflows/core/rate_limiter.py`,
`statflows/core/download.py` (boucle des requêtes, échéance, SIGTERM),
`statflows/sources/comtrade/client.py`, `statflows/parameters/comtrade.json`,
`docs/downloads*.md`, `docs/providers*.md`. En lecture seule :
`../trade-analysis/config/base/parameters_comtrade.yml` (`MAX_RUNTIME`) et
`../armature/armature/kedro/client_dataset.py` (options d'un client venues d'un YAML).

PROBLÈME, à reproduire d'abord par un test à horloge simulée : le quota journalier Comtrade
épuisé (clé gratuite ou premium individuelle), `RateLimiter.acquire` dort jusqu'à la libération de la fenêtre glissante, soit près de
24 h, à l'intérieur d'une requête. `max_runtime` n'est contrôlé qu'entre deux requêtes : il
est dépassé, et le pod attend jusqu'à être tué par le délai du workflow. La docstring de
`ComtradeClient.get_data` annonce une exception `RateLimitExceeded` qui n'existe pas.

TRAVAIL
1. Arrêt propre. Une attente de quota qui dépasse le temps restant avant l'échéance du run
   n'est jamais entamée : le run s'arrête comme à l'échéance (`stopped_early=True`, lots en
   attente et registre écrits, motif explicite). La requête en cours, peut-être déjà
   subdivisée, n'est ni enregistrée ni comptée en échec : elle est reprise au run suivant. Les
   attentes courtes (limite par seconde ou par minute) sont inchangées. Propose le mécanisme
   en mode plan. Sans échéance, le comportement actuel est conservé.
2. Même arrêt quand c'est le FOURNISSEUR qui refuse pour quota épuisé (un second run le même
   jour repart d'un compteur vide) : établis la réponse exacte de l'API d'après le code et la
   documentation du dépôt. Une clé invalide reste une erreur, pas un quota épuisé. Si la
   distinction n'est pas établie, dis-le et ne devine pas.
3. Quota choisi par abonnement. Trois niveaux, à déclarer sous un nom dans `comtrade.json` :
   - `free` : 500 appels par jour, 100 000 enregistrements par appel ;
   - `premium_individual` : 5 000 appels par jour, 250 000 par appel ;
   - `premium_institutional` : appels par jour illimités (aucune limite journalière dans le
     limiteur), 250 000 par appel.
   La limite actuelle d'un appel par seconde reste pour les trois. `ComtradeClient` reçoit un
   argument (nom à proposer, par ex. `subscription`), valeur simple exprimable en YAML, défaut
   `free` ; un nom inconnu lève une erreur qui liste les noms admis. Deux arguments facultatifs
   remplacent au besoin les limites de débit (même format que `RATE_LIMIT`) ou le plafond par
   appel. Tous passent par `ClientFactory(options=…)`.
   PIÈGE à couvrir : la troncature est détectée par `len(df) >= PARAMETERS["LIMIT"]`. Un
   abonnement déclaré plus haut que celui de la clé laisserait passer des réponses tronquées,
   sans subdivision. Établis comment l'API borne une réponse (argument `maxRecords` compris) et
   propose le garde-fou ; au minimum, une réponse d'exactement 100 000 lignes est traitée comme
   tronquée.
4. Tests hors ligne de ces trois points. Documentation anglaise et française, avec le tableau
   des abonnements et la manière d'en choisir un.

LIMITE : ce dépôt a déjà été relu en entier. Le diff reste minimal : aucun renommage ni
remaniement voisin, aucun changement pour Eurostat, l'OCDE ou l'UNSD hors du point 1.

CRITÈRES D'ACCEPTATION
- Suite complète du dépôt verte, lint compris. Le test de reproduction échoue sur l'ancien
  code et passe sur le nouveau.
- Sans nouvel argument, le client Comtrade garde ses limites actuelles.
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

## ✅ MF-01 — Après F-01 : release `statflows` (fait le 2026-12-17)

1. 📖 Diff de F-01 relu et fusionné.
2. PR de release-please fusionnée : étiquette **`v0.6.0`**, reprise dans F-04 et F-05.

---

## F-02 — `platform` : instance en un fichier, contrat de projet, services facultatifs

- **Modèle** : Opus · **Effort** : high · **Mode plan** : Oui · **Dépend de** : MF-00 (parallèle à F-01)
- **Dépôt** : `platform`, branche `feat/instance-config` · **Lancement** : `claude --add-dir ../armature --add-dir ../trade-analysis --add-dir ../dashboard-template-api --add-dir ../tradestat` depuis `platform`, en local, sans accès au cluster (scripts de `ci/` sous WSL `Ubuntu-22.04` : `helm` et `kubeconform` présents, **`yq` v4 à installer avant**)
- **Après** : relire, commiter, PR, fusion, puis F-04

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
  fermée (imports, renommages, report d'un motif) et exécution de tests ou de contrôles →
  `sonnet`, effort `low` à `medium`. La conception, les arbitrages, les invariants subtils
  et la relecture finale restent à la session.
- Un sous-agent démarre sans ce prompt : donne-lui les fichiers à lire et les règles qui
  s'appliquent à sa tâche (conventions de code, aucun commit). Vérifie son travail avant de
  t'y fier.

Dépôt `platform`. Lis-le en entier (`CLAUDE.md`, `README.md`, `docs/`, `bootstrap/`, `apps/`,
`projects/`, `services/`, `ci/`). En lecture seule : `../armature/docs/platform-contract.md`,
`../armature/docs/guides/{declare-platform,deploy-argocd,add-frontend}.md`,
`../armature/template/deploy/platform/`, `../trade-analysis/deploy/platform/`, les valeurs des
charts de `../trade-analysis/helm/` et de `../dashboard-template-api/helm/`,
`../tradestat/FINALISATION_ARCHITECTURE.md` (FD-06 à FD-10, FC-09, FC-10, FC-12).

OBJECTIF : `platform` accueille n'importe quel projet sans réécriture à la main, change de
namespace en modifiant un seul fichier, et n'impose ni l'API ni le portail. Ce prompt ne touche
PAS au cluster.

CONSTATS DE DÉPART
- Le template `armature` et ce dépôt ne rangent pas un projet de la même façon : chemins, projet
  ArgoCD, namespace, politique de synchronisation.
- Le namespace, le domaine, le bucket et le compte GitHub sont répétés dans les manifestes, les
  scripts et les runbooks.
- L'application racine en service suit le dossier `apps/` de la branche `main`, en
  synchronisation automatique : modifier ce dossier agit sur le cluster dès la fusion.

TRAVAIL
1. Fichier d'instance : `instances/<nom>/instance.yaml` (nom à proposer) réunit namespace,
   domaine, dépôt git et révision, registres, bucket et point d'accès S3, projet ArgoCD, services
   activés, projets, environnements et composants activés. Aucune de ces valeurs n'apparaît
   ailleurs : manifestes, amorçage, scripts et commandes des runbooks les en tirent.
2. Contrat de projet : `projects/<projet>/` est la copie SANS MODIFICATION du dossier
   `deploy/platform/` du projet. Un fichier descriptif versionné (`project.yaml`, nom à proposer)
   y déclare : composants (chart, version, release, fichiers de valeurs par environnement),
   environnements, bases et rôles PostgreSQL, secrets attendus (noms et clés), exposition à l'API
   (facultative), synchronisation. Il ne contient AUCUNE valeur d'instance.
   - Définis quelles valeurs d'instance la plateforme injecte (namespace, nom d'hôte calculé,
     bucket, point d'accès S3…) et sous quelle forme un chart les déclare recevoir, sans imposer
     les noms internes d'`armature` : un projet qui ne l'utilise pas doit pouvoir s'y conformer.
   - Écris le schéma JSON de ce format et une page `docs/contrat-projet.md`.
3. Mécanisme : en mode plan, compare au moins un chart Helm d'« app of apps », un
   `ApplicationSet` et une génération de manifestes versionnés. Critères : fonctionne avec l'ArgoCD
   namespacé actuel (v3.6.2) ; diff lisible ; rendu de la CI identique à celui d'ArgoCD ; pas de
   droit supplémentaire sur le cluster. Donne ta recommandation ; JE DÉCIDE.
4. Services facultatifs : PostgreSQL, MLflow, Argo Workflows, External Secrets, API, portail. Un
   service désactivé peut être fourni de l'extérieur (adresse et secret déclarés dans
   l'instance). L'API reçoit les fragments des seuls projets qui en déclarent un. Un projet peut
   apporter son propre frontend comme composant. Les services eux-mêmes sont écrits plus tard,
   sur le cluster : ne prépare ici que leur emplacement et leur activation.
5. Projet `trade-analysis` converti au format : composants pipeline et tableau de bord,
   environnements `cloud` et `demo` (`demo` : planifications suspendues au repos, catalogue de
   service propre `demo_serving`, distinct du `serving` de la production). Le dossier
   `recette/` et le retour d'urgence vers Helm disparaissent au profit de cet environnement.
6. Transition : l'ancien dossier `apps/` et la racine actuelle restent INCHANGÉS, pour que la
   fusion n'ait aucun effet sur le cluster. La nouvelle racine vit à un autre chemin. Une note
   dans `docs/amorcage.md` donne les commandes du remplacement, à exécuter plus tard.
7. CI hors ligne, sans valeur en dur :
   - schéma du contrat vérifié pour chaque projet ; rendu et `kubeconform` pour chaque instance ;
   - deux instances fictives de test : l'une avec un autre namespace, un autre domaine, un autre
     bucket et un autre hébergeur git ; l'autre avec un projet d'exemple qui n'utilise ni
     `armature`, ni l'API, ni le portail ;
   - un contrôle échoue si une valeur de l'instance réelle apparaît hors de son fichier (et hors
     de l'ancien `apps/`, retiré plus tard).
8. Documentation : README, ajout d'un projet (copier un dossier, ajouter une ligne), création
   d'une instance par un tiers, changement de namespace (fichier, secrets, puis données : dump et
   restauration des bases, copie S3, ou départ de zéro), choix des services.

CRITÈRES D'ACCEPTATION
- CI locale verte sur l'instance réelle et les deux instances fictives.
- À versions de chart égales, le rendu de `trade-analysis` en `cloud` est identique à celui des
  Applications actuelles, hors différences expliquées.
- `apps/` et `bootstrap/root-application.yaml` actuels inchangés.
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

## F-03 — API GraphQL : secrets par catalogue

- **Modèle** : Sonnet · **Effort** : high · **Mode plan** : Oui · **Dépend de** : MF-00 (parallèle)
- **Dépôt** : `dashboard-template-api`, branche `feat/catalog-secrets` · **Lancement** : `claude --add-dir ../armature --add-dir ../platform --add-dir ../tradestat` depuis `dashboard-template-api`, en local
- **Après** : MF-04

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
  fermée (imports, renommages, report d'un motif) et exécution de tests ou de contrôles →
  `sonnet`, effort `low` à `medium`. La conception, les arbitrages, les invariants subtils
  et la relecture finale restent à la session.
- Un sous-agent démarre sans ce prompt : donne-lui les fichiers à lire et les règles qui
  s'appliquent à sa tâche (conventions de code, aucun commit). Vérifie son travail avant de
  t'y fier.

Dépôt `dashboard-template-api`. Lis `CLAUDE.md`, `README.md`, `config/database.yaml`,
`helm/dashboard-template-api/` (valeurs, gabarits du ConfigMap, du Secret, du Deployment), la
documentation de déploiement, `../tradestat/REVISION_ARCHITECTURE.md` (VD-05),
`../tradestat/FINALISATION_ARCHITECTURE.md` (FD-08), `../platform/README.md`.

OBJECTIF : brancher un projet revient à déposer un fichier de valeurs. Chaque catalogue
PostgreSQL lit ses identifiants dans le secret de SON rôle de lecture, et plusieurs fichiers de
valeurs se fusionnent sans conflit. L'API sert tout catalogue au contrat de
`dt-ducklake-manager`, produit ou non par `armature`, déployé ou non par `platform`. C'est le
DERNIER changement prévu de ce dépôt.

TRAVAIL
1. Chart : `catalogs.<nom>.postgres.existingSecret`, avec `userKey` / `passwordKey`
   (`username` / `password` par défaut), lu par `secretKeyRef` dans `<NOM>_PG_USER` /
   `<NOM>_PG_PASSWORD`. Le mode actuel (`secrets.postgresCatalogs`) reste valable ; les deux
   modes sont exclusifs par catalogue, et le rendu échoue clairement si les deux sont renseignés.
2. Lecture S3 : même principe si un catalogue a ses propres identifiants (facultatif).
3. Tests de rendu : un, deux et trois fichiers de valeurs fusionnés, secret par catalogue,
   conflit refusé.
4. Documentation : « Brancher un projet » (fichier de valeurs par projet, rôle de lecture,
   schémas découverts), avec Helm seul puis avec ArgoCD. Version du chart montée.

CRITÈRES D'ACCEPTATION
- Tests et lint verts ; valeurs par défaut : rendu inchangé.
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

## F-04 — `armature` : fragment conforme au contrat, exposition facultative

- **Modèle** : Opus · **Effort** : high · **Mode plan** : Oui · **Dépend de** : MF-01, F-02
- **Dépôt** : `armature`, branche `feat/platform-contract` (+ `platform`, branche `feat/contract-example`) · **Lancement** : `claude --add-dir ../platform --add-dir ../dashboard-template-database --add-dir ../dashboard-template-api --add-dir ../trade-analysis --add-dir ../tradestat` depuis `armature`, en local
- **Après** : MF-04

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

Dépôt `armature`. Lis `CLAUDE.md`, `docs/` (concepts, contrat plateforme, guides),
`armature/serving/`, `armature/steps/serving.py`, `armature/kedro/{config_check,settings}.py`,
`copier.yml`, `template/`, `examples/forecast-toy/`, `../tradestat/FINALISATION_ARCHITECTURE.md`
(FD-07, FD-08, FD-11), `../tradestat/REVISION_ARCHITECTURE.md` (VD-03, VD-04, VD-05).
Plateforme : `../platform/docs/contrat-projet.md`, son schéma JSON et `../platform/ci/`.
Contrat de données : `../dashboard-template-database/docs/{index,schema,architecture}.md`,
`dt_ducklake_manager/schema/`, `operations/`. Côté lecture :
`../dashboard-template-api/README.md` et les valeurs de son chart (`catalogs`).

OBJECTIF : un projet généré entre dans `platform` sans retouche, et peut, S'IL LE SOUHAITE,
publier ses résultats au contrat de données pour être lu par l'API GraphQL. `armature` n'impose
ni `platform`, ni l'API, ni un frontend. C'est le DERNIER changement prévu de ce dépôt : il doit
le laisser dans son état définitif.

TRAVAIL
1. Fragment `deploy/platform/` du template : conforme au contrat de `platform`, copiable tel
   quel. Aucune valeur d'instance (namespace, projet ArgoCD, domaine, dépôt plateforme, bucket).
   Le schéma versionné est embarqué dans le paquet ; une commande contrôle un fragment, et la CI
   du projet généré l'exécute. Un défaut du contrat lui-même : propose le diff dans `../platform`.
2. Bucket et point d'accès S3 configurables au déploiement : la configuration du projet généré les
   lit dans l'environnement du pod par le résolveur `<namespace>.env` existant, avec la réponse
   copier comme valeur par défaut ; le chart les transmet. Vérifie que ni le bucket ni le
   namespace n'entrent dans une empreinte de fraîcheur, dans le code d'`armature` comme dans le
   template : sinon, propose la correction la moins invasive.
3. Publication « jeu de données au contrat » dans la bibliothèque, à côté des tables plates, qui
   restent le mode par défaut et ne changent pas :
   - un jeu = un schéma `fact_table` + `metadata` + `dataset_metadata`, écrit par
     `dt-ducklake-manager` ;
   - déclaration dans les paramètres de service : requête ou table source, clé primaire,
     colonnes et métadonnées (libellés FR / EN, unité, format, famille, hiérarchie, lien
     code → libellé, description), métadonnées du jeu (titre, description, source) ;
   - `config-check` vérifie les déclarations ; la publication vérifie que les colonnes
     produites leur correspondent ;
   - atomicité : établis en mode plan ce que DuckLake et `dt-ducklake-manager` permettent.
     Garantie attendue : un lecteur ne voit jamais un jeu à moitié publié, et
     `dataset_metadata.updated_at` n'avance qu'après une publication réussie. Tests sur un
     catalogue fichier fictif, dont la relecture par les contrôles de `dt-ducklake-manager`.
4. Exposition à l'API, FACULTATIVE : question copier, non par défaut. Si oui : un jeu d'exemple,
   et le fragment d'exposition généré par une commande (avec `--check`), aux seules entrées
   `catalogs.<nom>` du projet, secret du rôle de lecture aux clés
   `catalogs.<nom>.postgres.existingSecret`, `userKey`, `passwordKey`. Si non : aucun fichier,
   aucune mention de l'API dans le projet.
5. Dépendances : `statflows` v0.6.0 dans l'extra et dans le template ; exemple
   `forecast-toy` régénéré.
6. Essai de bout en bout : le fragment de trois projets générés (DuckLake avec exposition,
   DuckLake sans exposition, fichiers Parquet) copié sans retouche dans `../platform` passe sa CI.
   Garde le premier comme projet d'exemple de la CI de `platform` (diff dans `../platform`).
7. Documentation : contrat plateforme, déclaration dans un dépôt plateforme, déploiement par un
   autre ArgoCD ou par Helm SANS `platform`, page « Exposer ses résultats » (API fournie, autre
   API, outil de BI), page « Ajouter un frontend ».
8. État définitif : aucune mention propre au projet commerce ni à sa démonstration dans le code,
   les tests, le template et la documentation, hors lien vers `trade-analysis` comme exemple réel
   et hors noms que les contrats d'import interdisent ; README et pages à jour.

CRITÈRES D'ACCEPTATION
- `uv run pytest` complet vert ; `lint-imports` ; smoke test du template dans toutes ses
  variantes ; tests existants des tables plates inchangés.
- Les trois fragments passent la CI de `../platform` sans retouche.
- `copier update` d'un projet en v0.3.0 vers cette version : différences listées et attendues.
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

## 🖐 MF-04 — Après F-03 et F-04 : releases

1. `armature` : relire le diff, PR, fusion, release `v0.4.0`. La relecture **complète** attend
   MF-09, après un usage réel. Fusionner aussi la branche `feat/contract-example` de `platform`.
2. `dashboard-template-api` : PR, fusion, release ; image et chart publics ; noter les
   versions. **Fait** : release `v0.6.0`, version du chart (`Chart.yaml`) et `appVersion` à
   `0.6.0`. Image `ghcr.io/qbolliet/dashboard-template-api:0.6.0` (étiquette sans `v`), publique.
   Le chart n'était publié qu'en dépôt Helm HTTP (`chart-releaser`) : le job `publish-oci`
   de `release-chart.yml` (branche `ci/chart-oci`) ajoute la publication OCI sous
   `ghcr.io/qbolliet/charts/dashboard-template-api`. **À faire avant F-08** : fusionner cette
   branche, lancer le workflow « Release Helm Chart » à la main (`workflow_dispatch`, branche
   `main`) pour publier la version `0.6.0` sans nouvelle release, puis rendre le paquet public
   (GitHub → Packages → `charts/dashboard-template-api` → Package settings → visibilité).
3. Noms d'hôte choisis (**fait**) : API `dashboard-api`, soit
   `user-qbollietdgddi-dashboard-api.user.lab.sspcloud.fr` ; portail `dashboard-portal`, soit
   `user-qbollietdgddi-dashboard-portal.user.lab.sspcloud.fr`. Pour F-09 et F-11.
4. **Avant F-08**, accès à ArgoCD depuis Onyxia. Lancer le service VSCode avec un rôle
   Kubernetes `admin` sur le namespace, puis, dans son terminal (et non dans Claude Code) :

   ```bash
   read -rp "Utilisateur ArgoCD : " U; read -rsp "Mot de passe : " P; echo
   kubectl create secret generic argocd-cli-credentials \
     --from-literal=username="$U" --from-literal=password="$P"
   unset U P
   ```

   La saisie n'entre pas dans l'historique du shell. Les sessions F-08 à F-10 lisent ce Secret
   sans afficher ses valeurs.

---

## F-05 — `trade-analysis` : méthode et téléchargements définitifs

- **Modèle** : Opus · **Effort** : high · **Mode plan** : Oui · **Dépend de** : MF-01
- **Dépôt** : `trade-analysis`, branche `feat/production-start` · **Lancement** : `claude --add-dir ../tradestat --add-dir ../statflows --add-dir ../armature` depuis `trade-analysis`, en local (accès réseau à l'API publique d'Eurostat)
- **Après** : relire, commiter, PR, fusion **sans** la PR de release-please, puis F-06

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

Dépôt `trade-analysis`. Lis `CLAUDE.md`, `pyproject.toml`, `docs/exploitation.md`,
`config/base/parameters_{comtrade,eurostat,synthesis,baci,maintenance}.yml`,
`config/base/catalog.yml` (`clients.*`), `trade_analysis/steps/{downloads,synthesis}.py`,
`trade_analysis/io/registry_views.py`, `trade_analysis/methodology_sources.py`,
`../tradestat/FINALISATION_ARCHITECTURE.md`, `../tradestat/REVISION_ARCHITECTURE.md` (VD-08 et
sa note d'adoption), les CHANGELOG de `../tradestat` et `../statflows`.

VALEUR FOURNIE : la clé Comtrade du projet
(`COMTRADE_PREMIUM_INSTITUTIONNAL_SUBSCRIPTION_KEY`) est un abonnement premium
institutionnel : appels par jour illimités, 250 000 enregistrements par appel.

CONTEXTE : rien n'est en production. Elle démarrera avec ces réglages, sur des bases
vides. Les données `demo`, calculées par la version précédente, servent de recette.
Tout ce qui change une valeur ou une clé de registre doit donc entrer maintenant.

TRAVAIL
1. Dépendances : `tradestat` v0.3.0 (ou dernière v0.3.x) et `statflows` v0.6.0,
   `uv lock`. Si les étiquettes git des paquets se contredisent, applique le mécanisme déjà
   utilisé pour `dt-ducklake-manager`. Aucun import de `statflows.storage.ducklake` ne subsiste.
   Mets à jour les phrases du dépôt qui expliquent l'ancien blocage à v0.2.0 / v0.4.1.
2. SMAA corrigé, selon la note d'adoption de VD-08 :
   - `smaa_top_share` écrit dans `parameters_synthesis.yml` (propose 0,1, avec `smaa_k` = 50
     comme plafond ; JE DÉCIDE) ;
   - `smaa_top_share` digéré dans l'empreinte de la méthode SMAA ;
   - `tradestat.trade.aggregation.diagnostics` ajouté aux sources `synthesis` du verrou ;
   - `--accept synthesis` et `--bump coherence` : la recette `demo` doit montrer que seuls SMAA,
     consensus et cohérence sont recalculés.
3. Comtrade : abonnement passé en option de `clients.comtrade`
   (`subscription: premium_institutional`), à côté de la clé, avec un commentaire qui les lie : qui change de clé change cette valeur.
   Puis, avec 250 000 lignes par appel au lieu de 100 000, réexamine `products_step` (10
   aujourd'hui) : mesure sur les journaux ou les données `demo` la part des requêtes
   subdivisées et la durée d'un appel, estime la durée du rattrapage et propose une valeur ; JE
   DÉCIDE (la changer après le lancement ferait tout redemander ; si elle change, dis ce que
   `demo` redemandera). `MAX_RUNTIME` ajusté à cette mesure.
4. Comext, lots de produits (aujourd'hui `products_step: 1`, toute autre valeur refusée) :
   a. MESURE d'abord, sur l'API publique et sans dépasser 30 requêtes par minute : lots de 1,
      10, 25 et 50 codes NC8 d'un même chapitre, pour un grand et un petit déclarant. Relève la
      longueur d'URL, la taille, la durée, une éventuelle réponse asynchrone ou tronquée, et
      compare les lignes avec celles des requêtes unitaires. Estime aussi le nombre total de
      requêtes du périmètre de production, et la durée du rattrapage pour chaque taille.
   b. PRÉSENTE la mesure et ta recommandation ; JE DÉCIDE. Si les lots ne rendent pas
      exactement les mêmes lignes, garde 1 et passe à la suite.
   c. Implémentation : lots de codes d'un même chapitre, ordre produit-majeur conservé, clé de
      fragment par déclarant inchangée. Vérifie que les unités « partenaires » restent le
      couple déclarant × produit, qu'une réponse vide pour un des produits du lot est traitée
      comme aujourd'hui, et qu'une base déjà remplie par des requêtes unitaires, redemandée par
      lots à données égales, ne replanifie AUCUN partenaire (test).
   d. Budget de temps Comext : le plus long qui laisse au `daily` de quoi calculer les
      partenaires, publier et faire la maintenance avant son délai de 23 h.
5. Recette en un jour, test hors ligne : avec `--params`,
   `baci.REFRESH.MIN_INTERVAL_DAYS=0`, `synthesis.SYNTHESIS.CADENCE.MIN_INTERVAL_DAYS=0`,
   `synthesis.COHERENCE.CADENCE.MIN_INTERVAL_DAYS=0`, `maintenance.WEEKLY_DAY` et
   `maintenance.BACKUP.WEEKLY_DAY` sont bien pris en compte et n'entrent dans AUCUNE empreinte.
   Donne dans ton rapport la valeur exacte d'`extra-params` à utiliser en F-09.
6. Références du découpage : seules admises, les différences d'empreinte et de `revision` des
   points 2 à 4, justifiées dans `allowed_changes.yml`. Elles prouvent ici que rien d'autre n'a
   bougé ; le prompt suivant les retirera.

CRITÈRES D'ACCEPTATION
- `uv run pytest` complet (tests lents compris), `lint-imports`, `ruff check`,
  `kedro trade config-check` (base, cloud, demo, test), `render-argo --check`,
  `methodology check`, `armature chart sync --check`.
- Aucun changement des charts. S'il en faut un, signale-le : il impose une nouvelle version.
- Rapport : durée estimée du rattrapage, par source, avant et après ce prompt.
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

## F-06 — `trade-analysis` : `demo` isolé, instance configurable, alignement

- **Modèle** : Opus · **Effort** : high · **Mode plan** : Oui · **Dépend de** : F-05 (fusionné), MF-04
- **Dépôt** : `trade-analysis`, branche `feat/platform-contract` · **Lancement** : `claude --add-dir ../armature --add-dir ../platform --add-dir ../tradestat` depuis `trade-analysis`, en local
- **Après** : relire, commiter, PR, fusion **sans** la PR de release-please, puis F-07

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

Dépôt `trade-analysis`. Lis `CLAUDE.md`, `README.md`, `docs/`, `helm/README.md`,
`docs/template-deviations.md`, `.copier-answers.yml`, `.release-please-config.json`,
`.github/workflows/`, `config/`, `deploy/platform/`, `helm/trade-analysis-{pipeline,dashboard}/`,
`superset/README.md`, `tests/golden/split/`, `refactoring/`, `../armature/CHANGELOG.md` (v0.4.0),
`../armature/template/`, `../armature/.release-please-config.json`,
`../platform/docs/contrat-projet.md`, `../tradestat/FINALISATION_ARCHITECTURE.md` (FD-06 à FD-09).

CONTEXTE : rien n'est en production. `demo` n'est plus temporaire : il devient l'environnement de
recette permanent. Ce prompt ne change AUCUNE valeur calculée ni aucune empreinte de fraîcheur.

TRAVAIL
1. `armature` v0.4.0.
2. Instance configurable : bucket et point d'accès S3 lus dans l'environnement du pod par le
   résolveur `trade.env` (valeurs actuelles par défaut), dans `config/base` comme dans
   `config/demo`, les paramètres et le catalogue ; transmis par les charts ; namespace retiré de
   ce que l'image embarque. Prouve par un test que les empreintes de toutes les étapes sont
   identiques avant et après, et qu'un autre bucket donne les mêmes empreintes.
3. `demo` isolé : catalogue de service propre `demo_serving` (base et préfixe S3 distincts), au
   lieu du catalogue `serving` de la production. Tableau de bord, maintenance et sauvegardes
   suivent. Test : aucune base, aucun registre, aucun préfixe S3 n'est commun à `demo` et à
   `cloud`. Les textes qui présentent `demo` comme temporaire ou fictif sont corrigés : c'est un
   périmètre réduit de données réelles.
4. Fragment `deploy/platform/` au contrat : composants pipeline et tableau de bord (Superset),
   environnements `cloud` et `demo`, bases, rôles `trade_writer` et `trade_reader`, secrets.
   Superset lit avec le rôle de lecture seule. Le fragment passe la CI de `../platform` sans
   retouche.
5. Retrait des références du découpage : `tests/golden/split/`, `refactoring/`, leurs tests et
   leur job de CI. Avant, garde sous forme de tests ordinaires, s'ils n'existent pas déjà : les
   empreintes de fraîcheur de `cloud`, et les noms du contrat externe (catalogues, schémas,
   chemins, expériences, ressources Argo).
6. Alignement : `copier update` à blanc vers v0.4.0 ; adopte ce qui ne touche pas le contrat
   externe, justifie chaque refus dans `docs/template-deviations.md`.
7. Versions : release-please monte les deux `Chart.yaml` avec l'image, publication sur `v*` (fin
   des étiquettes `charts-v*`). Une release = une PR dans `platform`.
8. Documentation définitive : README, CLAUDE.md, `docs/`, `helm/README.md`, `superset/README.md`
   décrivent l'état ACTUEL (déploiement par `platform`, recette sur `demo`, changement de
   namespace), sans récit de migration.

CRITÈRES D'ACCEPTATION
- `uv run pytest` complet, `lint-imports`, `ruff check`, `render-argo --check`, `config-check`
  (base, cloud, demo, test), `methodology check`, `armature chart sync --check`, `helm template`
  des préréglages, `mkdocs build --strict`, `actionlint`.
- `grep -rn "qbollietdgddi"` : seulement des valeurs par défaut documentées, à lister.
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

## F-07 — `trade-analysis` : exposition des résultats au contrat

- **Modèle** : Sonnet · **Effort** : high · **Mode plan** : Oui · **Dépend de** : F-06 (fusionné)
- **Dépôt** : `trade-analysis`, branche `feat/expose-datasets` · **Lancement** : `claude --add-dir ../armature --add-dir ../platform --add-dir ../dashboard-template-api --add-dir ../tradestat` depuis `trade-analysis`, en local
- **Après** : MF-07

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

Dépôt `trade-analysis`. Lis `CLAUDE.md`, `config/{base,demo}/parameters_serving.yml`, le SQL de
service, `superset/README.md`, `docs/dashboards.md`, `deploy/platform/`, la page « Exposer ses
résultats » d'`../armature/docs/`, la documentation « Brancher un projet » de
`../dashboard-template-api/`, `../platform/docs/contrat-projet.md`,
`../tradestat/REVISION_ARCHITECTURE.md` (VD-03 à VD-06).

OBJECTIF : les résultats sont publiés au contrat de données, à côté des tables de Superset
(inchangées, Superset est conservé), et le fragment d'exposition est prêt pour `platform`. C'est
le DERNIER changement prévu de ce dépôt.

TRAVAIL
1. En mode plan, propose la liste des jeux exposés (scores de synthèse par niveau, métriques
   partenaires et réseau, flux redressés agrégés…) : source, clé, colonnes, libellés FR / EN,
   unités, hiérarchies (pays → région, SH6 → SH2), liens code → libellé, nom de schéma. JE
   VALIDE la liste et les libellés.
2. Déclarations dans les paramètres de service ; publication à la cadence existante, dans
   `cloud` comme dans `demo`.
3. Droits du rôle de lecture sur les nouveaux schémas, et fragment d'exposition des deux
   environnements, généré par `armature` et contrôlé en CI.
4. Tests en environnement `test` : jeux conformes, tables de Superset identiques.
   `docs/dashboards.md` : section « API ».
5. Un défaut d'`armature` rencontré ici se corrige DANS `armature`, sans contournement :
   décris-le et arrête-toi si une release d'`armature` est nécessaire.

CRITÈRES D'ACCEPTATION
- `uv run pytest` complet ; `config-check` ; `render-argo --check` ; `armature chart sync
  --check` ; contrôle du fragment par la CI de `../platform` ; `mkdocs build --strict`.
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

## 🖐 MF-07 — Après F-07 : release du projet

1. PR, CI verte, fusion, PR de release-please. Les deux charts et l'image sortent à la même
   version : c'est `<VERSION>` de F-09.
2. La relecture complète attend MF-09 : la recette peut encore demander un correctif.

---

## ✅ F-08 🔌 — `platform` : services définitifs (PostgreSQL, MLflow, Argo Workflows) (fait le 2026-12-19)

- **Modèle** : Opus · **Effort** : high · **Mode plan** : Oui · **Dépend de** : MF-04 (parallèle à F-05, F-06, F-07)
- **Dépôt** : `platform`, branche `feat/shared-services` — **session lancée depuis le service VSCode Onyxia**, `claude --add-dir ../trade-analysis --add-dir ../armature --add-dir ../tradestat`
- **Après** : MF-08 (rapport de la session)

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

Dépôt `platform`, depuis un service VSCode Onyxia. Lis `CLAUDE.md`, `README.md`, `docs/`,
`bootstrap/`, `instances/`, `services/`, `projects/trade-analysis/`,
`../trade-analysis/docker/Dockerfile`, `../trade-analysis/config/{base,demo}/catalog.yml`,
`../tradestat/FINALISATION_ARCHITECTURE.md`, `../tradestat/REFACTORING_ARCHITECTURE.md` (RD-18,
RD-19, RS-13, RS-14), la page « Contrat plateforme » d'`../armature/docs/`.

RÈGLES
- Ne JAMAIS afficher ni recopier la valeur d'un secret (clés seulement).
- Accès à ArgoCD : Secret `argocd-cli-credentials` du namespace (clés `username`, `password` ;
  s'il manque, demande-moi de le créer). Les valeurs passent directement du Secret à
  `argocd login user-qbollietdgddi-argo-cd.user.lab.sspcloud.fr --grpc-web`, par substitution de
  commande, sortie redirigée, sans `set -x` : jamais affichées ni écrites dans un fichier.
- Toute commande qui modifie le cluster ou les données est affichée en entier et CONFIRMÉE par
  moi avant exécution. Tu peux en regrouper plusieurs dans une seule demande si elles forment
  une étape cohérente.
- ArgoCD ne lit que ce qui est poussé : toute modification de `platform` passe par un diff que
  je relis, commite et pousse moi-même avant la synchronisation.
- Les anciens services Onyxia PostgreSQL et MLflow ne sont PAS supprimés ici.

OBJECTIF : des services définitifs, déclarés ici et réconciliés par ArgoCD, sur lesquels la
recette puis la production tourneront. Chacun s'active dans le fichier d'instance et ne contient
aucune valeur d'instance en dur.

ÉTAPES
0. INVENTAIRE, en lecture seule, puis ARRÊT. Je pense n'avoir RIEN en production (seulement
   des données `demo`) ; les documents plus anciens disent le contraire. Établis les faits :
   - releases Helm, `CronWorkflow` (suspendus ou non), `kedroEnv`, dernières exécutions ;
   - pour chaque base `comtrade`, `eurostat`, `vulnerabilities`, `serving`, `demo_*` : tables,
     nombre de lignes, dernier snapshot, taille ;
   - registres S3 : `trade/datasets/last_downloads/`, `trade/state/`, `trade/demo/` ; entrées
     marquées `"synthetic": true` ;
   - ressources que possède l'ancienne release (aucun secret partagé ne doit partir avec elle) ;
   - versions : CloudNativePG, PostgreSQL actuel, MLflow, Argo Workflows, et `pg_dump` dans
     l'image `ghcr.io/qbolliet/trade-analysis`.
   Propose ensuite le sort des données de production éventuelles. Règle absolue : un catalogue
   et ses registres S3 sont conservés ou supprimés ENSEMBLE, sinon un registre « à jour »
   désignerait une base vide. Par défaut : données brutes non fictives et volumineuses
   migrées ; résultats calculés supprimés avec leur état, et recalculés. JE DÉCIDE.
1. Remplacement de l'application racine selon `docs/amorcage.md` : nouvelle racine appliquée,
   anciennes Applications `trade-analysis-*` retirées sans cascade (jamais synchronisées),
   ancien dossier `apps/` supprimé du dépôt. Aucun projet n'est synchronisé.
2. Manifestes (poussés par moi, synchronisation manuelle d'abord) :
   - PostgreSQL : `Cluster` CloudNativePG, version majeure inférieure ou égale à celle de
     `pg_dump` dans l'image ; stockage dimensionné pour la production complète ; sauvegarde
     continue vers S3 par le mécanisme qui convient à la version de l'opérateur ;
     `ScheduledBackup` quotidien ; rôles et bases tirés des déclarations des projets, plus ceux de
     MLflow, avec `databaseReclaimPolicy: retain` ;
   - MLflow : chart épinglé, métadonnées dans la base `mlflow`, artefacts sur S3, Service interne
     stable ;
   - Argo Workflows : contrôleur namespacé épinglé à la version actuelle, compte de service
     `workflow` et ses droits inclus ;
   - Applications en `selfHeal`, SANS `prune` ni finaliseur de cascade ; `AppProject` étendu aux
     seules sources nécessaires ; CI verte, instances fictives comprises.
3. Secrets : donne-moi les commandes qui tirent chaque mot de passe une seule fois et le
   placent sous les formes attendues, sans l'afficher (clés `username` / `password` pour
   l'opérateur et l'API, clés `PG*` et `MLFLOW_*` pour le projet). Écriture pour le pipeline,
   lecture seule pour Superset et l'API.
4. Déploiement de PostgreSQL et de MLflow, puis contrôle : connexion avec chaque rôle depuis un
   pod, écriture refusée au rôle de lecture, expérience MLflow d'essai avec artefact.
5. Copie des données : anciennes planifications SUSPENDUES définitivement d'abord (deux
   instances ne doivent jamais entretenir les mêmes fichiers S3). `pg_dump` / `pg_restore` de
   `demo_eurostat`, `demo_comtrade`, `demo_vulnerabilities` et des bases de production retenues à
   l'étape 0 ; propriétaires remappés. `demo_serving` est créée vide : la publication la remplira.
   Nombre de lignes et snapshot courant identiques avant et après. Les anciens runs MLflow ne
   sont PAS migrés.
6. Sauvegarde : un `Backup` réussi, restauré dans un `Cluster` temporaire, une table comparée,
   cluster temporaire supprimé.
7. Argo Workflows, en dernier : retrait du service Onyxia, synchronisation du nouveau
   contrôleur, `Workflow` d'essai réussi avec le compte `workflow`. Si cela résiste, remets le
   service Onyxia, déclare-le comme service externe dans l'instance, note pourquoi dans son
   README, et passe à la suite : ce point ne bloque rien.
8. Documentation : README des services, runbook de sauvegarde et de restauration avec les
   commandes réellement exécutées, secrets attendus, état réel dans `README.md`.

CRITÈRES D'ACCEPTATION
- Inventaire présenté AVANT toute modification ; sort des données décidé par moi.
- Applications de services `Synced` / `Healthy` ; sauvegarde restaurée ; copies identiques.
- Rapport : ce que F-09 doit savoir (noms de secrets, données conservées, écarts).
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

## 🖐 MF-08 — Après F-08 : rapport, actions avant la recette

F-08 a été fait le 2026-12-19. Les PR #3 à #5 de `platform` sont fusionnées ; la PR de la
branche `feat/argo-ui-and-runbooks` reste à fusionner (point 1 ci-dessous). Cette section est
le rapport de F-08 que lit F-09. Aucune valeur de secret n'y figure.

### Services en place

| Service | Version | Application ArgoCD | Remarques |
|---|---|---|---|
| ArgoCD | v3.6.2 (chart inseefrlab `argo-cd` 3.5.0, release `argocd`) | racine `platform`, automatique sur `main` | réinstallé. Santé des Ingress forcée à « Healthy » (`ingress.publishesStatus: false` dans l'instance) : le contrôleur d'Ingress du SSP Cloud ne publie aucune adresse |
| PostgreSQL | PostgreSQL 17.12, `Cluster` `postgresql` (Service `postgresql-rw`), opérateur CloudNativePG 1.30.1 commun au cluster | `service-postgresql`, automatique (`selfHeal`, sans `prune`) | 10 bases en `databaseReclaimPolicy: retain` ; rôles `trade_writer`, `trade_reader`, `mlflow` |
| MLflow | 3.17.2 | `service-mlflow`, automatique | métadonnées dans la base `mlflow`, artefacts sous `s3://<bucket>/platform/mlflow/`, Service interne `mlflow:5000`, authentification basique. Exécuteur de tâches du serveur désactivé (mémoire) |
| Argo Workflows | contrôleur v3.6.10 (chart argo-helm 0.45.20), namespacé | `service-argo-workflows`, manuel, automatique dès la fusion du point 1 | compte `workflow` recréé avec les mêmes droits. Sans interface web (point 4) |

Anciens services Onyxia **toujours en marche** : PostgreSQL `postgresql-cnpg-82431`
(PostgreSQL 18.6) et MLflow `mlflow-284750`. Les anciennes planifications du pipeline sont
suspendues. La suppression des deux services attend F-10. Le service Argo Workflows
`argo-workflows-470615` a été désinstallé, avec son interface web et son Ingress.

### Secrets en place

| Secret | Type, clés | Usage |
|---|---|---|
| `trade-postgres-credentials` | Opaque : `PGHOST` (`postgresql-rw`), `PGPORT`, `PGUSER` (`trade_writer`), `PGPASSWORD`, `PGDATABASE` (`postgres`), `PGADMINUSER` (`trade_writer`) | pipeline ; le tableau de bord n'en lit que `PGHOST` et `PGPORT`. Même mot de passe que `trade-writer-password`. `PGADMINPASSWORD` est retiré : `armature` lit `PGPASSWORD` |
| `trade-writer-password` | basic-auth `username` / `password`, label `cnpg.io/reload` | rôle `trade_writer`, propriétaire des 8 bases du projet |
| `trade-reader-password` | basic-auth, label `cnpg.io/reload` | rôle `trade_reader`, lecture seule (Job de droits de `platform`) ; Superset |
| `trade-mlflow-credentials` | Opaque : `MLFLOW_TRACKING_URI` (`http://mlflow:5000`), `MLFLOW_TRACKING_USERNAME` (`trade-analysis`), `MLFLOW_TRACKING_PASSWORD` | pipeline. Utilisateur MLflow `trade-analysis` : `READ` par défaut, `MANAGE` sur ses expériences |
| `trade-s3-credentials` | inchangé | pipeline, tableau de bord |
| `mlflow-admin`, `mlflow-database`, `platform-s3-credentials` | services de la plateforme | hors projet |

Une rotation remplace ensemble `trade-writer-password` et `trade-postgres-credentials`.
Procédures : `platform/bootstrap/secrets.md`.

### Données

- **Copiées** depuis l'ancien PostgreSQL : `demo_eurostat` (snapshot 108, 44 tables),
  `demo_comtrade` (67, 50 tables), `demo_vulnerabilities` (43, 42 tables). Statistiques DuckLake
  et empreintes md5 identiques avant et après. Objets possédés par `trade_writer`, lus par
  `trade_reader`.
- **Conservés** sur S3 : registres `trade/demo/state/` (136 objets), données
  `trade/demo/datasets/` (487 objets), caches `cepii`, `unsd` et `structures`.
- **Créées vides** : `eurostat`, `comtrade`, `vulnerabilities`, `serving`, `demo_serving`.
- **Supprimés** (22 objets, restes de production sans catalogue) :
  `trade/datasets/last_downloads/comtrade.json`, `trade/datasets/comtrade/`,
  `trade/vulnerabilities/`.
- **Laissés en place, à traiter en F-10** : `trade/datasets/serving/` (voir plus bas).
- Anciens runs MLflow non migrés.

### Sauvegarde

- Sauvegarde de base quotidienne (`ScheduledBackup`) et archivage continu des WAL vers
  `s3://<bucket>/platform/postgresql`, par `spec.backup.barmanObjectStore`. Le plugin Barman
  Cloud est inutilisable : le namespace n'a pas le droit de créer un `ObjectStore`.
- Restauration essayée le 2026-12-19 dans un `Cluster` temporaire, supprimé ensuite : sauvegarde
  de base de 11:13 et WAL jusqu'à 12:43 rejoués (timeline 2), trois catalogues `demo_*`
  identiques à la source, expérience MLflow d'essai présente.
- Runbook : `platform/docs/sauvegarde-restauration.md` (contrôle de l'état, essai de
  restauration joué, deux procédures non jouées).

### Contrôles réussis

- `trade_writer` écrit. `trade_reader` lit les tables de `trade_writer`, y compris celles des
  schémas créés ensuite, mais ne peut ni créer, ni insérer, ni supprimer, ni lire les tables de
  MLflow. `mlflow` ne lit aucune table du projet.
- MLflow : sans identifiants, 401 ; avec `trade-analysis`, 403 sur l'administration ;
  expérience d'essai et artefact enregistrés ; `/health` répond par l'adresse publique.
- Argo Workflows : `Workflow` d'essai à deux étapes réussi sous le compte `workflow`, avec
  passage d'un paramètre de sortie. `CronWorkflow` et `WorkflowTemplate` existants conservés.

### Actions manuelles avant F-09

1. **`platform`** : fusionner la PR de `feat/argo-ui-and-runbooks` (runbook de sauvegarde,
   secrets des services, option d'interface Argo). La racine se synchronise seule :
   `service-argo-workflows` passe en automatique, sans changement de ressources. Le pré-vol de
   F-09 le vérifie.
2. **Demande aux administrateurs du SSP Cloud, à envoyer dès maintenant** (délai de réponse
   inconnu) :
   - les droits de créer, lire et modifier `objectstores.barmancloud.cnpg.io` pour le rôle
     `admin` du namespace ;
   - la date prévue du passage de l'opérateur CloudNativePG en 1.31.0.

   Motif : 1.31.0 supprime `spec.backup.barmanObjectStore`, seul mécanisme de sauvegarde
   utilisable aujourd'hui. L'opérateur est commun au cluster : sa montée de version ne dépend pas
   du projet, et la sauvegarde s'arrêterait avec elle. Dès les droits obtenus, un diff de
   `platform` passe la sauvegarde au plugin. Ce point ne bloque pas F-09.
3. **`trade-analysis`** : la release de MF-07 doit partir de `main` au-delà de `8fefb04`. Elle
   corrige deux écarts relevés dans l'ancienne copie `platform/projects/trade-analysis/` :
   - Superset y lit le catalogue avec `trade-postgres-credentials` (`readerSecret`), donc avec le
     rôle d'écriture ; `main` le fait lire par `trade_reader` (`5a7c675`) ;
   - `demo` y publie dans `serving` ; `main` le fait publier dans `demo_serving`, sous
     `trade/demo/datasets/serving/` (`1937c9e`).

   L'étape 1 de F-09 remplace la copie : rien d'autre à faire. Faire aussi `git pull` dans le
   clone de `trade-analysis` du service VSCode, resté en retard sur `origin/main`.
4. **Décider : interface web Argo pour suivre la recette** (facultatif).
   - Oui : ajouter `host: argo-workflows` sous `services.argo-workflows` dans
     `platform/instances/ssp-cloud/instance.yaml`, commiter, pousser. Ce sera le premier essai
     réel de l'option : si le serveur ne démarre pas, son rôle est à élargir. Connexion par jeton
     Kubernetes : `platform/services/argo-workflows/README.md`.
   - Non : suivi par `kubectl get workflows` et par l'interface d'ArgoCD.
5. **Décider : expérience MLflow d'essai** `trade-analysis-essai-plateforme` (id 1). La garder,
   comme trace de l'essai et de la restauration, ou la supprimer depuis l'interface MLflow avec
   le compte administrateur (`mlflow-admin`). Par défaut, elle est gardée.

### À traiter pendant F-09 (par la session, avec confirmation)

- **Étape 2, ressources Argo appliquées à la main, sans propriétaire** :
  - `WorkflowTemplate` `trade-pipeline-transition` et `CronWorkflow` suspendu
    `trade-pipeline-transition-daily` : à supprimer ;
  - `WorkflowTemplate` `trade-pipeline` (annotation `kedro-env: demo`) : il porte le nom du modèle
    de l'environnement `cloud`. À supprimer, l'environnement `cloud` le recréera en F-10 ;
  - l'Application `trade-analysis-pipeline-cloud` actuelle affiche « Healthy » à tort, faute de
    synchronisation, et ses `CronWorkflow` `daily` et `weekly` sont absents. Ne pas s'y fier, ne
    pas la synchroniser : aucun objet `cloud` en F-09.
- **Pré-vol** : condition `ContinuousArchiving` du `Cluster` et sauvegarde du jour, selon le
  runbook de sauvegarde.

### À traiter en F-10

- **`trade/datasets/serving/`** (968 objets, 567 Mo) appartient à l'ancien catalogue `serving`
  de l'ancien serveur, qui n'est pas copié. Le nouveau `serving`, vide, publiera sous **ce même
  chemin** dès la première `weekly` de production (`config/base/catalog.yml` de
  `trade-analysis`). À l'étape 1 de F-10, avant le lancement : supprimer ces fichiers et
  l'ancien catalogue `serving` ensemble, ou changer de chemin. Sinon deux catalogues
  entretiendraient le même préfixe.
- **Anciennes bases `demo_*`** de l'ancien serveur : elles désignent les mêmes fichiers S3 que
  les copies. Elles ne doivent plus jamais être écrites ni maintenues. À l'arrêt de l'ancien
  serveur, supprimer les bases **sans toucher** à `trade/demo/datasets/`, qui appartient
  désormais aux nouveaux catalogues.
- **Mot de passe de la base de l'ancien MLflow** (`mlflow-284750`) : apparu dans une sortie de
  session pendant F-08. Sans objet une fois le service supprimé ; vérifier que son secret part
  avec lui.

### Avant d'accueillir un autre projet sur l'instance

- `CONNECT` reste accordé à `PUBLIC` sur chaque base : `trade_reader` peut se connecter aux
  bases de MLflow, sans rien y lire. Ajouter `REVOKE CONNECT … FROM PUBLIC` au Job de droits de
  `platform/services/postgresql/` avant qu'un autre projet partage le serveur.

### Écarts acceptés, non traités

- **Fonctions GenAI côté serveur de MLflow indisponibles** (évaluateurs, optimisation de
  prompts). L'exécuteur de tâches du serveur est désactivé : ses 7 processus d'environ 250 Mi
  dépassaient la limite de mémoire. Le projet ne s'en sert pas. Pour les rétablir : relever la
  limite et retirer `MLFLOW_SERVER_ENABLE_JOB_EXECUTION` (`platform/services/mlflow/`).
- **`CronWorkflow` `duties-data-collection`** d'un autre projet, qui utilise aussi le compte
  `workflow` : il n'a plus d'horaire et n'a rien lancé depuis le 2026-11-23. Il n'appartient pas
  à ce projet.

---

## F-09 🔌 — Recette d'une journée : pipeline, Superset, API

- **Modèle** : Opus · **Effort** : high · **Mode plan** : Oui · **Dépend de** : MF-07, MF-08
- **Dépôt** : `platform`, branche `feat/recette` (+ `trade-analysis`, branche `docs/recette`) — **session lancée depuis le service VSCode Onyxia**, `claude --add-dir ../trade-analysis --add-dir ../dashboard-template-api --add-dir ../armature --add-dir ../tradestat`
- **Après** : MF-09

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

Dépôts `platform` et `../trade-analysis`, depuis un service VSCode Onyxia. Lis les deux
`CLAUDE.md`, `README.md`, `docs/`, `instances/`, `projects/trade-analysis/`, `services/`,
`../trade-analysis/docs/{exploitation,supervision,dashboards}.md`,
`../trade-analysis/deploy/platform/`, la documentation « Brancher un projet » et les valeurs du
chart de `../dashboard-template-api/`, `../tradestat/FINALISATION_ARCHITECTURE.md` (FD-01 à FD-08),
la section « MF-08 » de `../tradestat/FINALISATION_PROMPTS.md` (rapport de F-08).

VALEURS FOURNIES (demande-les si elles manquent) : `<VERSION>` de `trade-analysis` (MF-07) ;
version de l'API (MF-04 : `0.6.0` pour le chart, l'image et la release) et nom d'hôte de l'API
(MF-04, point 3 : nom court `dashboard-api`) ; `<EXTRA_PARAMS>` = valeur donnée par le rapport de F-05 ;
rapport de F-08 (section « MF-08 » : secrets, données conservées, points à traiter pendant la
recette).

RÈGLES
- Ne JAMAIS afficher ni recopier la valeur d'un secret (clés seulement).
- Accès à ArgoCD : Secret `argocd-cli-credentials` du namespace (clés `username`, `password` ;
  s'il manque, demande-moi de le créer). Les valeurs passent directement du Secret à
  `argocd login user-qbollietdgddi-argo-cd.user.lab.sspcloud.fr --grpc-web`, par substitution de
  commande, sortie redirigée, sans `set -x` : jamais affichées ni écrites dans un fichier.
- Toute commande qui modifie le cluster ou les données est affichée en entier et CONFIRMÉE par
  moi avant exécution. Tu peux en regrouper plusieurs dans une seule demande si elles forment
  une étape cohérente.
- ArgoCD ne lit que ce qui est poussé : toute modification de `platform` passe par un diff que
  je relis, commite et pousse moi-même avant la synchronisation.
- Pas de CLI `argo` dans le pod : on soumet un `Workflow` par `kubectl create -f`, avec
  `workflowTemplateRef`, `entrypoint`, `arguments` et `activeDeadlineSeconds`.
- La production (`cloud`) n'est PAS lancée ici : elle attend mes relectures.

OBJECTIF : prouver EN UN JOUR, sur `demo`, que la version finale fait ce qu'elle doit, de la
source jusqu'à Superset et à l'API. Aucune période d'observation.

PRINCIPE DES PASSES : avant chaque passe, écris le nombre d'unités attendu par étape, calculé
en lecture seule à partir des registres. Après, compare-le à `freshness/units_planned`. Un écart
est expliqué par une preuve (registre, snapshot) ou arrête la recette. Pendant qu'un workflow
tourne, avance sur l'étape suivante possible au lieu d'attendre.

ÉTAPES
1. Projet : `../trade-analysis/deploy/platform/` copié TEL QUEL dans `projects/trade-analysis/`,
   environnement `demo` activé dans l'instance. Toute retouche nécessaire est un défaut du
   contrat, à corriger à sa source. Pré-vol : services `Healthy`, secrets (clés), image et charts
   accessibles.
2. Suppression de l'ancienne release Helm du pipeline et de l'ancien Superset (liste montrée
   avant ; ni secret partagé ni compte de service).
3. PASSE 1 — nouvelle version sur données existantes, avec `<EXTRA_PARAMS>` (intervalles
   minimaux à 0, maintenance et sauvegarde au jour courant).
   - `daily` : téléchargement incrémental ; partenaires à zéro unité hors données réellement
     modifiées, même si Comext est redemandé par lots ; publication dans `demo_serving` ;
     maintenance lourde et sauvegarde exécutées.
   - `weekly` : BACI et réseau à zéro hors données modifiées ; synthèse limitée à SMAA et aux
     consensus ; cohérence des contextes touchés. Plus aucun score SMAA constant sur un groupe
     accepté (requête SQL).
4. PASSE 2 — idempotence et propagation d'une révision. Invalide un périmètre étroit
   (`kedro trade invalidate-freshness -e demo`, `--dry-run` d'abord), par exemple une métrique
   partenaire pour un déclarant et un préfixe de produit, et un millésime BACI ou une méthode de
   synthèse. Puis `daily` et `weekly`, avec `<EXTRA_PARAMS>`. Attendu : le périmètre invalidé
   est recalculé, l'aval suit ce que ses curseurs détectent (une valeur identique peut ne rien
   propager : dis-le d'avance), et TOUT LE RESTE est à zéro. Compare un échantillon de valeurs
   avant et après : identiques.
5. Superset : composant tableau de bord synchronisé sur `demo_serving`, lecture par le rôle de
   lecture seule. Le Job d'import réussit et chaque graphique rend des données. Je le parcours et
   je valide.
6. API : service activé dans l'instance (chart OCI épinglé, fragment d'exposition du projet,
   Redis, Ingress, origine CORS du futur portail). Une requête GraphQL par jeu exposé, un export,
   et le rechargement après une publication. Vérifie aussi que l'instance se rend sans erreur avec
   l'API désactivée.
7. BILAN, tableau à me présenter :
   - toutes les tâches `Succeeded`, `health: ok` ou avertissement expliqué ;
   - unités planifiées = unités attendues, aux deux passes ;
   - maintenance lourde, `pg_dump` vers S3 et sauvegarde CloudNativePG réussis ;
   - Superset validé par moi, API vérifiée ;
   - durée et mémoire maximale par tâche ; ce que cela laisse prévoir pour la production.
8. Au repos : planifications de `demo` suspendues ; Superset et l'API restent sur `demo`
   jusqu'à la production.
9. Écrits, sans récit d'historique : `../trade-analysis/docs/exploitation.md` (recette d'une
   version en un jour, avec la commande exacte), `docs/` de `platform` (montée de version,
   recette, exposition d'un projet).

EN CAS D'ÉCHEC : diagnostique, propose le correctif dans le bon dépôt, et reprends à la passe en
échec, pas au début. Une nouvelle version passe par moi (commit, push, release).

CRITÈRES D'ACCEPTATION
- Bilan complet ; dossier du projet copié sans retouche ; aucun objet `cloud` déployé.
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

## 🖐 MF-09 — Après la recette : les trois grandes relectures

1. Fusionner les documents de F-09 dans les deux dépôts.
2. 📖 **`armature` est définitif et vient de servir à un projet réel : le relire.**
3. 📖 **`dashboard-template-api` est définitif : le relire.**
4. 📖 **`trade-analysis` est définitif : le relire.**
5. **`tradestat`** est déjà relu. Un doute apparu pendant la recette se traite ici : c'est la
   dernière occasion de corriger une formule sans recalculer la production.
6. Corrections éventuelles : PR, release, montée de version. Si une valeur calculée change,
   rejouer la passe `weekly` sur `demo` (`docs/exploitation.md`). Puis F-10.

---

## F-10 🔌 — 🎯 Lancement de la production, arrêt des anciens services

- **Modèle** : Opus · **Effort** : high · **Mode plan** : Oui · **Dépend de** : MF-09, relecture de `tradestat` terminée
- **Dépôt** : `platform`, branche `feat/production` — **session lancée depuis le service VSCode Onyxia**, `claude --add-dir ../trade-analysis --add-dir ../dashboard-template-api --add-dir ../tradestat`. **L'étape 4 est irréversible.**
- **Après** : MF-10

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

Dépôt `platform`, depuis un service VSCode Onyxia. Lis `CLAUDE.md`, `README.md`, `docs/`,
`instances/`, `services/`, `projects/trade-analysis/`, `../trade-analysis/docs/exploitation.md`,
`../trade-analysis/docs/supervision.md`, `../tradestat/FINALISATION_ARCHITECTURE.md`, la section
« MF-08 » de `../tradestat/FINALISATION_PROMPTS.md` (points à traiter en F-10).

RÈGLES
- Ne JAMAIS afficher ni recopier la valeur d'un secret (clés seulement).
- Accès à ArgoCD : Secret `argocd-cli-credentials` du namespace (clés `username`, `password` ;
  s'il manque, demande-moi de le créer). Les valeurs passent directement du Secret à
  `argocd login user-qbollietdgddi-argo-cd.user.lab.sspcloud.fr --grpc-web`, par substitution de
  commande, sortie redirigée, sans `set -x` : jamais affichées ni écrites dans un fichier.
- Toute commande qui modifie le cluster ou les données est affichée en entier et CONFIRMÉE par
  moi avant exécution. Tu peux en regrouper plusieurs dans une seule demande si elles forment
  une étape cohérente.
- ArgoCD ne lit que ce qui est poussé : toute modification de `platform` passe par un diff que
  je relis, commite et pousse moi-même avant la synchronisation.
- Pas de CLI `argo` dans le pod : on soumet un `Workflow` par `kubectl create -f`, avec
  `workflowTemplateRef`, `entrypoint` et `activeDeadlineSeconds`.

Commence par me faire confirmer : recette validée, relectures terminées, version à déployer.

ÉTAPES
1. Pré-vol : services `Healthy`, sauvegarde du jour réussie, secrets (clés), bases de production
   et registres S3 cohérents avec la décision prise à l'inventaire (vides ensemble, ou migrés
   ensemble), aucun registre marqué `"synthetic": true`. Préfixe `trade/datasets/serving/`
   libéré de l'ancien catalogue `serving` avant toute publication (MF-08).
2. Lancement : environnement `cloud` activé dans l'instance (diff, push par moi),
   synchronisation, soumission d'une `daily`. Après quelques minutes : les deux sources écrivent,
   les registres avancent, et les catalogues sont bien ceux de production. Puis `automated` +
   `selfHeal` + `prune` et planifications actives.
3. Restitution : Superset et l'API passent sur la production dès qu'une `weekly` a publié ses
   tables ; d'ici là ils restent sur `demo`. Prépare ce changement (une ligne dans l'instance) et
   documente-le, sans l'appliquer avant que les données existent.
4. ARRÊT DES ANCIENS SERVICES
   a. Inventaire en lecture seule, avec nom exact et taille : anciens services Onyxia PostgreSQL
      et MLflow (et Argo Workflows s'il a été remplacé), leurs volumes, anciens workflows et
      modèles, objets `demo_dashboard` de l'ancien catalogue `serving`, secrets que plus rien ne
      référence. Les anciennes bases `demo_*` partent sans leurs fichiers S3 : `trade/demo/datasets/`
      appartient aux nouveaux catalogues.
   b. Contrôle : rien de ce que lisent `cloud` et `demo` ne figure dans la liste ; sinon, ARRÊT.
   c. UNE confirmation de ma part sur la liste complète, puis suppression. Dump final des
      anciennes bases sur S3 avant l'arrêt de l'ancien PostgreSQL. Ne supprime jamais un objet
      absent de la liste. Les services que tu ne peux pas supprimer par Helm me sont indiqués pour
      l'interface Onyxia.
   d. Vérification : production et `demo` inchangés, hors exécutions planifiées.
5. Documentation définitive : README (état réel), runbooks (ajouter un projet, exposer un projet,
   monter de version, revenir en arrière par `git revert`, restaurer, créer une instance, changer
   de namespace). Plus aucune mention des anciens services ni d'un identifiant de plan.

CRITÈRES D'ACCEPTATION
- Production `Synced` / `Healthy` et en téléchargement ; CI verte.
- Rapport : nombre de requêtes restantes et date de fin estimée du rattrapage, par source.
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

## 🖐 MF-10 — Contrôle du lendemain, dépôt `portal`

1. **Le lendemain matin, dix minutes** : la `daily` de 01:00 s'est terminée d'elle-même (et non
   par le délai de 23 h), `publish_serving` a tourné, et `coverage/eta_days` baisse dans MLflow.
   Avec la clé institutionnelle, aucun quota journalier n'est atteint : l'arrêt sur quota de
   F-01 n'est prouvé que par ses tests.
2. **Template frontend** (possible dès maintenant, sans attendre F-10) :
   `qb-templatization` a 140 commits d'avance sur `main`, et « Use this template » part de
   `main`. La fusionner d'abord (PR, CI verte).
3. Créer **`portal`** par **Use this template** (pas de fork), le cloner à côté des autres, et
   noter l'URL de l'API.

**Contrôles en tâche de fond, qui ne bloquent aucun prompt :**

| Quand | Regarder | Si ce n'est pas bon |
|---|---|---|
| première `weekly` (samedi 02:00), ou soumise à la main dès que 2025 est complète dans Comtrade | BACI, réseau et synthèse réussis à l'échelle réelle ; `memory/peak_mb` loin de la limite du pod | relever la machine dans `argo.yml`, republier, relancer |
| juste après | Superset et l'API passés de `demo` à la production (une ligne, F-10) | rester sur `demo` |
| premier dimanche | maintenance lourde et sauvegarde réussies | lire le run `trade-00-maintenance` |
| `coverage/eta_days` à 0 pour une source | rattrapage terminé : toutes les années sont traitées à la `weekly` suivante | relancer une `weekly` |

---

## F-11 — Portail : instance du template frontend

- **Modèle** : Sonnet · **Effort** : high · **Mode plan** : Oui · **Dépend de** : MF-10
- **Dépôt** : `portal` ; diff préparé dans `../platform`, branche `feat/portal` · **Lancement** : `claude --add-dir ../dashboard-template-frontend --add-dir ../dashboard-template-api --add-dir ../trade-analysis --add-dir ../armature --add-dir ../platform --add-dir ../tradestat` depuis `portal`, en local
- **Après** : MF-11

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
  fermée (imports, renommages, report d'un motif) et exécution de tests ou de contrôles →
  `sonnet`, effort `low` à `medium`. La conception, les arbitrages, les invariants subtils
  et la relecture finale restent à la session.
- Un sous-agent démarre sans ce prompt : donne-lui les fichiers à lire et les règles qui
  s'appliquent à sa tâche (conventions de code, aucun commit). Vérifie son travail avant de
  t'y fier.

Dépôt `portal`, instance du template `dashboard-template-frontend`. Lis `CLAUDE.md`,
`AGENTS.md`, `README.md`, `DESIGN_SYSTEM.md`, `config/`, la documentation du template
(installation, branchement de l'API, pages du manifeste), `../dashboard-template-api/schema.graphql`
et sa documentation, `../trade-analysis/docs/dashboards.md` (jeux exposés),
`../platform/README.md`, `../platform/docs/`, `../platform/services/`,
`../tradestat/REVISION_ARCHITECTURE.md` (VD-06). La compétence `dashboard-api-client` est disponible.

VALEURS FOURNIES (demande-les si elles manquent) : URL de l'API en service (MF-04 : `dashboard-api`),
nom d'hôte du portail (MF-04 : nom court `dashboard-portal`).

OBJECTIF : un portail multi-projets dont la première section présente les vulnérabilités du
commerce international, alimenté par l'API réelle et déployable par `platform`. Les
prévisions du PIB et des finances publiques s'y ajouteront comme d'autres sections. Superset
reste en service à côté : il n'est pas remplacé.

TRAVAIL
1. Identité du site et section « Commerce international — vulnérabilités » : pages construites
   sur les jeux exposés (tableaux, graphiques, filtres, export), aux libellés lus dans les
   métadonnées. En mode plan, propose les pages ; JE VALIDE. Vise les usages du tableau de bord
   Superset actuel. L'API peut encore servir les données `demo` si la production n'a pas publié
   de résultats : les pages ne doivent dépendre ni de l'environnement ni d'une année fixe.
2. Configuration au démarrage (URL de l'API lue dans un fichier servi depuis un ConfigMap)
   plutôt qu'une image par environnement.
3. Image non privilégiée et chart Helm minimal ; workflows de publication ; documents de travail
   et exemples du template retirés de l'instance.
4. Diff dans `../platform` : service `portal`, facultatif, activé dans l'instance (chart,
   valeurs, Ingress), origine CORS de l'API, rendu en CI avec et sans le portail, page
   « Ajouter la section d'un projet ».
5. README : ajouter la section d'un nouveau projet.

CRITÈRES D'ACCEPTATION
- Lint, tests et e2e du template verts ; image construite ; `helm template` ; pages vérifiées
  contre l'API en service ; CI de `platform` verte avec le diff.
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

## 🖐 MF-11 — Déploiement du portail, deux dernières relectures

1. `portal` : PR, fusion, release ; image et chart publics.
2. `platform` : reporter les versions publiées, PR, CI verte, fusion, synchronisation.
3. Parcourir le portail : pages, filtres, exports, données identiques à celles de Superset.
4. 📖 **`platform` est définitif : le relire.**
5. 📖 **`portal` est définitif : le relire.**

---

## F-12 — Clôture : documents archivés

- **Modèle** : Sonnet · **Effort** : medium · **Mode plan** : Non · **Dépend de** : MF-11
- **Dépôt** : `trade-analysis`, branche `docs/history` (+ `tradestat`, branche `docs/close`) · **Lancement** : `claude --add-dir ../tradestat --add-dir ../armature --add-dir ../platform` depuis `trade-analysis`, en local
- **Après** : MF-12

````text
Dépôts `trade-analysis` et `../tradestat`. Les dépôts ont été relus et sont définitifs :
NE MODIFIE NI CODE, NI CONFIGURATION, NI TEST, sauf ce qui est listé ici.

TRAVAIL
1. Déplace de `../tradestat` vers `docs/history/` (hors navigation du site) :
   `REFACTORING_ARCHITECTURE.md`, `REFACTORING_PROMPTS.md`, `REVISION_ARCHITECTURE.md`,
   `REVISION_PROMPTS.md`, `FINALISATION_ARCHITECTURE.md`, `FINALISATION_PROMPTS.md`. Ajoute un
   court index : statut « réalisé », date, et ce qui reste à faire (R-13, et la section « Et
   ensuite » de `FINALISATION_PROMPTS.md`). Corrige les liens internes.
2. `../tradestat` : supprime ces fichiers et `refactoring/`, après avoir vérifié qu'aucun test ni
   workflow ne les lit. Conserve `tests/golden/api-tradestat.json`, `tools/api_snapshot.py` et le
   site. `CLAUDE.md` et `README.md` ne renvoient plus à ces fichiers.
3. Recherche, dans `trade-analysis`, `tradestat`, `armature` et `platform`, les références mortes
   et les identifiants de plan (`R-12`, `K-18`, `E-04`, `F-06`, `RARCH`, `VARCH`, `FARCH`…) hors
   `docs/history/`. Dans `armature` et `platform`, liste-les sans rien modifier.

CRITÈRES D'ACCEPTATION
- `uv run pytest` vert dans `tradestat` ; `mkdocs build --strict` dans les deux dépôts.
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

## 🖐 MF-12 — Fin de parcours

1. Commits, PR et fusion dans les deux dépôts (commits `docs:` / `chore:`, aucune release).
2. `git worktree remove ../tradestat-pre-split` (l'étiquette `pre-split` reste sur GitHub).
3. Descriptions et sujets GitHub, liens croisés des README.
4. Supprimer les branches locales et distantes fusionnées.

---

## Et ensuite

Rien de ce qui suit n'est à préparer davantage : les prompts ci-dessus laissent les dépôts
prêts. Les prompts correspondants s'écriront le moment venu, quand les réponses seront connues.

### Déployer depuis GitLab

GitHub reste la source et garde sa chaîne complète. GitLab n'est qu'un second déploiement :

1. Miroirs GitLab de `platform` et de `trade-analysis` (et des autres si nécessaire).
2. Une seconde instance dans `platform` (`instances/<gitlab>/`) : adresse du dépôt GitLab, Superset
   activé, API et portail désactivés. Images et charts viennent toujours de `ghcr.io`.
3. Recette, puis synchronisation.
4. Sur l'instance GitHub, Superset se désactive d'une ligne : l'API et le portail restent seuls.

**À décider d'abord** :
- le **namespace**. Le même que GitHub : l'instance GitLab ne déploie que Superset, en lecture
  seule sur le catalogue de production. Un autre : déploiement complet, avec ses propres bases et
  fichiers. **Jamais deux pipelines qui écrivent dans les mêmes bases** ;
- l'**accès** : l'ArgoCD de l'instance doit pouvoir lire le dépôt GitLab et `ghcr.io`. Si
  `ghcr.io` est inaccessible, il faudra recopier images et charts dans le registre GitLab, par une
  CI réduite à cela.

### Changer de namespace

Runbook écrit en F-02 et complété en F-10 : modifier le fichier d'instance, recréer les secrets,
restaurer les bases et copier les fichiers S3, ou repartir de zéro.

### Ajouter la prévision du PIB et les finances publiques

1. Quand le pipeline existe : projet créé depuis le template `armature` (R-13 de
   `REFACTORING_PROMPTS.md`, à relire à la lumière de cette version), avec exposition à l'API.
2. Son dossier `deploy/platform/` se copie dans `platform/projects/`.
3. Une section s'ajoute à `portal`.
4. Un manque découvert dans `armature` donne lieu à une version mineure.
