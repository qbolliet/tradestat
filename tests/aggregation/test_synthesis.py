"""Tests du runner de synthèse (``tradestat.trade.aggregation.synthesis``).

``run_synthesis`` est une fonction pure : table de cellules → table longue de
scores, diagnostics d'ajustement et rapport. Les tests vérifient le contrat de
sortie (colonnes, clé primaire, sentinelles), les règles de saut (lignes
incomplètes, ``min_group_size``) et la cohérence rang / score par groupe. Aucun
test ne dépend de ``jax``.
"""

from __future__ import annotations

from dataclasses import replace

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from tradestat.trade.aggregation.methods import MethodSpec
from tradestat.trade.aggregation.synthesis import (
    CONSENSUS_PREFIX,
    GROUP_SENTINEL,
    ITEM_SENTINEL,
    LEVELS,
    SynthesisConfig,
    group_keys,
    iter_groups,
    run_synthesis,
    score_columns,
)

# Clé primaire de la table des scores
PRIMARY_KEY = [
    "freq",
    "flow",
    "indicators",
    "TIME_PERIOD",
    "reporter",
    "product",
    "method",
]

# Configuration réduite : huit méthodes, tirages courts, bootstrap au global
_METHODS = (
    MethodSpec(name="pareto", kind="pareto", params={"epsilon": 0.1}),
    MethodSpec(name="rank_mean", kind="rank_mean"),
    MethodSpec(name="critic_sum", kind="weighted", params={"weighting": "critic"}),
    MethodSpec(name="auto_sum", kind="weighted", params={"weighting": "auto"}),
    MethodSpec(name="bod", kind="bod"),
    MethodSpec(name="smaa", kind="smaa"),
    MethodSpec(name="cone_quantile", kind="cone_quantile"),
    MethodSpec(name="mpi", kind="mpi"),
)


@pytest.fixture
def _config() -> SynthesisConfig:
    """Configuration de synthèse réduite, déterministe et rapide."""
    return SynthesisConfig(
        metric_columns=("HHI", "CDI2", "CDI3", "WORLD_HHI"),
        methods=_METHODS,
        min_group_size=3,
        smaa_n_draws=64,
        smaa_k=5,
        consensus=("borda", "copeland"),
        consensus_top_n=20,
        bootstrap_methods=("critic_sum",),
        bootstrap_levels=("global",),
        bootstrap_n=3,
    )


@pytest.fixture
def _run(df_synthesis_toy: pd.DataFrame, _config: SynthesisConfig):
    """Exécution unique de la synthèse, partagée par les tests."""
    return run_synthesis(df_synthesis_toy, _config)


# ──────────────────────────────────────────────────────────────────────
# Groupes et colonnes
# ──────────────────────────────────────────────────────────────────────


def test_group_keys_and_levels() -> None:
    """Un groupe par produit, par pays, puis un groupe unique."""
    config = SynthesisConfig()
    assert LEVELS == ("by_product", "by_reporter", "global")
    assert group_keys("by_product", config) == ("product",)
    assert group_keys("by_reporter", config) == ("reporter",)
    assert group_keys("global", config) == ()
    with pytest.raises(ValueError, match="Unknown level"):
        group_keys("by_country", config)


def test_iter_groups_partitions_the_context(
    df_synthesis_toy: pd.DataFrame, _config: SynthesisConfig
) -> None:
    """Les groupes d'un niveau partitionnent exactement les lignes du contexte."""
    df_context = df_synthesis_toy[df_synthesis_toy["TIME_PERIOD"] == "2023"]
    for level in LEVELS:
        positions = np.concatenate(
            [group for _, group in iter_groups(df_context, _config, level)]
        )
        assert sorted(positions.tolist()) == list(range(len(df_context)))
    # Niveau global : un groupe unique portant la sentinelle
    groups = list(iter_groups(df_context, _config, "global"))
    assert len(groups) == 1 and groups[0][0] == GROUP_SENTINEL


# ──────────────────────────────────────────────────────────────────────
# Contrat de sortie
# ──────────────────────────────────────────────────────────────────────


