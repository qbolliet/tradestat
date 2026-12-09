"""Tests des estimateurs sklearn (``tradestat.trade.aggregation.estimators``).

Couverture des deux estimateurs qui refusent de choisir une pondération et
explorent le simplexe entier — :class:`ConeQuantileScorer` et
:class:`SmaaScorer` — et des registres qu'ils partagent avec
:class:`WeightedAggregator` (rang moyen, VIKOR, projection blanchie).
"""

from __future__ import annotations

import numpy as np
import pytest

from tradestat.trade.aggregation.estimators import (
    AGGREGATION_REGISTRY,
    _WEIGHT_FREE_AGGREGATIONS,
    ConeQuantileScorer,
    SmaaScorer,
    WeightedAggregator,
)


# ──────────────────────────────────────────────────────────────────────
# Registres
# ──────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    "aggregation", ["rank_mean", "vikor", "whitened_projection"]
)
def test_new_aggregations_are_registered(aggregation: str) -> None:
    """Les trois méthodes ajoutées sont pilotables par configuration."""
    assert aggregation in AGGREGATION_REGISTRY


def test_weight_free_aggregations_are_the_three_implicit_ones() -> None:
    """MPI, Mahalanobis et projection blanchie portent leur pondération
    implicitement : aucun vecteur de poids ne doit leur être ajusté."""
    assert _WEIGHT_FREE_AGGREGATIONS == {"mpi", "mahalanobis", "whitened_projection"}


@pytest.mark.parametrize("aggregation", ["rank_mean", "vikor"])
def test_weighted_aggregator_drives_the_new_aggregations(
    X_minmax: np.ndarray, aggregation: str
) -> None:
    """Bout en bout : pondération endogène + nouvelle agrégation."""
    aggregator = WeightedAggregator(weighting="entropy", aggregation=aggregation)
    scores = aggregator.fit(X_minmax).predict(X_minmax)
    assert scores.shape == (X_minmax.shape[0],)
    assert aggregator.weights_.shape == (X_minmax.shape[1],)


def test_weighted_aggregator_skips_weights_for_whitened_projection(
    X_uniform: np.ndarray,
) -> None:
    """Agrégation sans poids : ``weights_`` reste ``None`` et aucun
    avertissement n'est émis."""
    aggregator = WeightedAggregator(aggregation="whitened_projection").fit(X_uniform)
    assert aggregator.weights_ is None
    scores = aggregator.predict(X_uniform)
    assert scores.shape == (X_uniform.shape[0],)


# ──────────────────────────────────────────────────────────────────────
# ConeQuantileScorer
# ──────────────────────────────────────────────────────────────────────


def test_cone_quantile_scorer_reuses_its_draws(X_minmax: np.ndarray) -> None:
    """Les tirages sont fixés dans ``fit`` : deux ``predict`` successifs
    renvoient exactement le même score."""
    scorer = ConeQuantileScorer(n_draws=200, random_state=0).fit(X_minmax)
    np.testing.assert_array_equal(scorer.predict(X_minmax), scorer.predict(X_minmax))
    assert scorer.weight_draws_.shape == (200, X_minmax.shape[1])


def test_cone_quantile_scorer_bounds_frame_the_score(X_minmax: np.ndarray) -> None:
    """Le score par défaut est la borne « pire cas » ; l'écart des deux bornes
    mesure l'indétermination par produit."""
    scorer = ConeQuantileScorer(n_draws=200).fit(X_minmax)
    lower, upper = scorer.bounds(X_minmax)
    np.testing.assert_array_equal(scorer.predict(X_minmax), lower)
    assert np.all(lower <= upper)


def test_cone_quantile_scorer_upper_bound_dominates_lower(
    X_minmax: np.ndarray,
) -> None:
    """``bound="upper"`` renvoie la borne « meilleur cas »."""
    lower_scorer = ConeQuantileScorer(n_draws=200, random_state=0).fit(X_minmax)
    upper_scorer = ConeQuantileScorer(
        n_draws=200, random_state=0, bound="upper"
    ).fit(X_minmax)
    assert np.all(upper_scorer.predict(X_minmax) >= lower_scorer.predict(X_minmax))


