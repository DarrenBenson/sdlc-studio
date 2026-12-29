"""Unit tests for persona_resolve.py (RFC0020 D7: most-specific-first worker identity)."""
from __future__ import annotations

import contextlib
import importlib.util
import io
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brief_text  # noqa: E402 - output without its fence lines

SCRIPT = Path(__file__).resolve().parent.parent / "persona_resolve.py"


def _load():
    spec = importlib.util.spec_from_file_location("persona_resolve", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["persona_resolve"] = mod
    spec.loader.exec_module(mod)
    return mod


def _project_amigo(root: Path, seat: str, text: str) -> Path:
    d = root / "sdlc-studio" / "personas" / "amigos"
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"{seat}.md"
    p.write_text(text, encoding="utf-8")
    return p


def _seat(root: Path, filename: str, text: str) -> Path:
    d = root / "sdlc-studio" / "personas" / "seats"
    d.mkdir(parents=True, exist_ok=True)
    p = d / filename
    p.write_text(text, encoding="utf-8")
    return p


# A minimal seat card with a declared role and the three review-render sections present.
def _seat_body(role: str, name: str = "Sarah") -> str:
    return (f"<!-- role: {role} -->\n# {name} - {role} seat\n\n"
            "## Lens\n\nx\n## Pushes Back When\n\nx\n## Shadow\n\nx\n")


class ResolutionTests(unittest.TestCase):
    def test_an_unreadable_seats_folder_is_an_error_not_the_shipped_card(self) -> None:
        """BG2205. The refusal is made by hand, so the test holds for a user who may read all.
        MUTANTS: the folder is listed by a call that finds nothing in it; every file in
        it is read as a card. Control: once it can be
        read, the project's own card is the one resolved."""
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            mine, real = _seat(Path(d), "kim.md", _seat_body("qa")), os.scandir

            def denied(path=".", *a):
                if Path(os.fspath(path)) == mine.parent:
                    raise PermissionError(13, "Permission denied", str(path))
                return real(path, *a)

            with mock.patch("os.scandir", denied), mock.patch("os.listdir", denied):
                self.assertRaises(PermissionError, mod.resolve_card, Path(d), "qa")
            _seat(Path(d), "a.txt", _seat_body("qa"))  # not a card, though first by name
            self.assertEqual(mine, mod.resolve_card(Path(d), "qa"))

    def test_a_card_that_cannot_be_read_is_refused_in_a_line_that_names_it(self) -> None:
        """BG2206. Refusals are made by hand, so the test holds for a user who may read all.
        MUTANTS: a card that cannot be read is one with no role, or is taken unread from the legacy
        folder; the error of listing a folder, or of looking at a file in one, is left as the
        system raised it; a seat the project alone declares is called unknown; a reader of
        every card, the brief's or the list of seats, stops at a folder it cannot look at. Control: a folder named like a card is
        none, and the shipped card is used."""
        mod = _load()      # which puts the scripts on the path
        import critic

        def resolve(root: str, seat: str = "qa") -> tuple[int, str, str]:
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                rc = mod.main(["--root", root, "resolve", "--seat", seat, "--path-only"])
            return rc, out.getvalue(), err.getvalue()

        look, read, list_ = "os.stat", "pathlib.Path.read_bytes", "pathlib.Path.iterdir"
        real = {look: os.stat, read: Path.read_bytes, list_: Path.iterdir}
        for name, denied, seat in ((read, "seats/kim.md", "qa"), (list_, "seats", "qa"),
                                   (look, "seats", "qa"), (read, "seats/kim.md", "security"),
                                   (list_, "seats", "security"), (look, "amigos/qa.md", "qa"),
                                   (read, "amigos/qa.md", "qa")):
            with self.subTest(by=name, denied=denied, seat=seat), \
                    tempfile.TemporaryDirectory() as d:
                (_project_amigo(Path(d), "qa", _seat_body("qa")) if "amigos" in denied
                 else _seat(Path(d), "kim.md", _seat_body(seat)))

                def refuse(path, *a, _name=name, _denied=denied, **k):
                    if str(path).endswith(f"personas/{_denied}"):
                        raise PermissionError(13, "Permission denied", str(path))
                    return real[_name](path, *a, **k)

                with mock.patch(name, refuse):
                    rc, out, err = resolve(d, seat)
                    if name == look:    # the readers of every card pass over the folder
                        critic._declared_reviewers(d)
                        self.assertEqual(list(mod.SEATS), mod.seat_roster(d)[:3])
                        self.assertEqual([], mod.roleless_cards(d))
                self.assertEqual((1, ""), (rc, out))
                self.assertIn(f"personas/{denied} cannot be read", err)
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "sdlc-studio" / "personas" / "seats" / "old.md").mkdir(parents=True)
            rc, out, _err = resolve(d)
            self.assertEqual((0, True), (rc, "templates" in out))

    def test_two_cards_of_one_role_are_warned_of_once(self) -> None:
        """BG2206. MUTANT: `resolve` looks for the seat's card ahead of its list of seats, and
        again to use it."""
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            for name in ("ann.md", "kim.md"):
                _seat(Path(d), name, _seat_body("security"))
            err = io.StringIO()
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
                mod.main(["--root", d, "resolve", "--seat", "security", "--path-only"])
            self.assertEqual(1, err.getvalue().count("seat cards declare role"), err.getvalue())

    def test_default_card_used_when_no_project_override(self) -> None:
        # The skill ships engineering.md, so with no project override the default resolves.
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            card = mod.resolve_card(Path(d), "engineering")
            self.assertIsNotNone(card)
            self.assertEqual(card.name, "engineering.md")
            self.assertIn("templates", str(card))  # the skill default, not a project copy

    def test_project_override_wins(self) -> None:
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            mine = _project_amigo(root, "engineering", "# My staff frontend engineer\n")
            card = mod.resolve_card(root, "engineering")
            self.assertEqual(card, mine)  # most-specific-first: project beats default

    def test_skip_personas_is_generic(self) -> None:
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            self.assertIsNone(mod.resolve_card(Path(d), "engineering", skip_personas=True))

    def test_frame_empty_for_generic_byte_equivalent(self) -> None:
        # --skip-personas must yield a byte-equivalent contract: the framing is empty.
        mod = _load()
        self.assertEqual(mod.frame(None, "engineering", "build"), "")

    def test_frame_appends_contract_is_law(self) -> None:
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            mine = _project_amigo(root, "qa", "# Sam\n\nthe QA charter body\n")
            out = mod.frame(mine, "qa", "review")
            self.assertIn("the QA charter body", out)        # the card is included
            self.assertIn("is law", out)                     # contract-is-law guard
            self.assertIn("separate instance", out)          # independence reminder
            self.assertIn("review render", out)              # the requested render

    def test_unknown_seat_exits_nonzero(self) -> None:
        # The roster now includes the project's declared roles, so the refusal is judged
        # against a scratch root rather than whatever tree the suite runs from.
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(mod.main(["resolve", "--seat", "marketing", "--root", d]), 2)

    def test_cli_path_only_prints_resolved_path(self) -> None:
        import io
        from contextlib import redirect_stdout
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            mine = _project_amigo(root, "product", "# Lena\n")
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = mod.main(["resolve", "--seat", "product", "--root", str(root), "--path-only"])
            self.assertEqual(rc, 0)
            self.assertEqual(buf.getvalue().strip(), str(mine))


