"""docs/harnesses.md's run records are read for what a dated harness run must show.

The page records each fixture sprint run in a harness. A record is either a run, which names its
evidence, or `not run` with the reason, which invents no version, command or bug. A matrix cell
leaves Untested only on a run record that the cell names. Every check also runs on a broken copy
of the page, so a check that cannot fail is caught by the test that relies on it.
"""
# test-census-subject: docs/harnesses.md
from __future__ import annotations

import re
import unittest
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PAGE = REPO / "docs" / "harnesses.md"

RECORDS_HEADING = "## Run records"
MATRIX_HEADING = "## Capability matrix"
#: The six fields every record states, after its Status.
FIELDS = ("Date", "Harness version", "Model", "Commands", "Failures", "Bugs")
#: What a `not run` record may not invent: each reads `none`.
NONE_FIELDS = ("Harness version", "Commands", "Bugs")
COPILOT = "Copilot CLI on Grok 4.7"
CODEX = "Codex on a GPT model"
#: The cells each harness's row holds as Untested before any run is recorded.
UNTESTED_BEFORE = {"GitHub Copilot": ("Live reload",), "Codex": ("Live reload",)}
UNTESTED = r"(?i)untested\b[^;]*$"
#: A model of another vendor than the run's, which a single-model run may not name as its own.
OTHER_VENDOR = re.compile(r"(?i)\b(?:claude|opus|sonnet|haiku|gemini)\b")

_FIELD = re.compile(r"^- \*\*([^:*]+):\*\*\s*(.*)$")


def slug(title: str) -> str:
    return re.sub(r"[^a-z0-9 -]", "", title.lower()).replace(" ", "-")


def records(text: str) -> dict[str, dict[str, str]]:
    """Each record under the run records heading as {title: {field: value}}."""
    out: dict[str, dict[str, str]] = {}
    under, title, field = False, None, None
    for line in text.splitlines():
        if line.startswith("## "):
            under, title, field = line.strip() == RECORDS_HEADING, None, None
        elif under and line.startswith("### "):
            title, field = line[4:].strip(), None
            out[title] = {}
        elif under and title is not None:
            hit = _FIELD.match(line)
            if hit:
                field = hit.group(1)
                out[title][field] = hit.group(2).strip()
            elif field and line.startswith("  ") and line.strip():
                out[title][field] += " " + line.strip()
    return out


def record_problems(record: dict[str, str]) -> list[str]:
    """What keeps a record from being an honest run or an honest not-run."""
    problems = []
    status = record.get("Status", "")
    if status not in ("run", "not run"):
        problems.append(f"Status {status!r} is neither `run` nor `not run`")
    for name in FIELDS:
        if not record.get(name):
            problems.append(f"no {name}")
    stamp = record.get("Date", "")
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", stamp):
            raise ValueError(stamp)
        date.fromisoformat(stamp)
    except ValueError:
        if "Date" in record and record["Date"]:
            problems.append(f"Date {stamp!r} is not a calendar date")
    if status == "not run":
        if not record.get("Reason"):
            problems.append("a not-run record gives no Reason")
        if "Evidence" in record:
            problems.append("a not-run record names Evidence")
        for name in NONE_FIELDS:
            if record.get(name) and not record[name].lower().startswith("none"):
                problems.append(f"a not-run record invents {name}: {record[name]!r}")
    elif status == "run":
        if "Reason" in record:
            problems.append("a run record gives a Reason for not running")
        shown = re.findall(r"`([^`]+)`", record.get("Evidence", ""))
        if not shown:
            problems.append("a run record names no Evidence file")
        for path in shown:
            if not (REPO / path).is_file():
                problems.append(f"Evidence {path!r} is not a file in this repository")
        if not re.search(r"\d", record.get("Harness version", "")):
            problems.append("a run record's Harness version holds no version number")
        if not re.search(r"`[^`]+`", record.get("Commands", "")):
            problems.append("a run record names no command that worked")
    return problems


