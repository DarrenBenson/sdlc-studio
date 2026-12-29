#!/usr/bin/env python3
"""SDLC Studio config loader.

`templates/config-defaults.yaml` is the single source of truth for skill defaults.
This loader reads it (merged with an optional project `sdlc-studio/.config.yaml`
override) so scripts read the value instead of re-deriving it from a markdown
table. Before this, every default lived in three places - the YAML, a duplicate
fenced block in reference-config.md, and a prose table - and drifted.

PyYAML is required and imported lazily. A project `.config.yaml` that is
present when PyYAML will not import is refused with `sdlc_md.PyYamlRequired`, never read as
the defaults; with no project config there is nothing to misread, and `get` still degrades.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import outside_text, sdlc_md  # noqa: E402

DEFAULTS_PATH = Path(__file__).resolve().parent.parent / "templates" / "config-defaults.yaml"


class _PyYamlMissing(RuntimeError):
    """PyYAML will not import and no project config is present to refuse over. A RuntimeError,
    so `get` still degrades on it; `main` turns it into a one-line refusal for the CLI."""


def _yaml():
    try:
        import yaml
    except ImportError as exc:
        raise _PyYamlMissing(outside_text.own(
            "config loading needs PyYAML (pip install pyyaml)")) from exc
    return yaml


def _load_errors() -> tuple[type[BaseException], ...]:
    """The exception types `get` degrades on. BG0160: a malformed `.config.yaml` makes
    `yaml.safe_load` raise `yaml.YAMLError` (Parser/Scanner errors) - a subclass of Exception,
    NOT ValueError - so it slipped past the old `(RuntimeError, OSError, ValueError)` catch and
    tracebacked through every consumer. `yaml.YAMLError` is added when PyYAML is importable (the
    import is guarded: its absence is already covered by the RuntimeError from `_yaml`)."""
    errors: tuple[type[BaseException], ...] = (RuntimeError, OSError, ValueError)
    try:
        import yaml
        errors += (yaml.YAMLError,)
    except ImportError:  # pragma: no cover - PyYAML absence is the RuntimeError path
        pass
    return errors


def _deep_merge(base: dict, over: dict) -> dict:
    """`over` on `base`, section by section. A section the override leaves empty (its body only
    comments, which YAML reads as null) sets nothing, so the defaults' keys under it stand:
    replacing them with null made `show` and `get` read every one as declared nowhere."""
    out = dict(base)
    for key, val in over.items():
        if val is None and isinstance(out.get(key), dict):
            continue
        if isinstance(val, dict) and isinstance(out.get(key), dict):
            out[key] = _deep_merge(out[key], val)
        else:
            out[key] = val
    return out


_PARSED: dict[str, object] = {}


def _parse_cached(yaml, path: Path):
    """The parsed body of `path`, memoised on a hash of its bytes (never its mtime or size, so a
    rewrite inside one timestamp tick is read afresh). The result is shared: callers deep-copy
    before handing it on. A body that fails to parse is not cached, so it raises every time."""
    raw = path.read_bytes()
    key = hashlib.sha256(raw).hexdigest()
    if key not in _PARSED:
        _PARSED[key] = yaml.safe_load(raw.decode("utf-8")) or {}
    return _PARSED[key]


class SettingsUnusable(ValueError):
    """The project's `.config.yaml` cannot be used. The message names the file, the kind of
    fault and, where the parser marks one, the line and column; never the file's text, which
    the parser's own message quotes."""


def _parse_override(yaml, path: Path) -> dict:
    """The override's mapping, or `SettingsUnusable`. An OSError passes as raised: it names
    the file and the system's reason."""
    try:
        parsed = _parse_cached(yaml, path)
    except OSError:
        raise
    except UnicodeDecodeError:
        raise SettingsUnusable(outside_text.own(
            "{path} could not be read (it is not UTF-8 text)",
            path=outside_text.trusted(path, "place"))) from None
    except Exception as exc:  # noqa: BLE001 - a tagged value raises KeyError and the like
        mark = getattr(exc, "problem_mark", None)
        where = f" at line {mark.line + 1}, column {mark.column + 1}" if mark else ""
        raise SettingsUnusable(outside_text.own(
            "{path} could not be parsed{where} ({kind})",
            path=outside_text.trusted(path, "place"), where=outside_text.trusted(where, "text"),
            kind=outside_text.trusted(type(exc).__name__, "word"))) from None
    if not isinstance(parsed, dict):
        raise SettingsUnusable(outside_text.own("{path} is not a mapping of keys to values",
                                                path=outside_text.trusted(path, "place")))
    return parsed


