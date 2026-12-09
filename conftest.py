"""Configuration pytest racine : exécution isolée des doctests du paquet.

Les doctests de ``tradestat`` s'exécutent avec ``pytest`` (option
``--doctest-modules``, voir ``pyproject.toml``). Aucun ne doit laisser de fichier
dans le dépôt : chacun s'exécute dans un dossier temporaire.
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterator

import pytest
from _pytest.doctest import DoctestItem


# Répertoire de travail temporaire des doctests (filet de sécurité : les exemples
# écrivent déjà dans leur propre dossier temporaire)
@pytest.fixture(autouse=True)
def _doctest_in_tmp_dir(
    request: pytest.FixtureRequest, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[None]:
    """Run every doctest from a temporary working directory.

    The fixture is autouse but acts on doctest items only, so that the regular
    tests keep the working directory they were written for.

    Args:
        request: Pytest request, used to recognise a doctest item.
        tmp_path: Per-test temporary directory.
        monkeypatch: Pytest monkeypatch, restoring the working directory.

    Yields:
        ``None`` once the working directory is switched.
    """
    if isinstance(request.node, DoctestItem):
        monkeypatch.chdir(tmp_path)
    yield
