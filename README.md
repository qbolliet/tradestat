# tradestat

[![CI](https://github.com/qbolliet/tradestat/actions/workflows/ci.yml/badge.svg)](https://github.com/qbolliet/tradestat/actions/workflows/ci.yml)
[![Docs](https://img.shields.io/badge/docs-mkdocs-blue.svg)](https://qbolliet.github.io/tradestat/)
[![Python](https://img.shields.io/badge/python-3.13-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

<!-- --8<-- [start:intro] -->
Méthodes statistiques d'analyse du commerce international : redressement des flux
bilatéraux, métriques de vulnérabilité des approvisionnements et synthèse multicritère de
ces métriques en scores et en classements.

Le paquet ne contient que la méthodologie. Il ne télécharge rien, n'ordonnance rien et ne
fixe aucun choix d'exécution : les données et les paramètres sont fournis par l'appelant.
<!-- --8<-- [end:intro] -->

Documentation : <https://qbolliet.github.io/tradestat/> (méthodologie, guide d'usage et
référence de l'API).

<!-- --8<-- [start:ecosystem] -->

## Place dans l'écosystème

| Dépôt | Rôle | Relation avec `tradestat` |
|---|---|---|
| [`statflows`](https://github.com/qbolliet/statflows) | acquisition des données (Comtrade, Eurostat, UNSD) et persistance | dépendance de `tradestat` |
| **`tradestat`** | méthodologie du commerce international | ce dépôt |
| [`armature`](https://github.com/qbolliet/armature) | socle de mise en production de pipelines | aucune dépendance, dans un sens ni dans l'autre |
| `trade-analysis` | projet de production : étapes, configuration, déploiement, tableau de bord | dépend de `tradestat`, `armature` et `statflows` |

La règle est vérifiée à chaque exécution de la CI : `tradestat` n'importe aucun outil
d'orchestration ou de suivi, ni `armature`, ni le projet.

<!-- --8<-- [end:ecosystem] -->

<!-- --8<-- [start:installation] -->
## Installation

Python 3.13. Le paquet s'installe depuis un tag git :

```bash
uv add "tradestat @ git+https://github.com/qbolliet/tradestat@v0.2.0"
```

Extras facultatifs :

| Extra | Apporte | Nécessaire pour |
|---|---|---|
| `ducklake` | `duckdb`, `dt-ducklake-manager` | écrire les vulnérabilités dans des tables DuckLake (écrivain par défaut de `run_vulnerabilities` et `run_network_vulnerabilities`) |
| `optimal-transport` | `jax`, `ott-jax` | le score de Kantorovitch orienté |

Sans ces extras, le reste du paquet s'importe et s'exécute ; les fonctions concernées
lèvent une `ImportError` explicite.

<!-- --8<-- [end:installation] -->

<!-- --8<-- [start:organisation] -->
## Organisation

```
tradestat/
├── trade/
│   ├── processing/        # redressement BACI, harmonisation des nomenclatures HS
│   ├── vulnerabilities/   # métriques partenaires et de réseau, diagnostics
│   ├── aggregation/       # synthèse multicritère et contrôle de cohérence
│   └── methodology.py     # paramètres méthodologiques d'une configuration
├── storage/               # chargeurs et sauveurs tabulaires (local ou S3)
└── tracking.py            # protocole minimal de suivi d'exécution
```

La méthodologie est décrite sur le [site de documentation](https://qbolliet.github.io/tradestat/methodologie/).
<!-- --8<-- [end:organisation] -->

<!-- --8<-- [start:api] -->
## API

Les points d'entrée et leurs configurations sont exposés à la racine :

| Traitement | Fonction | Configuration |
|---|---|---|
| Redressement BACI | `run_baci` | `BaciConfig` |
| Vulnérabilités partenaires | `run_vulnerabilities` | `VulnerabilityConfig` |
| Vulnérabilités de réseau | `run_network_vulnerabilities` | `NetworkVulnerabilityConfig` |
| Synthèse multicritère | `run_synthesis` | `SynthesisConfig` |
| Cohérence des métriques et des synthèses | `run_coherence` | `CoherenceConfig` |

Les transformateurs et estimateurs suivent les conventions de scikit-learn (`fit`,
`transform`, `predict`). Les diagnostics d'une exécution sont renvoyés comme des données
(rapports et tableaux), et non comme de simples journaux.

Un exemple exécutable par brique, sur données fictives, figure dans le
[guide d'usage](https://qbolliet.github.io/tradestat/guide/).
<!-- --8<-- [end:api] -->

## Développement

```bash
uv sync                                  # environnement et dépendances de développement
uv run pytest                            # suite de tests et doctests
uv run --group docs mkdocs build --strict  # site de documentation (dossier site/)
uv run lint-imports                      # contrat d'import
uv run python tools/api_snapshot.py api.json --packages tradestat \
    --public-without-all --normalize --compare tests/golden/api-tradestat.json
```

Les tests du score de Kantorovitch sont ignorés sans l'extra `optimal-transport`
(`uv sync --extra optimal-transport`).

L'API publique est suivie par la référence `tests/golden/api-tradestat.json`, calculée avec
Python 3.13. Après un changement voulu, la même commande avec ce chemin pour fichier de
sortie, sans `--compare`, la réécrit.

Les versions sont publiées par release-please à partir des messages
[Conventional Commits](https://www.conventionalcommits.org/) : un tag `vX.Y.Z` par version.

## Notebooks

Les notebooks de `notebooks/` sont des explorations historiques. Plusieurs importent des
modules qui n'existent plus et ne s'exécutent pas en l'état.

## Licence

MIT, voir [`LICENSE`](LICENSE).
