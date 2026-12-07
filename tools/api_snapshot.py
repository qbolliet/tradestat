"""Capture et comparaison de l'API publique des packages.

Ce script parcourt récursivement le package ``tradestat.storage`` (chargeurs
tabulaires conservés localement ; le reste est fourni par ``statflows``), ou les packages
passés par ``--packages``. Pour chaque module exposant un ``__all__``, il sérialise dans
un JSON, pour chaque symbole réexporté :
le nom qualifié, le type (``class`` / ``function`` / ``constant`` / ``property``),
la signature ``inspect.signature`` pour les callables, ainsi que les méthodes
publiques des classes avec leur signature.

Avec ``--public-without-all``, un module sans ``__all__`` est aussi décrit : ses noms
publics (sans tiret bas initial) **définis** dans le module lui-même, et non importés.

Le snapshot obtenu sert de garde-fou : un mode ``--compare`` affiche le diff avec
un snapshot antérieur et sort en code 1 dès que l'API publique a bougé. Avec
``--normalize``, les parties des représentations qui changent d'une exécution ou d'un
système à l'autre (adresses mémoire, classes de chemin, ordre des ensembles) sont
neutralisées : sans cela, un snapshot versionné ne peut pas être comparé.

Examples:
    Génération d'un snapshot::

        $ python tools/api_snapshot.py tools/api_snapshot_before.json

    Comparaison avec un snapshot de référence (code retour 1 si divergence)::

        $ python tools/api_snapshot.py tools/api_snapshot_after.json \\
            --compare tools/api_snapshot_before.json

    Contrôle de l'API de tout le paquet contre la référence versionnée (les
    signatures dépendent de la version de Python : celle de la CI fait foi)::

        $ python tools/api_snapshot.py api.json --packages tradestat \\
            --public-without-all --normalize \\
            --compare tests/golden/api-tradestat.json

    La même commande, avec la référence pour fichier de sortie et sans
    ``--compare``, la réécrit après un changement d'API voulu.
"""

from __future__ import annotations

import argparse
import ast
import importlib
import inspect
import json
import pkgutil
import re
import sys
from typing import Any, Dict, List, Tuple

# Packages dont l'API publique est suivie
TRACKED_PACKAGES: Tuple[str, ...] = (
    "tradestat.storage",
)

# Longueur maximale par défaut de la représentation d'une constante
MAX_REPR_LENGTH = 200

# Parties d'une représentation propres à une exécution ou à un système
_MEMORY_ADDRESS = re.compile(r" at 0x[0-9A-Fa-f]+")
_PATH_CLASS = re.compile(r"\b(?:Windows|Posix)Path\(")
# Ensemble de chaînes, dont l'ordre d'affichage dépend de la graine de hachage
_SET_REPR = re.compile(r"(frozenset\(\{|(?<![\w)])\{)((?:'[^'\\]*'(?:, )?)+)(\})")

# Type alias pour la structure de snapshot : {module: {symbole: description}}
Snapshot = Dict[str, Dict[str, Any]]


def _safe_signature(obj: Any) -> str | None:
    """Return the ``inspect.signature`` string of an object, or None.

    Args:
        obj: Callable to introspect.

    Returns:
        The stringified signature, or None when it cannot be resolved.
    """
    try:
        return str(inspect.signature(obj))
    except (TypeError, ValueError):
        return None


def _describe_class_methods(cls: type) -> Dict[str, Dict[str, Any]]:
    """Describe the public methods and properties of a class.

    Args:
        cls: Class to introspect.

    Returns:
        Mapping ``{member_name: {"kind": ..., "signature": ...}}`` sorted by name,
        restricted to public members (no leading underscore) that are routines or
        properties.
    """
    members: Dict[str, Dict[str, Any]] = {}
    for name, member in inspect.getmembers(cls):
        if name.startswith("_"):
            continue
        if isinstance(member, property):
            members[name] = {"kind": "property", "signature": None}
        elif inspect.isfunction(member) or inspect.ismethod(member) or inspect.isbuiltin(member):
            members[name] = {"kind": "method", "signature": _safe_signature(member)}
        elif isinstance(member, (staticmethod, classmethod)):
            members[name] = {
                "kind": "method",
                "signature": _safe_signature(member.__func__),
            }
    return dict(sorted(members.items()))


