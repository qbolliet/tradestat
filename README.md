# tradestat

Méthodes statistiques d'analyse du commerce international : redressement des flux
bilatéraux, métriques de vulnérabilité des approvisionnements et synthèse multicritère de
ces métriques en scores et en classements.

Le paquet ne contient que la méthodologie. Il ne télécharge rien, n'ordonnance rien et ne
fixe aucun choix d'exécution : les données et les paramètres sont fournis par l'appelant.

## Place dans l'écosystème

| Dépôt | Rôle | Relation avec `tradestat` |
|---|---|---|
| [`statflows`](https://github.com/qbolliet/statflows) | acquisition des données (Comtrade, Eurostat, UNSD) et persistance | dépendance de `tradestat` |
| **`tradestat`** | méthodologie du commerce international | ce dépôt |
| [`armature`](https://github.com/qbolliet/armature) | socle de mise en production de pipelines | aucune dépendance, dans un sens ni dans l'autre |
| `trade-analysis` | projet de production : étapes, configuration, déploiement, tableau de bord | dépend de `tradestat`, `armature` et `statflows` |

La règle est vérifiée à chaque exécution de la CI : `tradestat` n'importe aucun outil
d'orchestration ou de suivi, ni `armature`, ni le projet.

## Installation

Python 3.13 ou 3.14. Le paquet s'installe depuis un tag git :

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

La méthodologie est décrite dans [`docs/methodologie.md`](docs/methodologie.md).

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

Les exemples ci-dessous portent sur des données fictives.

### Métriques de vulnérabilité partenaires

```python
import narwhals as nw
import pandas as pd

from tradestat.trade.vulnerabilities import (
    HerfindahlHirschmanIndex,
    VulnerabilityConfig,
    compute_vulnerabilities,
)

# Importations d'une cellule : deux partenaires et le total « WORLD »
flows = pd.DataFrame(
    {
        "flow": [1, 1, 1],
        "partner": ["CN", "US", "WORLD"],
        "OBS_VALUE": [60.0, 40.0, 100.0],
    }
)
config = VulnerabilityConfig(key_columns=("flow",))

scores, report = compute_vulnerabilities(
    nw.from_native(flows, eager_only=True), [HerfindahlHirschmanIndex(config)], config
)
print(scores.to_native())  # HHI = 0,52 ; HHI_ALERT = True
```

### Synthèse multicritère

```python
import pandas as pd

from tradestat import SynthesisConfig, run_synthesis
from tradestat.trade.aggregation import MethodSpec

cells = pd.DataFrame(
    {
        "freq": "A",
        "flow": 1,
        "indicators": "V",
        "TIME_PERIOD": "2024",
        "reporter": ["FR", "FR", "DE", "DE"],
        "product": ["a", "b", "a", "b"],
        "HHI": [0.8, 0.2, 0.5, 0.4],
        "CDI2": [0.7, 0.3, 0.6, 0.1],
    }
)
config = SynthesisConfig(
    metric_columns=("HHI", "CDI2"),
    levels=("global",),
    methods=(
        MethodSpec(name="mpi", kind="mpi"),
        MethodSpec(name="rank_mean", kind="rank_mean"),
    ),
    # Petit jeu de démonstration : seuil d'effectif d'un groupe abaissé
    min_group_size=3,
    consensus=(),
)

df_scores, df_fit, report = run_synthesis(cells, config)
# Rang 1 = unité la plus vulnérable
print(df_scores[["reporter", "product", "method", "score_global", "rank_global"]])
```

### Chargement et écriture tabulaires

```python
from tradestat.storage import Loader, Saver

# Lecture .xls, .xlsx ou .parquet ; écriture .parquet. Sans `bucket` : système local.
Saver().save(filepath="scores.parquet", obj=df_scores)
Loader().load(filepath="scores.parquet")
```

Avec `bucket=...`, les mêmes appels lisent et écrivent sur S3, via la connexion de
`statflows`.

## Développement

```bash
uv sync                                  # environnement et dépendances de développement
uv run pytest                            # suite de tests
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