class RoleFieldTests(unittest.TestCase):
    """The declared role field (RFC0021 D6): the resolver keys on it, never H1 prose or filename."""

    def test_card_role_reads_declared_field(self) -> None:
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            p = _seat(Path(d), "sarah.md", _seat_body("engineering"))
            self.assertEqual(mod.card_role(p), "engineering")

    def test_card_role_ignores_h1_prose(self) -> None:
        # The H1 says "Engineering" but the declared role is qa - the field wins, not the prose.
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            p = _seat(Path(d), "marcus.md",
                      "<!-- role: qa -->\n# Marcus - Engineering lead\n\n"
                      "## Lens\n\nx\n## Pushes Back When\n\nx\n## Shadow\n\nx\n")
            self.assertEqual(mod.card_role(p), "qa")

    def test_card_role_none_when_undeclared(self) -> None:
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            p = _seat(Path(d), "nobody.md", "# Nobody - just prose\n\n## Lens\n\nx\n")
            self.assertIsNone(mod.card_role(p))

    def test_default_cards_declare_their_role(self) -> None:
        # The shipped defaults carry a machine-readable role, not just an H1.
        mod = _load()
        for seat in ("engineering", "qa", "product"):
            card = mod.default_card(seat)
            self.assertIsNotNone(card, seat)
            self.assertEqual(mod.card_role(card), seat)