def test_scores_carry_the_expected_columns(_run, _config: SynthesisConfig) -> None:
    """Colonnes exactement celles de ``score_columns``, dans l'ordre."""
    df_scores, _, _ = _run
    assert list(df_scores.columns) == list(score_columns(_config))
    for level in LEVELS:
        assert str(df_scores[f"n_{level}"].dtype) == "Int64"
        assert str(df_scores[f"alert_{level}"].dtype) == "boolean"


def test_primary_key_is_unique(_run, df_synthesis_toy: pd.DataFrame) -> None:
    """Une ligne par cellule x méthode, clé primaire unique."""
    df_scores, _, _ = _run
    assert not df_scores.duplicated(PRIMARY_KEY).any()
    n_methods = len(_METHODS) + 2  # deux pseudo-méthodes de consensus
    assert len(df_scores) == len(df_synthesis_toy) * n_methods


def test_consensus_pseudo_methods_are_present(_run) -> None:
    """``consensus_borda`` et ``consensus_copeland`` figurent dans la table."""
    df_scores, _, _ = _run
    methods = set(df_scores["method"])
    assert f"{CONSENSUS_PREFIX}borda" in methods
    assert f"{CONSENSUS_PREFIX}copeland" in methods
    assert f"{CONSENSUS_PREFIX}kemeny" not in methods
    # Score du consensus : opposé du rang (convention « plus élevé = plus vulnérable »)
    consensus = df_scores[df_scores["method"] == f"{CONSENSUS_PREFIX}borda"]
    scored = consensus.dropna(subset=["rank_global"])
    assert not scored.empty
    assert np.allclose(scored["score_global"], -scored["rank_global"])


def test_rank_matches_score_within_every_group(_run, _config: SynthesisConfig) -> None:
    """Par groupe et par méthode, ``rank = rankdata(-score)``."""
    df_scores, _, _ = _run
    context = list(_config.context_columns)
    for level in LEVELS:
        keys = context + list(group_keys(level, _config)) + ["method"]
        for _, frame in df_scores.groupby(keys, sort=False):
            scored = frame.dropna(subset=[f"score_{level}"])
            if scored.empty:
                continue
            expected = stats.rankdata(-scored[f"score_{level}"].to_numpy())
            assert np.allclose(scored[f"rank_{level}"].to_numpy(), expected)


def test_incomplete_rows_are_not_scored(
    _run, df_synthesis_toy: pd.DataFrame, _config: SynthesisConfig
) -> None:
    """Une cellule incomplète reçoit ``NaN`` en score et en rang."""
    df_scores, df_fit, _ = _run
    incomplete = df_synthesis_toy[df_synthesis_toy["WORLD_HHI"].isna()]
    assert not incomplete.empty
    merged = df_scores.merge(incomplete[PRIMARY_KEY[:-1]], on=PRIMARY_KEY[:-1])
    real_methods = merged[~merged["method"].str.startswith(CONSENSUS_PREFIX)]
    for level in LEVELS:
        assert real_methods[f"score_{level}"].isna().all()
        assert real_methods[f"rank_{level}"].isna().all()
    # Le nombre de lignes exclues est rapporté
    assert "n_skipped_incomplete" in set(df_fit["statistic"])


def test_group_size_columns_count_the_scored_rows(_run) -> None:
    """``n_by_reporter`` compte les lignes effectivement scorées par la méthode."""
    df_scores, _, _ = _run
    mpi = df_scores[
        (df_scores["method"] == "mpi")
        & (df_scores["TIME_PERIOD"] == "2023")
        & (df_scores["reporter"] == "FR")
    ]
    scored = mpi["score_by_reporter"].notna().sum()
    assert set(mpi["n_by_reporter"].dropna().unique()) == {scored}


def test_method_below_min_group_size_is_skipped(_run) -> None:
    """Sous ``min_group_size``, la méthode est sautée avec sa ligne de diagnostic."""
    df_scores, df_fit, report = _run
    # `critic_sum` (défaut du registre : 30) ne peut pas être ajustée sur 3 pays
    critic = df_scores[df_scores["method"] == "critic_sum"]
    assert critic["score_by_product"].isna().all()
    assert critic["n_by_product"].notna().all()
    skipped = df_fit[df_fit["statistic"] == "skipped_min_group_size"]
    assert "critic_sum" in set(skipped["item_a"])
    assert report.levels["by_product"].n_methods_skipped > 0
    # Au niveau global (60 cellules), la même méthode est bien ajustée
    assert critic["score_global"].notna().any()


