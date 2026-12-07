"""Invalidation of the fingerprints of a freshness registry: historical entry point.

Equivalent of ``kedro trade invalidate-freshness`` (same options, same exit
codes), kept for the ``invalidate-freshness-script`` entry point. The
procedure, the options and the step declarations are documented with the
command (:mod:`armature.kedro.invalidation`, :mod:`kedro_pipeline.invalidation`).

Examples::

    invalidate-freshness-script --step partners --metrics HHI --reporters "FR;DE" --dry-run
    invalidate-freshness-script --step synthesis --reset-cursor
"""
# Importation des modules
# Modules de base
import sys
from typing import Optional, Sequence

# Paquet du projet Kedro et commande reprise
PROJECT_PACKAGE = "kedro_pipeline"
COMMAND = ("trade", "invalidate-freshness")


# Fonction principale
def main(argv: Optional[Sequence[str]] = None) -> int:
    """Run ``kedro trade invalidate-freshness`` with the given arguments.

    Args:
        argv: Command-line arguments (``sys.argv[1:]`` by default).

    Returns:
        Exit code: ``0`` on success, ``2`` on an invalid argument.
    """
    from kedro.framework.project import configure_project

    # Projet configuré avant la commande : ses réglages et son catalogue sont trouvés
    # quel que soit le dossier courant
    configure_project(PROJECT_PACKAGE)
    from kedro_pipeline.cli import cli

    arguments = list(sys.argv[1:] if argv is None else argv)
    try:
        cli.main([*COMMAND, *arguments], prog_name="invalidate-freshness-script", standalone_mode=True)
    except SystemExit as exit_:
        return int(exit_.code or 0) if not isinstance(exit_.code, str) else 1
    return 0


# Exécution du script principal
if __name__ == "__main__":
    raise SystemExit(main())
