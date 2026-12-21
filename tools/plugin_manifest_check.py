#!/usr/bin/env python3
"""Check that the plugin manifests agree with the skill and with install.sh.

Four manifests install the skill as a plugin: `.claude-plugin/plugin.json`,
`.claude-plugin/marketplace.json`, the Agent Plugins `plugin.json` and the Gemini CLI
`gemini-extension.json`. Each must carry the skill's name and version (`package.json` is the
version home) and name the skill folder `install.sh` copies, `.claude/skills/<SKILL_NAME>`,
which must hold a `SKILL.md`. No manifest may name a model, a tier or an effort setting.

Usage:
    python3 tools/plugin_manifest_check.py [--root DIR]

Exits 0 when every manifest agrees, 1 naming each file that does not.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

CLAUDE_PLUGIN = ".claude-plugin/plugin.json"
CLAUDE_MARKETPLACE = ".claude-plugin/marketplace.json"
AGENT_PLUGIN = "plugin.json"
GEMINI_EXTENSION = "gemini-extension.json"
AGENT_NAMESPACE = "io.github.darrenbenson.sdlc-studio"
MANIFESTS = (CLAUDE_PLUGIN, CLAUDE_MARKETPLACE, AGENT_PLUGIN, GEMINI_EXTENSION)

_MODEL_KEYS = {"model", "models", "tier", "tiers", "effort", "reasoning", "reasoningeffort"}
_MODEL_VALUE = re.compile(
    r"\b(claude|gpt|gemini|grok|llama|mistral|o[134])-[\w.-]*\d|\b(opus|sonnet|haiku)\b", re.I)


def _read_json(root: Path, rel: str, problems: list[str]):
    path = root / rel
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        problems.append(f"{rel}: missing")
    except (OSError, ValueError) as exc:
        problems.append(f"{rel}: unreadable ({exc})")
    return None


def install_skill_name(root: Path) -> str | None:
    """The skill name install.sh copies, from its SKILL_NAME assignment."""
    try:
        text = (root / "install.sh").read_text(encoding="utf-8")
    except OSError:
        return None
    match = re.search(r'^SKILL_NAME="([^"]+)"', text, re.M)
    return match.group(1) if match else None


def skill_folder(name: str) -> str:
    """The repository folder install.sh installs from for a skill name."""
    return f".claude/skills/{name}"


def _norm(path: str) -> str:
    path = path.replace("\\", "/")
    while path.startswith("./"):
        path = path[2:]
    return path.rstrip("/")


def model_mentions(node, where: str = "") -> list[str]:
    """Every key or value in a manifest that names a model, a tier or an effort."""
    found: list[str] = []
    if isinstance(node, dict):
        for key, value in node.items():
            if str(key).lower() in _MODEL_KEYS:
                found.append(f"{where}/{key}")
            found.extend(model_mentions(value, f"{where}/{key}"))
    elif isinstance(node, list):
        for i, value in enumerate(node):
            found.extend(model_mentions(value, f"{where}[{i}]"))
    elif isinstance(node, str) and _MODEL_VALUE.search(node):
        found.append(f"{where}={node}")
    return found


def check(root: Path) -> list[str]:
    """Return one line per disagreement; an empty list means the manifests agree."""
    problems: list[str] = []
    package = _read_json(root, "package.json", problems)
    if not isinstance(package, dict):
        return problems
    version = package.get("version")
    name = install_skill_name(root)
    if name is None:
        problems.append("install.sh: no SKILL_NAME assignment found")
        return problems
    if package.get("name") != name:
        problems.append(f"package.json: name {package.get('name')!r}, install.sh SKILL_NAME is {name!r}")
    folder = skill_folder(name)
    if not (root / folder / "SKILL.md").is_file():
        problems.append(f"{folder}/SKILL.md: missing, install.sh copies {folder}")

    def compare(rel: str, field: str, found, expected) -> None:
        if found != expected:
            problems.append(f"{rel}: {field} {found!r}, expected {expected!r}")

    def compare_path(rel: str, found) -> None:
        if not isinstance(found, str) or _norm(found) != folder:
            problems.append(f"{rel}: skills folder {found!r}, install.sh copies {folder!r}")

    def list_path(rel: str, found) -> None:
        if isinstance(found, list) and len(found) == 1:
            compare_path(rel, found[0])
        else:
            problems.append(f"{rel}: skills {found!r}, expected the one folder {folder!r}")

    docs = {rel: _read_json(root, rel, problems) for rel in MANIFESTS}

    manifest = docs[CLAUDE_PLUGIN]
    if isinstance(manifest, dict):
        compare(CLAUDE_PLUGIN, "name", manifest.get("name"), name)
        compare(CLAUDE_PLUGIN, "version", manifest.get("version"), version)
        list_path(CLAUDE_PLUGIN, manifest.get("skills"))

    market = docs[CLAUDE_MARKETPLACE]
    if isinstance(market, dict):
        plugins = market.get("plugins")
        if not isinstance(plugins, list) or len(plugins) != 1 or not isinstance(plugins[0], dict):
            problems.append(f"{CLAUDE_MARKETPLACE}: plugins must list exactly one plugin")
        else:
            entry = plugins[0]
            compare(CLAUDE_MARKETPLACE, "name", entry.get("name"), name)
            compare(CLAUDE_MARKETPLACE, "version", entry.get("version"), version)
            source = entry.get("source")
            if not isinstance(source, str) or _norm(source) not in ("", "."):
                problems.append(f"{CLAUDE_MARKETPLACE}: source {source!r}, expected this repository './'")
            list_path(CLAUDE_MARKETPLACE, entry.get("skills"))

    agent = docs[AGENT_PLUGIN]
    if isinstance(agent, dict):
        compare(AGENT_PLUGIN, "name", agent.get("name"), name)
        compare(AGENT_PLUGIN, "version", agent.get("version"), version)
        ext = agent.get("extensions")
        ours = ext.get(AGENT_NAMESPACE) if isinstance(ext, dict) else None
        compare_path(AGENT_PLUGIN, ours.get("skills") if isinstance(ours, dict) else None)

    gem = docs[GEMINI_EXTENSION]
    if isinstance(gem, dict):
        compare(GEMINI_EXTENSION, "name", gem.get("name"), name)
        compare(GEMINI_EXTENSION, "version", gem.get("version"), version)
        compare_path(GEMINI_EXTENSION, gem.get("skills"))

    for rel in MANIFESTS:
        if docs[rel] is not None:
            for hit in model_mentions(docs[rel]):
                problems.append(f"{rel}: names a model, tier or effort at {hit}")
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[1]))
    args = parser.parse_args(argv)
    problems = check(Path(args.root))
    for line in problems:
        print(line, file=sys.stderr)
    if problems:
        return 1
    print("plugin manifests agree with the skill and install.sh")
    return 0


if __name__ == "__main__":
    sys.exit(main())