def _describe_symbol(qualified_name: str, obj: Any, max_repr_length: int) -> Dict[str, Any]:
    """Describe a single public symbol exported by a module.

    Args:
        qualified_name: Fully qualified name (``module.symbol``).
        obj: The object bound to that symbol.
        max_repr_length: Maximum length of a constant ``repr`` (0: no limit).

    Returns:
        Description dict with keys ``qualified_name``, ``kind`` and, depending on
        the kind, ``signature`` (callables), ``methods`` (classes) or ``value``
        (constants).
    """
    description: Dict[str, Any] = {"qualified_name": qualified_name}

    if inspect.isclass(obj):
        description["kind"] = "class"
        description["signature"] = _safe_signature(obj)
        description["methods"] = _describe_class_methods(obj)
    elif inspect.isfunction(obj) or inspect.isbuiltin(obj) or inspect.ismethod(obj):
        description["kind"] = "function"
        description["signature"] = _safe_signature(obj)
    elif callable(obj) and not isinstance(obj, type):
        # Instances callables (ex. objets partiels, singletons configurés)
        description["kind"] = "function"
        description["signature"] = _safe_signature(obj)
    else:
        description["kind"] = "constant"
        description["value"] = _safe_repr(obj, max_repr_length)

    return description


def _safe_repr(obj: Any, max_len: int) -> str:
    """Return a truncated ``repr`` of an object, never raising.

    Args:
        obj: Object to represent.
        max_len: Maximum length of the returned string (0: no limit).

    Returns:
        A ``repr`` string, truncated with an ellipsis when longer than ``max_len``.
    """
    try:
        text = repr(obj)
    except Exception:  # noqa: BLE001 - un repr défaillant ne doit pas casser le snapshot
        text = f"<unrepresentable {type(obj).__name__}>"
    if max_len and len(text) > max_len:
        text = text[: max_len - 3] + "..."
    return text


def _iter_modules(package_name: str) -> List[str]:
    """Return the names of ``package_name`` and all its importable submodules.

    Args:
        package_name: Dotted path of the root package.

    Returns:
        Sorted list of module names.

    Raises:
        ImportError: If the root package itself cannot be imported.
    """
    root = importlib.import_module(package_name)
    names = {package_name}
    for module_info in pkgutil.walk_packages(root.__path__, prefix=f"{package_name}."):
        names.add(module_info.name)
    return sorted(names)


def _defined_public_names(module: Any) -> List[str]:
    """Return the public names defined by a module itself (not imported into it).

    A name is public when it has no leading underscore. Classes and functions
    count when their ``__module__`` is the module; other objects (constants)
    count when the module assigns them at top level, read from its source.

    Args:
        module: Imported module.

    Returns:
        Sorted public names.

    Examples:
        >>> import json
        >>> "dumps" in _defined_public_names(json), "codecs" in _defined_public_names(json)
        (True, False)
    """
    names = set()
    for name, obj in vars(module).items():
        if name.startswith("_") or inspect.ismodule(obj):
            continue
        if inspect.isclass(obj) or inspect.isfunction(obj):
            if getattr(obj, "__module__", None) == module.__name__:
                names.add(name)
    # Constantes : affectations de premier niveau du source du module
    try:
        tree = ast.parse(inspect.getsource(module))
    except (OSError, TypeError, SyntaxError):
        tree = None
    if tree is not None:
        for node in tree.body:
            targets = node.targets if isinstance(node, ast.Assign) else (
                [node.target] if isinstance(node, ast.AnnAssign) else []
            )
            for target in targets:
                if isinstance(target, ast.Name) and not target.id.startswith("_") and hasattr(module, target.id):
                    obj = getattr(module, target.id)
                    if not inspect.ismodule(obj):
                        names.add(target.id)
    return sorted(names)


