"""`sprint lane clear` drops an in-flight marker no lane is behind and keeps every other, and
`sprint resume`, `lane brief` and `drive step` read the markers the same way (US1377).

The fixture is `test_sprint_drive_step`'s repository and open run, with its temporary harness
store: a lane was started for a unit because `lane brief` marked it, and its agent started
because a subagent transcript opens on that brief.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/lanes.py
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil
import test_meter_reads_true as meter
import test_sprint_drive as walk
import test_sprint_drive_step as step_fixture
from lib import lanes, run_state, sdlc_md

A, B, C, D = step_fixture.A, step_fixture.B, step_fixture.C, step_fixture.D


class _Fixture(step_fixture._StepFixture):  # noqa: SLF001
    def brief(self, *units: str) -> str:
        rc, out, err = self.run_sprint("lane", "brief", "--units", *units)
        self.assertEqual(0, rc, out + err)
        # the session that briefed them records what it ran and where
        meter._Transcripts._append(self.tx.main,  # noqa: SLF001
                                   [f'{{"cwd": "{self.root}", "said": "{" ".join(units)}"}}'])
        return out

    def marked(self) -> list[str]:
        return sorted(r["unit"] for r in run_state.lanes_in_flight(self.root))

    def clear(self, *units: str) -> tuple[int, str, str]:
        return self.run_sprint("lane", "clear", "--units", *units)

    def finish(self, unit: str) -> None:
        path = sdlc_md.find_by_id(self.root, unit)[0]
        text = path.read_text(encoding="utf-8")
        was = sdlc_md.extract_field(text, "Status")
        path.write_text(text.replace(f"**Status:** {was}", "**Status:** Done"), encoding="utf-8")

    def resume(self) -> str:
        rc, out, err = self.run_sprint("handoff")
        self.assertEqual(0, rc, out + err)
        rc, out, err = self.run_sprint("resume")
        self.assertEqual(0, rc, out + err)
        return out

    def worktree(self, name: str) -> Path:
        wt = self.base / name
        gitutil.git(["worktree", "add", "-q", "-b", name, str(wt), "main"], self.root)
        return wt


class LaneClearTests(_Fixture):
    def test_a_stale_marker_is_cleared_and_a_live_one_is_kept(self) -> None:
        self.brief(A, B, C)
        self.finish(B)
        # C's agent is at work: briefed, its worktree holding an edit it has not staged
        self.briefed("a3", f"Unit: {C} ({self.root}/sdlc-studio/stories/x.md)")
        walk._write(self.worktree("agent-a3"), "src/c.py", "C = 3\n")  # noqa: SLF001

        shown = self.resume()
        self.assertIn(f"{A}'s lane marker is stale: clear it with `sprint.py lane clear --units "
                      f"{A}`", shown)
        self.assertIn(f"{B}'s lane marker is stale", shown)
        self.assertNotIn(f"{C}'s lane marker is stale", shown)
        self.assertIn(f"await the in-flight lane: {C}", shown)

        rc, out, err = self.run_sprint("lane", "brief", "--units", D)
        self.assertEqual(0, rc, out + err)
        self.assertIn(f"stale lane marker: {A} - no subagent was briefed with it", err)
        self.assertIn(f"stale lane marker: {B} - {B} is Done", err)
        self.assertIn(f"in flight: {C} - briefed and not yet returned", err)

        rc, out, err = self.clear(A, B, C)
        self.assertEqual(2, rc, out + err)
        self.assertIn(f"{A}: in-flight marker cleared - no subagent was briefed with it", out)
        self.assertIn(f"{B}: in-flight marker cleared - {B} is Done", out)
        self.assertIn(f"{C}'s marker is kept: the worktree ", err)
        self.assertIn("holds staged or uncommitted work", err)
        self.assertEqual([C, D], self.marked())

    def test_a_finished_unit_with_uncommitted_work_is_kept(self) -> None:
        self.brief(A)
        self.finish(A)
        wt = self.worktree("agent-a1")
        walk._write(wt, "src/a.py", "A = 2\n")  # noqa: SLF001
        gitutil.git(["add", "--", "src/a.py"], wt)
        rc, out, err = self.clear(A)
        self.assertEqual(2, rc, out + err)
        self.assertIn("holds staged or uncommitted work", err)
        self.assertEqual([A], self.marked())

    def test_an_agent_briefed_by_drive_s_prompt_file_keeps_its_marker(self) -> None:
        self.brief(A)
        self.briefed("a1", f"Read {self.root}/sdlc-studio/.local/drive/{A}-build.txt and do it")
        rc, out, err = self.clear(A)
        self.assertEqual(2, rc, out + err)
        self.assertIn("a subagent was briefed with it", err)
        self.assertNotIn(f"{A}'s lane marker is stale", self.resume())

    def test_every_brief_form_the_tool_prints_keeps_a_live_marker(self) -> None:
        story = sdlc_md.find_by_id(self.root, B)[0]
        plain = story.read_text(encoding="utf-8")
        forms = {"printed": self.brief(A)}
        forms["json"] = self.run_sprint("lane", "brief", "--units", A, "--format", "json")[1]
        # outside text anywhere in the project fences every brief, the path with it
        story.write_text(plain.replace("> **Points:**",
                                       "> **Provenance:** external - github\n> **Points:**"),
                         encoding="utf-8")
        forms["fenced"] = self.brief(A)
        self.assertNotIn(f"Unit: {A} (", forms["fenced"])
        story.write_text(plain, encoding="utf-8")
        forms["earlier release"] = f"Unit: {A} ({self.root}/sdlc-studio/stories/x.md)"
        for kind in ("build", "repair-r1"):
            forms[kind] = f"Read {self.root}/sdlc-studio/.local/drive/{A}-{kind}.txt and do it"
        # another checkout's brief of the same id says nothing about this one's lane
        other = lanes.brief_mark(self.base, A)
        self.assertNotEqual(other, lanes.brief_mark(self.root, A))
        # each form carries the line, and a brief printed in a linked worktree the same one
        for form in ("printed", "json", "fenced"):
            self.assertIn(lanes.brief_mark(self.root, A), forms[form], form)
        linked = self.base / "agent-z9"
        gitutil.git(["worktree", "add", "-q", "--detach", str(linked)], self.root)
        self.assertEqual(lanes.brief_mark(self.root, A), lanes.brief_mark(linked, A))
        agent = self.tx.subagents / "agent-a1.jsonl"
        self.briefed("a1", other)
        rc, out, err = self.clear(A)
        self.assertEqual(0, rc, out + err)
        for form, prompt in forms.items():
            with self.subTest(form=form):
                agent.unlink()
                self.brief(A)
                self.briefed("a1", prompt)
                rc, out, err = self.clear(A)
                self.assertEqual(2, rc, out + err)
                self.assertIn("a subagent was briefed with it", err)

    def test_a_home_lane_with_uncommitted_work_is_kept(self) -> None:
        story = sdlc_md.find_by_id(self.root, A)[0]
        story.write_text(story.read_text(encoding="utf-8").replace(
            "> **Points:**", "> **Isolation:** home\n> **Points:**"), encoding="utf-8")
        self.brief(A)
        walk._write(self.root, "src/a.py", "A = 2\n")  # noqa: SLF001
        rc, out, err = self.clear(A)
        self.assertEqual(2, rc, out + err)
        self.assertIn("its lane is the main checkout, which holds uncommitted work", err)
        self.assertEqual([A], self.marked())

    def test_what_cannot_be_told_keeps_the_marker(self) -> None:
        # no session transcript names the unit, so whether its agent started is unknown
        rc, out, err = self.run_sprint("lane", "brief", "--units", A)
        self.assertEqual(0, rc, out + err)
        rc, out, err = self.clear(A)
        self.assertEqual(2, rc, out + err)
        self.assertIn("cannot be told", err)
        # a clean `lane run` worktree may hold a session at work
        self.brief(B)
        self.worktree(f"lane-{B.lower()}")
        rc, out, err = self.clear(B)
        self.assertEqual(2, rc, out + err)
        self.assertIn("whether the session in it is at work cannot be told", err)
        self.assertEqual([A, B], self.marked())

    def test_drive_step_names_a_stale_marker_rather_than_waiting_on_it(self) -> None:
        self.brief(B, C)
        self.builder("a1", A, "A = 2\n")
        rc, out, err = self.step("a1")
        self.assertEqual(0, rc, out + err)
        self.verdict(A, step_fixture.APPROVE, by="ra")
        rc, out, err = self.step("ra")
        self.assertEqual(0, rc, out + err)
        self.assertIn(f"{B} (a stale lane marker: clear it with `sprint.py lane clear --units "
                      f"{B}`)", out)

    def test_no_unit_named_and_no_marker(self) -> None:
        rc, out, err = self.run_sprint("lane", "clear")
        self.assertEqual(2, rc, out + err)
        rc, out, err = self.clear(A)
        self.assertEqual(0, rc, out + err)
        self.assertIn(f"{A}: no in-flight marker", out)


if __name__ == "__main__":
    unittest.main()
