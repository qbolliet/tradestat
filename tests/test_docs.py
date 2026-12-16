"""Site de documentation : couverture de la navigation et exemples du guide.

Deux garde-fous complètent la construction ``mkdocs build --strict`` : chaque module
public du paquet a une page de référence de l'API présente dans la navigation, et les
exemples Python du guide d'usage s'exécutent (ils partagent un même espace de noms, dans
l'ordre de la page, comme un lecteur qui les enchaîne).
"""

from __future__ import annotations

import os
import re
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
PACKAGE = REPO_ROOT / "tradestat"
DOCS = REPO_ROOT / "docs"


def public_modules() -> set[str]:
    """Return the dotted names of the public modules of the package.

    A module is public when neither it nor any of its parents starts with an underscore;
    the ``__init__`` files of packages only re-export and have no page of their own.
    """
    modules = set()
    for path in PACKAGE.rglob("*.py"):
        parts = path.relative_to(REPO_ROOT).with_suffix("").parts
        if parts[-1] == "__init__" or any(part.startswith("_") for part in parts):
            continue
        modules.add(".".join(parts))
    return modules


def documented_modules() -> set[str]:
    """Return the modules rendered by a page listed in the navigation of ``mkdocs.yml``."""
    config = (REPO_ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    # Lecture textuelle de la navigation (le fichier porte des étiquettes YAML propres à
    # mkdocs, que le chargeur sûr refuse)
    nav = config.split("\nnav:", 1)[1]
    pages = re.findall(r":\s*(\S+\.md)\s*$", nav, flags=re.MULTILINE)
    documented = set()
    for page in pages:
        text = (DOCS / page).read_text(encoding="utf-8")
        documented.update(re.findall(r"^:::\s+(\S+)\s*$", text, flags=re.MULTILINE))
    return documented


def test_every_public_module_is_in_the_navigation():
    missing = public_modules() - documented_modules()
    assert not missing, f"modules absent de la navigation : {sorted(missing)}"


def test_navigation_only_documents_existing_modules():
    unknown = documented_modules() - public_modules()
    assert not unknown, f"pages d'API sans module public : {sorted(unknown)}"


def test_guide_examples_run(tmp_path, monkeypatch):
    text = (DOCS / "guide.md").read_text(encoding="utf-8")
    blocks = re.findall(r"^```python\n(.*?)^```", text, flags=re.MULTILINE | re.DOTALL)
    assert blocks, "aucun exemple Python dans le guide"
    # Les exemples écrivent leurs fichiers dans un dossier temporaire
    monkeypatch.chdir(tmp_path)
    namespace: dict = {"__name__": "guide"}
    for index, block in enumerate(blocks, start=1):
        try:
            exec(compile(block, f"guide.md[bloc {index}]", "exec"), namespace)
        except ImportError as error:
            pytest.skip(f"dépendance optionnelle absente : {error}")
    assert os.path.exists(tmp_path / "scores.parquet")