def build_snapshot(
    packages: Tuple[str, ...] = TRACKED_PACKAGES,
    public_without_all: bool = False,
    max_repr_length: int = MAX_REPR_LENGTH,
) -> Snapshot:
    """Build the public-API snapshot for the given packages.

    Args:
        packages: Dotted paths of the root packages to introspect.
        public_without_all: Also describe the modules without ``__all__``, from
            the public names they define themselves.
        max_repr_length: Maximum length of a constant ``repr`` (0: no limit).

    Returns:
        Mapping ``{module_name: {symbol_name: description}}`` sorted by module and
        by symbol. By default only modules exposing a non-empty ``__all__`` are
        included.
    """
    snapshot: Snapshot = {}

    for package_name in packages:
        for module_name in _iter_modules(package_name):
            try:
                module = importlib.import_module(module_name)
            except Exception as exc:  # noqa: BLE001 - un module cassé est signalé, pas fatal
                print(f"[warn] import impossible : {module_name} ({exc})", file=sys.stderr)
                continue

            exported = getattr(module, "__all__", None)
            if not exported and public_without_all:
                exported = _defined_public_names(module)
            if not exported:
                continue

            module_entry: Dict[str, Any] = {}
            for symbol_name in sorted(exported):
                if not hasattr(module, symbol_name):
                    print(
                        f"[warn] {module_name}.__all__ référence un symbole absent : {symbol_name}",
                        file=sys.stderr,
                    )
                    continue
                obj = getattr(module, symbol_name)
                module_entry[symbol_name] = _describe_symbol(
                    f"{module_name}.{symbol_name}", obj, max_repr_length
                )

            if module_entry:
                snapshot[module_name] = module_entry

    return dict(sorted(snapshot.items()))


def _normalize_text(text: str) -> str:
    """Neutralise the run- and system-dependent parts of a representation.

    Args:
        text: Signature, ``repr`` or any other string of a snapshot.

    Returns:
        The string with memory addresses elided, ``WindowsPath`` and
        ``PosixPath`` written ``Path`` and the elements of string sets sorted.

    Examples:
        >>> _normalize_text("<object at 0x7F3A>")
        '<object at 0x…>'
        >>> _normalize_text("(PosixPath('a'), frozenset({'b', 'a'}))")
        "(Path('a'), frozenset({'a', 'b'}))"
    """
    text = _MEMORY_ADDRESS.sub(" at 0x…", text)
    text = _PATH_CLASS.sub("Path(", text)

    def _sorted_set(match: re.Match[str]) -> str:
        items = sorted(re.findall(r"'[^'\\]*'", match.group(2)))
        return f"{match.group(1)}{', '.join(items)}{match.group(3)}"

    return _SET_REPR.sub(_sorted_set, text)


def normalize_snapshot(node: Any, max_repr_length: int = MAX_REPR_LENGTH) -> Any:
    """Make a snapshot comparable across runs and operating systems.

    Constant representations are truncated **after** normalisation: cutting the
    raw ``repr`` would stop at a place depending on the length of the memory
    addresses it contains. The snapshot must therefore be built without
    truncation (``max_repr_length=0``).

    Args:
        node: Snapshot, or any part of it (dict, list, string or scalar).
        max_repr_length: Maximum length of a ``value`` string (0: no limit).

    Returns:
        A normalised copy of ``node``.

    Examples:
        >>> normalize_snapshot({"value": "abcdefgh"}, max_repr_length=6)
        {'value': 'abc...'}
        >>> normalize_snapshot({"signature": "(x=<f at 0x1A>)"})
        {'signature': '(x=<f at 0x…>)'}
    """
    if isinstance(node, str):
        return _normalize_text(node)
    if isinstance(node, list):
        return [normalize_snapshot(item, max_repr_length) for item in node]
    if not isinstance(node, dict):
        return node

    normalized = {}
    for key, value in node.items():
        value = normalize_snapshot(value, max_repr_length)
        if key == "value" and isinstance(value, str) and max_repr_length and len(value) > max_repr_length:
            value = value[: max_repr_length - 3] + "..."
        normalized[key] = value
    return normalized


def _diff_symbol(module: str, name: str, before: Dict[str, Any], after: Dict[str, Any]) -> List[str]:
    """Return the human-readable diff lines for a single symbol.

    Args:
        module: Name of the module owning the symbol.
        name: Symbol name.
        before: Previous description.
        after: Current description.

    Returns:
        List of diff lines (empty when the symbol is unchanged).
    """
    lines: List[str] = []
    prefix = f"  {module}.{name}"

    if before.get("kind") != after.get("kind"):
        lines.append(f"{prefix}: type {before.get('kind')} -> {after.get('kind')}")

    if before.get("signature") != after.get("signature"):
        lines.append(
            f"{prefix}: signature {before.get('signature')} -> {after.get('signature')}"
        )

    if before.get("value") != after.get("value"):
        lines.append(f"{prefix}: valeur {before.get('value')} -> {after.get('value')}")

    before_methods = before.get("methods", {}) or {}
    after_methods = after.get("methods", {}) or {}
    for method_name in sorted(set(before_methods) - set(after_methods)):
        lines.append(f"{prefix}.{method_name}: méthode supprimée")
    for method_name in sorted(set(after_methods) - set(before_methods)):
        lines.append(f"{prefix}.{method_name}: méthode ajoutée")
    for method_name in sorted(set(before_methods) & set(after_methods)):
        b_method = before_methods[method_name]
        a_method = after_methods[method_name]
        if b_method != a_method:
            lines.append(
                f"{prefix}.{method_name}: {b_method.get('signature')} -> {a_method.get('signature')}"
            )

    return lines


