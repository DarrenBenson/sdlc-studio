"""A brief's text without the two lines of each `external-text` fence, for a test about what a
brief says rather than where it says it. A test about the fence reads the brief as printed."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lib import sdlc_md  # noqa: E402 - the scripts folder is put on the path first
from lib.outside_text import AFFECTS  # noqa: E402,F401 - what a diff line says in place of paths


def joined(text: str) -> str:
    """`text` less the opening and closing line of every `external-text` fence; all else, the
    content of each fence with it, as printed."""
    fence, data, out = None, False, []
    for line in text.split("\n"):
        fence, edge = sdlc_md.fence_step(line.strip(), fence)
        if edge and fence is not None:
            data = line.lstrip().lstrip("`").startswith("external-text ")
        if not (edge and data):
            out.append(line)
    return "\n".join(out)
