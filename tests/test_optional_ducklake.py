"""Tests du caractère optionnel de la dépendance ``dt_ducklake_manager``.

Seuls l'écriture DuckLake des résultats et leur relecture (existence de la table)
requièrent le paquet : le reste du package, lecture des tables sources comprise,
doit s'importer et fonctionner sans lui. L'absence du module est simulée
en plaçant ``None`` dans ``sys.modules`` — la machinerie d'importation de CPython
lève alors ``ImportError`` sur toute tentative d'importation.
"""

from __future__ import annotations

import importlib
import sys

import pytest


# Fixture de simulation de l'absence de dt_ducklake_manager
@pytest.fixture
def ducklake_manager_absent(monkeypatch: pytest.MonkeyPatch) -> None:
    """Rend ``dt_ducklake_manager`` non importable pour la durée du test.

    ``monkeypatch`` restaure ``sys.modules`` au démontage, y compris si le paquet
    était réellement installé et déjà chargé.
    """
    monkeypatch.setitem(sys.modules, "dt_ducklake_manager", None)
    # Sous-modules éventuellement déjà en cache : sans purge, un
    # `from dt_ducklake_manager.x import y` continuerait de résoudre
    for name in [k for k in sys.modules if k.startswith("dt_ducklake_manager.")]:
        monkeypatch.delitem(sys.modules, name)


# ──────────────────────────────────────────────────────────────────────
# Importation du package
# ──────────────────────────────────────────────────────────────────────


def test_import_tradestat_without_ducklake_manager(
    ducklake_manager_absent: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``import tradestat`` réussit sans la dépendance optionnelle."""
    # Purge du cache : le package est déjà importé par le reste de la suite,
    # l'importation doit être rejouée à froid pour être significative.
    # `monkeypatch` réinstalle les modules d'origine au démontage.
    for name in [
        k for k in sys.modules if k == "tradestat" or k.startswith("tradestat.")
    ]:
        monkeypatch.delitem(sys.modules, name)

    module = importlib.import_module("tradestat")

    # Les symboles de calcul restent exposés
    assert hasattr(module, "run_vulnerabilities")
    assert hasattr(module, "run_baci")

    # Loader / Saver tabulaires accessibles
    storage = importlib.import_module("tradestat.storage")
    assert storage.__all__ == ["Loader", "Saver"]


# ──────────────────────────────────────────────────────────────────────
# write_dataframe
# ──────────────────────────────────────────────────────────────────────


def test_write_result_raises_explicit_import_error(
    ducklake_manager_absent: None,
) -> None:
    """L'écriture par défaut lève une ``ImportError`` nommant l'extra à installer."""
    from tradestat.trade.vulnerabilities.runner import _write_result

    # L'importation précède tout usage de la connexion : `conn` et `result`
    # peuvent donc valoir None.
    with pytest.raises(ImportError, match=r"tradestat\[ducklake\]") as excinfo:
        _write_result(
            None,
            ["id"],
            writer=None,
            conn=None,
            catalog_alias="db",
            schema="s1",
            write_options=None,
        )

    assert "dt-ducklake-manager" in str(excinfo.value)


def test_injected_writer_does_not_need_the_extra(
    ducklake_manager_absent: None,
) -> None:
    """Un écrivain injecté par l'appelant se passe du paquet."""
    from tradestat.trade.vulnerabilities.runner import _write_result

    calls = []
    created = _write_result(
        "scores",
        ("id",),
        writer=lambda data, keys: calls.append((data, keys)) or True,
        conn=None,
        catalog_alias="db",
        schema="s1",
        write_options=None,
    )

    assert created is True
    assert calls == [("scores", ["id"])]


def test_read_previous_result_raises_explicit_import_error(
    ducklake_manager_absent: None,
) -> None:
    """La relecture d'un résultat (existence de la table) nomme l'extra manquant."""
    from tradestat.trade.vulnerabilities.runner import read_previous_result

    with pytest.raises(ImportError, match=r"tradestat\[ducklake\]"):
        read_previous_result(None, "db", "s1")


# ──────────────────────────────────────────────────────────────────────
# Contrat de données
# ──────────────────────────────────────────────────────────────────────


def test_local_fact_table_name_matches_the_data_contract() -> None:
    """Le nom local de la table de faits est celui de dt-ducklake-manager."""
    tables = pytest.importorskip("dt_ducklake_manager.tables")
    from tradestat.trade.vulnerabilities.runner import _FACT_TABLE

    assert _FACT_TABLE == tables.FACT_TABLE