def diff_snapshots(before: Snapshot, after: Snapshot) -> List[str]:
    """Compute the diff between two snapshots.

    Args:
        before: Reference snapshot.
        after: Current snapshot.

    Returns:
        List of diff lines. An empty list means the public API is unchanged.
    """
    lines: List[str] = []

    for module in sorted(set(before) - set(after)):
        lines.append(f"- module supprimé : {module}")
    for module in sorted(set(after) - set(before)):
        lines.append(f"+ module ajouté : {module}")

    for module in sorted(set(before) & set(after)):
        before_symbols = before[module]
        after_symbols = after[module]
        for name in sorted(set(before_symbols) - set(after_symbols)):
            lines.append(f"- symbole supprimé : {module}.{name}")
        for name in sorted(set(after_symbols) - set(before_symbols)):
            lines.append(f"+ symbole ajouté : {module}.{name}")
        for name in sorted(set(before_symbols) & set(after_symbols)):
            lines.extend(
                _diff_symbol(module, name, before_symbols[name], after_symbols[name])
            )

    return lines


def _parse_args(argv: List[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments.

    Args:
        argv: Optional argument list (defaults to ``sys.argv``).

    Returns:
        Parsed namespace with ``output``, ``packages``, ``public_without_all``,
        ``max_repr_length``, ``normalize`` and ``compare`` attributes.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("output", help="Chemin du fichier JSON de sortie du snapshot.")
    parser.add_argument(
        "--packages",
        nargs="+",
        metavar="PACKAGE",
        default=list(TRACKED_PACKAGES),
        help="Packages racines à décrire (défaut : %(default)s).",
    )
    parser.add_argument(
        "--public-without-all",
        action="store_true",
        help=(
            "Décrire aussi les modules sans __all__, à partir des noms publics qu'ils "
            "définissent eux-mêmes."
        ),
    )
    parser.add_argument(
        "--max-repr-length",
        type=int,
        default=MAX_REPR_LENGTH,
        help="Longueur maximale des représentations de constantes, 0 sans limite (défaut : %(default)s).",
    )
    parser.add_argument(
        "--normalize",
        action="store_true",
        help=(
            "Neutraliser ce qui dépend de l'exécution ou du système (adresses mémoire, "
            "classes de chemin, ordre des ensembles), avant troncature."
        ),
    )
    parser.add_argument(
        "--compare",
        metavar="FICHIER",
        help=(
            "Snapshot antérieur à comparer au snapshot courant. Affiche le diff et "
            "sort en code 1 si l'API publique a changé."
        ),
    )
    return parser.parse_args(argv)


def main(argv: List[str] | None = None) -> int:
    """Entry point.

    Args:
        argv: Optional argument list (defaults to ``sys.argv``).

    Returns:
        Process exit code: 0 if the API is unchanged (or no comparison was
        requested), 1 if ``--compare`` detected a change.
    """
    args = _parse_args(argv)

    snapshot = build_snapshot(
        tuple(args.packages),
        public_without_all=args.public_without_all,
        # Troncature différée après la normalisation, le cas échéant
        max_repr_length=0 if args.normalize else args.max_repr_length,
    )
    if args.normalize:
        snapshot = normalize_snapshot(snapshot, args.max_repr_length)
    with open(args.output, "w", encoding="utf-8") as handle:
        json.dump(snapshot, handle, indent=2, ensure_ascii=False, sort_keys=True)
        handle.write("\n")
    print(f"Snapshot écrit : {args.output}")

    if not args.compare:
        return 0

    with open(args.compare, "r", encoding="utf-8") as handle:
        reference = json.load(handle)

    changes = diff_snapshots(reference, snapshot)
    if not changes:
        print(f"API publique inchangée par rapport à {args.compare}.")
        return 0

    print(f"\nChangements d'API par rapport à {args.compare} :")
    for line in changes:
        print(line)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
