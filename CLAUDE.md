# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Ce dépôt contient `tradestat`, la méthodologie d'analyse du commerce international : redressement des flux bilatéraux (BACI), métriques de vulnérabilité (partenaires et réseau) et synthèse multicritère de ces métriques. Il ne contient ni orchestration, ni configuration d'exécution, ni déploiement.

Frontières avec les autres dépôts :
- `statflows` (dépendance) : acquisition des données sources (conventions SDMX, rate limiting, clients Comtrade / Eurostat / UNSD), stockage JSON et connexion S3.
- `dt-ducklake-manager` (extra `ducklake`) : contrat des tables DuckLake (`fact_table`, `metadata`, `dataset_metadata`) et utilitaires de tables (`dt_ducklake_manager.tables` : écriture par création puis upsert, existence de la table de faits). Toute logique générique de tables DuckLake lui appartient.
- `armature` : socle de mise en production de pipelines. Aucune dépendance, dans un sens ni dans l'autre.
- `trade-analysis` : projet qui exploite `tradestat` (étapes, pipelines, configuration, déploiement, tableau de bord). Il dépend de `tradestat`, jamais l'inverse. Le verrou méthodologique (décision de recalculer la production après un changement de formule) vit dans ce projet, pas ici.

`tradestat` n'importe ni Kedro, ni MLflow, ni argo-kedro, ni plotly, ni `armature`, ni `trade_analysis` : contrôle par `.importlinter` et `tests/test_tradestat_isolation.py`.

Le paquet est structuré comme suit :
- "tradestat/trade/processing/" : redressement BACI et harmonisation des nomenclatures HS.
- "tradestat/trade/vulnerabilities/" : métriques partenaires et de réseau, diagnostics, runners.
- "tradestat/trade/aggregation/" : synthèse multicritère à trois niveaux de comparaison (`by_product`, `by_reporter`, `global`), via un registre déclaratif de méthodes (`methods.py`) qui construit des pipelines sklearn, et contrôle de cohérence entre métriques et entre méthodes. Convention partagée par tout le module : **rang 1 = unité la plus vulnérable**.
- "tradestat/trade/methodology.py" : paramètres méthodologiques d'une configuration, ceux qui influencent les valeurs calculées.
- "tradestat/storage/" : rôle résiduel de chargeurs / sauveurs tabulaires (`Loader`, `Saver` — lecture `.xls` / `.xlsx` / `.parquet`, écriture `.parquet`, en local ou sur S3 via `statflows`).
- "tradestat/tracking.py" : protocole minimal de suivi d'exécution (`RunTracker`, `NullTracker`), sans dépendance à un outil ; les implémentations sont fournies par l'appelant.

`SynthesisConfig` est validée à sa construction par `validate_synthesis_config` (métriques des méthodes incluses dans `metric_columns`, polarités, niveaux, consensus, méthodes de bootstrap, types de méthode) : `SynthesisConfig()` s'exécute de bout en bout, aucune méthode par défaut ne nomme de métrique.

Le site de documentation (mkdocs-material, mkdocstrings) est construit depuis "docs/" et publié sur GitHub Pages (`.github/workflows/docs.yml`, `mkdocs.yml`) : page d'accueil tirée du `README.md`, guide d'usage (`docs/guide.md`, exemples exécutés par `tests/test_docs.py`), méthodologie découpée par brique (`docs/methodologie/`) et référence de l'API (`docs/api/`, une page par module public). C'est la source unique de la documentation méthodologique : la tenir à jour avec le code, et ajouter une page d'API (et son entrée dans la navigation de `mkdocs.yml`) pour tout nouveau module public, sans quoi `tests/test_docs.py` échoue.

Je ne souhaite pas qu'il y ait de valeurs hardcodées qui présagent de l'exécution des différentes méthodologies implémentées ici : je préfère qu'il y ait des arguments, valorisés par l'appelant (en pratique à partir de ses fichiers de configuration) lors de l'exécution.