def load_config(repo_root: Path | str = ".", defaults_path: Path | str = DEFAULTS_PATH) -> dict:
    """Skill defaults merged with the project's `.config.yaml` override, if present. A present
    override with no PyYAML raises `sdlc_md.PyYamlRequired` before anything is read. Each file is
    parsed once per distinct content in a process; the dict returned is the caller's own copy. An override that cannot be parsed or is not a
    mapping raises `SettingsUnusable`."""
    override = Path(repo_root) / "sdlc-studio" / ".config.yaml"
    yaml = sdlc_md.require_pyyaml(override) if override.exists() else _yaml()
    cfg = _parse_cached(yaml, Path(defaults_path))
    if override.exists():
        cfg = _deep_merge(cfg, _parse_override(yaml, override))
    return copy.deepcopy(cfg)


_DEGRADE_WARNED = False


def get(repo_root: Path | str, dotted: str, default=None):
    """Resolve a dotted key (e.g. `coverage.unit`) from the config, or `default`.

    BG0093: if the config cannot be loaded at all (PyYAML absent with no project config, or an
    unreadable/malformed override), degrade to `default` with a one-line stderr warning instead
    of raising. A PRESENT override with PyYAML absent is not degraded: `load_config` raises
    `sdlc_md.PyYamlRequired`, a SystemExit this function's catch does not reach (US1297)."""
    global _DEGRADE_WARNED
    try:
        cur = load_config(repo_root)
    except _load_errors() as exc:
        if not _DEGRADE_WARNED:
            _DEGRADE_WARNED = True
            outside_text.tell("warning: could not load .config.yaml ({exc}); using built-in "
                              "defaults (config-driven behaviour needs PyYAML: pip install "
                              "pyyaml)", exc=exc, to=sys.stderr)
        return default
    for part in dotted.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return default
        cur = cur[part]
    return cur


def feature_enabled(repo_root: Path | str, feature: str) -> bool:
    """Is `<feature>.enabled` in force? THE one resolution of knob-then-schema, shared.

    `<feature>.enabled` when the project states one, and the schema version otherwise. Two
    reasons for a knob rather than the schema gate alone, both learned rather than designed.

    The v3 gate BUNDLES. A project wanting one control had to adopt plan-review, spec-guard, the
    inbox status and the v3 id format in a single act across every artefact it holds, so the
    controls stayed unreachable in practice: the project that BUILT the triage session cap filed
    801 findings in a month with that cap sitting unused, and hand-rolled the consolidation the
    fold does automatically. And the schema version describes the shape of artefacts, which is
    not what any of these features is about.

    ONE definition, called by both adopters. Two copies of this resolution are two answers to the
    question "is this on", and they drift the moment either is touched - which is the class of
    defect this repository files against itself most often.

    An unset knob keeps the previous behaviour exactly, so no consuming project changes.
    """
    try:
        stated = get(repo_root, f"{feature}.enabled", None)
    except Exception:  # noqa: BLE001 - config must never break a feature check
        stated = None
    if stated is None:
        # `sdlc_md` is already bound at module level (line 21) and imports nothing from this
        # module, so there is no cycle to avoid. The deferred import that used to sit here said
        # there was: a claim in a comment, unexamined because comments are not executed. An
        # independent seat ruled it FALSE in the claim-inventory pass.
        return sdlc_md.is_schema_v3(repo_root)
    return bool(stated)


def _json_default(value):
    """ISO-8601 for the date and datetime values PyYAML makes of an unquoted YAML date, so a
    config holding one prints rather than crashing. Anything else is still refused, as
    json.dumps would refuse it."""
    import datetime
    if isinstance(value, (datetime.date, datetime.datetime)):
        return value.isoformat()
    raise TypeError(outside_text.own(
        "Object of type {kind} is not JSON serialisable",
        kind=outside_text.trusted(type(value).__name__, "word")))