def test_alert_column_is_nullable_boolean(_run) -> None:
    """Seules les méthodes définissant une alerte renseignent ``alert_*``."""
    df_scores, _, _ = _run
    pareto = df_scores[df_scores["method"] == "pareto"]
    assert pareto["alert_global"].notna().any()
    mpi = df_scores[df_scores["method"] == "mpi"]
    assert mpi["alert_global"].isna().all()


def test_bootstrap_bounds_are_filled_where_requested(_run) -> None:
    """Bornes de rang renseignées pour les méthodes et niveaux demandés."""
    df_scores, _, _ = _run
    critic = df_scores[df_scores["method"] == "critic_sum"]
    bounded = critic.dropna(subset=["rank_low_global"])
    assert not bounded.empty
    assert (bounded["rank_low_global"] <= bounded["rank_high_global"]).all()
    # Niveaux hors `bootstrap_levels` : aucune borne
    assert critic["rank_low_by_reporter"].isna().all()


# ──────────────────────────────────────────────────────────────────────
# Diagnostics et rapport
# ──────────────────────────────────────────────────────────────────────


def test_fit_diagnostics_shape_and_sentinels(_run, _config: SynthesisConfig) -> None:
    """Format long des diagnostics, famille ``fit``, sentinelles ``'ALL'`` et ``''``."""
    _, df_fit, _ = _run
    expected = [
        *_config.context_columns,
        "level",
        "reporter",
        "product",
        "family",
        "statistic",
        "item_a",
        "item_b",
        "value",
        "n",
    ]
    assert list(df_fit.columns) == expected
    assert set(df_fit["family"]) == {"fit"}
    assert not df_fit[["reporter", "product", "item_a", "item_b"]].isna().any().any()
    # Groupe absent : sentinelle 'ALL' ; objet absent : sentinelle ''
    at_product = df_fit[df_fit["level"] == "by_product"]
    assert set(at_product["reporter"]) == {GROUP_SENTINEL}
    weights = df_fit[df_fit["statistic"] == "weight"]
    assert not weights.empty and (weights["item_b"] != ITEM_SENTINEL).all()
    assert (df_fit[df_fit["statistic"] == "kmo"]["item_b"] == ITEM_SENTINEL).all()


def test_auto_selection_is_reported(_run) -> None:
    """La méta-pondération ``auto`` rapporte son schéma retenu."""
    _, df_fit, _ = _run
    selections = df_fit[df_fit["statistic"].str.startswith("auto_selected__")]
    assert not selections.empty
    assert (selections["value"] == 1.0).all()
    assert set(selections["item_a"]) == {"auto_sum"}


def test_report_metrics_are_finite(_run) -> None:
    """``to_metrics()`` ne renvoie ni ``NaN`` ni infini (contrainte du suivi)."""
    _, _, report = _run
    metrics = report.to_metrics()
    assert metrics["synthesis.n_contexts"] == 2.0
    assert all(np.isfinite(value) for value in metrics.values())
    for level in LEVELS:
        assert metrics[f"synthesis.{level}.n_groups"] > 0
        assert f"synthesis.{level}.seconds_mpi" in metrics


def test_runner_is_pure(df_synthesis_toy: pd.DataFrame, _config: SynthesisConfig) -> None:
    """Le runner ne modifie pas sa table d'entrée et reste reproductible."""
    before = df_synthesis_toy.copy()
    first, _, _ = run_synthesis(df_synthesis_toy, _config, log_artifacts=False)
    pd.testing.assert_frame_equal(df_synthesis_toy, before)
    second, _, _ = run_synthesis(df_synthesis_toy, _config, log_artifacts=False)
    pd.testing.assert_frame_equal(first, second)


def _sorted_scores(frame: pd.DataFrame) -> pd.DataFrame:
    """Scores triés sur la clé primaire, pour comparer deux exécutions."""
    return frame.sort_values(PRIMARY_KEY).reset_index(drop=True)


