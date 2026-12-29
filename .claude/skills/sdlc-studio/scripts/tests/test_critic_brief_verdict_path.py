"""US1011: a review brief names the file the reviewer writes its verdict block to.

After the unchanged return contract, `critic.py brief` prints an absolute path under the main
checkout's `sdlc-studio/reviews/verdicts/<UNIT>/`, unique per briefing, and the `UNIT:` and
`BRIEF:` lines the file opens with; the footer's record command reads that path with
`--from-verdict`. The path and its header lines stay out of the fingerprint, so two briefs of the
same scope share one, and a rejoinder names a fresh file rather than the earlier one.

Every case drives `critic.py` through its entry point in a throwaway project, from a working
directory that is not the project root.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/critic.py
from __future__ import annotations

import contextlib
import io
import json
import re
import shlex
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402
import loader  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brief_text  # noqa: E402 - output without its fence lines
SCRIPTS = Path(__file__).resolve().parent.parent
CRITIC = SCRIPTS / "critic.py"
critic = loader.load_script("critic")
run_state = critic.run_state


def _seats_dropped(argv: list[str]) -> list[str]:
    """The footer's record argv without the `--reviewer` and `--author` seats it names, so a
    case records under its own ids; a footer missing either flag fails here."""
    for flag in ("--reviewer", "--author"):
        at = argv.index(flag)
        del argv[at:at + 2]
    return argv

UNIT = "US0001"


def _write(root: Path, rel: str, body: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")


def _project(root: Path) -> None:
    """One story with a QA seat card, in a throwaway project."""
    _write(root, "src/widget.py", "def w():\n    return 1\n")
    _write(root, "sdlc-studio/personas/seats/qa.md", "<!-- role: qa -->\n# Sam - QA amigo\n\ncharter\n\n## Lens\n\nx\n\n## Pushes Back When\n\nx\n\n## Shadow\n\nx\n")
    _write(root, f"sdlc-studio/stories/{UNIT}-widget.md",
           f"# {UNIT}: widget\n\n> **Status:** Review\n> **Points:** 2\n> **Epic:** EP0001\n"
           "> **Affects:** src/widget.py\n\n## Acceptance Criteria\n\n### AC1: works\n"
           "- **Verify:** shell true\n")


def _critic(cwd: Path, *args: str, run=brief_text.run) -> subprocess.CompletedProcess:
    return run([sys.executable, "-B", str(CRITIC), *args], cwd=cwd, capture_output=True,
               text=True, timeout=300, env=gitutil.git_env(), check=False)


def _brief(cwd: Path, root: Path, *extra: str) -> subprocess.CompletedProcess:
    # as printed: a brief is read and recorded byte for byte
    r = _critic(cwd, "brief", "--unit", UNIT, "--seat", "qa", *extra, "--root", str(root),
                run=subprocess.run)
    assert r.returncode == 0, r.stderr
    return r


def _named(stdout: str) -> tuple[Path, str]:
    """The verdict path the brief names after its return contract, and the stem its BRIEF line
    gives. The two header lines must be the last two lines of the brief, in order."""
    tail = stdout[stdout.rindex(critic._RETURN_CONTRACT) + len(critic._RETURN_CONTRACT):]
    lines = [ln.strip() for ln in tail.splitlines() if ln.strip()]
    paths = [ln for ln in lines if ln.endswith(".txt") and "/verdicts/" in ln]
    assert len(paths) == 1, f"{len(paths)} verdict paths after the contract:\n{tail}"
    assert lines[-2:] == [f"UNIT: {UNIT}", f"BRIEF: {Path(paths[0]).stem}"], tail
    return Path(paths[0]), lines[-1].split(": ", 1)[1]


def _footer(stderr: str) -> list[str]:
    """The record command the footer prints, as argv after `critic.py`, without its seats."""
    m = re.search(r"record the verdict with:\s+critic\.py (record .*)$", stderr, re.M)
    assert m, f"no record command in the footer:\n{stderr}"
    return _seats_dropped(shlex.split(m.group(1)))


def _fingerprint(stderr: str) -> str:
    m = re.search(r"^brief fingerprint: (\S+)$", stderr, re.M)
    assert m, stderr
    return m.group(1)


def _record(cwd: Path, root: Path, argv: list[str]) -> subprocess.CompletedProcess:
    r = _critic(cwd, *argv, "--reviewer", "qa-seat", "--author", "builder", "--root", str(root))
    assert r.returncode == 0, r.stderr
    return r


def _open_run(root: Path, batch: list[str]) -> Path:
    """A hand-written open run over `batch`, with a plan snapshot; its state file."""
    state = root / "sdlc-studio" / ".local" / "run-state.json"
    state.parent.mkdir(parents=True, exist_ok=True)
    state.write_text(json.dumps({
        "run_id": "RUN-01ABCDEF", "outcome": "running", "started_at": "2026-12-24T00:00:00Z",
        "batch": batch, "plan_snapshot": {"units": {}, "rates": {}}}), encoding="utf-8")
    return state


def _verdict(root: Path, verdict: str, units: str, flag: str = "--unit", extra=()):
    issues = "[new] broken (src/widget.py:1)" if verdict == "REJECT" else "none"
    return _critic(root, "record", flag, units, "--verdict", verdict, "--issues", issues,
                   "--reviewer", "r (qa)", "--author", "b (engineering)", *extra, "--root", str(root))


class UnreadableRunTests(unittest.TestCase):

    def test_no_verb_prints_a_traceback_over_a_run_state_cut_short(self) -> None:
        """BG2204. MUTANT: the error is left to end the program."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _project(root)
            _write(root, "sdlc-studio/.local/run-state.json", '{"run":')
            at = ("--unit", UNIT, "--root", str(root))
            for verb in (("brief", "--seat", "qa"), ("brief", "--seat", "qa", "--unit", "US0002"),
                         ("record", "--verdict", "APPROVE", "--reviewer", "q (qa)", "--author", "b")):
                r = _critic(root, *verb, *at)
                self.assertNotEqual(0, r.returncode, r.stdout)
                self.assertNotIn("Traceback", r.stderr, verb)
            r = _critic(root, "brief", "--seat", "qa", *at)
            self.assertEqual((2, "", 1), (r.returncode, r.stdout, len(r.stderr.splitlines())), r.stderr)
            self.assertIn("run-state.json is not valid JSON", r.stderr)

    def test_no_verb_prints_a_traceback_over_a_run_state_of_the_wrong_shape(self) -> None:
        """BG2209. MUTANTS: bytes that are not text, or a field no reader can use, end the program;
        `approach spend` answers with another exit than the other verbs; a fault that is not the run
        state's is called one. Control: an odd field every reader passes over refuses nothing."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _project(root)
            state = root / "sdlc-studio" / ".local" / "run-state.json"
            state.parent.mkdir(parents=True, exist_ok=True)
            at = ("--unit", UNIT, "--root", str(root))
            brief = ("brief", "--seat", "qa")
            both = (brief, ("approach", "spend", "--seat", "qa", "--agent", "a"))
            for held, why, verbs in (
                    (b'{"goal": "\xff"}', "is not UTF-8 text", both),
                    (b'{"run":', "is not valid JSON", both),
                    (b'{"batch": 5, "outcome": "running"}', "holds a `batch` of the", (brief,)),
                    (b'{"batch": [5], "outcome": "running", "run_id": "RUN-1"}',
                     "holds a `batch` of the", (brief,)),
                    (b'{"batch_changes": 5, "run_id": "RUN-1"}', "holds a `batch_changes` of the",
                     (brief,))):
                state.write_bytes(held)
                for verb in verbs:
                    with self.subTest(held=held, verb=verb):
                        r = _critic(root, *verb, *at)
                        self.assertEqual((2, ""), (r.returncode, r.stdout), r.stderr)
                        self.assertEqual(1, len(r.stderr.splitlines()), r.stderr)
                        self.assertIn(f"the run state at {state} {why}", r.stderr)
                        self.assertIn("Repair it, or delete it", r.stderr)
                self.assertEqual(held, state.read_bytes())
            for names, wrong in (
                    (("run_id", "started_at", "ended_at", "outcome", "sprint_goal", "goal",
                      "base_ref", "report"), 5),
                    (("batch", "batch_changes", "delegated_tokens", "lanes_in_flight", "reopened",
                      "review_ceiling_overrides", "review_rounds", "rulings",
                      "session_token_stamps"), "x"),
                    (("appetite", "lane_seats", "plan_snapshot", "review_base",
                      "review_base_out_of_batch", "review_rows",
                      "session_token_baseline", "solution_review_rows", "sprint_goal_review",
                      "sprint_goal_verdict", "unit_actuals"), [])):
                for name in names:
                    state.write_text(json.dumps({name: wrong}), encoding="utf-8")
                    self.assertIn(f"holds a `{name}` of the wrong type",
                                  str(run_state.misshapen(root)))
                    state.write_text(json.dumps({name: None}), encoding="utf-8")
                    self.assertIsNone(run_state.misshapen(root), name)
            state.write_bytes(b'{"goal": "\xff"}')
            for script, rc, *args in (
                    ("sprint.py", 2, "reopen", "--reason", "late", "--root", str(root)),
                    ("retro.py", 1, "--root", str(root), "accuracy", "--id", "RETRO0001",
                     "--delegated-tokens", "5")):
                r = brief_text.run([sys.executable, "-B", str(SCRIPTS / script), *args],
                                   capture_output=True, text=True, timeout=120,
                                   env=gitutil.git_env(), check=False)
                self.assertEqual((rc, 1), (r.returncode, len(r.stderr.splitlines())), r.stderr)
                self.assertIn("is not UTF-8 text", r.stderr)
            for held, why in ((b'{"run":', "is not valid JSON"),
                              (b'{"goal": "\xff"}', "is not UTF-8 text"),
                              (b'{"batch": 5, "outcome": "running", "run_id": "RUN-1"}',
                               "holds a `batch` of the")):
                state.write_bytes(held)
                r = brief_text.run(
                    [sys.executable, "-B", str(SCRIPTS / "sprint.py"), "handoff", "--root",
                     str(root)], capture_output=True, text=True, timeout=120,
                    env=gitutil.git_env(), check=False)
                self.assertEqual((2, 1), (r.returncode, len(r.stderr.splitlines())), r.stderr)
                self.assertIn(f"the run state at {state} {why}", r.stderr)
                self.assertEqual(held, state.read_bytes())
            state.write_bytes(b'{"goal": "\xff"}')
            sprint, landing = loader.load_script("sprint"), root / "landing"
            _write(landing, "commit.log", "[main 0123abc] fix\n 1 file changed\n")
            with mock.patch.object(sprint, "_latest_landing", return_value=landing), \
                    mock.patch.object(sprint, "_COMMIT_MADE_RE", re.compile("main")):
                self.assertIsNone(sprint._landed_delivery(root, UNIT))
            state.write_bytes(b'{"batch": null, "plan": {}, "rulings": ["x"], "run_id": 5}')
            self.assertEqual(0, _critic(root, *brief, *at).returncode)
            state.write_bytes(b"{}")
            with mock.patch.object(critic, "cmd_show", side_effect=TypeError("another fault")), \
                    self.assertRaisesRegex(TypeError, "another fault"):
                critic.main(["show", "--root", str(root)])


    def test_a_verdict_is_recorded_or_the_run_file_is_left_as_it_was(self) -> None:
        """BG2209. `record` over each field given each other type, for a unit the run holds and one
        it does not. MUTANTS: the review base is noted before the rounds are read; the base noted
        out of the batch is left out of the types a run is written in."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _project(root)
            state = root / "sdlc-studio" / ".local" / "run-state.json"
            state.parent.mkdir(parents=True, exist_ok=True)
            ledger = critic.verdicts_path(root)
            whole = {"run_id": "RUN-01ABCDEF", "outcome": "running",
                     "started_at": "2026-12-24T00:00:00Z"}
            refused = set()
            for batch in ([UNIT], ["US0002"]):
                for name in sorted({*whole, *run_state._WRITTEN_AS}):
                    for odd in (5, "x", ["x"], {"x": 1}, True):
                        held = json.dumps({**whole, "batch": batch, name: odd})
                        state.write_text(held, encoding="utf-8")
                        ledger.unlink(missing_ok=True)
                        err = io.StringIO()
                        with self.subTest(batch=batch, name=name, odd=odd), \
                                contextlib.redirect_stderr(err), \
                                contextlib.redirect_stdout(io.StringIO()):
                            rc = critic.main(["record", "--unit", UNIT, "--verdict", "APPROVE",
                                              "--reviewer", "r", "--author", "a", "--root",
                                              str(root)])
                            if rc:
                                refused.add(name)
                                self.assertEqual(2, rc)
                                self.assertRegex(err.getvalue(), re.escape(
                                    f"the run state at {state} holds a `{name}")
                                    + r"(\.[^`]+)?` of the wrong type")
                                self.assertEqual(held, state.read_text(encoding="utf-8"))
                                self.assertFalse(ledger.exists())
            self.assertLessEqual({"batch", "batch_changes", "review_base_out_of_batch"}, refused)


    def test_a_record_past_the_cap_writes_nothing_over_a_field_it_cannot_use(self) -> None:
        """BG2247. Each field `record` uses, in another type, before an APPROVE that would return a
        carried unit to the run and before a verdict on a unit the run holds. MUTANTS: the
        snapshot, its units or its rates checked after the row, or not at all; the fields of a
        held unit not checked. Control: the same verdict over the repaired file is recorded."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _project(root)
            state = _open_run(root, [UNIT])
            ledger = critic.verdicts_path(root)

            def refuses(name: str, held: dict, odd, verdict: str) -> None:
                wrong = json.loads(json.dumps(held))
                at, keys = wrong, name.split(".")
                for key in keys[:-1]:
                    at = at[key]
                at[keys[-1]] = odd
                state.write_text(json.dumps(wrong), encoding="utf-8")
                before = (state.read_bytes(), ledger.read_bytes() if ledger.exists() else None)
                with self.subTest(name=name, verdict=verdict):
                    r = _verdict(root, verdict, UNIT)
                    self.assertEqual((2, "", 1), (r.returncode, r.stdout,
                                                  len(r.stderr.splitlines())), r.stderr)
                    self.assertIn(f"the run state at {state} holds a `{name}` of the wrong type",
                                  r.stderr)
                    self.assertIn("Repair it", r.stderr)
                    self.assertEqual(before, (state.read_bytes(),
                                              ledger.read_bytes() if ledger.exists() else None))
                    r = _verdict(root, verdict, UNIT, extra=("--dry-run",))
                    self.assertEqual(2, r.returncode, r.stdout)
                state.write_text(json.dumps(held), encoding="utf-8")

            held = json.loads(state.read_text(encoding="utf-8"))
            for name, odd in (("batch", 5), ("batch_changes", 5), ("outcome", 5), ("run_id", 5),
                              ("started_at", 5), ("review_base", []), ("unit_actuals", [])):
                refuses(name, held, odd, "REJECT")
            for _ in range(2):
                r = _verdict(root, "REJECT", UNIT)
                self.assertEqual(0, r.returncode, r.stderr)
            carried = json.loads(state.read_text(encoding="utf-8"))
            self.assertEqual([], carried["batch"], "the unit was not carried at the cap")
            # a refusal at the cap, of the carried unit the run no longer holds, writes nothing
            before = (state.read_bytes(), ledger.read_bytes())
            r = _verdict(root, "REJECT", UNIT)
            self.assertEqual(2, r.returncode, r.stdout)
            self.assertEqual(before, (state.read_bytes(), ledger.read_bytes()))
            for name, odd in (("plan_snapshot", 5), ("plan_snapshot.units", 5),
                              ("plan_snapshot.rates", "x"), ("review_base_out_of_batch", 5),
                              ("batch_changes", "x"), ("batch", 5)):
                refuses(name, carried, odd, "APPROVE")
            r = _verdict(root, "APPROVE", UNIT)
            self.assertEqual(0, r.returncode, r.stderr)
            self.assertEqual([UNIT], json.loads(state.read_text(encoding="utf-8"))["batch"])

    def test_a_part_written_batch_says_which_unit_was_recorded(self) -> None:
        """BG2247. Two units, only the second needing the odd field. MUTANT: the refusal ends the
        command, so no line says the first was recorded and the exit reads as nothing written."""
        for name, batch, units in (("review_base_out_of_batch", [UNIT], (UNIT, "US0002")),
                                   ("review_base", [UNIT], ("US0002", UNIT)),
                                   ("unit_actuals", [UNIT], ("US0002", UNIT))):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as d:
                root = Path(d)
                _project(root)
                story = root / f"sdlc-studio/stories/{UNIT}-widget.md"
                _write(root, "sdlc-studio/stories/US0002-other.md",
                       story.read_text(encoding="utf-8").replace(UNIT, "US0002"))
                state = _open_run(root, batch)
                held = json.loads(state.read_text(encoding="utf-8"))
                state.write_text(json.dumps({**held, name: 5}), encoding="utf-8")
                r = _verdict(root, "APPROVE", ",".join(units), flag="--units")
                self.assertEqual(1, r.returncode, r.stdout + r.stderr)
                self.assertIn(f"record: 1 unit(s) written ({units[0]}); 1 REFUSED ({units[1]})",
                              r.stdout)
                self.assertIn(f"record refused for {units[1]}: the run state at {state} holds a "
                              f"`{name}` of the wrong type", r.stderr)
                self.assertEqual([units[0]],
                                 [row["unit"] for row in critic.read_verdicts(root)])


def _paths(value, at=()):
    """The path to every value nested in `value`."""
    items = value.items() if isinstance(value, dict) else (
        enumerate(value) if isinstance(value, list) else ())
    for key, held in items:
        yield (*at, key)
        yield from _paths(held, (*at, key))


def _files(root: Path) -> dict:
    return {p: p.read_bytes() for p in root.rglob("*")
            if p.is_file() and p.suffix != ".lock" and ".git" not in p.parts}


def _put_back(root: Path, held: dict) -> None:
    for p in _files(root).keys() - held.keys():
        p.unlink()
    for p, body in held.items():
        if not p.exists() or p.read_bytes() != body:
            p.write_bytes(body)


def _record_here(root: Path, verdict: str, *extra: str) -> tuple:
    """`record` in this process: (exit, stderr); a traceback is an exception here."""
    argv = ["record", "--unit", UNIT, "--verdict", verdict, "--reviewer", "r (qa)",
            "--author", "b (engineering)", "--issues",
            "[new] broken (src/widget.py:1)" if verdict == "REJECT" else "none",
            *extra, "--root", str(root)]
    err = io.StringIO()
    with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
        return critic.main(argv), err.getvalue()


class NestedRunFieldTests(unittest.TestCase):
    """BG2247. Every value nested in the run state, in each other type, on each route of
    `record`: refused with nothing changed, or recorded as over the undamaged file."""

    def test_every_nested_value_of_another_type_is_refused_whole_or_passed_over(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _project(root)
            state = _open_run(root, [UNIT])
            held = json.loads(state.read_text(encoding="utf-8"))
            held["plan_snapshot"] = {
                "units": {"US0009": {"planned_points": 2}},
                "rates": {"tokens_per_point": {"value": 1000}, "usd_per_million": {"value": 4.0}}}
            held["batch_changes"] = [{"action": "add", "id": "US0009", "reason": "why"}]
            held["unit_actuals"] = {UNIT: {"started_at": "2026-12-24T00:00:00Z"}}
            held["review_base"] = {"US0009": 0}
            held["review_base_out_of_batch"] = {"US0009": 0}
            state.write_text(json.dumps(held), encoding="utf-8")
            ledger = critic.verdicts_path(root)
            routes = {"first": _files(root)}
            _record_here(root, "REJECT")
            routes["after a REJECT"] = _files(root)
            _record_here(root, "REJECT")
            routes["carried"] = _files(root)
            self.assertEqual([], json.loads(state.read_text(encoding="utf-8"))["batch"])
            _put_back(root, routes["first"])
            state.write_text(json.dumps({**held, "batch": []}), encoding="utf-8")
            routes["dropped"] = _files(root)
            for route, verdict in (("first", "APPROVE"), ("first", "REJECT"),
                                   ("after a REJECT", "REJECT"), ("after a REJECT", "APPROVE"),
                                   ("carried", "APPROVE"), ("dropped", "REJECT")):
                self._sweep(root, state, ledger, routes[route], verdict, route)

    def _sweep(self, root, state, ledger, stage, verdict, route) -> None:
        _put_back(root, stage)
        base = json.loads(state.read_text(encoding="utf-8"))
        rc, err = _record_here(root, verdict)
        self.assertEqual(0, rc, f"control {route} {verdict}: {err}")
        control = (ledger.read_bytes(), json.loads(state.read_text(encoding="utf-8"))["batch"])
        for path in _paths(base):
            for odd in (5, "x", ["x"], {"x": 1}, True):
                _put_back(root, stage)
                wrong = json.loads(json.dumps(base))
                at = wrong
                for key in path[:-1]:
                    at = at[key]
                was = at[path[-1]]
                if type(odd) is type(was) or (isinstance(was, float) and type(odd) is int):
                    continue
                at[path[-1]] = odd
                state.write_text(json.dumps(wrong), encoding="utf-8")
                before = _files(root)
                with self.subTest(route=route, verdict=verdict, path=path, odd=odd):
                    rc, err = _record_here(root, verdict)
                    if rc:
                        self.assertEqual(2, rc, err)
                        self.assertIn("holds a `", err)
                        self.assertEqual(before, _files(root))
                        self.assertEqual(2, _record_here(root, verdict, "--dry-run")[0])
                    else:
                        self.assertEqual(control, (ledger.read_bytes(), json.loads(
                            state.read_text(encoding="utf-8"))["batch"]))

    def test_the_values_a_record_decides_on_are_refused_by_name(self) -> None:
        """The two the round's reviewer drove, a null entry and a start time. Control: the
        repaired file."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _project(root)
            state = _open_run(root, [UNIT])
            self.assertEqual(0, _record_here(root, "REJECT")[0])
            one = _files(root)
            held = json.loads(state.read_text(encoding="utf-8"))
            self.assertEqual(0, _record_here(root, "REJECT")[0])
            carried = json.loads(state.read_text(encoding="utf-8"))
            past = _files(root)
            for stage, good, verdict, field, key, odd, named in (
                    (one, held, "REJECT", "review_base", UNIT, "x", f"review_base.{UNIT}"),
                    (one, held, "REJECT", "review_base", UNIT, None, f"review_base.{UNIT}"),
                    (one, held, "REJECT", "unit_actuals", UNIT, {"started_at": 5},
                     f"unit_actuals.{UNIT}.started_at"),
                    (past, carried, "APPROVE", "plan_snapshot", "rates",
                     {"tokens_per_point": 5}, "plan_snapshot.rates.tokens_per_point"),
                    (past, carried, "APPROVE", "plan_snapshot", "rates",
                     {"tokens_per_point": {"value": "x"}},
                     "plan_snapshot.rates.tokens_per_point.value"),
                    *((past, carried, "APPROVE", "plan_snapshot", "rates",
                       {"tokens_per_point": {"value": rate}},
                       "plan_snapshot.rates.tokens_per_point.value")
                      for rate in (float("inf"), float("-inf"), float("nan"))),
                    # a unit the run holds, dropped and added again, is rounded by this entry
                    (one, held, "REJECT", "review_base_out_of_batch", UNIT, "x",
                     f"review_base_out_of_batch.{UNIT}"),
                    # and a unit it does not hold by this one
                    (one, {**held, "batch": []}, "REJECT", "review_base", UNIT, "x",
                     f"review_base.{UNIT}")):
                with self.subTest(named=named, odd=odd):
                    _put_back(root, stage)
                    state.write_text(json.dumps(
                        {**good, field: {**good.get(field, {}), key: odd}}), encoding="utf-8")
                    before = _files(root)
                    for extra in ((), ("--dry-run",)):
                        rc, err = _record_here(root, verdict, *extra)
                        self.assertEqual(2, rc, err)
                        self.assertIn(f"holds a `{named}` of the wrong type", err)
                    self.assertEqual(before, _files(root))
                    state.write_text(json.dumps(good), encoding="utf-8")
                    self.assertEqual(0, _record_here(root, verdict)[0])


