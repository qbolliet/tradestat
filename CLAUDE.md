# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Je suis en train de développer un pipeline permettant de calculer des scores de vulnérabilités automatiquement du téléchargement des données sources au calcul des métriques en passant par leur preprocessing.

Le projet est structuré comme suit :
- le dossier "macroforecast/" contient le package. Je ne souhaite pas qu'il y ait de valeurs hardcodées qui présagent de l'exécution des différentes méthodologies implémentées ici, je préfères qu'il y ait des arguments qui seront valorisés à travers les valeurs dans des fichiers de configuration lors de l'exécution. Le sous-dossier "trade/" contient les logiques de preprocessing des données et de calcul des vulnérabilités. C'est dans ce dossier que je veux appliquer la majorité des changements que je prévois.
- le téléchargement des données sources depuis les différents providers (conventions SDMX, rate limiting, clients Comtrade / Eurostat / UNSD, orchestration des mises à jour) ainsi que le stockage générique (JSON, tables DuckLake, connexion S3) sont désormais fournis par la dépendance externe `statflows`. La frontière est la suivante : `statflows` s'occupe de l'acquisition et de la persistance des données brutes ; `macroforecast` ne contient plus que la méthodologie (preprocessing, redressement BACI, métriques de vulnérabilité). Seule l'écriture DuckLake (`write_dataframe`) requiert `dt-ducklake-manager` : son absence lève une `ImportError` explicite, le reste du package s'importe et s'exécute sans lui.
- le sous-dossier "macroforecast/storage/" ne conserve qu'un rôle résiduel : les chargeurs / sauveurs tabulaires (`Loader`, `Saver` — lecture `.xls` / `.xlsx` / `.parquet`, écriture `.parquet`, en local ou sur S3 via `statflows`). Toute logique de stockage générique appartient à `statflows`.
- le sous-dossier "macroforecast/trade/aggregation/" contient la synthèse multicritère : combinaison des métriques de vulnérabilité (partenaires + réseau) en scores agrégés, à trois niveaux de comparaison (`by_product`, `by_reporter`, `global`), via un registre déclaratif de méthodes (`methods.py`) qui construit des pipelines sklearn. Deux scripts en consomment la méthodologie : `scripts/compute_synthetic_scores.py` (scores synthétiques, schéma DuckLake `synthesis`) et `scripts/compute_synthesis_coherence.py` (contrôle de cohérence entre métriques et entre méthodes, schéma `synthesis_diagnostics`). Convention partagée par tout le module : **rang 1 = unité la plus vulnérable**. Les références méthodologiques de ce module sont la note `Methodologie synthese multicritere.tex` (et sa bibliographie `bibliography.bib`) ; l'ancien fichier `Documentation agregation metriques.tex` est conservé à titre historique mais n'est plus la référence à jour.
- le dossier "scripts/" contient les scripts du pipeline qui sont paramétrisés à partir des fichiers de configuration dans "config/". A terme de souhaite migrer ces étapes vers kedro (en utilisant kedro-viz pour documenter le pipeline, argo-kedro pour l'ordonnancement et kedro-mlflow pour le stockage des métriques (j'aurai dans ce cas un serveur mlflow précis)). 

A des fins de lisibilité, j'aimerais respecter autant que possible dans les étapes de processing et de modélisation des données les conventions de l'API sklearn.

Actuellement les différentes étapes du pipeline qui sont dans "scripts" ne peuvent pas être exécutées car je n'ai pas accès à mon bucket S3 et ne suis plus sur le cloud. En cas de besoin u pourras créer des exemples ad hoc sur des données fictives pour t'assurer du bon fonctionnement du code.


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
