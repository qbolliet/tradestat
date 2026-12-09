# Guide d'usage

Chaque brique a un exemple court, exécutable tel quel, sur des données fictives. Les
paramètres méthodologiques sont des arguments : les valeurs ci-dessous illustrent l'appel et
ne constituent pas des recommandations. Les exemples de cette page sont exécutés par la suite
de tests, afin qu'ils restent synchrones avec le code.

## Redressement BACI

`run_baci` réconcilie les déclarations miroirs sur des tables déjà chargées ; il exige une
nomenclature HS unique en entrée (voir [le redressement](methodologie/baci.md)). Deux briques
amont se manipulent séparément : l'harmonisation des millésimes du SH et l'inférence du
régime de valorisation des importations (CAF ou FAB).

```python
import pandas as pd

from tradestat.trade.processing.classification import HsHarmonizer
from tradestat.trade.processing.baci import infer_import_valuation_regime

# Correspondance HS2022 -> HS2017 : deux codes récents se replient sur un seul code ancien
table = pd.DataFrame(
    {"source_code": ["010121", "010129"], "target_code": ["010121", "010121"]}
)
declarations = pd.DataFrame(
    {
        "classificationCode": ["H6", "H6", "H5"],
        "cmdCode": ["010121", "010129", "010121"],
        "period": ["2023", "2023", "2019"],
        "primaryValue": [10.0, 20.0, 7.0],
    }
)
harmonizer = HsHarmonizer({("HS2022", "HS2017"): table})
harmonized = harmonizer.fit_transform(declarations)
print(harmonized)  # toutes les lignes en H5, valeurs sommées par code cible

# Régime de valorisation des importations de chaque déclarant, par année
comtrade = pd.DataFrame(
    {
        "flowCode": ["M", "M", "M", "X"],
        "reporterISO": ["AAA", "BBB", "CCC", "AAA"],
        "period": ["2020", "2020", "2020", "2020"],
        "cifvalue": [100.0, 0.0, 0.0, 0.0],
        "fobvalue": [0.0, 100.0, 0.0, 500.0],
    }
)
print(infer_import_valuation_regime(comtrade))  # AAA : CAF, BBB : FAB, CCC : CAF (défaut)
```

Le déroulement complet se lance par `run_baci(df_comtrade, df_dist, df_geo, config=BaciConfig())`,
qui renvoie les flux réconciliés et un `BaciReport`. Il demande des tables COMTRADE et CEPII
réalistes : l'estimation de la gravité n'a pas de sens sur quelques lignes.

## Métriques partenaires

Une métrique par classe, une configuration commune, un score et une colonne d'alerte par
cellule.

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

## Métriques de réseau

Elles portent sur le graphe mondial d'un produit, à partir des flux réconciliés.

```python
import narwhals as nw
import pandas as pd

from tradestat.trade.vulnerabilities import (
    NetworkVulnerabilityConfig,
    WorldExportConcentration,
    compute_network_vulnerabilities,
)

# Flux réconciliés d'un produit : deux exportateurs vers un importateur
flows = pd.DataFrame(
    {
        "product": ["01", "01"],
        "exporter": ["CN", "US"],
        "importer": ["FR", "FR"],
        "reconciled_value": [60.0, 40.0],
    }
)
config = NetworkVulnerabilityConfig(key_columns=("product",))
metrics = [WorldExportConcentration(config, flow=flow) for flow in ("import", "export")]
scores, report = compute_network_vulnerabilities(
    nw.from_native(flows, eager_only=True), metrics, config, flows=("import", "export")
)
print(scores.to_native()[["flow", "WORLD_HHI", "WORLD_HHI_ALERT"]])
```

## Synthèse multicritère

`run_synthesis` classe les cellules à partir d'une table de métriques déjà jointe. Le rang 1
désigne l'unité la plus vulnérable.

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
synthesis_config = SynthesisConfig(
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
df_scores, df_fit, synthesis_report = run_synthesis(cells, synthesis_config)
print(df_scores[["reporter", "product", "method", "score_global", "rank_global"]])
```

Une méthode se déclare par un dictionnaire converti en `MethodSpec` (voir
[Déclarer une méthode](methodologie/synthese.md#declarer-une-methode)) :

```python
from tradestat.trade.aggregation.methods import build_method, method_spec_from_mapping

spec = method_spec_from_mapping(
    {
        "name": "critic_sum",
        "kind": "weighted",
        "params": {"weighting": "critic", "aggregation": "weighted_sum"},
    }
)
pipeline = build_method(spec, SynthesisConfig(metric_columns=("HHI", "CDI2"), methods=(spec,)))
print([name for name, _ in pipeline.steps])  # orient, winsorize, scale, estimate
```

## Contrôle de cohérence

`run_coherence` reprend les mêmes contextes et groupes que la synthèse et produit une table
longue de diagnostics.

```python
from tradestat import CoherenceConfig, run_coherence

# `cells`, `df_scores` et `synthesis_config` viennent de l'exemple de synthèse ci-dessus
df_diagnostics, coherence_report = run_coherence(
    cells, df_scores, synthesis_config, CoherenceConfig()
)
print(df_diagnostics[["family", "statistic", "item_a", "item_b", "value"]].head())
```

## Chargement et écriture tabulaires

```python
import pandas as pd

from tradestat.storage import Loader, Saver

# Lecture .xls, .xlsx ou .parquet ; écriture .parquet. Sans `bucket` : système local
Saver().save(filepath="scores.parquet", obj=pd.DataFrame({"a": [1, 2]}))
print(Loader().load(filepath="scores.parquet"))
```

Avec `bucket=...`, les mêmes appels lisent et écrivent sur S3, via la connexion de
`statflows`.
