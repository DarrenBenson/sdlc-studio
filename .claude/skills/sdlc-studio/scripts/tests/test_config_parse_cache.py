"""US1432: config.load_config parses each file once per content and hands out copies."""
from __future__ import annotations

import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import config  # noqa: E402
from lib import sdlc_md  # noqa: E402


class ConfigParseCacheTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        (self.root / "sdlc-studio").mkdir()
        self.override = self.root / "sdlc-studio" / ".config.yaml"
        self.override.write_text("review:\n  mode: aaaa\n", encoding="utf-8")

    def test_ac1_unchanged_config_is_parsed_once_per_file(self):
        keys = ["review.mode", "coverage.unit", "nope.nothing"] * 17
        expected = config.load_config(self.root)
        config._PARSED.clear()
        real = yaml.safe_load
        with mock.patch.object(yaml, "safe_load", side_effect=real) as spy:
            for key in keys[:50]:
                config.get(self.root, key)
        self.assertEqual(spy.call_count, 2)
        self.assertEqual(config.get(self.root, "review.mode"), "aaaa")
        self.assertEqual(config.load_config(self.root), expected)

    def test_ac2_a_rewritten_or_removed_override_is_read_afresh(self):
        self.assertEqual(config.get(self.root, "review.mode"), "aaaa")
        st = self.override.stat()
        self.override.write_text("review:\n  mode: bbbb\n", encoding="utf-8")
        os.utime(self.override, ns=(st.st_atime_ns, st.st_mtime_ns))
        self.assertEqual(self.override.stat().st_size, st.st_size)
        self.assertEqual(config.get(self.root, "review.mode"), "bbbb")
        self.override.unlink()
        default = config.load_config(self.root / "elsewhere")["review"].get("mode")
        self.assertEqual(config.get(self.root, "review.mode"), default)
        self.assertNotIn(default, ("aaaa", "bbbb"))

    def test_ac3_a_mutated_result_does_not_leak_and_error_paths_are_unchanged(self):
        first = config.load_config(self.root)
        first["review"]["mode"] = "mutated"
        first["review"]["injected"] = [1]
        for val in first.values():
            if isinstance(val, dict):
                val["leak"] = 1
        again = config.load_config(self.root)
        self.assertEqual(again["review"]["mode"], "aaaa")
        self.assertNotIn("injected", again["review"])
        self.assertTrue(all("leak" not in v for v in again.values() if isinstance(v, dict)))
        self.assertEqual(config.get(self.root, "review.mode"), "aaaa")
        # BG0093: a malformed override degrades to the default with one warning
        self.override.write_text("review: [unclosed\n", encoding="utf-8")
        config._DEGRADE_WARNED = False
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertEqual(config.get(self.root, "review.mode", "dflt"), "dflt")
            self.assertEqual(config.get(self.root, "review.mode", "dflt"), "dflt")
        self.assertEqual(err.getvalue().count("warning:"), 1)
        # US1297: a present override with no PyYAML refuses, cache or not
        self.override.write_text("review:\n  mode: aaaa\n", encoding="utf-8")
        config.load_config(self.root)
        with mock.patch.dict(sys.modules, {"yaml": None}):
            with self.assertRaises(sdlc_md.PyYamlRequired):
                config.load_config(self.root)


if __name__ == "__main__":
    unittest.main()