class SeatResolutionTests(unittest.TestCase):
    """BG0042 / RFC0021 D6: the resolver reads role-matched seats, not just amigos/."""

    def test_role_matched_seat_resolves_over_default(self) -> None:
        # The load-bearing BG0042 AC: a project seat (no amigo override) must beat the skill default.
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            seat = _seat(root, "sarah.md", _seat_body("engineering"))
            card = mod.resolve_card(root, "engineering")
            self.assertEqual(card, seat)  # the authored seat, not Dani the default

    def test_declared_seat_beats_amigo_override(self) -> None:
        # CR0218 converged home: the declared-role seat is THE project authority; the
        # legacy personas/amigos/<seat>.md file no longer shadows it (the old amigos-first
        # order buried every authored/generated seat on upgraded projects).
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            seat = _seat(root, "sarah.md", _seat_body("engineering"))
            _project_amigo(root, "engineering", "<!-- role: engineering -->\n# Mine\n")
            self.assertEqual(mod.resolve_card(root, "engineering"), seat)

    def test_zero_claim_role_falls_through_to_default(self) -> None:
        # No seat declares the role -> fall through to the skill default, never crash (D6).
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _seat(root, "sarah.md", _seat_body("qa"))  # qa seat present, engineering absent
            card = mod.resolve_card(root, "engineering")
            self.assertIsNotNone(card)
            self.assertIn("templates", str(card))  # fell through to the default, not the qa seat

    def test_two_claim_role_is_deterministic_lexical(self) -> None:
        # Two seats declare engineering -> deterministic lexical-by-filename pick, no crash (D6).
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _seat(root, "zoe.md", _seat_body("engineering", "Zoe"))
            first = _seat(root, "anna.md", _seat_body("engineering", "Anna"))
            self.assertEqual(mod.resolve_card(root, "engineering"), first)  # anna.md < zoe.md

    def test_two_claim_role_warns(self) -> None:
        # The ambiguity must surface a warning, not resolve silently (D6).
        import io
        from contextlib import redirect_stderr
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _seat(root, "zoe.md", _seat_body("engineering", "Zoe"))
            _seat(root, "anna.md", _seat_body("engineering", "Anna"))
            buf = io.StringIO()
            with redirect_stderr(buf):
                mod.resolve_card(root, "engineering")
            self.assertIn("engineering", buf.getvalue())
            self.assertIn("anna.md", buf.getvalue())

    def test_render_less_review_seat_is_hard_error(self) -> None:
        # A resolved seat lacking its review render breaks seat-no-review-render, a blocking
        # rule of the persona standard: refused by name, never a fallback to the default.
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _seat(root, "sarah.md", "<!-- role: engineering -->\n# Sarah\n\nno review sections\n")
            with self.assertRaises(mod.StandardRefused) as ctx:
                mod.resolve_card(root, "engineering", render="review")
            self.assertIsInstance(ctx.exception, mod.RenderError)
            self.assertIn("sdlc-studio/personas/seats/sarah.md", str(ctx.exception))
            self.assertIn("seat-no-review-render", str(ctx.exception))
            # A card held by a blocking rule is told to fix the card and re-check it: a brief
            # could never clear the hold, since a PASS cannot stand while the rule fails.
            self.assertIn("Run next: fix seat-no-review-render", str(ctx.exception))
            self.assertIn("check --card sdlc-studio/personas/seats/sarah.md", str(ctx.exception))
            self.assertNotIn("persona_review.py brief --card", str(ctx.exception))

    def test_render_less_seat_is_refused_for_build_too(self) -> None:
        # A blocking rule holds the card whichever render is asked for: the build render is
        # refused through the same message, not framed from a card that cannot review.
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _seat(root, "sarah.md", "<!-- role: engineering -->\n# Sarah\n\nbuild only\n")
            with self.assertRaises(mod.StandardRefused) as ctx:
                mod.resolve_card(root, "engineering", render="build")
            self.assertIn("seat-no-review-render", str(ctx.exception))


