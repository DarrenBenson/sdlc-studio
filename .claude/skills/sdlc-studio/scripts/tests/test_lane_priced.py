"""US1117: `sprint lane return --agent` prices a lane from its builder's own transcript, and the
sprint report's unit row shows that priced cost.

Every case drives the command (`sprint.main(["lane", "return", ...])`) over US1091's fixture
harness store (`test_meter_reads_true`), and reads the record the command wrote or the page
`build_report` derives from it. The expected prices are formed from the fixture's own weight
table, typed in that module and nowhere in the code under test.

BG1513's cases read a throwaway HOME's harness projects store, with `SDLC_STUDIO_TRANSCRIPTS`
unset: a builder spawned from another project's session files its transcript under that
project's folder, which `lane return --agent` searches after the lane repository's own.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/sprint.py
from __future__ import annotations

import contextlib
import io
import json
import os
import shutil
import sys
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_meter_reads_true as meter  # noqa: E402 - US1091's harness store and workspace
import test_sprint_drive_step as steps  # noqa: E402 - the drive-step fixture repository

#: The builder's two messages: X is logged on two lines, the first with a smaller output count
#: than the message's last, as the harness logs a message per content block.
BUILD_X = meter._usage(40, 400, 5_000, 0, 120_000)
BUILD_X_EARLY_OUTPUT = 90
BUILD_Y = meter._usage(15, 150, 800, 0, 30_000)
#: The repair agent's one message.
REPAIR_Z = meter._usage(25, 250, 2_500, 0, 60_000)


def _priced_with(parts: dict, weights: dict) -> int:
    return round(sum(parts[c] * weights[c] for c in meter.COMPONENTS))


def _says(tx, agent: str, msg_id: str, usage: dict, early_output: int | None = None) -> None:
    """`agent` logs one message to its own transcript: on two lines when `early_output` is given
    (the first carrying that smaller output count), else on one."""
    usages = ([dict(usage, output_tokens=early_output)] if early_output is not None else [])
    lines = [json.dumps({"type": "assistant", "cwd": "/work/repo",
                         "message": {"id": msg_id, "model": meter.MODEL, "role": "assistant",
                                     "content": [{"type": "text"}], "usage": u}})
             for u in usages + [usage]]
    tx._append(tx.subagents / f"agent-{agent}.jsonl", lines)


class LanePricedTests(meter._Case):
    def _records(self, ws, unit: str) -> list[dict]:
        return [r for r in ws.state().get(self.rs.DELEGATED) or [] if r.get("unit") == unit]

    def _build(self, ws) -> None:
        _says(ws.tx, "b7", "msg_b7_x", BUILD_X, early_output=BUILD_X_EARLY_OUTPUT)
        _says(ws.tx, "b7", "msg_b7_y", BUILD_Y)

    def _priced_run(self):
        """An open run whose US0101 was built by agent b7 and repaired by agent r9, each
        returned with `--agent`, US0101 cleared by the gate and the meter read since."""
        ws = self.workspace()
        ws.open()
        self._build(ws)
        rc, out = ws.lane("return", "--units", "US0101", "--agent", "b7")
        self.assertEqual(0, rc, out)
        _says(ws.tx, "r9", "msg_r9_z", REPAIR_Z)
        rc, out = ws.lane("return", "--units", "US0101", "--agent", "r9")
        self.assertEqual(0, rc, out)
        self.rs.update(ws.root, report_gate_clear=["US0101"])
        self.rs.stamp_tokens(ws.root, "report")
        return ws

    def test_the_agent_transcript_prices_the_lane_once_per_message(self) -> None:
        """AC1. MUTANTS: `_aggregate` summing a message's two lines instead of keeping one (X's
        output counted as 90 + 400); keeping a message's first line instead of its largest (90);
        the lane reading the whole session (`claude_tokens`, so the main thread and agent a1
        join b7); a weight copied rather than read from `TOKEN_WEIGHTS` at the moment of
        pricing (the patched output weight of 7 is not applied); the components or the priced
        figure left off the record. Each moves the priced figure or the components asserted."""
        weights = dict(meter.WEIGHTS, output=7)
        live = meter._live("lib.run_state")
        with unittest.mock.patch.dict(live.TOKEN_WEIGHTS, {"output": 7}):
            ws = self.workspace()
            ws.open()
            self._build(ws)
            rc, out = ws.lane("return", "--units", "US0101", "--agent", "b7")
        self.assertEqual(0, rc, out)
        parts = meter._sum(BUILD_X, BUILD_Y)
        [rec] = self._records(ws, "US0101")
        self.assertEqual(parts, rec["components"])
        self.assertEqual(_priced_with(parts, weights), rec["priced"])
        self.assertNotEqual(meter._priced(parts), rec["priced"],
                            "premise: the patched weight moves the price")
        self.assertEqual(meter._tokens(parts), rec["tokens"])
        self.assertEqual(self.rs.READ_FROM_TRANSCRIPT, rec["provenance"])
        self.assertEqual("agent-b7.jsonl", Path(rec["transcript"]).name)
        self.assertIn(f"agent priced cost recorded (read from agent-b7.jsonl): "
                      f"{rec['priced']:,} {self.rs.PRICED_LABEL}", out)

    def test_a_repair_adds_to_the_unit_priced_row(self) -> None:
        """AC2. MUTANTS: `unit_agent_totals` keeping the last priced record instead of summing
        them (the row reads the repair alone); the row's label not `priced`; the cell dropped
        from the unit row; the per-point row dividing by the planned points (4) instead of the
        delivered (2), or dividing the Tokens row instead of the Priced cost row; the per-point
        row left out of the page `render_markdown` writes; the Priced column left out of either
        template, so the page a reader reads shows no unit's priced cost; a unit no agent was
        priced for given no cell under the rule, so the page refuses its unfilled placeholder."""
        sr = meter._live("sprint_report")
        ws = self._priced_run()
        page = ws.page()
        units = next(s for s in page["sections"] if s["key"] == "estimates")["unit_rows"]
        row = next(u for u in units if u["unit_id"]["value"] == "US0101")
        build = meter._priced(meter._sum(BUILD_X, BUILD_Y))
        repair = meter._priced(meter._parts(REPAIR_Z))
        self.assertEqual(build + repair, row["eu_priced"]["value"])
        self.assertEqual("priced", row["eu_priced"]["label"])
        other = next(u for u in units if u["unit_id"]["value"] == "US0102")
        self.assertEqual(sr.NOT_MEASURED, other["eu_priced"]["value"],
                         "a unit no agent was priced for reads NOT MEASURED, as its neighbours do")
        self.assertIn("lane return --units US0102 --agent", other["eu_priced"]["reason"])
        # The page a reader reads: the cell in a column headed Priced, in both renders.
        shown = f"{build + repair:,} priced"
        md = sr.render_markdown(page)
        self.assertIn("| Forecast tokens | Tokens | Priced |", md)
        line = next(ln for ln in md.splitlines() if ln.startswith("| US0101 |"))
        self.assertTrue(line.endswith(f" agent tokens | {shown} |"), line)
        line = next(ln for ln in md.splitlines() if ln.startswith("| US0102 |"))
        self.assertIn(f"| {sr.NOT_MEASURED} - no agent returned for it was priced", line)
        html = sr.render_html(page)
        self.assertIn('<th scope="col" class="num">Tokens</th>'
                      '<th scope="col" class="num">Priced</th>', html)
        self.assertIn(f'<td class="num">{shown}</td></tr>', html)
        priced = ws.row(page, "Priced cost")["est_actual"]["value"]
        self.assertIsInstance(priced, int, "premise: the run's priced cost is measured")
        per_point = ws.row(page, "Priced per point")
        self.assertEqual(round(priced / 2), per_point["est_actual"]["value"])
        self.assertNotEqual(round(priced / 4), per_point["est_actual"]["value"],
                            "premise: delivered and planned points differ")
        self.assertIn("Priced per point", meter._live("sprint_report").render_markdown(page))

    def test_an_unknown_agent_warns_and_records_no_priced_cost(self) -> None:
        """AC3. MUTANTS: the warning dropped, or naming the id but not the directory searched;
        a priced 0 recorded for an agent with no transcript; the return raising or refusing on
        an unknown agent; a warning printed with the transcript present (the control)."""
        ws = self.workspace()
        ws.open()
        rc, out = ws.lane("return", "--units", "US0101", "--agent", "nosuch")
        self.assertEqual(0, rc, out)
        self.assertIn("US0101: ", out)
        self.assertIn("WARNING --agent nosuch was not priced", out)
        self.assertIn(str(ws.tx.subagents), out)
        self.assertEqual([], self._records(ws, "US0101"))
        rc, out = ws.lane("return", "--units", "US0101", "--agent", "nosuch", "--tokens", "5000")
        self.assertEqual(0, rc, out)
        [rec] = self._records(ws, "US0101")
        self.assertEqual(5000, rec["tokens"])
        self.assertNotIn("priced", rec)
        self.assertEqual(self.rs.SUPPLIED, rec["provenance"])
        self._build(ws)
        rc, out = ws.lane("return", "--units", "US0102", "--agent", "b7")
        self.assertEqual(0, rc, out)
        self.assertNotIn("WARNING", out)
        self.assertIsInstance(self._records(ws, "US0102")[0]["priced"], int)

    def test_a_second_return_of_the_same_agent_replaces_its_reading(self) -> None:
        """MUTANT: `record_delegated_tokens` appending a second reading of the same transcript
        for the same unit instead of replacing the first, so the messages the first reading
        held are counted twice on the unit's row."""
        ws = self.workspace()
        ws.open()
        self._build(ws)
        ws.lane("return", "--units", "US0101", "--agent", "b7")
        _says(ws.tx, "b7", "msg_b7_w", REPAIR_Z)
        rc, out = ws.lane("return", "--units", "US0101", "--agent", "b7")
        self.assertEqual(0, rc, out)
        [rec] = self._records(ws, "US0101")
        whole = meter._priced(meter._sum(BUILD_X, BUILD_Y, REPAIR_Z))
        self.assertEqual(whole, rec["priced"])
        self.assertEqual(whole, self.rs.unit_agent_totals(ws.state())["US0101"]["priced"])

    def test_the_priced_unit_mark_round_trips(self) -> None:
        """LC-017. MUTANTS: the mark dropped from the envelope (`build_report`), so a page filed
        under the rule re-derives with it off and reads INVALIDATED; the rule hard-wired on in
        `revalidate`, so a page filed before it re-derives with rows it never carried; either
        gated output built without its rule check (the per-point row, or the unit's priced
        cell), or the Priced column shown on a page without the mark. The control: the page
        with its mark removed by hand reads INVALIDATED, not edited."""
        sr = meter._live("sprint_report")
        ws = self._priced_run()
        page = sr.build_report(ws.root, meter.RETRO)
        self.assertEqual(sr.PRICED_PER_POINT, page[sr.PRICED_UNIT_RULE])
        check = sr.revalidate(ws.root, sr.file_report(ws.root, page))
        self.assertTrue(check["valid"], check["changes"])
        before = sr.build_report(ws.root, meter.RETRO, priced_unit_rule=False)
        self.assertNotIn(sr.PRICED_UNIT_RULE, before)
        check = sr.revalidate(ws.root, sr.file_report(ws.root, before))
        self.assertTrue(check["valid"], check["changes"])
        # Each gated output, one by one: a page filed without the mark carries and renders
        # neither, so an output leaking past its gate is caught here and not first by a signed
        # page reading INVALIDATED.
        est = next(s for s in before["sections"] if s["key"] == "estimates")
        self.assertNotIn("Priced per point", [r["est_measure"]["value"] for r in est["rows"]])
        self.assertEqual([], [u["unit_id"]["value"] for u in est["unit_rows"] if "eu_priced" in u])
        ruled = next(s for s in page["sections"] if s["key"] == "estimates")["unit_rows"]
        shown = sr._cell(next(u for u in ruled if u["unit_id"]["value"] == "US0101")["eu_priced"])
        for name, render in (("markdown", sr.render_markdown), ("html", sr.render_html)):
            self.assertIn(shown, render(page), f"premise: the {name} page shows the cell")
            text = render(before)
            self.assertNotIn("Priced per point", text, name)
            self.assertNotIn(shown, text, name)
            self.assertNotIn("| Priced |", text, name)
            self.assertNotIn('class="num">Priced</th>', text, name)
        dropped = {k: v for k, v in page.items() if k not in (sr.PRICED_UNIT_RULE, "fingerprint")}
        check = sr.revalidate(ws.root, sr.file_report(ws.root, dropped))
        self.assertFalse(check["valid"], "the rule moves no figure on this fixture")
        self.assertTrue(check["changes"], check)
        self.assertEqual([], check["edited"], "INVALIDATED, not an edited page")

    # -- BG1513: the harness projects store of a throwaway HOME, read with no transcripts
    # folder named, so the lane repository's own folder and every other project's are searched.

    OTHER = "-work-project-a"

    def _store(self):
        """An open run, then HOME moved to a temporary one whose projects store is returned,
        with `SDLC_STUDIO_TRANSCRIPTS` unset: `(the workspace, the store, the repo's slug)`."""
        ws = self.workspace()
        ws.open()
        home = self.tmp / "home"
        env = unittest.mock.patch.dict(os.environ, {
            "HOME": str(home), "XDG_CONFIG_HOME": str(home / ".config"),
            "XDG_DATA_HOME": str(home / ".local" / "share"), "GIT_CONFIG_GLOBAL": os.devnull})
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop(self.rs.TRANSCRIPTS_ENV, None)
        projects = home / ".claude" / "projects"
        projects.mkdir(parents=True)
        return ws, projects, self.rs.harness_project_slug(ws.root)

    @staticmethod
    def _built(folder: Path, agent: str = "b7") -> meter._Transcripts:
        """A session in `folder` whose subagent `agent` built the lane (X and Y)."""
        tx = meter._Transcripts(folder)
        tx.main_says("msg_main_1", meter.MAIN_1)
        _says(tx, agent, f"msg_{agent}_x", BUILD_X, early_output=BUILD_X_EARLY_OUTPUT)
        _says(tx, agent, f"msg_{agent}_y", BUILD_Y)
        return tx

    def _priced(self, ws) -> dict:
        [rec] = [r for r in ws.state().get(self.rs.DELEGATED) or [] if r.get("unit") == "US0101"]
        return rec

    def test_an_agent_spawned_from_another_project_s_session_is_priced(self) -> None:
        """AC1. The builder's transcript lies only under project A's folder. MUTANTS: the
        search kept to the lane repository's own folder (unpriced, warned); the directory read
        left unnamed."""
        ws, projects, _slug = self._store()
        other = self._built(projects / self.OTHER)
        rc, out = ws.lane("return", "--units", "US0101", "--agent", "b7")
        self.assertEqual(0, rc, out)
        self.assertNotIn("WARNING", out)
        rec = self._priced(ws)
        parts = meter._sum(BUILD_X, BUILD_Y)
        self.assertEqual(parts, rec["components"])
        self.assertEqual(meter._priced(parts), rec["priced"])
        self.assertEqual(str(other.subagents / "agent-b7.jsonl"), rec["transcript"])
        self.assertIn(f"--agent b7 was read from another project's transcripts, in "
                      f"{other.subagents}", out)

    def test_the_foreign_directory_is_named_on_stderr_so_json_stays_one_document(self) -> None:
        """AC1's fixture under `--format json`, its two streams read apart (`ws.lane` merges
        them): stdout parses as one JSON document naming the unit, and the line naming the
        directory read is on stderr alone. MUTANT: that line printed to stdout, ahead of the
        document."""
        ws, projects, _slug = self._store()
        other = self._built(projects / self.OTHER)
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = meter._live("sprint").main(["lane", "return", "--units", "US0101", "--agent",
                                             "b7", "--format", "json", "--root", str(ws.root)])
        self.assertEqual(0, rc, out.getvalue() + err.getvalue())
        line = f"--agent b7 was read from another project's transcripts, in {other.subagents}"
        self.assertIn(line, err.getvalue())
        self.assertNotIn("another project", out.getvalue())
        doc = json.loads(out.getvalue())
        self.assertIn("US0101", json.dumps(doc))
        self.assertEqual(meter._priced(meter._sum(BUILD_X, BUILD_Y)), self._priced(ws)["priced"])

    def test_the_lane_repository_s_own_transcript_wins_over_another_project_s(self) -> None:
        """AC2. Agent b7 has a transcript under the lane repository's own folder and another,
        of different usage, under project A's. MUTANT: the wider search read first."""
        ws, projects, slug = self._store()
        own = meter._Transcripts(projects / slug)
        own.main_says("msg_main_1", meter.MAIN_1)
        _says(own, "b7", "msg_b7_z", REPAIR_Z)
        self._built(projects / self.OTHER)
        rc, out = ws.lane("return", "--units", "US0101", "--agent", "b7")
        self.assertEqual(0, rc, out)
        rec = self._priced(ws)
        self.assertEqual(str(own.subagents / "agent-b7.jsonl"), rec["transcript"])
        self.assertEqual(meter._priced(meter._sum(REPAIR_Z)), rec["priced"])
        self.assertNotIn("another project", out)

    def test_an_unknown_agent_names_every_directory_searched(self) -> None:
        """AC3. No folder holds agent-nosuch.jsonl: the warning names the agent, the lane
        repository's own directory and project A's, and no priced cost is recorded. MUTANTS:
        only the repository's own directory named; a missing agent priced as nought."""
        ws, projects, slug = self._store()
        own = meter._Transcripts(projects / slug)
        own.main_says("msg_main_1", meter.MAIN_1)
        self._built(projects / self.OTHER)
        (projects / "notes.txt").write_text("a stray file, not a project folder\n",
                                             encoding="utf-8")
        rc, out = ws.lane("return", "--units", "US0101", "--agent", "nosuch")
        self.assertEqual(0, rc, out)
        self.assertIn("WARNING --agent nosuch was not priced: agent 'nosuch'", out)
        self.assertIn(str(own.subagents), out)
        self.assertIn(str(projects / self.OTHER), out)
        self.assertEqual(1, out.count(str(projects / slug)),
                         "the repository's own folder was searched again as another project's")
        self.assertNotIn("notes.txt", out)
        self.assertEqual([], [r for r in ws.state().get(self.rs.DELEGATED) or []
                              if r.get("unit") == "US0101"])
        with self.subTest("the repository's own folder holds no session either"):
            for f in (projects / slug).glob("*.jsonl"):
                f.unlink()
            rc, out = ws.lane("return", "--units", "US0101", "--agent", "nosuch")
            self.assertEqual(0, rc, out)
            self.assertIn(f"{projects / slug}, which holds no session transcript", out)
            self.assertIn(str(projects / self.OTHER), out)
        with self.subTest("the store itself is absent"):
            shutil.rmtree(projects)
            rc, out = ws.lane("return", "--units", "US0101", "--agent", "nosuch")
            self.assertEqual(0, rc, out)
            self.assertIn(f"no session transcript (*.jsonl) in {projects / slug}, so agent "
                          f"'nosuch' has no subagents directory", out)

    def test_the_newest_of_two_foreign_transcripts_is_read(self) -> None:
        """Two other projects' folders each hold an `agent-b7.jsonl`: the newer is read.
        MUTANT: the oldest match read."""
        _ws, projects, _slug = self._store()
        old = self._built(projects / "-work-project-a")
        new = meter._Transcripts(projects / "-work-project-b")
        new.main_says("msg_main_1", meter.MAIN_1)
        _says(new, "b7", "msg_b7_z", REPAIR_Z)
        os.utime(old.subagents / "agent-b7.jsonl", (1_800_000_000, 1_800_000_000))
        os.utime(new.subagents / "agent-b7.jsonl", (1_900_000_000, 1_900_000_000))
        got = self.rs.agent_transcript_tokens(_ws.root, "b7")
        self.assertEqual(str(new.subagents / "agent-b7.jsonl"), got["source"])
        self.assertEqual(str(new.subagents), got[self.rs.ELSEWHERE])
        self.assertEqual(meter._priced(meter._sum(REPAIR_Z)), got["priced"])

    def test_a_named_transcripts_folder_is_the_only_one_read(self) -> None:
        """`SDLC_STUDIO_TRANSCRIPTS` names the one folder read: another project's `agent-b7`
        is not priced, and no other folder is named. MUTANTS: the named folder searched past;
        an id that is not a plain name looked for in other projects' folders."""
        ws, projects, slug = self._store()
        own = meter._Transcripts(projects / slug)
        own.main_says("msg_main_1", meter.MAIN_1)
        self._built(projects / self.OTHER)
        named = {self.rs.TRANSCRIPTS_ENV: str(projects / slug)}
        got = self.rs.agent_transcript_tokens(ws.root, "b7", env=named)
        self.assertIsNone(got["priced"])
        self.assertNotIn(str(projects / self.OTHER), got["reason"])
        stray = self.rs.agent_transcript_tokens(ws.root, "../b7")
        self.assertIsNone(stray["priced"])
        self.assertNotIn(str(projects / self.OTHER), stray["reason"])