def _leaf_sources(merged: dict, override: dict, prefix: str = ""):
    """(dotted key, value, "project" | "default") for every LEAF of the merged config.

    Judged per leaf, never per section: a project setting `coverage.unit` sets that leaf, and
    its siblings still come from the defaults. A list or a scalar is a leaf, as `_deep_merge`
    treats it - the project's value replaces the default's whole."""
    for key, val in merged.items():
        dotted = f"{prefix}{key}"
        mine = override.get(key, _ABSENT) if isinstance(override, dict) else _ABSENT
        if isinstance(val, dict) and val:
            yield from _leaf_sources(val, mine if isinstance(mine, dict) else {}, dotted + ".")
        else:
            yield dotted, val, ("default" if mine is _ABSENT else "project")


_ABSENT = object()


def _project_override(repo_root: Path | str) -> dict:
    """The project's own `.config.yaml`, parsed, or {} when it has none."""
    path = Path(repo_root) / "sdlc-studio" / ".config.yaml"
    if not path.exists():
        return {}
    return _yaml().safe_load(path.read_text(encoding="utf-8")) or {}


def cmd_show(args: argparse.Namespace) -> int:
    """Print the resolved config, or a single dotted key. Both paths take `_json_default`, so a
    date prints whether it is the key's value or nested under it. `--sources` prints one
    `<source> <dotted key> = <value>` line per leaf that config-defaults.yaml or the project's
    .config.yaml declares, under `--key` when one is given. A default that lives only in its
    reader's code is in neither file, so it is not listed."""
    if getattr(args, "sources", False):
        for dotted, val, source in _leaf_sources(load_config(args.root),
                                                 _project_override(args.root)):
            if args.key and dotted != args.key and not dotted.startswith(args.key + "."):
                continue
            print(f"{source:<7} {dotted} = {json.dumps(val, default=_json_default)}")
        return 0
    if args.key:
        # Walked here rather than through `get`, whose `default` cannot tell a key the config
        # sets to null from one it never declares: printing `null` at exit 0 for a misspelt key
        # reads as a key that is set.
        cur = load_config(args.root)
        for part in args.key.split("."):
            if not isinstance(cur, dict) or part not in cur:
                outside_text.refused(
                    "config show", "config: no key `{key}` - neither config-defaults.yaml nor "
                    "the project's .config.yaml declares it (`config.py show --sources` lists "
                    "the keys that are)", key=outside_text.trusted(args.key, "given"),
                    to=sys.stderr)
                return 1
            cur = cur[part]
        print(outside_text.document(cur, default=_json_default))
    else:
        print(outside_text.document(load_config(args.root), indent=2, default=_json_default))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="SDLC Studio config loader.")
    sub = parser.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("show", help="Print resolved config (or a single --key).")
    s.add_argument("--key", help="Dotted key, e.g. coverage.unit")
    s.add_argument("--sources", action="store_true",
                   help="one line per key that config-defaults.yaml or the project's "
                        ".config.yaml declares, marked `default` or `project`; a default that "
                        "lives only in its reader's code is not listed")
    s.add_argument("--root", default=".", help="Repo root (default: .)")
    s.set_defaults(func=cmd_show)
    sdlc_md.add_global_root(parser)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    # Resolve the root ONCE and write it back, so every verb below anchors on the tree the
    # run belongs to. The family default `.` means "work it out from here", not "the cwd
    # is the project": otherwise a run from a subdirectory acts on a stray tree and exits 0.
    args.root = str(sdlc_md.resolve_root(args))
    try:
        return args.func(args)
    except (SettingsUnusable, OSError) as exc:  # the project's settings file cannot be used
        outside_text.refused("config show", exc, to=sys.stderr)
        return 2
    except _PyYamlMissing as exc:
        # `get` degrades on this; a command that prints the config has nothing to print without
        # it, so it refuses in one line rather than ending in a traceback.
        outside_text.tell("error: {why}", why=outside_text.trusted(exc, "text"), to=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(outside_text.run(main, catch=False))