class IndependenceFloorTests(unittest.TestCase):
    """RFC0021 D5: build and review of ONE seat card are separate instances."""

    def test_build_and_review_both_carry_independence_note(self) -> None:
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            seat = _seat(root, "sarah.md", _seat_body("engineering"))
            build = mod.frame(seat, "engineering", "build")
            review = mod.frame(seat, "engineering", "review")
            for out in (build, review):
                self.assertIn("separate instance", out)
                self.assertIn("never sign off your own work", out)

    def test_critic_requires_author_differs_even_from_one_card(self) -> None:
        # Build and review framed from one seat card are distinct delegation instances; the critic
        # gate still demands author != reviewer. One id (a self-review) is NOT independent.
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "critic", SCRIPT.parent / "critic.py")
        critic = importlib.util.module_from_spec(spec)
        swap = mock.patch.dict(sys.modules)
        swap.start()
        self.addCleanup(swap.stop)
        sys.modules["critic"] = critic
        spec.loader.exec_module(critic)
        # two instances of the one seat -> independent
        self.assertTrue(critic.is_independent(
            {"author": "sarah-build-7", "reviewer": "sarah-review-9"}))
        # one shared instance (signed off own work) -> NOT independent
        self.assertFalse(critic.is_independent(
            {"author": "sarah-build-7", "reviewer": "sarah-build-7"}))


class ConsultResolutionTests(unittest.TestCase):
    """CR0124: consult resolves its seat through the same declared-`role:` chain as delegation,
    so an authored seat is honoured in consult, not only in delegation."""

    def test_consult_resolves_authored_seat_over_generic(self) -> None:
        # The load-bearing CR0124 AC: a project seat (role-matched) drives the consult, not the
        # generic enriched seat schema.
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            seat = _seat(root, "sarah.md", _seat_body("engineering"))
            card = mod.resolve_consult(root, "engineering")
            self.assertEqual(card, seat)  # the authored seat, not the generic template

    def test_consult_falls_back_to_generic_schema_when_no_seat(self) -> None:
        # No seat fills the role and no default exists -> the generic enriched seat schema is the
        # fallback (the consult still has a charter to run against).
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            card = mod.resolve_consult(root, "ux")  # a role the skill ships no default for
            self.assertIsNotNone(card)
            self.assertEqual(card.name, "amigo-template.md")  # the generic schema fallback

    def test_consult_uses_skill_default_when_no_authored_seat(self) -> None:
        # A role the skill ships a default for, with no authored seat -> the default seat, not the
        # bare generic schema.
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            card = mod.resolve_consult(root, "engineering")
            self.assertIsNotNone(card)
            self.assertEqual(card.name, "engineering.md")
            self.assertIn("templates", str(card))

    def test_consult_render_less_seat_is_hard_error(self) -> None:
        # A consult needs the review render; a render-less authored seat is refused through the
        # persona standard's message, never a silent fallback to the generic schema.
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _seat(root, "sarah.md", "<!-- role: engineering -->\n# Sarah\n\nno review sections\n")
            with self.assertRaises(mod.StandardRefused) as ctx:
                mod.resolve_consult(root, "engineering")
            self.assertIn("seat-no-review-render", str(ctx.exception))
            self.assertNotIn("amigo-template.md", str(ctx.exception))

    def test_consult_cli_path_only_prints_authored_seat(self) -> None:
        import io
        from contextlib import redirect_stdout
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            seat = _seat(root, "sarah.md", _seat_body("engineering"))
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = mod.main(["resolve-consult", "--role", "engineering",
                               "--root", str(root), "--path-only"])
            self.assertEqual(rc, 0)
            self.assertEqual(buf.getvalue().strip(), str(seat))


class ConvergedHomeTests(unittest.TestCase):
    """CR0218 (RFC0021 D2, Dani's blocking consult finding): personas/seats/ is THE runtime
    home. A role-claiming seat card must beat the legacy personas/amigos/<seat>.md file -
    the old amigos-first order silently shadowed every authored/generated seat on upgraded
    projects. The legacy path stays as a warned fallback, never the winner."""

    def test_declared_seat_beats_legacy_amigos_file(self) -> None:
        pr = _load()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _project_amigo(root, "qa", _seat_body("qa", "Generic Sam"))
            authored = _seat(root, "priya.md", _seat_body("qa", "Priya"))
            card = pr.resolve_card(root, "qa")
            self.assertEqual(card, authored)  # seats/ wins; amigos/ no longer shadows

    def test_legacy_amigos_fallback_warns(self) -> None:
        pr = _load()
        import io
        from contextlib import redirect_stderr
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            legacy = _project_amigo(root, "qa", _seat_body("qa", "Old Sam"))
            err = io.StringIO()
            with redirect_stderr(err):
                card = pr.resolve_card(root, "qa")
            self.assertEqual(card, legacy)          # still resolves (back-compat)
            self.assertIn("legacy", err.getvalue()) # but says migrate to seats/
            self.assertIn("seats/", err.getvalue())


