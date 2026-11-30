"""BG1795: the run meter, the cost anatomy and verdict provenance read the transcript of each
agent a Workflow spawns.

Claude Code writes such an agent's transcript two folders below the session's subagents
directory, at `subagents/workflows/<run id>/agent-*.jsonl`. Each reader globbed
`subagents/agent-*.jsonl` alone, so a run that drove agents through a Workflow read short by
their whole spend and said nothing.

Every fixture is US1091's harness store (`test_meter_reads_true`): a1 flat in the subagents
directory, a2 under `workflows/wf_x/`, and a copy of a1's record, under a1's message id, in a2's
nested transcript, which must count once. The expected figures are formed here from the
fixture's usages, never read back from the code under test.

Run from the repo root:
    pytest .claude/skills/sdlc-studio/scripts/tests/test_meter_workflow_agents.py
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/run_state.py
from __future__ import annotations

import contextlib
import io
import json
import os
import sys
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_meter_reads_true as meter  # noqa: E402 - US1091's harness store and workspace

#: a2's one message, unlike a1's in every component, so a reading that drops or doubles it
#: moves every figure
AGENT_A2 = meter._usage(7, 70, 1_100, 0, 13_000)
#: two transcripts in layouts the harness does not write, unlike a1's, a2's and each other's,
#: so a reader that reaches either moves the reading
STRAY_Z1 = meter._usage(3, 30, 900, 0, 9_000)
STRAY_Z2 = meter._usage(2, 20, 400, 0, 4_000)
#: the file a2 writes, which verdict provenance must trace to a2
WRITTEN = "APPROVE\n"


def _a2_lines(target: Path) -> list[str]:
    """a2's transcript: its own message, logged per block and once more carrying a Write of
    `target` under the same id and usage, then a copy of a1's message under a1's id."""
    own = meter._Transcripts._records("msg_a2", AGENT_A2, None, "/work/repo")
    write = json.dumps({"type": "assistant", "cwd": "/work/repo", "message": {
        "id": "msg_a2", "model": meter.MODEL, "role": "assistant", "usage": dict(AGENT_A2),
        "content": [{"type": "tool_use", "id": "t_w", "name": "Write",
                     "input": {"file_path": str(target), "content": WRITTEN}}]}})
    copy = meter._Transcripts._records("msg_agent_a", meter.AGENT_A, None, "/work/repo")
    return [*own, write, *copy]


def _nested(tx) -> Path:
    return tx.subagents / "workflows" / "wf_x" / "agent-a2.jsonl"


class WorkflowAgentTests(meter._Case):
    def test_the_meter_reads_a_workflow_agent(self) -> None:
        """AC1. MUTANTS: the Workflow folder not read, or a folder one level down read in its
        place (a2's message drops from every figure); the flat folder dropped for the Workflow
        one (the nested fixture reads one transcript, not two, and the flat-only control reads
        the main thread alone); a Workflow transcript read twice (three transcripts read); any
        folder two levels down read (`*/*/`, z1 under `other/x/` is counted) or any depth below
        `workflows/` (`workflows/**/`, z2 under `workflows/wf_x/deeper/` is counted)."""
        tx = meter._Transcripts(self.tmp / "nested")
        tx.main_says("msg_main_1", meter.MAIN_1)
        tx.agent_says("a1", "msg_agent_a", meter.AGENT_A)
        tx._append(_nested(tx), _a2_lines(self.tmp / "out.md"))
        tx._append(tx.subagents / "other" / "x" / "agent-z1.jsonl",
                   tx._records("msg_z1", STRAY_Z1, None, "/work/repo"))
        tx._append(tx.subagents / "workflows" / "wf_x" / "deeper" / "agent-z2.jsonl",
                   tx._records("msg_z2", STRAY_Z2, None, "/work/repo"))
        reading = self.rs.session_tokens(self.tmp / "repo", tx.dir)

        main, agents = meter._sum(meter.MAIN_1), meter._sum(meter.AGENT_A, AGENT_A2)
        both = {c: main[c] + agents[c] for c in meter.COMPONENTS}
        self.assertEqual(agents, reading["subagents"],
                         "a1 and a2 each once, a1's message seen in both folders once, and "
                         "neither transcript in another layout read")
        self.assertEqual(main, reading["main"])
        self.assertEqual(both, reading["components"])
        self.assertEqual(meter._tokens(both), reading["tokens"])
        self.assertEqual(meter._priced(both), reading["priced"])
        self.assertTrue(reading["includes_subagents"])
        self.assertIn("2 subagent transcript", reading["basis"])

        # the positive control: the flat transcript alone reads as it did before the nested read
        flat = meter._Transcripts(self.tmp / "flat")
        flat.main_says("msg_main_1", meter.MAIN_1)
        flat.agent_says("a1", "msg_agent_a", meter.AGENT_A)
        alone = self.rs.session_tokens(self.tmp / "repo", flat.dir)
        only = {c: main[c] + meter._parts(meter.AGENT_A)[c] for c in meter.COMPONENTS}
        self.assertEqual(meter._parts(meter.AGENT_A), alone["subagents"])
        self.assertEqual(main, alone["main"])
        self.assertEqual(only, alone["components"])
        self.assertEqual((meter._tokens(only), meter._priced(only)),
                         (alone["tokens"], alone["priced"]))
        self.assertTrue(alone["includes_subagents"])
        self.assertIn("1 subagent transcript", alone["basis"])

    def test_the_anatomy_and_provenance_read_a_workflow_agent(self) -> None:
        """AC2. MUTANTS: the anatomy's file list left flat (a2 absent from the reviewer row); the
        Workflow transcripts read before the flat ones (a1's message, copied into a2's
        transcript, booked to a2); a2 keyed by its folder (`wf_x`) rather than its own
        transcript's name (a2 booked to other); verdict provenance's contexts left flat (no
        `agent-a2` to look up)."""
        ws = self.workspace()  # the session's main thread, and a1 flat beside it
        target = self.tmp / "verdict.md"
        ws.tx._append(_nested(ws.tx), _a2_lines(target))
        ws.open()
        critic = meter._live("critic")
        critic.record_verdict(ws.root, "US0101", "APPROVE", reviewer="agent-a2",
                              author="agent-zz")

        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = meter._live("sprint").main(["cost", "--anatomy", "--format", "json",
                                             "--root", str(ws.root)])
        self.assertEqual(0, rc, out.getvalue() + err.getvalue())
        got = json.loads(out.getvalue())
        roles = {row["role"]: row for row in got["roles"]}
        self.assertEqual(["agent-a2"], roles["reviewer"]["agent_ids"],
                         "a2 under the role the recorded verdict gives its own id")
        self.assertEqual(meter._parts(AGENT_A2), roles["reviewer"]["components"])
        self.assertEqual(["agent-a1"], roles["other"]["agent_ids"])
        self.assertEqual(meter._parts(meter.AGENT_A), roles["other"]["components"],
                         "a1's message, copied into a2's transcript, booked once")
        self.assertEqual(2, got["subagent_files"])
        reading = self.rs.session_tokens(ws.root, ws.tx.dir)
        self.assertEqual(reading["components"], got["total"]["components"],
                         "the anatomy's total is the meter's")
        self.assertEqual(reading["priced"], got["total"]["priced"])

        provenance = meter._live("lib.verdict_provenance")
        env = {self.rs.TRANSCRIPTS_ENV: str(ws.tx.dir)}
        _folder, contexts = provenance._contexts(ws.root, meter.SESSION, env)
        found = dict(contexts)
        self.assertIn("agent-a2", found, "verdict provenance looks a2 up by its agent id")
        self.assertEqual(_nested(ws.tx), found["agent-a2"])
        self.assertEqual(ws.tx.subagents / "agent-a1.jsonl", found["agent-a1"])
        self.assertEqual("agent-a2",
                         provenance._writer(contexts, target, WRITTEN.encode("utf-8")),
                         "a2's write of the verdict file is traced to a2")

    def test_lane_return_prices_a_workflow_agent_here_and_in_another_project(self) -> None:
        """The unit reader behind `sprint lane return --agent` (`agent_transcript_tokens`) finds a
        Workflow agent's transcript by its id, in the lane repository's own session and, as
        BG1513's search does for a flat one, in another project's; a flat agent reads as before.
        MUTANTS: the own session's lookup left on the flat path (w3 prices to None); the
        cross-project search left on the flat path (w4 prices to None)."""
        home = self.tmp / "home"
        projects = home / ".claude" / "projects"
        repo = self.tmp / "repo"
        repo.mkdir()
        moved = unittest.mock.patch.dict(os.environ, {"HOME": str(home)})
        moved.start()
        self.addCleanup(moved.stop)
        own = meter._Transcripts(projects / self.rs.harness_project_slug(repo))
        own.main_says("msg_main_1", meter.MAIN_1)
        own.agent_says("a1", "msg_agent_a", meter.AGENT_A)
        w3 = own.subagents / "workflows" / "wf_y" / "agent-w3.jsonl"
        own._append(w3, own._records("msg_w3", AGENT_A2, None, "/work/repo"))
        other = meter._Transcripts(projects / "-elsewhere-project")
        other.main_says("msg_other_1", meter.MAIN_1)
        w4 = other.subagents / "workflows" / "wf_z" / "agent-w4.jsonl"
        other._append(w4, other._records("msg_w4", STRAY_Z1, None, "/work/elsewhere"))

        here = self.rs.agent_transcript_tokens(repo, "w3", env={})
        self.assertEqual(str(w3), here.get("source"), here.get("reason"))
        self.assertEqual(meter._parts(AGENT_A2), here["components"])
        self.assertEqual(meter._priced(meter._parts(AGENT_A2)), here["priced"])
        self.assertNotIn(self.rs.ELSEWHERE, here)

        there = self.rs.agent_transcript_tokens(repo, "w4", env={})
        self.assertEqual(str(w4), there.get("source"), there.get("reason"))
        self.assertEqual(meter._parts(STRAY_Z1), there["components"])
        self.assertEqual(str(other.subagents), there[self.rs.ELSEWHERE],
                         "the foreign session's subagents directory is the one named")

        flat = self.rs.agent_transcript_tokens(repo, "a1", env={})
        self.assertEqual(str(own.subagents / "agent-a1.jsonl"), flat.get("source"))
        self.assertEqual(meter._parts(meter.AGENT_A), flat["components"])


if __name__ == "__main__":
    unittest.main()
