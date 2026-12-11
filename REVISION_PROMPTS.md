# Prompts de révision : à exécuter avant M-06b

> Compagnon de **`REVISION_ARCHITECTURE.md`** (ci-après « VARCH »), qui consigne les
> constats de la relecture du 2026-12-09 et les décisions qui en découlent.
> `REFACTORING_ARCHITECTURE.md` (« RARCH ») reste la référence du découpage.
>
> Rédigé le 2026-12-09, après P-01 de `REFACTORING_PROMPTS.md`. Les prompts de ce fichier
> s'exécutent **avant M-06b** (amorçage de `platform` sur Onyxia). Ils réunissent les
> correctifs issus de la relecture et la **restructuration des dépendances** : utilitaires
> DuckLake dans `dt-ducklake-manager`, et `armature` sans base imposée. Ainsi, la recette
> de R-12, lente en demo, ne valide qu'une fois la structure définitive. Les prompts à
> exécuter **après** M-06b (E-04 à E-10, P-03, P-04) sont dans `REFACTORING_PROMPTS.md`
> (phases 6 et 7).
>
> **Correspondance avec la première version de ce plan** :
> - V-04 = ancien E-01 ;
> - V-05 = ancien V-04 + ancien E-02 ;
> - V-06 = ancien V-05 + ancien E-03.
>
> Dépôts, tous clonés dans le même dossier parent (`…\COD Code\`) : `tradestat`,
> `dashboard-template-database` (paquet `dt-ducklake-manager`), `statflows`, `armature`,
> `trade-analysis`, et `platform`. P-01 est commité en local mais pas encore poussé :
> M-06b le pousse.

## Mode d'emploi

Mêmes règles que `REFACTORING_PROMPTS.md` (section « Mode d'emploi ») :

1. Respecter l'ordre et les **actions manuelles** 🖐.
2. Avant de coller un prompt : `/model` pour le modèle, `/effort` pour le niveau d'effort,
   `Shift+Tab` jusqu'à « plan mode » quand c'est indiqué. Relire et valider le plan.
3. Lancer la session **depuis le dossier du dépôt indiqué**, avec les dossiers frères
   listés dans « Lancement » (`claude --add-dir …`).
4. **Aucune session ne commite.** Chaque prompt propose ses messages de commit
   (Conventional Commits, en anglais). Relire le diff, lancer les tests, commiter soi-même.
5. **Gel fonctionnel** (RARCH RD-14, VARCH VD-12) : aucune valeur calculée par la
   production ne change avant la bascule. `trade-analysis` garde `tradestat` v0.2.0. Il ne
   change que de dépendances techniques (`armature`, `statflows`, `dt-ducklake-manager`),
   et les références du découpage le prouvent hors ligne. Sur le cluster, la recette de
   R-12 le vérifie ensuite.
6. **Une seule session à la fois par dépôt.** V-01 → V-03 et l'étape `tradestat` de V-04
   travaillent sur la même branche de `tradestat` : jamais en même temps.
7. Toutes les sessions se lancent **en local** (aucun 🔌).

## Vue d'ensemble

| ID | Titre | Dépôt de la session | Modèle | Effort | Mode plan | Dépend de |
|---|---|---|---|---|---|---|
| 🖐 MV-00 | Intégration des documents de révision dans `tradestat`, branches de travail | — | — | — | — | P-01 |
| V-01 | `tradestat` : configuration de synthèse, doctests, ruff, Python 3.13 | tradestat | Sonnet | high | **Oui** | MV-00 |
| V-02 | `tradestat` : SMAA sur les petits groupes (méthodologie) | tradestat | **Opus** | high | **Oui** | V-01 |
| V-03 | `tradestat` : site de documentation (mkdocstrings, méthodologie) | tradestat | Sonnet | medium | Non | V-02 |
| V-04 | Utilitaires de tables DuckLake dans `dt-ducklake-manager` | **dashboard-template-database** (+ `statflows`, `tradestat`) | **Opus** | high | **Oui** | MV-00 |
| 🖐 MV-01a | Releases `dt-ducklake-manager` v0.7.0 (pendant V-04) et `statflows` v0.5.0 | — | — | — | — | V-04 |
| 🖐 MV-01b | Release `tradestat` v0.3.0, Pages | — | — | — | — | V-03, V-04 |
| V-05 | `armature` : cœur sans base imposée, Python 3.13, garde de version des charts | **armature** | **Opus** | xhigh | **Oui** | MV-01a |
| 🖐 MV-02 | Release `armature` v0.3.0 | — | — | — | — | V-05 |
| V-06 | `trade-analysis` (+ `platform`) : dépendances restructurées et hygiène, sans changement de valeur | **trade-analysis** | Sonnet | high | **Oui** | MV-02 |
| 🖐 MV-03 | Fusion, étiquette d'image (et charts) pour R-12, commit de `platform` | — | — | — | — | V-06 |
| 🖐 M-06b | *(suite de `REFACTORING_PROMPTS.md`)* | — | — | — | — | MV-01b, MV-03 |

```mermaid
flowchart LR
  P01[P-01] --> MV00((MV-00))
  MV00 --> V01 --> V02 --> V03 --> MV01b((MV-01b))
  MV00 --> V04 --> MV01a((MV-01a))
  V04 --> MV01b
  MV01a --> V05 --> MV02((MV-02)) --> V06 --> MV03((MV-03))
  MV01b --> M06b((M-06b))
  MV03 --> M06b
```

**Chemin critique.** V-04 → MV-01a → V-05 → MV-02 → V-06 → MV-03. V-04 peut démarrer tout
de suite. Les prompts V-01 à V-03 de `tradestat` avancent en parallèle : la production ne
les utilise pas avant E-04.

**Choix des modèles.**
- **Opus** :
  - V-02 : correction d'une méthode statistique, avec propriétés à préserver (dominance,
    « rang 1 = plus vulnérable »), effets sur les consensus et la cohérence ;
  - V-04 : déplacement d'une frontière entre bibliothèques publiées ;
  - V-05, en `xhigh` : refonte des dépendances du socle, avec format des registres et rendu
    Helm constants, et template à décliner.
- **Sonnet** : correctifs repérés (V-01), configuration d'un site (V-03), adoption fermée
  par le prompt précédent et prouvée par les références (V-06).
- **Mode plan** partout, sauf V-03.
- **Haiku** : aucun prompt. Il convient aux retouches entre deux prompts (lint, lien,
  régénération d'une référence déjà admise).

---

## 🖐 MV-00 — Avant V-01 et V-04 : intégration des documents, branches

1. `tradestat` : `main` local porte le commit R-10 (`7892580`), et les documents de
   révision ne sont pas commités.
   ```powershell
   git switch -c docs/revision
   git add REVISION_ARCHITECTURE.md REVISION_PROMPTS.md REFACTORING_PROMPTS.md
   git commit -m "docs(refactoring): plan the review fixes and move the dependency restructuring before the switch"
   git push -u origin docs/revision
   ```
   PR → `main`, CI verte, fusion par *merge commit* (commits `docs:` : aucune release).
   Puis `git switch main; git pull` (après une fusion *squash* :
   `git reset --hard origin/main`), et `git branch -D refacto/tradestat-only`.
2. Branches de travail (depuis `main` à jour) :
   - `tradestat` : `revision/tradestat` (V-01 à V-03 et l'étape `tradestat` de V-04) ;
   - `dashboard-template-database` : `refactor/table-helpers` ;
   - `statflows` : `refactor/ducklake-helpers` ;
   - `armature` : `feat/optional-ducklake` (V-05) ;
   - `trade-analysis` : `revision/pre-switch` (V-06, créée après MV-02).

---

## V-01 — `tradestat` : configuration de synthèse, doctests, ruff, Python 3.13

- **Modèle** : Sonnet · **Effort** : high · **Mode plan** : Oui · **Dépend de** : MV-00
- **Dépôt** : `tradestat`, branche `revision/tradestat` · **Lancement** : `claude` depuis `tradestat`
- **Après** : relire le diff, commiter, enchaîner V-02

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

Dépôt `tradestat`, branche `revision/tradestat`. Lis `CLAUDE.md`, `README.md`,
`REVISION_ARCHITECTURE.md` (VARCH : VC-01, VC-02, VC-04, VC-06, VD-09),
`docs/methodologie.md` (§3.11 « Méthodes par défaut »), `pyproject.toml`,
`.github/workflows/ci.yml`, `tradestat/trade/aggregation/{synthesis,methods}.py`,
`tradestat/storage/`.

CONTEXTE : la production (`trade-analysis`) épingle `tradestat` v0.2.0 et passe toute sa
configuration de synthèse explicitement. Ce prompt corrige des défauts du paquet sans
changer AUCUNE valeur calculée avec une configuration explicite.

TRAVAIL
1. Cohérence de `SynthesisConfig` (VC-02). Reproduction : `run_synthesis(df,
   SynthesisConfig())` sur une table fictive aux colonnes par défaut lève `ValueError`
   (`kantorovich` demande `WORLD_HHI`, absent de `metric_columns`).
   - Validation À LA CONSTRUCTION (`__post_init__`), dans une seule fonction réutilisée par
     `run_synthesis` (pas de double maintenance) : métriques de chaque méthode incluses dans
     `metric_columns`, polarités sur des métriques connues, `levels` inclus dans `LEVELS`,
     `consensus` et `bootstrap_methods` connus. Messages d'erreur qui listent les valeurs
     admises.
   - Valeurs par défaut cohérentes : `SynthesisConfig()` doit s'exécuter de bout en bout.
     En mode plan, propose deux options au moins (ex. : méthode `kantorovich` par défaut sans
     liste de métriques fixe ; ou métriques par défaut alignées), avec leur effet sur la
     doc et sur la référence d'API, et recommande. Respecte la règle de `CLAUDE.md` : pas de
     valeur en dur qui présage de l'exécution ; l'appelant reste maître de tout.
   - Tests : configuration par défaut exécutable ; chaque incohérence rejetée à la
     construction avec un message explicite.
   - `docs/methodologie.md` (§3.11) à jour.
2. Doctests (VC-04) : 9 exemples sur 10 échouent dans `tradestat/storage/`
   (`uv run pytest --doctest-modules tradestat/storage`), et l'exemple de `save_local` écrit
   `output.parquet` dans le dossier courant.
   - Corrige-les sans accès réseau ni S3 : fichiers dans un dossier temporaire, objets
     construits dans l'exemple. `# doctest: +SKIP` seulement pour un exemple qui exige un
     bucket réel, en le disant dans le texte de l'exemple.
   - Fais exécuter les doctests de TOUT le paquet par `pytest` (configuration dans
     `pyproject.toml` et fixtures dans un `conftest.py` si besoin), corrige les autres
     échecs éventuels et donne leur nombre avant / après.
   - Aucun fichier ne doit être écrit hors d'un dossier temporaire (`git status` propre
     après `pytest`).