class UnreadableFolderTests(unittest.TestCase):
    """BG2216. A folder of cards that cannot be read is refused by name, never a traceback and never
    a project with no cards."""

    @unittest.skipIf(os.geteuid() == 0, "root reads every folder")
    def test_each_command_that_lists_cards_names_the_folder_it_cannot_read(self) -> None:
        """MUTANTS: a command does not ask, so it ends in a PermissionError or passes over cards
        it never saw; only the top folder is asked about; the folder is not named."""
        card, scripts = "sdlc-studio/personas/seats/qa.md", SCRIPT.parent
        verbs = (("persona_review", "check"), ("persona_review", "owed"),
                 ("persona_review", "brief", "--card", card, "--seat", "product"),
                 ("persona_review", "record", "--card", card, "--outcome", "pass", "--reviewer",
                  "Lee Hart (product)"),
                 ("persona_gen", "classify"), ("persona_gen", "accept"),
                 ("persona_memory", "list", "--persona", "qa"),
                 ("validate", "personas"), ("validate", "seats"), ("validate", "serves"))
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            top = root / "sdlc-studio" / "personas"
            for name in ("seats", "stakeholders", "memory", "amigos"):
                (top / name).mkdir(parents=True)
            (root / card).write_text("<!-- role: qa -->\n# Sam Lee - qa\n", encoding="utf-8")
            for folder, mode, asked in (
                    (top, 0, verbs), (top / "seats", 0, verbs), (top.parent, 0, verbs[:1]),
                    (top, 0o444, verbs[:1]),        # its names can be listed, and no card opened
                    *((top / n, 0, verbs[:1]) for n in ("stakeholders", "memory", "amigos"))):
                for name, *args in asked:
                    with self.subTest(folder=folder.name, mode=mode, command=f"{name} {args[0]}"):
                        folder.chmod(mode)
                        try:
                            proc = brief_text.run(
                                [sys.executable, str(scripts / f"{name}.py"), *args,
                                 "--root", str(root)],
                                capture_output=True, text=True, timeout=60)
                        finally:
                            folder.chmod(0o755)
                        self.assertEqual(
                            (2, "", f"error: {folder} cannot be read, so which persona cards this "
                                    f"project has is unknown; make it readable\n"),
                            (proc.returncode, proc.stdout, proc.stderr))
            self.assertEqual("", _load().unreadable_folder(root), "control: every folder can be read")


class SeatNameFenceTests(unittest.TestCase):
    """BG0349: `seat_name` skips fenced illustration by the ONE shared CommonMark tracker. The
    naive toggle released a four-backtick block on its inner three-backtick fence, so an H1 QUOTED
    inside a card's example became the seat's name."""

    TICK = "`"

    def test_h1_quoted_inside_a_longer_fenced_block_is_not_the_seat_name(self) -> None:
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            card = Path(d) / "card.md"
            card.write_text(
                self.TICK * 4 + "markdown\n"
                + self.TICK * 3 + "\n"
                "# Ghost Name - Engineering amigo\n"
                + self.TICK * 3 + "\n"
                + self.TICK * 4 + "\n\n"
                "# Real Name - Engineering amigo\n",
                encoding="utf-8")
            self.assertEqual(mod.seat_name(card, "engineering"), "Real Name")

    def test_a_fence_carrying_an_info_string_never_closes(self) -> None:
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            card = Path(d) / "card.md"
            card.write_text(
                self.TICK * 3 + "markdown\n"
                + self.TICK * 3 + "text\n"
                "# Ghost Name - Engineering amigo\n"
                + self.TICK * 3 + "\n\n"
                "# Real Name - Engineering amigo\n",
                encoding="utf-8")
            self.assertEqual(mod.seat_name(card, "engineering"), "Real Name")


if __name__ == "__main__":
    unittest.main()