def test_group_seed_depends_on_random_state_and_group_only() -> None:
    """La graine d'un groupe dérive de ``random_state`` et de sa clé, jamais de l'exécution."""
    import pickle

    from tradestat.trade.aggregation.synthesis import _group_seed

    config = SynthesisConfig(random_state=7)
    seed = _group_seed(config, ("A", 1), "by_product", "85411000")
    assert seed == _group_seed(config, ("A", 1), "by_product", "85411000")
    # Aller-retour pickle de la configuration et du contexte (envoi à un worker)
    sent_config, sent_context = pickle.loads(pickle.dumps((config, ("A", 1))))
    assert seed == _group_seed(sent_config, sent_context, "by_product", "85411000")
    # Une autre graine, un autre groupe ou un autre contexte donnent une autre graine
    assert seed != _group_seed(SynthesisConfig(random_state=8), ("A", 1), "by_product", "85411000")
    assert seed != _group_seed(config, ("A", 1), "by_product", "85411001")
    assert seed != _group_seed(config, ("A", 2), "by_product", "85411000")


def test_random_methods_do_not_depend_on_the_order_of_the_contexts(
    df_synthesis_toy: pd.DataFrame, _config: SynthesisConfig
) -> None:
    """Contextes calculés ensemble, en ordre inverse ou un par un : mêmes scores."""
    context_columns = list(_config.context_columns)
    frames = [frame for _, frame in df_synthesis_toy.groupby(context_columns, sort=False)]
    together, _, _ = run_synthesis(df_synthesis_toy, _config, log_artifacts=False)

    reversed_run, _, _ = run_synthesis(
        pd.concat(frames[::-1], ignore_index=True), _config, log_artifacts=False
    )
    alone = pd.concat(
        [run_synthesis(frame, _config, log_artifacts=False)[0] for frame in frames[::-1]],
        ignore_index=True,
    )
    pd.testing.assert_frame_equal(_sorted_scores(together), _sorted_scores(reversed_run))
    pd.testing.assert_frame_equal(_sorted_scores(together), _sorted_scores(alone))


def test_group_seed_does_not_depend_on_the_type_of_the_key_values() -> None:
    """Un même groupe lu en int32, int64, float ou texte reçoit la même graine."""
    from tradestat.trade.aggregation.synthesis import _group_seed

    config = SynthesisConfig(random_state=7)
    seeds = {
        _group_seed(config, ("A", flow, "V", period), "global", "ALL")
        for flow in (1, np.int32(1), np.int64(1), 1.0, np.float64(1.0))
        for period in (2022, np.int64(2022), 2022.0)
    }
    assert len(seeds) == 1


# ──────────────────────────────────────────────────────────────────────
# Cohérence de la configuration
# ──────────────────────────────────────────────────────────────────────


def test_default_config_runs_end_to_end(df_synthesis_toy: pd.DataFrame) -> None:
    """``SynthesisConfig()`` s'exécute sur une table aux colonnes par défaut."""
    config = SynthesisConfig()
    # Colonnes par défaut seulement : `WORLD_HHI` n'est pas requise
    df_metrics = df_synthesis_toy.drop(columns=["WORLD_HHI"])
    df_scores, _, report = run_synthesis(df_metrics, config, log_artifacts=False)
    assert list(df_scores.columns) == list(score_columns(config))
    assert report.n_contexts == 2
    # Niveau global : 60 cellules par contexte, au-dessus du plancher de taille
    assert df_scores["score_global"].notna().any()
    # Chaque méthode par défaut est ajustée sur les métriques de la configuration
    assert set(df_scores["method"]) >= {spec.name for spec in config.methods}


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        (
            {"methods": (MethodSpec(name="k", kind="mpi", metrics=("HHI", "WORLD_HHI")),)},
            r"Method 'k' asks for metric\(s\) \['WORLD_HHI'\].*\['HHI', 'CDI2', 'CDI3'\]",
        ),
        (
            {"polarities": (("WORLD_HHI", -1),)},
            r"Polarity metric\(s\) \['WORLD_HHI'\] are not in metric_columns",
        ),
        ({"polarities": (("HHI", 2),)}, r"must be -1 or 1"),
        (
            {"levels": ("by_country",)},
            r"Unknown level\(s\) \['by_country'\]. Available: \['by_product', "
            r"'by_reporter', 'global'\]",
        ),
        (
            {"bootstrap_levels": ("nowhere",)},
            r"Unknown bootstrap level\(s\) \['nowhere'\]. Available",
        ),
        (
            {"methods": (MethodSpec(name="m", kind="mpi", levels=("galaxy",)),)},
            r"Method 'm' has unknown level\(s\) \['galaxy'\]. Available",
        ),
        (
            {"consensus": ("plurality",)},
            r"Unknown consensus rule\(s\) \['plurality'\]. "
            r"Available: \['borda', 'copeland', 'kemeny'\]",
        ),
        (
            {"bootstrap_methods": ("ghost",)},
            r"Unknown bootstrap method\(s\) \['ghost'\]. Configured methods: \['mpi'\]",
        ),
        (
            {"methods": (MethodSpec(name="x", kind="not_a_kind"),)},
            r"Unknown method kind 'not_a_kind'. Available",
        ),
        (
            {"methods": (MethodSpec(name="a", kind="mpi"), MethodSpec(name="a", kind="mpi"))},
            r"Duplicated method name\(s\) \['a'\]",
        ),
    ],
)
def test_inconsistent_config_is_rejected_on_construction(overrides: dict, message: str) -> None:
    """Chaque incohérence est rejetée à la construction, avec les valeurs admises."""
    params = {"methods": (MethodSpec(name="mpi", kind="mpi"),), **overrides}
    with pytest.raises(ValueError, match=message):
        SynthesisConfig(**params)