#: The fresh repair agent's one message, unlike the first builder's.
FRESH = meter._usage(70, 700, 9_000, 0, 40_000)


class FreshRepairAgentTests(steps._StepFixture):
    """US1385: a repair agent spawned fresh into a worktree made again under the first
    builder's name is priced under its own id."""

    def _recreated(self, body: str) -> Path:
        """The worktree `agent-a1`, which the repair's brief made again, holding a staged
        repair of unit A, and fresh agent `b9`'s transcript of the work it did there."""
        wt = self.base / "agent-a1"
        rel = self.UNITS[steps.A][0]
        for path in (rel, f"changelog.d/{steps.A}.md"):
            steps.walk._write(wt, path, body)
            steps.gitutil.git(["add", "--", path], wt)
        lane = "sdlc-studio/.local/lane"
        claims = [{"surface": surface, "claim": "it lands", "ruling": "TRUE"}
                  for surface in ("commit message", f"changelog.d/{steps.A}.md")]
        for name, text in (("commit-msg.txt", f"fix({steps.A}): {body}"),
                           (f"{steps.A}-claims.json", json.dumps(claims)),
                           (f"{steps.A}-mutants.json", "[]")):
            steps.walk._write(wt, f"{lane}/{name}", text)
        steps.meter._Transcripts._append(
            self.tx.subagents / "agent-b9.jsonl",
            self.tx._records("msg_b9", FRESH, None, str(wt)))
        return wt

    def _by_agent(self) -> dict:
        return {Path(r["transcript"]).name: r["priced"] for r in self.priced(steps.A)}

    def test_a_fresh_repair_agent_is_priced_under_its_own_id(self) -> None:
        """MUTANTS: the landing priced from the worktree's name (`agent-a1`, the first agent
        again and `b9` under no id); `drive step` looking the worktree up by the id alone (the
        step refused); the builder left as `a1` in drive's lane record."""
        self.round_one_reject()
        first = self._by_agent()
        self.assertEqual(["agent-a1.jsonl"], list(first), "premise: round one priced a1")
        self._recreated("A = 3\n")
        # control: an agent that works in no awaiting worktree is still refused
        steps.meter._Transcripts._append(
            self.tx.subagents / "agent-zz.jsonl",
            self.tx._records("msg_zz", FRESH, None, str(self.root)))
        rc, out, err = self.step("zz")
        self.assertEqual(2, rc, out + err)
        rc, out, err = self.step("b9")
        self.assertEqual(0, rc, out + err)
        self.assertIn(f"{steps.A}'s return priced from agent-b9's transcript", out)
        got = self._by_agent()
        self.assertEqual(["agent-a1.jsonl", "agent-b9.jsonl"], sorted(got))
        self.assertEqual(first["agent-a1.jsonl"], got["agent-a1.jsonl"])
        self.assertEqual(meter._priced(meter._parts(FRESH)), got["agent-b9.jsonl"])
        self.assertEqual("b9", self.lanes()[steps.sdlc_md.norm_id(steps.A)]["builder"])

    def test_lane_land_by_hand_prices_the_agent_it_is_told(self) -> None:
        """MUTANTS: `--agent` not handed to the landing; the id taken with its `agent-` prefix."""
        self.round_one_reject()
        first = self._by_agent()
        wt = self._recreated("A = 3\n")
        rc, out, err = self.run_sprint("lane", "land", "--worktree", str(wt), "--units",
                                       steps.A, "--agent", "agent-b9")
        self.assertEqual(0, rc, out + err)
        self.assertIn(f"{steps.A}'s return priced from agent-b9's transcript", out)
        got = self._by_agent()
        self.assertEqual(["agent-a1.jsonl", "agent-b9.jsonl"], sorted(got))
        self.assertEqual(first["agent-a1.jsonl"], got["agent-a1.jsonl"])


