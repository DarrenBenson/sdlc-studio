"""BG1864: `lessons propose --accept --dry-run` prints the note the filer returns."""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import lessons  # noqa: E402


def _run(result: dict, dry_run: bool, fmt: str = "text") -> str:
    args = argparse.Namespace(accept=True, decline=False, id="LC-001", type="cr",
                              affects="a.py", size=None, points=None,
                              dry_run=dry_run, format=fmt, root=".")
    out = io.StringIO()
    with mock.patch.object(lessons, "_root", return_value=Path(".")), \
            mock.patch.object(lessons, "accept_proposal", return_value=result), \
            contextlib.redirect_stdout(out):
        rc = lessons.cmd_propose(args)
    assert rc == 0
    return out.getvalue()


BASE = {"id": "CR-<minted-at-write>", "path": "p/x.md", "lesson": "LC-001"}


class ProposeDryRunNoteTests(unittest.TestCase):
    def test_note_is_printed_after_the_would_file_line(self) -> None:
        lines = _run({**BASE, "note": "ids are minted at write time"}, True).splitlines()
        self.assertTrue(lines[0].startswith("would file CR-<minted-at-write>"))
        self.assertEqual("ids are minted at write time", lines[1])

    def test_no_note_prints_a_single_line(self) -> None:
        self.assertEqual(1, len(_run(dict(BASE), True).splitlines()))

    def test_json_mode_is_unchanged(self) -> None:
        out = _run({**BASE, "note": "n"}, True, "json")
        self.assertEqual("n", json.loads(out)["note"])


if __name__ == "__main__":
    unittest.main()