def test_replace_revalidates_config(_config: SynthesisConfig) -> None:
    """``dataclasses.replace`` repasse par la validation."""
    with pytest.raises(ValueError, match="Unknown consensus rule"):
        replace(_config, consensus=("plurality",))
    assert replace(_config, consensus=("borda",)).consensus == ("borda",)


def test_run_synthesis_revalidates_config(
    df_synthesis_toy: pd.DataFrame, _config: SynthesisConfig
) -> None:
    """Une configuration altérée après construction est rejetée au lancement."""
    object.__setattr__(_config, "consensus", ("plurality",))
    with pytest.raises(ValueError, match="Unknown consensus rule"):
        run_synthesis(df_synthesis_toy, _config, log_artifacts=False)


# ──────────────────────────────────────────────────────────────────────
# Scores dégénérés : SMAA sur les petits groupes, garde « score constant »
# ──────────────────────────────────────────────────────────────────────


# Fonction de construction d'un contexte à un produit et `n` déclarants
def _single_product_frame(n: int, seed: int = 0, **extra_columns) -> pd.DataFrame:
    """Table fictive : un contexte, un produit, ``n`` déclarants.

    Le groupe ``by_product`` et le groupe ``global`` comptent ``n`` lignes ;
    chaque groupe ``by_reporter`` n'en compte qu'une (sauté).
    """
    rng = np.random.default_rng(seed)
    common = rng.normal(size=(n, 1))
    metrics = np.abs(0.6 * common + rng.normal(size=(n, 3)))
    df = pd.DataFrame(metrics, columns=["HHI", "CDI2", "CDI3"])
    df["freq"], df["flow"], df["indicators"], df["TIME_PERIOD"] = "A", "M", "V", "2023"
    df["reporter"] = [f"R{index:03d}" for index in range(n)]
    df["product"] = "P1"
    for name, value in extra_columns.items():
        df[name] = value
    return df


def test_default_smaa_ranks_a_group_of_forty_rows() -> None:
    """Valeurs par défaut sur 40 lignes : le facteur SMAA prend au moins deux
    valeurs (la profondeur absolue de 50 rendait tous les facteurs égaux à 1)."""
    df_scores, _, _ = run_synthesis(
        _single_product_frame(40), SynthesisConfig(), log_artifacts=False
    )
    smaa = df_scores[df_scores["method"] == "smaa"]
    assert smaa["score_by_product"].nunique() >= 2
    assert smaa["score_global"].nunique() >= 2


