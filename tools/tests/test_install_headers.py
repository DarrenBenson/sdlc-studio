"""BG2257: each installer's comment header names every agent that installer can install for.

The agents are read from the installer itself: its target list, and the line it prints for each
target after installing to it, which opens with the agent's name (`Name: ...`) or, for a folder
several agents share, lists them (`... read by A, B and C (...)`)."""
# test-census-subject: install.ps1
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

#: installer -> (its target list, one target's printed note)
INSTALLERS = {
    "install.sh": (r'^ALL_TARGETS="([^"]+)"',
                   r'^\s+{target}\)\s+echo "((?:\\.|[^"\\])*)" ;;'),
    "install.ps1": (r"^\s*\$AllTargets = @\(([^)]+)\)",
                    r"^\s+'{target}'\s+\{{ '([^']*)' \}}"),
}


def _agents(note: str) -> list[str]:
    """The agents one target's note names."""
    shared = re.search(r"\bread by ([^(]+)\(", note)
    if not shared:
        return [note.split(":", 1)[0].strip()]
    return [name for name in (part.strip(" .") for part in
                              re.split(r",\s*(?:and\s+)?|\s+and\s+", shared.group(1))) if name]


def _header(text: str) -> str:
    """The comment block that opens the script, as one line."""
    lines = []
    for line in text.splitlines():
        if not line.startswith("#"):
            break
        lines.append(line.lstrip("#").strip())
    return " ".join(lines)


class InstallerHeaderTests(unittest.TestCase):
    def test_each_header_names_every_agent_its_installer_installs_for(self) -> None:
        for name, (list_re, note_re) in INSTALLERS.items():
            text = (ROOT / name).read_text(encoding="utf-8")
            targets = re.findall(r"[a-z]+", re.search(list_re, text, re.M).group(1))
            self.assertTrue(targets, name)
            header = _header(text)
            for target in targets:
                note = re.search(note_re.format(target=target), text, re.M)
                self.assertIsNotNone(note, f"{name} prints no note for the {target} target")
                for agent in _agents(note.group(1)):
                    with self.subTest(installer=name, target=target, agent=agent):
                        self.assertIn(agent, header)

    def test_only_the_opening_comment_block_is_the_header(self) -> None:
        self.assertEqual(_header("# one\n# two\n\n# three\nx\n"), "one two")


if __name__ == "__main__":
    unittest.main()