3. Ruff (VC-06) : `tradestat` n'a pas de configuration. Ajoute `[tool.ruff]` /
   `[tool.ruff.lint]` identiques à ceux d'`../armature/pyproject.toml` (règles
   `E4,E7,E9,F`, `target-version = "py313"`), puis corrige les 27 avertissements (16 F401,
   10 E402, 1 F541) sans changement de comportement. Un import tardif voulu (dépendance
   optionnelle) reste en place avec une exception ciblée (`per-file-ignores` ou `# noqa`)
   et sa raison. Ajoute `ruff check` à la CI si le workflow réutilisable d'`armature` ne le
   fait pas déjà (lis `../armature/.github/workflows/reusable-tests.yml` s'il est
   accessible, sinon le dépôt GitHub au tag appelé).
4. Python (VD-09) : `requires-python = ">=3.13,<3.14"`, classifiers alignés, `uv lock`.
   Vérifie que le diff de `uv.lock` ne change aucune version de paquet.
5. Référence d'API : `uv run python tools/api_snapshot.py api.json --packages tradestat
   --public-without-all --normalize --compare tests/golden/api-tradestat.json`. Si l'API
   publique change (nouvelle fonction de validation publique, valeurs par défaut), réécris
   la référence et justifie chaque différence dans ton rapport.
6. `CLAUDE.md` : commandes (doctests, ruff), version de Python.

CRITÈRES D'ACCEPTATION
- `uv run pytest` complet vert, doctests compris ; `uv run lint-imports` ; `uv run ruff
  check .` sans avertissement ; comparaison de la référence d'API verte.
- La reproduction de VC-02 passe ; `git status` ne montre aucun fichier créé par les tests.
- Aucune valeur calculée ne change avec une configuration explicite : les tests existants de
  la synthèse passent sans modification de leurs valeurs attendues.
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

## V-02 — `tradestat` : SMAA sur les petits groupes (méthodologie)

- **Modèle** : Opus · **Effort** : high · **Mode plan** : Oui · **Dépend de** : V-01
- **Dépôt** : `tradestat`, branche `revision/tradestat` · **Lancement** : `claude --add-dir ../trade-analysis` depuis `tradestat` (`trade-analysis` en lecture seule)
- **Après** : relire le diff, commiter, enchaîner V-03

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

Dépôt `tradestat`, branche `revision/tradestat`. Lis `CLAUDE.md`, VARCH
(`REVISION_ARCHITECTURE.md` : VC-03, VD-08), `docs/methodologie.md` (§3.3, §3.5, §3.10,
§3.11, §4.2), `tradestat/trade/aggregation/` (`estimators.py` : `SmaaScorer` et
`ConeQuantileScorer` ; `functions.py` : `smaa_rank_acceptability` et voisines ;
`methods.py` : registre, `min_group_size`, `DRAW_PARAMETERS` ; `synthesis.py` : `smaa_k`,
`smaa_n_draws`, consensus ; `coherence.py` : statistique `smaa_confidence_top{k}_share`)
et leurs tests. En lecture seule : `../trade-analysis/config/base/parameters_synthesis.yml`
(configuration de production) et `../trade-analysis/trade_analysis/methodology_sources.py`
(sources du verrou méthodologique).

CONTEXTE : `SmaaScorer` note chaque unité par la part des tirages de poids sous lesquels
elle se classe parmi les `k` premières. Quand le groupe compte `k` unités ou moins, toutes
valent 1 : la méthode ne classe plus rien. En production, `min_group_size: 30` et
`smaa_k: 50` : tout groupe de 30 à 50 unités reçoit un score SMAA constant, qui entre dans
les consensus (Borda, Copeland) et dans la statistique de cohérence. La correction est un
changement de MÉTHODOLOGIE : elle sera adoptée par la production après la bascule, avec
montée de `revision` et recalcul ciblé. Ce prompt ne modifie pas `trade-analysis`.

TRAVAIL
1. Diagnostic chiffré sur données fictives : score en fonction de `n` (3, 30, 49, 50, 51,
   100, 500) et de `k` ; nombre de valeurs distinctes ; effet sur les consensus et sur la
   statistique de cohérence ; discrimination faible juste au-dessus de `k`.
2. Conception (en mode plan) : au moins trois options, avec avantages, limites et effet sur
   les paramètres publics, puis une recommandation :
   a. profondeur relative à la taille du groupe (part des premiers), avec plafond absolu
      facultatif ;
   b. profondeur absolue conservée, refus de configuration quand la taille minimale de
      groupe de la méthode n'excède pas `k` ;
   c. méthode ignorée, avec diagnostic, quand le groupe compte `k` unités ou moins.
   Contraintes :
   - aucun score constant sur un groupe accepté ;
   - convention « rang 1 = unité la plus vulnérable » ;
   - propriété de dominance de §3.3 : une unité dominée ne passe jamais devant celle qui
     la domine ;
   - paramètres passés par l'appelant (aucune valeur en dur qui présage de l'exécution) ;
   - API sklearn (paramètres au constructeur, validation dans `fit`) ;
   - graines par groupe inchangées.
3. Contrôle de la même classe de défaut (score constant ou dégénéré sur un groupe accepté)
   pour les autres méthodes et pseudo-méthodes : quantile de cône, consensus (`consensus_top_n`
   face à la taille du groupe), bootstrap, Kantorovich, Pareto. Donne un tableau. Ne corrige
   que les défauts de même nature ; documente les autres limites.
4. Implémentation et tests (petits groupes, frontières `n = k - 1, k, k + 1`, dominance,
   reproductibilité). La validation de configuration de V-01 refuse toute combinaison
   dégénérée.
5. Documentation : `docs/methodologie.md` (§3.5, §3.10, §3.11, §4.2) à jour sur place ;
   nom de la statistique de cohérence s'il change.
6. Note d'adoption pour la production, à écrire dans VARCH (VD-08, avec une ligne de
   journal) et non dans `trade-analysis` :
   - empreintes dont la `revision` devra monter (méthode SMAA, consensus, statistique de
     cohérence ; vérifie dans `methodology_sources.py` quelles sources couvrent quoi) ;
   - nouvelles clés de `parameters_synthesis.yml` et valeurs à choisir (je déciderai) ;
   - périmètre du recalcul.
7. Référence d'API réécrite si l'API publique change, chaque différence justifiée.

CRITÈRES D'ACCEPTATION
- Avec les valeurs par défaut et sur 40 lignes fictives, SMAA rend au moins deux valeurs
  distinctes. Aucun groupe accepté ne reçoit de score constant (test paramétré).
- `uv run pytest` complet vert ; `lint-imports` ; `ruff check` ; référence d'API à jour et
  justifiée.
- VARCH VD-08 complété (note d'adoption) ; `docs/methodologie.md` à jour.
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants. Un paramètre public renommé ou
  retiré se signale par `!` et un pied `BREAKING CHANGE:`.
````

---

## V-03 — `tradestat` : site de documentation (mkdocstrings, méthodologie)

- **Modèle** : Sonnet · **Effort** : medium · **Mode plan** : Non · **Dépend de** : V-02
- **Dépôt** : `tradestat`, branche `revision/tradestat` · **Lancement** : `claude --add-dir ../statflows` depuis `tradestat`
- **Après** : MV-01b (quand V-04 a aussi terminé son étape `tradestat`)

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

Dépôt `tradestat`, branche `revision/tradestat`. Lis `CLAUDE.md`, `README.md`, VARCH
(`REVISION_ARCHITECTURE.md` : VC-16, VD-11), `docs/methodologie.md` en entier,
`pyproject.toml`, et le modèle à reprendre : `../statflows/mkdocs.yml`,
`../statflows/.github/workflows/docs.yml`, groupe `docs` de `../statflows/pyproject.toml`.

OBJECTIF : `tradestat` publie un site qui explique les briques méthodologiques et décrit le
code à partir des docstrings. Il est distinct du site du pipeline, qui est celui de
`trade-analysis`.

RÈGLES
- Les documents de méthodologie retirés du dépôt (`.tex`, bibliographie, `AGREGATION_*.md`)
  ne sont ni rétablis ni cités. Le site porte lui-même le contenu utile.
- Source unique : les pages de `docs/` REMPLACENT `docs/methodologie.md` (contenu déplacé,
  pas copié).
- Pages en français (comme la méthodologie) ; référence de l'API en anglais (docstrings).

TRAVAIL
1. `mkdocs.yml` repris de `statflows` : mkdocs-material, mkdocstrings (style Google,
   mêmes options), `site_url: https://qbolliet.github.io/tradestat/`, `repo_url`, formules
   (`pymdownx.arithmatex` et MathJax), mermaid, admonitions, snippets (README en page
   d'accueil).
2. Pages :
   - accueil (README) ;
   - méthodologie découpée par brique, à partir de `docs/methodologie.md` : redressement
     BACI, métriques partenaires et de réseau, synthèse multicritère, contrôle de cohérence,
     références (ancres et liens internes corrigés) ;
   - guide d'usage : un exemple court et exécutable par brique, sur données fictives ;
   - référence de l'API : une page par module public (`::: tradestat.trade.aggregation.synthesis`…),
     pas une page par symbole. Un test vérifie que chaque module public figure dans la
     navigation.
3. `pyproject.toml` : groupe `docs` (mêmes bornes que `statflows`).
4. `.github/workflows/docs.yml` : construction `--strict` sur chaque PR ; publication
   `mkdocs gh-deploy` sur `main` (comme `statflows`).
5. `README.md` (badge, lien du site), `CLAUDE.md` (le site est construit depuis `docs/` ;
   commande de construction ; règle « tenir à jour avec le code »), `.gitignore` (`site/`).

CRITÈRES D'ACCEPTATION
- `uv run --group docs mkdocs build --strict` vert, sans avertissement de référence
  croisée ; `uv run pytest` vert (test de couverture de la navigation compris).
- `actionlint` vert s'il est disponible.
- Liste des actions GitHub à faire en MV-01b (Pages).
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

## V-04 — Utilitaires de tables DuckLake dans `dt-ducklake-manager`

- **Modèle** : Opus · **Effort** : high · **Mode plan** : Oui · **Dépend de** : MV-00 (peut démarrer tout de suite)
- **Dépôt** : `dashboard-template-database` (paquet `dt-ducklake-manager`, branche `refactor/table-helpers`), puis `../statflows` (branche `refactor/ducklake-helpers`) et `../tradestat` (branche `revision/tradestat`, sans autre session ouverte dessus) · **Lancement** : `claude --add-dir ../statflows --add-dir ../tradestat --add-dir ../armature --add-dir ../trade-analysis` depuis `dashboard-template-database`, en local
- **Après** : MV-01a (une étape au milieu du prompt, une à la fin), puis MV-01b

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

Dépôt `dashboard-template-database` (paquet `dt-ducklake-manager`) ; dépôts frères modifiés :
`../statflows`, `../tradestat`. Lis les `CLAUDE.md` et `README.md` de ces trois dépôts,
`../tradestat/REVISION_ARCHITECTURE.md` (VARCH : « Couplages constatés », §2, VD-01, VD-03,
VD-12, VQ-01, VQ-02, VQ-05), `docs/architecture.md` et `docs/schema.md` de
`dt-ducklake-manager`, `../statflows/statflows/storage/` (en entier) et ses tests,
`../statflows/docs/storage.md`.

CONTEXTE : la production (`trade-analysis`) n'a pas encore basculé. Elle adoptera ces
versions AVANT la bascule, avec `tradestat` v0.2.0 inchangé, qui importe
`statflows.storage.ducklake.tables`. Tout changement de comportement des écritures DuckLake
serait donc visible dans la recette de production.

OBJECTIF : les utilitaires de tables DuckLake génériques quittent `statflows` pour
`dt-ducklake-manager`, propriétaire du contrat de données. `statflows` ne garde que
l'acquisition. Aucun changement de comportement : mêmes tables écrites, mêmes snapshots,
mêmes messages de commit DuckLake.

TRAVAIL
1. Inventaire des consommateurs de `statflows.storage.ducklake` dans tous les dépôts frères
   présents (`armature`, `tradestat`, `trade-analysis`, `macro-forecast`, `ts-forecast`…),
   symbole par symbole.
2. `dt-ducklake-manager` (branche `refactor/table-helpers`) :
   - module public d'accueil (nom à trancher en plan, VQ-01) pour `write_dataframe`,
     `write_dataframe_with_report`, `WriteResult`, `fact_table_exists`,
     `current_snapshot`, `changes_since`, `TableChanges`, `FACT_TABLE` ;
   - les valeurs propres au SDMX (colonne temporelle `TIME_PERIOD`) deviennent des
     arguments explicites, sans défaut SDMX ;
   - tests déplacés depuis `statflows` (données fictives), documentation (page de l'API,
     guide) ; aucune dépendance nouvelle.
3. ARRÊTE-TOI : propose les commits de `dt-ducklake-manager`. Je le publie (MV-01a, étape 1)
   et je te donne l'étiquette.
4. `statflows` (branche `refactor/ducklake-helpers`) :
   - dépendance `dt-ducklake-manager` à la nouvelle étiquette (extras et
     `[tool.uv.sources]`) ;
   - code et tests branchés sur le nouveau module ;
   - `statflows.storage.ducklake` est supprimé, sans alias (VQ-02, tranché le
     2026-12-11). `tradestat` v0.2.0 ne fonctionne donc qu'avec `statflows` v0.4.1, que
     la production garde jusqu'à E-04 ;
   - `docs/storage.md` à jour ;
   - vérifie que l'import de `dt_ducklake_manager` reste confiné à l'extra `ducklake`,
     comme le déclare `pyproject.toml` (relève tout import de premier niveau qui
     contredirait cette déclaration).
5. `tradestat` (branche `revision/tradestat`) : `tradestat/trade/vulnerabilities/runner.py`
   importe du nouveau module, par l'extra `ducklake` de `tradestat`, déjà adossé à
   `dt-ducklake-manager` (borne inférieure à la nouvelle étiquette). VQ-05 : rapporte ce
   que `tradestat.storage` utilise encore de `statflows` (connexion S3) et propose, sans
   l'appliquer, son devenir.
6. Vérification croisée : dans un environnement temporaire du scratchpad (sources `path`
   jamais commitées), les suites suivantes passent avec les nouvelles versions :
   - `statflows`, `tradestat` et `armature` ;
   - `trade-analysis` (`-m "not slow"`, références du découpage comprises), avec
     `tradestat` v0.2.0, `statflows` v0.4.1 et `dt-ducklake-manager` v0.7.0.

CRITÈRES D'ACCEPTATION
- Tests verts dans les trois dépôts modifiés ; plus aucun code dupliqué entre `statflows` et
  `dt-ducklake-manager` hors alias ; vérification croisée rapportée.
- Référence d'API de `tradestat` inchangée (l'import est interne) ou différence justifiée.
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants. Messages séparés par dépôt ;
  `feat` pour l'ajout dans `dt-ducklake-manager` et la délégation de `statflows` (versions
  mineures attendues).
