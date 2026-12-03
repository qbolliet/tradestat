"""Indépendance de la méthodologie vis-à-vis de toute orchestration.

``tradestat`` doit pouvoir s'installer et s'exécuter seul : aucun de ses modules
n'importe Kedro, MLflow, argo-kedro, le socle ``armature`` ni le projet
``kedro_pipeline``, même paresseusement à l'import. Le contrôle statique est fait
par ``lint-imports`` ; ce test le complète à l'exécution : un sous-processus
importe ``tradestat`` et tous ses sous-modules derrière un chercheur de modules
qui refuse ces paquets.
"""

from __future__ import annotations

import subprocess
import sys
import textwrap
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

# Préfixes des modules interdits à la méthodologie
FORBIDDEN_PREFIXES = ("kedro", "mlflow", "argo_kedro", "armature", "kedro_pipeline")

# Script du sous-processus : chercheur refusant les modules interdits, puis import exhaustif
_SCRIPT = textwrap.dedent(
    """
    import importlib
    import pkgutil
    import sys

    FORBIDDEN = {forbidden!r}


    class ForbiddenFinder:
        # Chercheur placé en tête de sys.meta_path : refus des modules interdits
        @staticmethod
        def find_spec(name, path=None, target=None):
            if name.startswith(FORBIDDEN):
                raise ImportError(f"tradestat must not import {{name}}")
            return None


    sys.meta_path.insert(0, ForbiddenFinder())
    sys.path.insert(0, {root!r})

    import tradestat

    imported = ["tradestat"]
    for module in pkgutil.walk_packages(tradestat.__path__, prefix="tradestat."):
        importlib.import_module(module.name)
        imported.append(module.name)
    leaked = sorted(name for name in sys.modules if name.startswith(FORBIDDEN))
    assert not leaked, leaked
    print(len(imported))
    """
)


def test_tradestat_imports_without_any_orchestration_package() -> None:
    script = _SCRIPT.format(forbidden=FORBIDDEN_PREFIXES, root=str(REPO_ROOT))
    completed = subprocess.run(
        [sys.executable, "-c", script], cwd=REPO_ROOT, capture_output=True, text=True, check=False,
    )
    assert completed.returncode == 0, completed.stderr[-4000:]
    # Import exhaustif : le paquet et ses sous-paquets (trade, storage, tracking…)
    assert int(completed.stdout.strip().splitlines()[-1]) > 10


def test_the_finder_does_refuse_a_forbidden_module() -> None:
    # Témoin : le même mécanisme fait bien échouer l'import d'un paquet interdit
    script = _SCRIPT.format(forbidden=FORBIDDEN_PREFIXES, root=str(REPO_ROOT)) + "\nimport armature\n"
    completed = subprocess.run(
        [sys.executable, "-c", script], cwd=REPO_ROOT, capture_output=True, text=True, check=False,
    )
    assert completed.returncode != 0
    assert "tradestat must not import armature" in completed.stderr
