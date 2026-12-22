"""BG0792: the release verify lane's per-verifier ceiling clears its slow verifiers unprompted.

The lane read 120 s unless `SDLC_VERIFY_TIMEOUT` said otherwise, while CI's corpus-verify job sets
300. A criterion whose verifier takes 177 s (US0940 AC1's) read green on CI and red in a local
`gate.py --release` on the v6.0.0-rc.1 commit, so the cut runbook carried the override by hand.
BG1998 moved the default from 300 to 900, measured on a gate host.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/gate.py
from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loader  # noqa: E402

gate = loader.load_script("gate")
verify_ac = loader.load_script("verify_ac")

STORY = ("# US9301: s\n\n> **Status:** Done\n\n## Acceptance Criteria\n\n"
         "### AC1: it behaves\n\n- **Then** it behaves\n- **Verify:** shell true\n")


class ReleaseVerifyCeilingTests(unittest.TestCase):

    def _ceilings(self, env: dict) -> list:
        """The timeout the verify lane hands each verifier it runs, under `env`."""
        seen = []
        missing = object()
        # `gate._verify_acs` runs `import verify_ac` on every call, which answers with whatever
        # `sys.modules["verify_ac"]` holds at that moment, and a sibling test may have replaced the
        # entry since this module loaded. Patch the object the entry holds now and hold the entry
        # on that object for the call, so the lane and the recorder cannot name different modules.
        # Only this one entry is set and restored: patching the whole of `sys.modules` would drop
        # modules another test imports meanwhile.
        held = sys.modules.get("verify_ac", missing)
        current = verify_ac if held is missing else held
        real = current.verify_story

        def recording(*args, **kwargs):
            seen.append(kwargs.get("timeout"))
            return real(*args, **kwargs)

        try:
            sys.modules["verify_ac"] = current
            with tempfile.TemporaryDirectory() as t:
                stories = Path(t) / "sdlc-studio" / "stories"
                stories.mkdir(parents=True)
                (stories / "US9301-x.md").write_text(STORY, encoding="utf-8")
                with mock.patch.dict(os.environ, env, clear=True), \
                        mock.patch.object(current, "verify_story", recording):
                    gate._verify_acs(t)
        finally:
            if held is missing:
                sys.modules.pop("verify_ac", None)
            else:
                sys.modules["verify_ac"] = held
        self.assertTrue(seen, "the verify lane ran no verifier, so no ceiling was recorded")
        return seen

    def test_the_verify_ceiling_defaults_to_the_gate_host_figure(self) -> None:
        """AC1. MUTANTS: HEAD's 120 s default; a default that ignores the override."""
        base = {k: v for k, v in os.environ.items() if k != gate.VERIFY_TIMEOUT_ENV}
        self.assertEqual([900], self._ceilings(base))
        self.assertEqual([45], self._ceilings({**base, gate.VERIFY_TIMEOUT_ENV: "45"}))


if __name__ == "__main__":
    unittest.main()
