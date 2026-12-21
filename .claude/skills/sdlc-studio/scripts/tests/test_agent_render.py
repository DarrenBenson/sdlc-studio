"""The renderer that turns a markdown agent source into each harness's native agent file.

`RoundTripTests` parses every format back and compares the body; `CodexTests` pins the TOML
escaping; `ModelTests` pins that no rendered file names a vendor model.
"""
# test-census-subject: .claude/skills/sdlc-studio/templates/agents/sdlc-builder.md
# test-census-subject: .claude/skills/sdlc-studio/templates/agents/sdlc-reviewer.md
from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

import yaml

SKILL = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SKILL / "scripts" / "lib"))
import agent_render  # noqa: E402

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10
    tomllib = None

SOURCES = sorted((SKILL / "templates" / "agents").glob("*.md"))
TRICKY = ('---\nname: tricky\ndescription: "Says \\"hi\\": a: b"\ntools: Bash\n---\n'
          'Line one with "quotes" and a back\\slash \\n and a tab\there.\n\n'
          '```\nprint("x")\n```\n---\nnot a fence\n')


def parse_back(harness: str, text: str) -> dict:
    """The name (where the format carries it), description and body a rendered file holds."""
    if harness == "codex":
        data = tomllib.loads(text)
        return {"name": data["name"], "description": data["description"],
                "body": data["developer_instructions"]}
    m = re.match(r"\A---\n(.*?)\n---\n", text, re.S)
    meta = yaml.safe_load(m.group(1))
    return {"name": meta.get("name"), "description": meta["description"], "body": text[m.end():]}


def rendered(source_text: str) -> dict:
    agent = agent_render.parse_source(source_text)
    return agent, {h: agent_render.render(agent, h) for h in agent_render.HARNESSES}


class RoundTripTests(unittest.TestCase):

    def test_every_format_carries_the_source_body_unchanged(self) -> None:
        """AC1. Each of the four formats, parsed back, holds the source's description and a
        byte-identical body, for both shipped agents and a body with quotes, backslashes, tabs,
        a code fence and a stray fence line. MUTANTS: the body stripped; a trailing newline
        dropped; the description left out."""
        self.assertTrue(SOURCES)
        texts = [p.read_text(encoding="utf-8") for p in SOURCES] + [TRICKY]
        for text in texts:
            agent, files = rendered(text)
            expected = text.split("\n---\n", 1)[1]  # everything after the closing fence
            for harness, out in files.items():
                if harness == "codex" and tomllib is None:
                    continue
                with self.subTest(agent=agent["name"], harness=harness):
                    back = parse_back(harness, out)
                    self.assertEqual(expected, back["body"])
                    self.assertEqual(agent["description"], back["description"])
                    if harness != "opencode":
                        self.assertEqual(agent["name"], back["name"])

    def test_paths_follow_each_harness_folder(self) -> None:
        self.assertEqual(
            [".codex/agents/a.toml", ".gemini/agents/a.md", ".github/agents/a.agent.md",
             ".opencode/agents/a.md"],
            [agent_render.target_path(h, "a") for h in agent_render.HARNESSES])
        with self.assertRaises(ValueError):
            agent_render.render({"name": "a", "description": "d", "body": ""}, "cursor")
        with self.assertRaises(ValueError):
            agent_render.parse_source("no frontmatter")


@unittest.skipIf(tomllib is None, "tomllib needs Python 3.11")
class CodexTests(unittest.TestCase):

    def test_toml_parses_and_escapes_the_body(self) -> None:
        """AC2. The Codex file parses with tomllib and holds exactly name, description and
        developer_instructions, the last equal to a body full of quotes, backslashes, control
        characters and triple quotes. MUTANTS: backslash not escaped; quote not escaped; a
        field dropped."""
        agent = {"name": "n", "description": 'd "q" \\',
                 "body": 'a "b" \\ c\n\t\x01\x7f """ \'\'\' end\r\n'}
        data = tomllib.loads(agent_render.render(agent, "codex"))
        self.assertEqual({"name", "description", "developer_instructions"}, set(data))
        self.assertEqual(agent["body"], data["developer_instructions"])
        self.assertEqual(agent["description"], data["description"])


class ModelTests(unittest.TestCase):

    def test_no_rendered_agent_carries_a_model_id(self) -> None:
        """AC3. No rendered file has a model field, a tools list or a vendor model id, even from
        a source that carries them. MUTANTS: the source's `model` copied through; the source's
        `tools` copied through."""
        source = ("---\nname: m\ndescription: d\ntools: Bash, Read\nmodel: claude-sonnet-5\n---\n"
                  "Body.\n")
        for text in [source] + [p.read_text(encoding="utf-8") for p in SOURCES]:
            agent, files = rendered(text)
            for harness, out in files.items():
                with self.subTest(agent=agent["name"], harness=harness):
                    head = out.split("Body", 1)[0] if text is source else out.split("\n---\n")[0]
                    self.assertNotRegex(head, r"(?im)^\s*(model|tools)\s*[:=]")
                    self.assertNotRegex(out, r"claude-(opus|sonnet|haiku|fable)|gpt-\d|gemini-\d")


if __name__ == "__main__":
    unittest.main()