def rewrite(text: str, title: str, field: str, value: str | None) -> str:
    """A copy of `text` whose record `title` has `field` set to `value`, or dropped when None.
    A field the record lacks is added after its Status line."""
    lines, out, under, skipping = text.splitlines(), [], False, False
    for line in lines:
        if line.startswith("## "):
            under, skipping = False, False
        if line.startswith("### "):
            under, skipping = line[4:].strip() == title, False
        hit = _FIELD.match(line) if under else None
        if skipping and (hit or not line.startswith("  ")):
            skipping = False
        if hit and hit.group(1) == field:
            skipping = True
            if value is not None:
                out.append(f"- **{field}:** {value}")
            continue
        if skipping:
            continue
        out.append(line)
        if under and value is not None and hit and hit.group(1) == "Status" \
                and field not in ("Status",) and not any(
                    _FIELD.match(x) and _FIELD.match(x).group(1) == field for x in lines):
            out.append(f"- **{field}:** {value}")
    return "\n".join(out) + "\n"


def cell(text: str, harness: str, capability: str) -> str:
    lines = text.splitlines()
    at = lines.index(MATRIX_HEADING)
    rows = []
    for line in lines[at + 1:]:
        if line.startswith("## "):
            break
        if line.lstrip().startswith("|"):
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
    header = rows[0]
    row = next(r for r in rows[2:] if r[0] == harness)
    return row[header.index(capability)]


def with_cell(text: str, harness: str, capability: str, value: str) -> str:
    old = cell(text, harness, capability)
    lines = text.splitlines()
    at = lines.index(MATRIX_HEADING)
    for k in range(at, len(lines)):
        if lines[k].startswith(f"| {harness} |"):
            assert old in lines[k]
            lines[k] = lines[k].replace(f"| {old} |", f"| {value} |", 1)
            return "\n".join(lines) + "\n"
    raise AssertionError(harness)


def moved_problems(text: str, harness: str, title: str) -> list[str]:
    """Each cell of the harness's row that was Untested before and is not now, without a `run`
    record that the cell names by its heading."""
    record = records(text).get(title)
    if record is None:
        return [f"no record titled {title!r}"]
    problems = []
    for capability in UNTESTED_BEFORE[harness]:
        now = cell(text, harness, capability)
        if re.match(UNTESTED, now):
            continue
        if record.get("Status") != "run":
            problems.append(f"{harness} / {capability} left Untested on a {record.get('Status')!r}"
                            f" record")
        elif title not in now:
            problems.append(f"{harness} / {capability} left Untested without naming {title!r}")
    return problems


def a_run(text: str, title: str, **fields: str) -> str:
    """A copy of `text` whose record `title` claims a run, with the fields a run states."""
    copy = rewrite(text, title, "Status", "run")
    copy = rewrite(copy, title, "Reason", None)
    values = {"Harness version": "1.2.3", "Commands": "`sprint.py plan`", "Evidence":
              "`docs/harnesses.md`", **fields}
    for name, value in values.items():
        copy = rewrite(copy, title, name, value)
    return copy


class RunRecordTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.page = PAGE.read_text(encoding="utf-8")

    def test_each_record_has_its_six_fields_and_a_broken_copy_fails(self):
        found = records(self.page)
        self.assertEqual({COPILOT, CODEX} - set(found), set(), "a harness has no record")
        for title, record in found.items():
            with self.subTest(record=title):
                self.assertEqual(record_problems(record), [])
        for name in FIELDS:
            copy = rewrite(self.page, COPILOT, name, None)
            self.assertNotEqual(copy, self.page, f"the fixture did not drop {name}")
            with self.subTest(dropped=name):
                self.assertTrue(record_problems(records(copy)[COPILOT]), name)
        undated = rewrite(self.page, COPILOT, "Date", "yesterday")
        self.assertTrue(record_problems(records(undated)[COPILOT]), "a date that is not a date")
        impossible = rewrite(self.page, COPILOT, "Date", "2026-13-40")
        self.assertTrue(record_problems(records(impossible)[COPILOT]), "an impossible date")
        compact = rewrite(self.page, COPILOT, "Date", "20261221")
        self.assertTrue(record_problems(records(compact)[COPILOT]), "a date not in YYYY-MM-DD")
        unnamed = rewrite(self.page, CODEX, "Model", None)
        self.assertTrue(record_problems(records(unnamed)[CODEX]), "a model not named")
        status = rewrite(self.page, CODEX, "Status", "maybe")
        self.assertTrue(record_problems(records(status)[CODEX]), "a status that is neither")

    def test_an_unavailable_harness_is_not_run_with_a_reason_never_faked(self):
        found = records(self.page)
        for title in (COPILOT, CODEX):
            record = found[title]
            with self.subTest(record=title):
                self.assertEqual(record["Status"], "not run")
                self.assertRegex(record["Reason"], r"(?i)not installed|finds nothing")
                self.assertEqual(record_problems(record), [])
        faked = {
            "a not-run record with no reason": rewrite(self.page, COPILOT, "Reason", None),
            "an invented version": rewrite(self.page, COPILOT, "Harness version", "1.4.2"),
            "an invented command": rewrite(self.page, COPILOT, "Commands", "`sprint.py plan`"),
            "an invented bug": rewrite(self.page, COPILOT, "Bugs", "BG9999"),
            "evidence on a not-run record": rewrite(self.page, COPILOT, "Evidence",
                                                    "`docs/harnesses.md`"),
        }
        for case, copy in faked.items():
            with self.subTest(case=case):
                self.assertNotEqual(copy, self.page, case)
                self.assertTrue(record_problems(records(copy)[COPILOT]), case)
        claimed = {
            "a run claimed with no evidence":
                rewrite(a_run(self.page, COPILOT), COPILOT, "Evidence", None),
            "a run whose evidence is no file":
                a_run(self.page, COPILOT, Evidence="`docs/no-such-transcript.txt`"),
            "a run with no version number": a_run(self.page, COPILOT, **{"Harness version": "none"}),
            "a run with no command": a_run(self.page, COPILOT, Commands="none: nothing ran"),
        }
        for case, copy in claimed.items():
            with self.subTest(case=case):
                self.assertTrue(record_problems(records(copy)[COPILOT]), case)
        with self.subTest(case="a run with its evidence is accepted"):
            honest = records(a_run(self.page, COPILOT))[COPILOT]
            self.assertEqual(record_problems(honest), [])


class _HarnessRun:
    """What each harness's record must show; bound to a harness and a record title."""
    harness = ""
    title = ""

    @classmethod
    def setUpClass(cls):
        cls.page = PAGE.read_text(encoding="utf-8")

    def check_a_cell_moves_only_on_a_dated_run(self):
        self.assertEqual(moved_problems(self.page, self.harness, self.title), [])
        for capability in UNTESTED_BEFORE[self.harness]:
            self.assertRegex(cell(self.page, self.harness, capability), UNTESTED,
                             "a cell left Untested while the record is not a run")
        claim = f"Skills reload on edit ([install.sh][install])"
        moved = with_cell(self.page, self.harness, "Live reload", claim)
        self.assertNotEqual(moved, self.page)
        self.assertNotEqual(moved_problems(moved, self.harness, self.title), [],
                            "a cell moved on documentation alone")
        run = a_run(moved, self.title)
        self.assertNotEqual(moved_problems(run, self.harness, self.title), [],
                            "a moved cell that names no record")
        named = with_cell(run, self.harness, "Live reload", f"{claim}; see {self.title}")
        self.assertEqual(moved_problems(named, self.harness, self.title), [],
                         "a cell moved on a dated run that it names is refused")
        notrun = with_cell(self.page, self.harness, "Live reload", f"{claim}; see {self.title}")
        self.assertNotEqual(moved_problems(notrun, self.harness, self.title), [],
                            "a not-run record cannot move a cell, even one that names it")