@pytest.mark.parametrize("n", [30, 40, 50, 51, 100])
def test_no_accepted_group_receives_a_constant_score(n: int) -> None:
    """Aucun groupe accepté, pour aucune méthode ni aucun consensus, ne reçoit
    un score constant : la garde saute la méthode plutôt que de l'écrire."""
    config = SynthesisConfig(smaa_n_draws=500)
    df_scores, _, _ = run_synthesis(_single_product_frame(n, seed=n), config, log_artifacts=False)
    for level in LEVELS:
        keys = list(group_keys(level, config))
        for method, df_method in df_scores.groupby("method"):
            scored = df_method.dropna(subset=[f"score_{level}"])
            groups = scored.groupby(keys) if keys else [(None, scored)]
            for _, df_group in groups:
                if len(df_group) >= 2:
                    assert df_group[f"score_{level}"].nunique() >= 2, (method, level)


def test_constant_score_is_skipped_and_left_out_of_the_consensus() -> None:
    """Une méthode ajustée sur une métrique constante classe tout le monde à
    égalité : elle est sautée (``skipped_constant_score``) et le consensus du
    groupe est identique à celui calculé sans elle."""
    df = _single_product_frame(40, CONST=1.0)
    methods = (
        MethodSpec(name="rank_mean", kind="rank_mean"),
        MethodSpec(name="mpi", kind="mpi"),
        MethodSpec(name="flat", kind="rank_mean", metrics=("CONST",)),
    )
    config = SynthesisConfig(
        metric_columns=("HHI", "CDI2", "CDI3", "CONST"),
        methods=methods,
        levels=("by_product",),
        min_group_size=3,
    )
    df_scores, df_fit, _ = run_synthesis(df, config, log_artifacts=False)
    flat = df_scores[df_scores["method"] == "flat"]
    assert flat["score_by_product"].isna().all()
    assert flat["rank_by_product"].isna().all()
    skipped = df_fit[df_fit["statistic"] == "skipped_constant_score"]
    assert set(skipped["item_a"]) == {"flat"}

    reference, _, _ = run_synthesis(
        df, replace(config, methods=methods[:2]), log_artifacts=False
    )
    for rule in ("borda", "copeland"):
        name = f"{CONSENSUS_PREFIX}{rule}"
        with_flat = df_scores[df_scores["method"] == name].set_index("reporter")
        without = reference[reference["method"] == name].set_index("reporter")
        pd.testing.assert_series_equal(
            with_flat["rank_by_product"], without["rank_by_product"].reindex(with_flat.index)
        )


@pytest.mark.parametrize(
    "overrides, message",
    [
        ({"bootstrap_methods": ("cone_quantile",)}, r"\['cone_quantile'\] have no fitted state"),
        ({"bootstrap_methods": ("pareto",)}, r"\['pareto'\] have no fitted state"),
        ({"bootstrap_n": 1}, r"bootstrap_n must be an integer >= 2"),
        ({"bootstrap_ci": 1.0}, r"bootstrap_ci must lie strictly between 0 and 1"),
        ({"smaa_n_draws": 0}, r"smaa_n_draws must be an integer >= 1"),
        ({"consensus_top_n": 0}, r"consensus_top_n must be an integer >= 1"),
        ({"smaa_top_share": 1.0}, r"top share must lie strictly between 0 and 1"),
        ({"smaa_k": 0}, r"cap k must be None or an integer >= 1"),
        (
            {"methods": (MethodSpec(name="s", kind="smaa", params={"top_share": 0.0}),)},
            r"top share must lie strictly between 0 and 1",
        ),
        (
            {"methods": (MethodSpec(name="m", kind="mpi", min_group_size=1),)},
            r"\['m'\] have a min_group_size below 2",
        ),
    ],
)
def test_degenerate_config_is_rejected_on_construction(overrides: dict, message: str) -> None:
    """Toute valeur qui rendrait un score constant ou un intervalle de rang de
    largeur nulle est refusée à la construction."""
    params = {
        "methods": (
            MethodSpec(name="pareto", kind="pareto"),
            MethodSpec(name="cone_quantile", kind="cone_quantile"),
            MethodSpec(name="smaa", kind="smaa"),
        ),
        **overrides,
    }
    with pytest.raises(ValueError, match=message):
        SynthesisConfig(**params)


def test_smaa_cap_is_optional() -> None:
    """``smaa_k=None`` : profondeur relative sans plafond, configuration admise."""
    assert SynthesisConfig(smaa_k=None).smaa_k is None