def test_cone_quantile_scorer_rejects_unknown_bound(X_minmax: np.ndarray) -> None:
    """Une borne inconnue lève ``ValueError`` dès ``fit``."""
    with pytest.raises(ValueError):
        ConeQuantileScorer(bound="median").fit(X_minmax)


# ──────────────────────────────────────────────────────────────────────
# SmaaScorer
# ──────────────────────────────────────────────────────────────────────


def test_smaa_scorer_returns_the_confidence_factor(X_minmax: np.ndarray) -> None:
    """Le score est la part des pondérations admissibles plaçant le produit
    dans les ``k`` premiers : dans ``[0, 1]``, et ``result_`` conserve le
    ``SmaaResult`` complet."""
    scorer = SmaaScorer(k=50, n_draws=200, random_state=0)
    scores = scorer.fit_predict(X_minmax)
    assert scores.shape == (X_minmax.shape[0],)
    assert scores.min() >= 0.0 and scores.max() <= 1.0
    np.testing.assert_allclose(scores, scorer.result_.confidence_factor)
    assert scorer.result_.central_weight.shape == X_minmax.shape[:1] + (
        X_minmax.shape[1],
    )


def test_smaa_scorer_reuses_its_draws(X_minmax: np.ndarray) -> None:
    """Tirages fixés dans ``fit`` : ``predict`` est déterministe."""
    scorer = SmaaScorer(k=50, n_draws=200, random_state=0).fit(X_minmax)
    np.testing.assert_array_equal(scorer.predict(X_minmax), scorer.predict(X_minmax))
    assert scorer.weight_draws_.shape == (200, X_minmax.shape[1])


def test_smaa_scorer_confidence_factor_ranks_the_dominant_first() -> None:
    """Un produit dominant est dans le top 1 sous *toute* pondération ; un
    produit dominé n'y est jamais."""
    X = np.array([[1.0, 1.0], [0.5, 0.6], [0.0, 0.0]])
    scores = SmaaScorer(k=1, n_draws=200, random_state=0).fit_predict(X)
    np.testing.assert_allclose(scores, [1.0, 0.0, 0.0])


def test_smaa_scorer_rejects_weight_free_aggregation(X_minmax: np.ndarray) -> None:
    """Explorer le simplexe n'a aucun sens pour une agrégation qui ignore ses
    poids : ``ValueError`` explicite."""
    with pytest.raises(ValueError, match="ignores its weights"):
        SmaaScorer(aggregation="mahalanobis").fit(X_minmax)


def test_smaa_scorer_rejects_unknown_aggregation(X_minmax: np.ndarray) -> None:
    """Une agrégation hors registre lève ``ValueError``."""
    with pytest.raises(ValueError, match="Unknown aggregation"):
        SmaaScorer(aggregation="borda").fit(X_minmax)


# ──────────────────────────────────────────────────────────────────────
# SmaaScorer : profondeur relative à la taille du groupe
# ──────────────────────────────────────────────────────────────────────

# Combinaisons (part de tête, plafond absolu) : défaut, plafond actif sur les
# petits groupes, part extrême sans plafond, demi-groupe
_SMAA_DEPTHS = [(0.1, 50), (0.99, 5), (0.99, None), (0.5, 50)]
_SMAA_SIZES = [2, 3, 4, 5, 6, 30, 40, 49, 50, 51, 100]


# Fonction utilitaire : profondeur attendue, écrite indépendamment du code testé
def _expected_depth(n: int, top_share: float, k) -> int:
    """Profondeur ``max(1, min(ceil(top_share * n), k, n - 1))``."""
    depth = int(np.ceil(round(top_share * n, 9)))
    if k is not None:
        depth = min(depth, k)
    return max(1, min(depth, n - 1))


