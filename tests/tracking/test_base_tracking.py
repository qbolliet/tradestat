"""Protocole minimal de suivi : `log_text` du traqueur neutre et séparateur des métriques."""

from __future__ import annotations

from dataclasses import dataclass

from tradestat.tracking import NULL_TRACKER, NullTracker, flatten_metrics


@dataclass
class _Inner:
    share: float = 0.5


@dataclass
class _Report:
    n: int = 3
    inner: _Inner = None
    flag: bool = True

    def __post_init__(self) -> None:
        self.inner = self.inner or _Inner()


def test_flatten_metrics_default_separator_is_unchanged() -> None:
    assert flatten_metrics(_Report(), prefix="step") == {"step.n": 3.0, "step.inner.share": 0.5, "step.flag": 1.0}


def test_flatten_metrics_slash_separator_groups_by_section() -> None:
    assert flatten_metrics(_Report(), prefix="step", sep="/") == {
        "step/n": 3.0, "step/inner/share": 0.5, "step/flag": 1.0,
    }
    assert flatten_metrics({"a": {"b": 1}}, sep="/") == {"a/b": 1.0}


def test_null_tracker_accepts_log_text() -> None:
    assert NullTracker().log_text("texte", "report/summary.md") is None
    assert NULL_TRACKER.log_text("texte", "a.md") is None