class MixedHarnessDelegatedTests(unittest.TestCase):
    """A Copilot lane run delegated inside a run two harnesses' sessions read, on a plan kept on
    request-based billing (`pricing.copilot_billing: requests`): the lane's tokens join the
    Copilot part, which carries no token price, never the part the raw table prices.

    MUTANTS this must fail on: the delegated totals priced as one table-priced part whatever
    harness each record names; a lane record's harness read as no harness; the per-harness
    delegated split summed into the wrong part."""

    MODEL = "gpt-6-luna"
    #: Typed here, so the expected dollars never come from the code under test.
    PARTS = {"input": 1_000_000, "output": 100_000, "cache_read": 0,
             "cache_write_5m": 0, "cache_write_1h": 0}
    PART_USD = 0.15   # 1,000,000 x $0.10 + 100,000 x $0.50, per million

    def _dollar(self, lanes: list[tuple[str, str]]) -> tuple[float, str]:
        import dataclasses  # noqa: PLC0415
        sr, rs = meter._live("sprint_report"), meter._live("lib.run_state")
        prices = meter._live("lib.prices")
        zero = dict.fromkeys(self.PARTS, 0)
        sessions = [[{"tokens": 0, "components": dict(zero),
                      rs.BY_MODEL: {self.MODEL: dict(zero)}, "harness": h, "model": self.MODEL},
                     {"tokens": 1_100_000, "components": dict(self.PARTS),
                      rs.BY_MODEL: {self.MODEL: dict(self.PARTS)}, "harness": h,
                      "model": self.MODEL}] for h in ("claude", "codex")]
        run = rs._priced_delta(sessions)  # noqa: SLF001
        run["tokens"] = 2_200_000
        state = {rs.DELEGATED: [{"tokens": 1_100_000, "agent": agent, "unit": "BG0001",
                                 "provenance": rs.READ_FROM_TRANSCRIPT, "priced": 1,
                                 "components": dict(self.PARTS),
                                 rs.BY_MODEL: {self.MODEL: dict(self.PARTS)},
                                 **({"harness": tag} if tag else {})}
                                for agent, tag in lanes]}
        table = dataclasses.replace(prices.load(), copilot_billing=prices.REQUEST_BILLING)
        usd = {"table": table, "error": None, "today": None, "premium_rule": True,
               "billing": prices.REQUEST_BILLING, "harness_billing_rule": True,
               "mixed_dollars_rule": True, "lane_dollars_rule": True,
               "harness": sr._run_harness(state, run)}  # noqa: SLF001
        sec = sr._estimates_section(state, "state.json", [], run, None, usd=usd)  # noqa: SLF001
        row = next(r for r in sec["rows"] if r["est_measure"]["value"] == "Dollar cost")
        return (float(str(row["est_actual"]["value"]).lstrip("$").replace(",", "")),
                row["est_basis"]["value"])

    def test_delegated_copilot_lane_uses_request_basis(self) -> None:
        """AC2. The Claude and Codex sessions are priced and the Copilot lane is named unpriced,
        whether its harness is read from its agent name or from its tag; an untagged delegated
        total is still priced by the table as it stands, and a Codex lane's split is summed into
        the Codex session's part, never put in its place."""
        for lanes in ([("lane-run-copilot", "")], [("b7", "copilot")]):
            got, basis = self._dollar(lanes)
            self.assertAlmostEqual(2 * self.PART_USD, got, delta=0.0001, msg=basis)
            self.assertIn(f"not priced, and never counted as $0: {self.MODEL} (33.3%", basis)
        got, basis = self._dollar([("b7", "")])
        self.assertAlmostEqual(3 * self.PART_USD, got, delta=0.0001, msg=basis)
        got, basis = self._dollar([("lane-run-copilot", ""), ("b8", "")])
        self.assertAlmostEqual(3 * self.PART_USD, got, delta=0.0001, msg=basis)
        self.assertIn("(25.0%", basis)
        got, basis = self._dollar([("lane-run-codex", "")])
        self.assertAlmostEqual(3 * self.PART_USD, got, delta=0.0001, msg=basis)


if __name__ == "__main__":
    unittest.main()