@pytest.mark.parametrize("n", _SMAA_SIZES)
@pytest.mark.parametrize("top_share, k", _SMAA_DEPTHS)
def test_smaa_scorer_never_returns_a_constant_score(n: int, top_share: float, k) -> None:
    """Quelle que soit la taille du groupe, le facteur de confiance prend au
    moins deux valeurs : la profondeur ne dépasse jamais ``n - 1``, et la
    somme des facteurs (égale à la profondeur) reste inférieure à ``n``."""
    X = np.random.default_rng(n).random((n, 3))
    scorer = SmaaScorer(top_share=top_share, k=k, n_draws=200, random_state=0)
    scores = scorer.fit_predict(X)
    assert np.unique(scores).size >= 2
    assert scorer.result_.k == _expected_depth(n, top_share, k)
    assert scores.sum() == pytest.approx(scorer.result_.k)


@pytest.mark.parametrize("n, depth", [(4, 3), (5, 4), (6, 5)])
def test_smaa_scorer_boundaries_around_the_cap(n: int, depth: int) -> None:
    """Frontières ``n = k - 1, k, k + 1`` pour ``k = 5`` : la profondeur vaut
    ``n - 1`` tant que le plafond n'est pas atteint, puis ``k``."""
    X = np.random.default_rng(n).random((n, 3))
    scorer = SmaaScorer(top_share=0.99, k=5, n_draws=200, random_state=0)
    scores = scorer.fit_predict(X)
    assert scorer.result_.k == depth
    assert np.unique(scores).size >= 2


@pytest.mark.parametrize("n", [4, 5, 6, 40])
@pytest.mark.parametrize("top_share, k", [(0.99, 5), (0.1, 50)])
def test_smaa_scorer_respects_dominance(n: int, top_share: float, k) -> None:
    """Une unité dominée ne passe jamais devant celle qui la domine : chaque
    ligne domine strictement la suivante, les facteurs sont donc décroissants."""
    rng = np.random.default_rng(n)
    # Chaînes de dominance : cumuls décroissants d'incréments strictement positifs
    X = np.cumsum(rng.random((n, 3)) + 0.01, axis=0)[::-1]
    scores = SmaaScorer(top_share=top_share, k=k, n_draws=200, random_state=0).fit_predict(X)
    assert np.all(np.diff(scores) <= 0.0)
    # Données mêlées : toute paire dominante garde un facteur au moins égal
    Y = rng.random((n, 3))
    scores = SmaaScorer(top_share=top_share, k=k, n_draws=200, random_state=0).fit_predict(Y)
    dominates = (Y[:, None, :] >= Y[None, :, :]).all(axis=2) & (
        Y[:, None, :] > Y[None, :, :]
    ).any(axis=2)
    rows, columns = np.nonzero(dominates)
    assert np.all(scores[rows] >= scores[columns])


def test_smaa_scorer_is_reproducible() -> None:
    """Même graine : mêmes tirages et mêmes scores, d'un estimateur à l'autre."""
    X = np.random.default_rng(0).random((40, 3))
    first = SmaaScorer(n_draws=200, random_state=7).fit(X)
    second = SmaaScorer(n_draws=200, random_state=7).fit(X)
    np.testing.assert_array_equal(first.weight_draws_, second.weight_draws_)
    np.testing.assert_array_equal(first.predict(X), second.predict(X))


@pytest.mark.parametrize(
    "params", [{"top_share": 0.0}, {"top_share": 1.0}, {"top_share": -0.1}, {"k": 0}]
)
def test_smaa_scorer_rejects_a_degenerate_depth(params) -> None:
    """Une part hors de ``]0, 1[`` ou un plafond nul lève ``ValueError`` à
    l'ajustement (convention sklearn)."""
    X = np.random.default_rng(0).random((10, 3))
    with pytest.raises(ValueError, match="SMAA"):
        SmaaScorer(**params).fit(X)


def test_smaa_scorer_rejects_a_single_row() -> None:
    """Une seule ligne ne se classe pas : ``ValueError`` à la prédiction."""
    X = np.random.default_rng(0).random((10, 3))
    scorer = SmaaScorer(n_draws=50).fit(X)
    with pytest.raises(ValueError, match="at least two units"):
        scorer.predict(X[:1])