A des fins de lisibilité, j'aimerais respecter autant que possible dans les étapes de processing et de modélisation des données les conventions de l'API sklearn.

Seules l'écriture DuckLake des résultats (`write_dataframe`) et leur relecture (`read_previous_result`, `read_previous_network_result`, qui testent l'existence de la table) requièrent `dt-ducklake-manager` (extra `ducklake`), importé paresseusement : son absence lève une `ImportError` explicite, le reste du package (lecture des tables sources comprise) s'importe et s'exécute sans lui. De même, `jax` et `ott-jax` (extra `optimal-transport`) sont importés paresseusement.

## Commandes

- `uv sync` puis `uv run pytest` : tests **et doctests** du paquet (`--doctest-modules` dans `pyproject.toml`, exécutés depuis un dossier temporaire par le `conftest.py` racine), sur des données fictives (aucun accès réseau ni bucket S3 requis). Un exemple de docstring qui exige un bucket réel porte `# doctest: +SKIP`, avec la raison dans son texte ; les autres écrivent leurs fichiers dans un dossier temporaire. En cas de besoin, créer des exemples ad hoc sur des données fictives pour vérifier le code.
- `uv run ruff check .` : analyse statique (règles `E4,E7,E9,F`, identiques à celles d'`armature`) ; la CI l'exécute dans un job dédié. Un import tardif voulu (réexport, `sys.path` des notebooks) est conservé avec une exception ciblée (`per-file-ignores`) et sa raison.
- `uv run lint-imports` : contrat d'import.
- `uv run --group docs mkdocs build --strict` : construction du site (dossier `site/`, ignoré par git) ; un avertissement (référence croisée, ancre, docstring mal formée) fait échouer la construction, comme sur chaque PR.
- `uv run python tools/api_snapshot.py api.json --packages tradestat --public-without-all --normalize --compare tests/golden/api-tradestat.json` : API publique (référence calculée avec Python 3.13, seule version supportée : `requires-python = ">=3.13,<3.14"`). Un changement d'API voulu s'accompagne de la réécriture de la référence.
- Messages de commit au format Conventional Commits : release-please en déduit les versions.


## Conventions de Code

### Style et Typage
- **Type hints** : Utiliser systématiquement les annotations de type (`typing`, `pandas`, `numpy`)
- **Compatibilité sklearn** : Les transformateurs et splitters doivent suivre la convention sklearn (méthodes `fit()`, `transform()`, `split()`, etc.)

### Commentaires et Documentation

#### Commentaires internes (FRANÇAIS)
- Écrire en **français** pour faciliter la compréhension technique
- Privilégier les formulations nominales :
  - ✅ `# Vérification des arguments`
  - ❌ `# Vérifier les arguments`
- Commenter les implémentations abstraites ou techniques
- Expliquer le "pourquoi" plutôt que le "quoi" quand le code est clair

#### Docstrings (ENGLISH)
- Convention **Google Style** obligatoire
- Inclure systématiquement :
  - Description concise de la fonction/classe
  - `Args:` avec types et descriptions
  - `Returns:` avec type et description
  - `Raises:` pour les exceptions possibles
  - `Examples:` avec cas d'usage concrets (doctest quand possible)

**Exemple de docstring :**
```python
def validate_temporal_data(
    data: Union[pd.Series, pd.DataFrame],
    time_col: Optional[str] = None,
    strict: bool = True
) -> pd.DataFrame:
    """Validate and prepare time series or panel data.

    Args:
        data: Time series or panel data to validate
        time_col: Name of the time column (if None, uses index)
        strict: If True, raises errors; if False, attempts corrections

    Returns:
        Validated DataFrame with proper temporal index

    Raises:
        ValueError: If validation fails and strict=True

    Examples:
        >>> dates = pd.date_range('2023-01-01', periods=5)
        >>> series = pd.Series([1, 2, 3, 4, 5], index=dates)
        >>> validated = validate_temporal_data(series)
    """
```