class BriefVerdictPathTests(unittest.TestCase):

    def test_the_brief_names_an_absolute_verdict_path_and_records_from_it(self) -> None:
        """AC1. Mutants: the path printed relative to the working directory; the return contract
        parameterised with the path, which breaks the neutrality check's exact strip; the footer
        still printing `--verdict <APPROVE|REJECT>`."""
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as elsewhere:
            root = Path(d)
            _project(root)
            r = _brief(Path(elsewhere), root)
            self.assertIn(critic._RETURN_CONTRACT, r.stdout, "the return contract changed")
            self.assertEqual([], critic.neutrality_violations(r.stdout))
            path, stem = _named(r.stdout)
            self.assertTrue(path.is_absolute(), f"{path} is not absolute")
            self.assertEqual(root.resolve() / "sdlc-studio" / "reviews" / "verdicts" / UNIT,
                             path.parent)
            self.assertTrue(path.parent.is_dir(), "the unit's verdict directory was not made")
            self.assertFalse(path.exists(), "the brief wrote the reviewer's file itself")
            fp = _fingerprint(r.stderr)
            self.assertTrue(stem.startswith(f"{fp}-"), stem)
            argv = _footer(r.stderr)
            self.assertNotIn("--verdict", argv)
            self.assertEqual(str(path), argv[argv.index("--from-verdict") + 1])
            self.assertEqual(fp, argv[argv.index("--brief") + 1])
            # the reviewer's file, as the brief told it to write it
            path.write_text(f"UNIT: {UNIT}\nBRIEF: {stem}\nVERDICT: APPROVE\nISSUES: none\n"
                            "BLOCKING: none\n", encoding="utf-8")
            _record(Path(elsewhere), root, argv)
            row = critic.read_verdicts(root)[-1]
            self.assertEqual((UNIT, "APPROVE", fp), (row["unit"], row["verdict"], row["brief"]))
            noted = critic._noted_row(root, UNIT, fp)
            self.assertEqual(str(path), noted.get("verdict_file"),
                             "the brief note does not record the issued path")

    def test_a_brief_gives_one_place_for_the_verdict_block(self) -> None:
        """BG2194, for one unit, for several and for a re-review. MUTANTS: the contract opens by
        asking for the block back; it does not say the verdict file comes first; the file section
        no longer says not to return the block."""
        with tempfile.TemporaryDirectory() as d:
            self._one_place(Path(d))

    def _one_place(self, root: Path) -> None:
        _project(root)
        _write(root, "sdlc-studio/stories/US0002-other.md", (
            root / f"sdlc-studio/stories/{UNIT}-widget.md").read_text(encoding="utf-8").replace(
                UNIT, "US0002"))
        prior = root / "prior.txt"
        prior.write_text("VERDICT: REJECT\nISSUES: [new] a fault (a.py:1)\nBLOCKING: [new] a fault\n",
                         encoding="utf-8")
        for extra in ((), ("--unit", "US0002"), ("--rejoinder", str(prior))):
            with self.subTest(extra=extra):
                proc = _brief(root, root, *extra)
                self.assertIn("It goes in the verdict file\nwhere this brief names one below, and is "
                              "returned only where it names none:\nVERDICT: ", proc.stdout)
                self.assertRegex(proc.stdout, r"do not return (?:the block|them)\.")
                self.assertNotRegex(proc.stdout, r"(?i)(?:^|then )return (?:exactly|the same)")

    def test_two_briefs_share_a_fingerprint_and_not_a_path(self) -> None:
        """AC2. Mutant: the path or its header lines left inside the fingerprinted text, so each
        brief's fingerprint differs and a record warns about a scope that has not changed."""
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as elsewhere:
            root, cwd = Path(d), Path(elsewhere)
            _project(root)
            first, second = _brief(cwd, root), _brief(cwd, root)
            self.assertNotEqual(_named(first.stdout)[0], _named(second.stdout)[0])
            fp = _fingerprint(first.stderr)
            self.assertEqual(fp, _fingerprint(second.stderr))
            for n, r in enumerate((first, second)):
                saved = cwd / f"brief-{n}.txt"
                saved.write_text(r.stdout, encoding="utf-8")
                rec = _record(cwd, root, ["record", "--unit", UNIT, "--verdict", "APPROVE",
                                          "--brief-file", str(saved), "--tier",
                                          critic.tier_for(root, UNIT)])
                self.assertEqual(fp, critic.read_verdicts(root)[-1]["brief"], rec.stderr)
                self.assertNotIn("changed since", rec.stderr)

    def test_a_saved_repair_brief_is_recorded_and_read_against_the_printed_fingerprint(self) -> None:
        """A repair's saved brief opens with the reviewer line the landing wrote. Recording with
        `--brief-file` on it, and the resume brief's reading of it, both use the fingerprint the
        brief printed. Mutant: `--brief-file` hashing the file whole (the row carries a value no
        brief printed and the lane reads as rejected). Control: the plain saved brief."""
        from lib import resume_brief  # noqa: PLC0415 - only this case reads a lane's state
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as elsewhere:
            root, cwd = Path(d), Path(elsewhere)
            _project(root)
            printed = _brief(cwd, root)
            fp = _fingerprint(printed.stderr)
            for name, text in (("plain", printed.stdout),
                               ("repair", f"{critic.REVIEWER_LINE}qa-seat - resume them\n\n"
                                          + printed.stdout)):
                with self.subTest(name):
                    saved = cwd / f"{name}.txt"
                    saved.write_text(text, encoding="utf-8")
                    _record(cwd, root, ["record", "--unit", UNIT, "--verdict", "REJECT",
                                        "--issues", "[new] a finding (src/widget.py:2)",
                                        "--brief-file", str(saved), "--tier",
                                        critic.tier_for(root, UNIT)])
                    self.assertEqual(fp, critic.read_verdicts(root)[-1]["brief"])
                    self.assertIs(False, resume_brief._approved(root, UNIT, saved))
            self.assertEqual(fp, critic.saved_brief_fingerprint(printed.stdout))

    def test_a_rejoinder_never_names_an_earlier_rounds_file(self) -> None:
        """AC3. Mutant: a path derived from the unit and seat alone, so the second reviewer
        overwrites the first one's file in place."""
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as elsewhere:
            root, cwd = Path(d), Path(elsewhere)
            _project(root)
            first = _brief(cwd, root)
            path, stem = _named(first.stdout)
            path.write_text(f"UNIT: {UNIT}\nBRIEF: {stem}\nVERDICT: REJECT\n"
                            "ISSUES: [new] w returns 1 (src/widget.py:2)\n"
                            "BLOCKING: w returns 1\n", encoding="utf-8")
            _record(cwd, root, _footer(first.stderr))
            self.assertEqual("REJECT", critic.read_verdicts(root)[-1]["verdict"])
            again = _brief(cwd, root, "--rejoinder", str(path))
            self.assertIn("w returns 1", again.stdout, "control: the prior verdict is quoted")
            new_path, new_stem = _named(again.stdout)
            self.assertNotEqual(path, new_path)
            self.assertEqual(path.parent, new_path.parent)
            for stream in (again.stdout, again.stderr):
                self.assertNotIn(str(path), stream)
                self.assertNotIn(stem, stream)
            argv = _footer(again.stderr)
            self.assertEqual(str(new_path), argv[argv.index("--from-verdict") + 1])
            self.assertTrue(new_stem.startswith(f"{_fingerprint(again.stderr)}-"))

    def test_a_linked_worktree_brief_names_the_main_checkout(self) -> None:
        """A brief printed in a linked worktree names a file in the main checkout, where the
        recorder runs. Mutant: the path taken from `--root` unresolved."""
        with tempfile.TemporaryDirectory() as d:
            main, linked = Path(d) / "main", Path(d) / "linked"
            _project(main)
            gitutil.git(["init", "-q"], main)
            gitutil.git(["add", "-A"], main)
            gitutil.git(["commit", "-qm", "fixture"], main)
            gitutil.git(["worktree", "add", "-q", str(linked)], main)
            path, _ = _named(_brief(Path(d), linked).stdout)
            self.assertEqual(main.resolve() / "sdlc-studio" / "reviews" / "verdicts" / UNIT,
                             path.parent)


if __name__ == "__main__":
    unittest.main()