````

---

## 🖐 MV-01a — Pendant et après V-04 : releases `dt-ducklake-manager` et `statflows`

1. Au point d'arrêt de V-04 : `dt-ducklake-manager`, PR `refactor/table-helpers` → `main`,
   CI verte, fusion, release-please → `v0.7.0`. Donner l'étiquette à la session.
2. Après V-04 : `statflows`, PR, CI verte, fusion, release-please → `v0.5.0`. Vérifier le
   site de documentation publié des deux dépôts.
3. Commiter l'étape `tradestat` de V-04 sur `revision/tradestat`, sans la pousser seule :
   elle part avec V-01 à V-03 (MV-01b).

---

## 🖐 MV-01b — Après V-03 et V-04 : release `tradestat` v0.3.0, Pages

1. `git push -u origin revision/tradestat`, PR → `main`. CI verte : tests, doctests, ruff,
   API, construction du site. Fusion.
2. Fusionner la PR de release-please : étiquette `v0.3.0`. La production reste sur v0.2.0
   jusqu'à E-04.
3. Après la première exécution du workflow `docs` sur `main` : **Settings → Pages** →
   *Deploy from a branch* → `gh-pages` / `(root)`. **About** → *Website* :
   `https://qbolliet.github.io/tradestat/`. Cette décision annule la désactivation de Pages
   prévue en M-05 et M-06 (le site publié n'est plus celui du pipeline).

---

## V-05 — `armature` : cœur sans base imposée, Python 3.13, garde de version des charts

- **Modèle** : Opus · **Effort** : xhigh · **Mode plan** : Oui · **Dépend de** : MV-01a
- **Dépôt** : `armature`, branche `feat/optional-ducklake` · **Lancement** : `claude --add-dir ../statflows --add-dir ../dashboard-template-database --add-dir ../trade-analysis --add-dir ../tradestat` depuis `armature`, en local
- **Après** : MV-02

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

Dépôt `armature`, branche `feat/optional-ducklake`. Lis `CLAUDE.md`, `README.md`, `docs/`
(concepts, contrat plateforme, guides, page des workflows réutilisables),
`../tradestat/REVISION_ARCHITECTURE.md` (VARCH : « Couplages constatés », VC-01, VC-12,
VD-02, VD-09, VD-10, VD-12), `pyproject.toml`, `.importlinter`, `copier.yml`, `template/`
(dont `pyproject.toml.jinja` et `.github/workflows/helm.yml.jinja`), `helm/armature-pipeline/`
(pré-vol), `armature/chart_files/`, `.github/workflows/{ci,reusable-tests,reusable-helm,charts,
template-smoke,release-please}.yml`, `.release-please-config.json`, et
`../statflows/statflows/storage/json/`, `../statflows/statflows/storage/_connection.py`,
`../statflows/statflows/core/registry.py` (`sanitize_shard`).

CONTEXTE : `trade-analysis` adoptera cette version AVANT la bascule de sa production
(prompt suivant), avec `tradestat` v0.2.0. Ses références du découpage doivent rester
identiques, et le rendu de son chart backend aussi. Seule exception admise : le label
`helm.sh/chart`, si le chart doit être republié.

OBJECTIF :
- VD-02 : un socle utilisable sans DuckLake ni `statflows`, DuckLake (extra `ducklake`) et
  l'étape de téléchargement (extra `downloads`) devenant optionnels. PAS d'abstraction
  générale de base de données : le cœur fonctionne sans DuckLake, la fraîcheur reposant
  alors sur les seules empreintes. Aucun changement de comportement pour un projet qui
  installe les extras : mêmes registres (format, chemins), mêmes empreintes, même rendu
  Argo et Helm avec les valeurs par défaut.
- VD-09 : Python 3.13 seulement.
- VD-10 : aucun chart publié dont la version diffère de l'étiquette.

TRAVAIL
1. Dépendances : cœur, extras `ducklake` (`dt-ducklake-manager` v0.7.0, `duckdb`,
   `psycopg2`, `pytz`) et `downloads` (`statflows>=0.4.1` : la production garde v0.4.1
   jusqu'à E-04, voir VARCH VD-01). En mode plan, vérifie fichier
   par fichier la répartition des modules proposée par VARCH VD-02 : tableau module → cœur
   / extra, avec les imports qui le justifient.
2. Imports DuckLake depuis `dt-ducklake-manager` (plus aucun `statflows.storage.ducklake`).
3. Registres de fraîcheur : stockage JSON local / S3 propre au socle (`boto3`), en
   remplacement de `statflows.storage.json`. Mêmes chemins, même JSON au caractère près,
   même résolution des identifiants et du point d'accès S3 (liste des variables
   d'environnement lues, identique). `sanitize_shard` repris à l'identique. Test de
   compatibilité : fichiers écrits par l'ancienne implémentation relus et réécrits à
   l'identique ; même résultat que `statflows` sur une batterie de clés (test marqué, exécuté
   quand l'extra `downloads` est installé).
4. Imports paresseux et `ImportError` explicite, qui nomme l'extra manquant. Datasets Kedro
   DuckLake chargés seulement à l'usage. `armature.kedro` et la CLI s'importent sans extra.
5. Contrats `import-linter` : le cœur n'importe ni `armature.ducklake`, ni `armature.serving`,
   ni `armature.steps.{downloads,serving,maintenance}`, ni `statflows`, ni
   `dt_ducklake_manager`. Marqueurs `pytest` `ducklake` / `downloads`. Job de CI « cœur sans
   extra ».
6. Chart `armature-pipeline` : pré-vol PostgreSQL / DuckLake conditionné par une valeur. Le
   rendu par défaut reste IDENTIQUE (test de rendu existant). Limite au strict nécessaire
   les changements de `armature/chart_files/` : chaque changement oblige les projets à
   republier leurs charts.
7. Python (VD-09) :
   - `requires-python = ">=3.13,<3.14"` et classifiers, dans `pyproject.toml` et
     `examples/forecast-toy/` ;
   - `uv lock` des deux ;
   - template : borne `<3.14` dans `pyproject.toml.jinja`, choix `python_version` réduit à
     `3.13` dans `copier.yml` ;
   - workflows et documentation alignés.
8. Garde de version des charts (VD-10), dans `reusable-helm.yml` :
   - nouvelle entrée `tag-prefix` (chaîne, vide par défaut) ;
   - quand `publish` est vrai et que la référence est une étiquette, chaque chart de
     `charts` doit avoir `version` égale au nom de l'étiquette privé de `tag-prefix`.
     Sinon, échec AVANT l'empaquetage, avec un message qui liste chart, version lue et
     version attendue ;
   - publication sans étiquette (`workflow_dispatch`) : contrôle sauté, message explicite ;
   - script écrit dans le workflow (un workflow réutilisable n'a pas accès aux fichiers
     d'`armature` depuis le dépôt appelant) ; un test `pytest` extrait ce bloc `run` du YAML
     et l'exécute sur des charts fictifs : cas conforme, version divergente, deux charts dont
     un divergent ;
   - même contrôle dans le job de publication de `charts.yml` (bibliothèque, étiquettes
     `v*`) ;
   - `helm.yml.jinja` du template passe `tag-prefix` ;
   - documentation des workflows réutilisables : nouvelle entrée, et règle « une étiquette
     n'est jamais réutilisée, une republication est une nouvelle version ».
9. Template : questions copier `storage` (`ducklake` | `none`) et `downloads` (oui / non) ;
   projet généré cohérent dans chaque combinaison (pipelines de service et de maintenance
   absents sans DuckLake) ; matrice de `template-smoke`.
10. Documentation : page « Choisir ses briques » (cœur, extras, cas d'usage : statistique
    sur DuckLake, règles métier sur fichiers, prévision) ; `README.md`, `CLAUDE.md`.
11. Non-régression du projet de production : suite complète de `../trade-analysis`
    (références du découpage comprises) contre cette branche d'`armature`, avec
    `statflows` v0.4.1, `dt-ducklake-manager` v0.7.0 et `tradestat` v0.2.0, dans un
    environnement temporaire du scratchpad (sources `path` jamais commitées).
    - Résultat attendu : aucune différence de référence, hors chemins de modules des
      paquets.
    - Indique si `armature chart sync --check` du projet échoue : les charts du projet
      devraient alors être republiés.

CRITÈRES D'ACCEPTATION
- `uv run pytest` complet vert avec tous les extras ; job « cœur sans extra » vert ;
  `lint-imports` ; `ruff check` ; `actionlint` s'il est disponible.
- Template : chaque combinaison générée passe ses tests hors ligne et son rendu Helm.
- `trade-analysis` vert contre la branche, différences rapportées et justifiées.
- `statflows` n'est plus une dépendance obligatoire (`uv tree` du cœur).
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants. Le passage en extras est un
  changement incompatible (`feat!:` et pied `BREAKING CHANGE:` qui donne les extras à
  installer).
````

---

## 🖐 MV-02 — Après V-05 : release `armature` v0.3.0

1. PR → `main`. CI verte : `ci` (dont « cœur sans extra »), `charts`, `template-smoke`.
   Fusion.
2. Fusionner la PR de release-please : étiquette `v0.3.0`. Vérifier que `charts` a publié
   `armature-pipeline` 0.3.0 (garde de version verte).
3. `trade-analysis` : `git switch main; git pull; git switch -c revision/pre-switch`.

---

## V-06 — `trade-analysis` (+ `platform`) : dépendances restructurées et hygiène, sans changement de valeur

- **Modèle** : Sonnet · **Effort** : high · **Mode plan** : Oui · **Dépend de** : MV-02
- **Dépôt** : `trade-analysis`, branche `revision/pre-switch` ; modifications dans `../platform` (branche `main` locale, non poussée) · **Lancement** : `claude --add-dir ../platform --add-dir ../armature --add-dir ../statflows --add-dir ../dashboard-template-database --add-dir ../tradestat` depuis `trade-analysis`, en local
- **Après** : MV-03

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
- `platform` : commentaires YAML et documentation en français.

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

Dépôt `trade-analysis`, branche `revision/pre-switch`. Lis `CLAUDE.md`,
`../tradestat/REVISION_ARCHITECTURE.md` (VARCH : VC-01, VC-06, VC-12, VC-14, VD-01, VD-02,
VD-09, VD-10, VD-12), `../tradestat/REFACTORING_ARCHITECTURE.md` (§2.3, changements admis),
`docs/template-deviations.md`, `helm/README.md`, `docs/exploitation.md` (« Promouvoir une
version »), `.github/workflows/`, `Dockerfile`, `tests/golden/split/allowed_changes.yml`
(en-tête), `../armature/CHANGELOG.md` (v0.3.0) et sa page « Choisir ses briques »,
`../platform/CLAUDE.md`, `../platform/apps/`, `../platform/projects/trade-analysis/`,
`../platform/docs/montee-de-version.md`.

GEL FONCTIONNEL (impératif) : la bascule R-12 n'a pas eu lieu, et sa recette exige zéro
recalcul. AUCUNE valeur calculée ne change.
- `tradestat` reste à l'étiquette v0.2.0.
- Configuration (`config/`), DAG rendu, empreintes de fraîcheur, SQL de service, contrat
  externe : identiques.
- Les références `tests/golden/split/` restent vertes. Seules entrées nouvelles admises
  dans `allowed_changes.yml`, chacune justifiée :
  a. chemins de modules des paquets (règle `package`) ;
  b. label `helm.sh/chart`, si les charts doivent être republiés.
- Toute autre différence : ARRÊTE-TOI et explique.

OBJECTIF : la production adopte la structure de dépendances définitive, et les correctifs
de la relecture, avant sa bascule. La recette de R-12 la validera en une seule fois.

TRAVAIL
1. Dépendances (VD-01, VD-02, VD-09) :
   - `armature` v0.3.0 avec les extras `ducklake`, `downloads`, `mlflow`, `reports` ;
     override `dt-ducklake-manager` v0.7.0 ; `statflows` reste en v0.4.1 (v0.5.0 n'a plus
     le module qu'importe `tradestat` v0.2.0 ; il monte en E-04) ;
   - `requires-python = ">=3.13,<3.14"`, `uv lock`, extras de l'image (`Dockerfile`) ;
   - rapporte la liste exacte des paquets dont la version change (`uv export --frozen`,
     avant / après) : seuls `armature`, `dt-ducklake-manager` et leurs
     éventuelles dépendances nouvelles, justifiées.
2. Imports `statflows.storage.ducklake` du projet remplacés par le module de
   `dt-ducklake-manager`. `tradestat` v0.2.0 importe encore `statflows.storage.ducklake`,
   présent dans `statflows` v0.4.1 sans avertissement : aucun filtre à poser.
3. Charts : `armature chart sync`. Si les fichiers synchronisés ou la dépendance
   `armature-pipeline` changent :
   - passage à la bibliothèque 0.3.0 (OCI) et `Chart.lock` ;
   - montée COMMUNE de version des deux charts ;
   - rendu des préréglages identique aux références, au label `helm.sh/chart` près.
   Sinon, charts inchangés.
4. Workflows : appels `@v0.3.0` des workflows réutilisables d'`armature` ; `helm.yml`
   passe `tag-prefix: charts-v`.
5. Ruff (VC-06), sans changement de comportement :
   - F821 `tests/test_baci_steps.py:288` : comprends d'abord ce que mesure le test, et s'il
     le mesure vraiment. Corrige-le pour qu'il mesure ce qu'il annonce, avec les mêmes
     assertions ;
   - F841 `trade_analysis/steps/coherence.py:710` : variable inutilisée retirée (vérifie
     qu'aucun effet de bord n'est perdu) ;
   - E731 `tests/test_superset_bundle.py:299` : `def` à la place de la lambda.
6. Règle de version des charts, écrite dans `helm/README.md`, `docs/exploitation.md`
   (« Promouvoir une version »), `docs/template-deviations.md` (lignes « Publication des
   charts », dépendances) et `../platform/docs/montee-de-version.md` :
   - les deux charts portent toujours la même version ;
   - l'étiquette `charts-vX.Y.Z` porte cette version, et la CI le vérifie ;
   - une étiquette n'est jamais réutilisée : republier = nouvelle version, puis PR dans
     `platform`.
7. Copies obsolètes (VC-14) : supprime `REFACTORING_ARCHITECTURE.md` et
   `REFACTORING_PROMPTS.md` à la racine. Les références sont dans `../tradestat` jusqu'à leur
   archivage par K-18. Corrige toute mention de ces copies locales (elles doivent viser
   `../tradestat/`).
8. `../platform` (local, non poussé) : si la version des charts a changé, report dans
   `apps/` et dans `projects/trade-analysis/recette/`. L'étiquette d'image reste le marqueur
   `<TAG>`, fourni en R-12. `CLAUDE.md` de `trade-analysis` : dépendances et extras à jour.

CRITÈRES D'ACCEPTATION
- `uv run pytest` complet vert (slow compris), `tests/test_split_golden.py` compris, avec
  pour seules entrées nouvelles dans `allowed_changes.yml` celles des cas a et b.
- `uv run lint-imports` ; `uv run ruff check .` sans avertissement ; `kedro trade
  render-argo --check` ; `kedro trade config-check` (base, cloud, demo, test) ; `armature
  chart sync --check` ; `helm template` des préréglages des deux charts conforme aux
  références ; `uv run --extra docs mkdocs build --strict` ; `actionlint` s'il est
  disponible.
- `git diff --stat` : rien sous `config/`.
- `platform` : `yamllint --strict .` et `bash ci/check-secrets.sh` verts. `bash ci/render.sh`
  seulement si les charts n'ont pas changé : sinon, il est relancé en MV-03, après leur
  publication.
- Liste des contrôles de MV-03.
COMMITS
- Ne crée JAMAIS de commit (ni `git commit`, ni `--amend`, ni rebase, ni tag, ni push) : je
  relis le diff avant tout commit et je commite moi-même.
- À la fin, propose le ou les messages de commit au format Conventional Commits, en
  anglais, comme l'historique du dépôt (release-please en dépend) : `<type>(<portée>):
  <résumé>` puis un corps court qui explique le pourquoi. Donne pour chaque message la liste
  exacte des fichiers qu'il regroupe (commande `git add …` prête à copier). Plusieurs
  commits si le diff contient des changements indépendants. Messages séparés pour
  `trade-analysis` et pour `../platform`.
````

---

## 🖐 MV-03 — Après V-06 : fusion, étiquette d'image et charts pour R-12, commit de `platform`

1. `trade-analysis` : push, PR → `main`. CI verte : `ci`, `helm` sans publication, `docs`.
   Fusion.
   - Le workflow `image` publie `sha-<court>` du commit de fusion. **C'est désormais le
     `<TAG>` de R-12**, à la place de celui de M-06.
   - La PR de release-please peut être fusionnée.
2. Si V-06 a monté la version des charts : étiquette `charts-vX.Y.Z` sur le commit de
   fusion (`git tag charts-vX.Y.Z; git push origin charts-vX.Y.Z`). La garde vérifie la
   version avant la publication. Vérifier ensuite que les deux charts sont publiés et
   publics.
3. `platform` : relancer `bash ci/render.sh` et `bash ci/kubeconform.sh` (charts publiés),
   puis commiter les modifications de V-06 avec les commits de P-01. Rien n'est encore
   poussé : M-06b pousse.
4. Reprendre `REFACTORING_PROMPTS.md` à **M-06b**.
