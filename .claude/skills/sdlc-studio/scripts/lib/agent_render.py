#!/usr/bin/env python3
"""Render one markdown agent source into each harness's native agent file.

The source is a Claude Code subagent definition: YAML frontmatter (`name`, `description`, and
Claude-only keys such as `tools`) over a markdown instruction body. Each target keeps the name,
the description and the body, and drops every Claude-only key: tool names and model ids differ
per harness, so a rendered agent names neither a tool list nor a model and inherits the session's.

Formats, from each harness's agent documentation:

- Codex: `.codex/agents/<name>.toml` with `name`, `description`, `developer_instructions`.
- Gemini CLI: `.gemini/agents/<name>.md`, frontmatter `name` and `description`.
- GitHub Copilot: `.github/agents/<name>.agent.md`, frontmatter `name` and `description`.
- opencode: `.opencode/agents/<name>.md`, frontmatter `description` and `mode: subagent`; the
  name is the file name.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

HARNESSES = ("codex", "gemini", "copilot", "opencode")

_FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.S)
_TOML_ESCAPES = {"\\": "\\\\", '"': '\\"', "\b": "\\b", "\t": "\\t", "\n": "\\n",
                 "\f": "\\f", "\r": "\\r"}


def parse_source(text: str) -> dict:
    """The `name`, `description` and `body` of a markdown agent source. The body is every byte
    after the closing frontmatter fence. A source with no frontmatter, or without a name or
    description, is refused."""
    import yaml  # noqa: PLC0415 - PyYAML is the one required third-party package
    m = _FRONTMATTER.match(text)
    if not m:
        raise ValueError("agent source has no YAML frontmatter")
    meta = yaml.safe_load(m.group(1)) or {}
    if not isinstance(meta, dict):
        raise ValueError("agent source frontmatter is not a mapping")
    for key in ("name", "description"):
        if not isinstance(meta.get(key), str) or not meta[key].strip():
            raise ValueError(f"agent source has no {key}")
    return {"name": meta["name"], "description": meta["description"], "body": text[m.end():]}


def _toml_string(value: str) -> str:
    """`value` as a single-line TOML basic string, every control character escaped."""
    out = []
    for ch in value:
        if ch in _TOML_ESCAPES:
            out.append(_TOML_ESCAPES[ch])
        elif ord(ch) < 0x20 or ord(ch) == 0x7F:
            out.append(f"\\u{ord(ch):04x}")
        else:
            out.append(ch)
    return '"' + "".join(out) + '"'


def _frontmatter(fields: list[tuple[str, str]], body: str) -> str:
    # A JSON string is a valid YAML double-quoted scalar, so any description survives.
    lines = [f"{key}: {json.dumps(value, ensure_ascii=False)}" for key, value in fields]
    return "---\n" + "\n".join(lines) + "\n---\n" + body


def render(agent: dict, harness: str) -> str:
    """The file text for `agent` (from `parse_source`) in `harness`'s format."""
    name, description, body = agent["name"], agent["description"], agent["body"]
    if harness == "codex":
        return (f"name = {_toml_string(name)}\n"
                f"description = {_toml_string(description)}\n"
                f"developer_instructions = {_toml_string(body)}\n")
    if harness in ("gemini", "copilot"):
        return _frontmatter([("name", name), ("description", description)], body)
    if harness == "opencode":
        return _frontmatter([("description", description), ("mode", "subagent")], body)
    raise ValueError(f"unknown harness {harness!r}; expected one of {', '.join(HARNESSES)}")


def target_path(harness: str, name: str) -> str:
    """The project-relative path of the rendered file for agent `name`."""
    return {"codex": f".codex/agents/{name}.toml",
            "gemini": f".gemini/agents/{name}.md",
            "copilot": f".github/agents/{name}.agent.md",
            "opencode": f".opencode/agents/{name}.md"}[harness]


def render_file(source: Path | str, harness: str) -> tuple[str, str]:
    """`(relative path, text)` for the markdown agent source at `source` in `harness`'s format."""
    agent = parse_source(Path(source).read_text(encoding="utf-8"))
    return target_path(harness, agent["name"]), render(agent, harness)