class CopilotRunTests(_HarnessRun, unittest.TestCase):
    harness, title = "GitHub Copilot", COPILOT

    def test_a_cell_moves_only_on_a_dated_run(self):
        self.check_a_cell_moves_only_on_a_dated_run()

    def test_the_copilot_record_is_dated_or_not_run_with_a_reason(self):
        record = records(self.page)[self.title]
        self.assertEqual(record_problems(record), [])
        self.assertRegex(record["Date"], r"^\d{4}-\d{2}-\d{2}$")
        self.assertIn("grok-4.7", record["Model"])
        self.assertIn(record["Status"], ("run", "not run"))
        self.assertNotRegex(record["Model"], OTHER_VENDOR, "a vendor's model is named")
        for case, copy in {
            "no date": rewrite(self.page, self.title, "Date", None),
            "no reason": rewrite(self.page, self.title, "Reason", None),
            "a substituted model": rewrite(self.page, self.title, "Model", "claude-opus-5-5"),
        }.items():
            with self.subTest(case=case):
                changed = records(copy)[self.title]
                self.assertTrue(record_problems(changed) or
                                "grok-4.7" not in changed["Model"], case)


class CodexRunTests(_HarnessRun, unittest.TestCase):
    harness, title = "Codex", CODEX

    def test_a_cell_moves_only_on_a_dated_run(self):
        self.check_a_cell_moves_only_on_a_dated_run()

    def test_the_codex_record_is_dated_or_not_run_with_a_reason(self):
        record = records(self.page)[self.title]
        self.assertEqual(record_problems(record), [])
        self.assertRegex(record["Date"], r"^\d{4}-\d{2}-\d{2}$")
        for case, copy in {
            "no date": rewrite(self.page, self.title, "Date", None),
            "no reason": rewrite(self.page, self.title, "Reason", None),
            "an invented version": rewrite(self.page, self.title, "Harness version", "0.9"),
        }.items():
            with self.subTest(case=case):
                self.assertTrue(record_problems(records(copy)[self.title]), case)

    @staticmethod
    def lane_model_problems(record: dict[str, str]) -> list[str]:
        """A run names a GPT model for its builder and reviewer lanes and no other vendor's; a
        not-run record says no lane ran and names no model as used."""
        model = record.get("Model", "")
        if record.get("Status") == "not run":
            return [] if re.search(r"(?i)\bno lane ran\b", model) and not re.search(
                r"(?i)\bgpt-", model) else ["a not-run record names a model or no lane count"]
        problems = []
        if not re.search(r"(?i)\bgpt-[\w.-]+", model):
            problems.append("no GPT model id named")
        for lane in ("builder", "reviewer"):
            if lane not in model.lower():
                problems.append(f"the {lane} lane is not named")
        if OTHER_VENDOR.search(model):
            problems.append("a vendor's model is named beside the GPT one")
        return problems

    def test_the_record_names_the_model_each_lane_ran_on(self):
        self.assertEqual(self.lane_model_problems(records(self.page)[self.title]), [])
        good = "builder and reviewer both ran on gpt-5.1-codex"
        ok = records(a_run(self.page, self.title, Model=good))[self.title]
        self.assertEqual(self.lane_model_problems(ok), [], "an honest run record is refused")
        for case, model in {
            "no model": "builder and reviewer",
            "no reviewer lane": "builder ran on gpt-5.1-codex",
            "a fallback to another vendor": f"{good}, falling back to claude-opus-5-5",
        }.items():
            with self.subTest(case=case):
                record = records(a_run(self.page, self.title, Model=model))[self.title]
                self.assertNotEqual(self.lane_model_problems(record), [], case)
        claims = rewrite(self.page, self.title, "Model", "gpt-5.1-codex")
        self.assertNotEqual(self.lane_model_problems(records(claims)[self.title]), [],
                            "a not-run record that names a model as used")


if __name__ == "__main__":
    unittest.main()
