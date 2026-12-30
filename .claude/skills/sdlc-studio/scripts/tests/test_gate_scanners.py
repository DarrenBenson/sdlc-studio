"""The `security-scan` gate lane: a project's own scanners, named in `gate.scanners`, run by the
gate over its files. Each scanner here is a small Python script, and each project a throwaway
git repository."""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/scanners.py
# test-census-subject: .claude/skills/sdlc-studio/help/gate.md
# test-census-subject: .claude/skills/sdlc-studio/templates/config-defaults.yaml
from __future__ import annotations

import contextlib
import json
import os
import shlex
import signal
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402 - confined git for the fixture repos
import quiet  # noqa: E402 - console diagnostics capture

SCRIPTS = Path(__file__).resolve().parent.parent
SKILL = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))
import gate  # noqa: E402
from lib import scanners  # noqa: E402

#: `<mode> <record> [files]`: appends the files it was given to the record, and finds `PLANTED`.
FAKE = """\
import json, os, signal, subprocess, sys, time
mode, record, files = sys.argv[1], sys.argv[2], sys.argv[3:]
with open(record, "a", encoding="utf-8") as out:
    out.write(json.dumps(files) + "\\n")
if mode == "signal":
    os.kill(os.getpid(), signal.SIGKILL)
if mode in ("hang", "leave"):
    later = "import sys, time; time.sleep(30); open(sys.argv[1], 'w')"
    child = subprocess.Popen([sys.executable, "-c", later, record + ".woke"])
    with open(record + ".pid", "w") as out:
        out.write(str(child.pid))
    if mode == "hang":
        time.sleep(30)
    sys.exit(0)
if mode == "two":
    sys.exit(2)
found = 0
for name in files:
    with open(name, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            if "PLANTED" in line:
                print("found", line.strip(), "in", name)
                found = 1
sys.exit(found)
"""


class Project:
    """A throwaway repository with an `sdlc-studio/` folder, and the fake scanner beside it."""

    def __init__(self, case: unittest.TestCase, sub: str = "") -> None:
        tmp = tempfile.TemporaryDirectory()
        case.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.repo = self.tmp / "repo"
        self.root = self.repo / sub if sub else self.repo
        self.root.mkdir(parents=True)
        (self.tmp / "fake.py").write_text(FAKE, encoding="utf-8")
        (self.root / "sdlc-studio").mkdir()
        gitutil.git(["init", "-q"], self.repo)
        # the config is never among the files a scanner is given; nothing here ignores a log
        (self.repo / ".git" / "info").mkdir(exist_ok=True)
        (self.repo / ".git" / "info" / "exclude").write_text(".config.yaml\n", encoding="utf-8")

    def command(self, mode: str = "scan", record: str = "seen", files: bool = True) -> str:
        words = [sys.executable, str(self.tmp / "fake.py"), mode, str(self.tmp / record)]
        return " ".join(map(shlex.quote, words)) + (" {files}" if files else "")

    def config(self, scanners_value: object, timeout: object = None) -> None:
        gate_block = {"scanners": scanners_value}
        if timeout is not None:
            gate_block["scanner_timeout_seconds"] = timeout
        (self.root / "sdlc-studio" / ".config.yaml").write_text(
            json.dumps({"gate": gate_block}), encoding="utf-8")

    def write(self, name: str, text: str = "fine\n") -> None:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def git(self, *args: str) -> str:
        return gitutil.git(list(args), self.repo).stdout.decode()

    def stage(self) -> None:
        self.git("add", "-A")

    def commit(self) -> None:
        self.stage()
        self.git("commit", "-q", "-m", "c")

    def pushed(self) -> None:
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")

    def runs(self, record: str = "seen") -> list[list[str]]:
        path = self.tmp / record
        if not path.exists():
            return []
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]

    def seen(self, record: str = "seen") -> list[str]:
        """The files the scanner was given over every run since the last call."""
        names = sorted(n for run in self.runs(record) for n in run)
        (self.tmp / record).unlink(missing_ok=True)
        return names

    def gate(self, *args: str, only: bool = True) -> subprocess.CompletedProcess:
        argv = [sys.executable, str(SCRIPTS / "gate.py"), "--root", str(self.root), *args]
        if only:
            argv += ["--only", "security-scan"]
        return subprocess.run(argv, capture_output=True, text=True, timeout=120,
                              env=gitutil.git_env())

    def lane(self, *args: str, only: bool = True) -> dict:
        done = self.gate(*args, "--format", "json", only=only)
        report = json.loads(done.stdout)
        found = [c for c in report["checks"] if c["check"] == "security-scan"]
        assert len(found) == 1, done.stdout + done.stderr
        return found[0]

    def log(self, name: str) -> Path:
        return self.root / "sdlc-studio" / ".local" / "scanners" / f"{name}.log"


@contextlib.contextmanager
def only_the_scanners_real():
    """Every other lane of every mode answers at once, so a run's lane list is what is read."""
    def fake(*_args, **_kwargs):
        return {"count": 0, "blocking": True, "detail": "faked"}
    patches = [mock.patch.dict(table, {name: fake for name in table}) for table in (
        gate.DEFAULT_CHECKS, gate.ON_DEMAND_CHECKS, gate.WHOLE_WORKSPACE_LANES,
        gate.PUSHED_RANGE_LANES, gate.LESSONS_CLOSE_CHECKS)]
    patches += [mock.patch.object(gate, name, fake) for name in (
        "_verify_acs", "_review_legs", "_versions_strict", "_changelog_fragments",
        "_full_suite", "_release_rehearsal", "_module_alone")]
    with contextlib.ExitStack() as stack, mock.patch.dict(os.environ, gitutil.git_env(),
                                                          clear=True):
        for patch in patches:
            stack.enter_context(patch)
        yield


def gone(pid: int, wait: float = 5.0) -> bool:
    """Whether `pid` has ended (a zombie has) within `wait` seconds."""
    deadline = time.monotonic() + wait
    while time.monotonic() < deadline:
        try:
            state = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0]
        except FileNotFoundError:
            if Path("/proc/self").exists():
                return True
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                return True
        else:
            if state == "Z":
                return True
        time.sleep(0.05)
    return False


class ConfiguredScannerTests(unittest.TestCase):

    def test_a_scanner_reads_the_staged_files_and_its_exit_counts(self) -> None:
        """US1409 AC1. Mutants: deleted files handed over; `-z` dropped, so a non-ASCII name
        comes back quoted; a leading dash passed as an option; exit 1 read as a pass."""
        p = Project(self)
        p.write("gone.txt")
        p.write("kept.txt")
        p.commit()
        names = ["a b.txt", "it's.txt", "-lead.txt", "caf\u00e9.txt"]
        for name in names:
            p.write(name)
        (p.root / "gone.txt").unlink()
        p.config({"leaks": p.command(), "audit": p.command(record="bare", files=False)})
        p.stage()

        done = p.gate(only=False)
        self.assertIn("security-scan", done.stdout, done.stderr)
        self.assertEqual(p.runs("bare"), [[]])
        self.assertEqual(p.seen(), sorted(["a b.txt", "it's.txt", "./-lead.txt", "caf\u00e9.txt"]))
        lane = p.lane()
        self.assertEqual((lane["status"], lane["blocking"]), ("pass", True), lane["detail"])
        self.assertIn("leaks: exit 0 (4 file(s))", lane["detail"])
        self.assertIn("audit: exit 0 (ran as written)", lane["detail"])
        self.assertIn("4 staged file(s)", lane["detail"])

        p.write("a b.txt", "PLANTED\n")
        p.git("add", "a b.txt")
        self.assertEqual(p.gate().returncode, 1)
        self.assertIn("leaks: exit 1: findings, or it did not finish", p.lane()["detail"])

    def test_another_exit_status_is_named_and_fails(self) -> None:
        """Mutant: only exit 1 counted as a failure."""
        p = Project(self)
        p.write("a.txt")
        p.config({"odd": p.command("two")})
        p.stage()
        lane = p.lane()
        self.assertEqual(lane["status"], "fail")
        self.assertIn("odd: exit 2: findings, or it did not finish", lane["detail"])

    def test_a_scanner_that_does_not_run_is_never_a_pass(self) -> None:
        """US1409 AC2. Mutants: a missing scanner passes; a signal or a timeout read as clean;
        the first failure stops the others; the timeout leaves a child alive."""
        p = Project(self)
        p.write("a.txt")
        p.write("plain.sh", "not a program\n")
        (p.root / "plain.sh").chmod(0o755)
        p.config({"absent": "no-such-scanner-here {files}", "broken": "./plain.sh",
                  "killed": p.command("signal"), "slow": p.command("hang", "slow"),
                  "last": p.command(record="last")}, timeout=1)
        p.stage()
        lane = p.lane()
        self.assertFalse((p.tmp / "slow.woke").exists(), "the gate waited the scanner out")
        detail = lane["detail"]
        self.assertEqual((lane["status"], lane["count"]), ("fail", 4), detail)
        self.assertIn("absent: NOT RUN: no-such-scanner-here is not installed", detail)
        self.assertIn("broken: NOT RUN: it could not be started", detail)
        self.assertIn("or not executable (read nothing)", detail)
        self.assertIn("killed: DID NOT FINISH: ended by signal SIGKILL", detail)
        self.assertIn("slow: DID NOT FINISH: passed the 1 s timeout", detail)
        self.assertIn("last: exit 0", detail)
        self.assertTrue(p.seen("last"))
        self.assertTrue(gone(int((p.tmp / "slow.pid").read_text())), "the child lives on")

    def test_a_staged_file_that_is_no_longer_a_file_on_disk_is_not_scanned(self) -> None:
        """Mutants: a staged file turned into a link or folder dropped silently; `_regular`
        following links."""
        p = Project(self)
        p.write("ok.txt")
        p.commit()
        p.write("secret.txt", "PLANTED\n")
        p.stage()
        for swap in (lambda path: path.symlink_to("ok.txt"), Path.mkdir):
            (p.root / "secret.txt").unlink()
            swap(p.root / "secret.txt")
            p.config({"leaks": p.command()})
            lane = p.lane()
            self.assertEqual(lane["status"], "fail")
            self.assertIn("no longer a file on disk: secret.txt", lane["detail"])
            if (p.root / "secret.txt").is_symlink():
                (p.root / "secret.txt").unlink()
                (p.root / "secret.txt").write_text("")

    def test_a_file_staged_as_a_link_is_left_out(self) -> None:
        """Mutant: the index mode not read, so a staged link counts as unread."""
        p = Project(self)
        p.write("ok.txt")
        (p.root / "link").symlink_to("ok.txt")
        p.config({"leaks": p.command()})
        p.stage()
        self.assertEqual(p.lane()["status"], "pass")
        self.assertEqual(p.seen(), ["ok.txt"])

    def test_a_lane_that_raises_blocks(self) -> None:
        """Mutant: `security-scan` taken out of BLOCKING_ON_ERROR."""
        p = Project(self)
        with mock.patch.object(scanners, "lane", side_effect=RuntimeError("boom")), \
                quiet.diagnostics():
            report = gate.run_gate(str(p.root), only=["security-scan"])
        self.assertEqual([(c["status"], c["blocking"]) for c in report["checks"]],
                         [("error", True)])
        self.assertFalse(report["ok"])

    def test_a_link_for_the_log_folder_is_not_followed(self) -> None:
        """Mutant: the link check in `log_folder` dropped."""
        p = Project(self)
        p.write("key.txt", "PLANTED\n")
        p.config({"leaks": p.command()})
        p.stage()
        victim = p.tmp / "victim"
        victim.mkdir()
        (victim / "mine.log").write_text("untouched")
        p.log("leaks").parent.parent.mkdir(parents=True)
        p.log("leaks").parent.symlink_to(victim)
        lane = p.lane()
        self.assertIn("output not kept", lane["detail"])
        self.assertEqual(sorted(f.name for f in victim.iterdir()), ["mine.log"])

    def test_a_missing_scanner_alone_fails_the_gate(self) -> None:
        """Mutant: a missing scanner passes."""
        p = Project(self)
        p.write("a.txt")
        p.config({"absent": "no-such-scanner-here"})
        p.stage()
        self.assertEqual(p.gate().returncode, 1)

    def test_what_a_clean_scanner_leaves_running_neither_hangs_the_gate_nor_lives_on(self) -> None:
        """Mutants: output read through a pipe; the group ended only on a timeout."""
        p = Project(self)
        p.config({"leaver": p.command("leave", files=False)})
        self.assertEqual(p.lane()["status"], "pass")
        self.assertFalse((p.tmp / "seen.woke").exists(), "the gate waited the child out")
        self.assertTrue(gone(int((p.tmp / "seen.pid").read_text())))

    def test_a_timeout_ends_the_scanner_where_there_is_no_process_group_call(self) -> None:
        """Mutant: `os.killpg` assumed to exist, as it does not on Windows."""
        p = Project(self)
        p.config({"slow": p.command("hang", files=False)}, timeout=1)
        saved = os.killpg
        del os.killpg
        try:
            lane = scanners.lane(str(p.root))
        finally:
            os.killpg = saved
            with contextlib.suppress(OSError, ValueError):
                os.kill(int((p.tmp / "seen.pid").read_text()), signal.SIGKILL)
        self.assertIn("slow: DID NOT FINISH", lane["detail"])

    def test_a_setting_that_names_no_usable_command_fails_and_says_why(self) -> None:
        """US1409 AC2. Mutants: a setting of the wrong shape read as no scanner; a `{files}`
        inside a word passed through as written."""
        p = Project(self)
        cases = (("run-me {files}", "not a mapping"), (["x"], "not a mapping"),
                 (False, "not a mapping"), ("", "not a mapping"),
                 ({"x": ""}, "x: NOT RUN"), ({"x": None}, "x: NOT RUN"), ({"x": 3}, "x: NOT RUN"),
                 ({"": "true"}, "not a non-empty string"),
                 ({"x": "scan 'open"}, "cannot be split"),
                 ({"x": "scan --list={files}"}, "a word of its own"),
                 ({"x": "{files}"}, "a word of its own"))
        for value, says in cases:
            with self.subTest(value=value):
                p.config(value)
                lane = p.lane()
                self.assertEqual(lane["status"], "fail")
                self.assertIn(says, lane["detail"])

    def test_one_unusable_entry_does_not_stop_the_others(self) -> None:
        """Mutant: the first bad entry returns at once."""
        p = Project(self)
        p.config({"bad": "", "good": p.command(files=False)})
        lane = p.lane()
        self.assertIn("good: exit 0", lane["detail"])
        self.assertEqual(lane["count"], 1)

    def test_a_timeout_that_is_no_positive_number_reads_as_the_default(self) -> None:
        """Mutant: a zero, negative or unreadable timeout used as written."""
        p = Project(self)
        for raw, want in ((0, 300), (-1, 300), ("soon", 300), (True, 300), ([1], 300),
                          ("nan", 300), ("inf", 300), (7, 7), ("2.5", 2.5)):
            with self.subTest(raw=raw):
                p.config({}, timeout=raw)
                self.assertEqual(scanners.timeout_seconds(str(p.root)), want)

    def test_output_is_kept_in_a_file_and_an_unread_file_is_named(self) -> None:
        """US1409 AC4. Mutants: the output printed; a file differing from the staged copy read
        silently; a staged file missing from disk skipped as though scanned."""
        p = Project(self)
        p.write("key.txt", "PLANTED-hunter2\n")
        p.write("changed.txt")
        p.write("lost.txt")
        p.config({"leaks": p.command()})
        p.stage()
        p.write("changed.txt", "changed since it was staged\n")
        (p.root / "lost.txt").unlink()
        for form in ((), ("--format", "json")):
            done = p.gate(*form)
            self.assertEqual(done.returncode, 1)
            self.assertNotIn("hunter2", done.stdout + done.stderr)
        detail = p.lane()["detail"]
        self.assertIn("sdlc-studio/.local/scanners/leaks.log", detail)
        self.assertIn("hunter2", p.log("leaks").read_text(encoding="utf-8"))
        self.assertIn("NOT SCANNED, missing or no longer a file on disk: lost.txt", detail)
        self.assertIn("read from disk, which differs from what is staged: changed.txt", detail)

    def test_a_kept_log_cannot_be_committed_and_is_the_owners_alone(self) -> None:
        """US1409 AC4. Mutants: the folder's `.gitignore` not written; the log left readable
        by others."""
        p = Project(self)
        p.write("key.txt", "PLANTED\n")
        p.config({"leaks": p.command()})
        p.stage()
        old = os.umask(0)
        try:
            scanners.lane(str(p.root))
        finally:
            os.umask(old)
        log = p.log("leaks")
        self.assertEqual(stat.S_IMODE(log.stat().st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(log.parent.stat().st_mode), 0o700)
        self.assertEqual((log.parent / ".gitignore").read_text(), "*\n")
        p.stage()
        self.assertNotIn("scanners", p.git("diff", "--cached", "--name-only"))
        self.assertIn("leaks.log", p.git("check-ignore", str(log)))

    def test_each_run_replaces_the_logs_of_the_last(self) -> None:
        """Mutants: an old log appended to or left for a renamed or now clean scanner."""
        p = Project(self)
        p.write("key.txt", "PLANTED\n")
        p.config({"old": p.command()})
        p.stage()
        p.lane()
        p.lane()
        self.assertEqual(p.log("old").read_text().count("found"), 1)
        p.config({"new": p.command()})
        p.lane()
        self.assertFalse(p.log("old").exists())
        self.assertTrue(p.log("new").exists())
        p.config({"new": p.command(files=False)})
        p.lane()
        self.assertFalse(p.log("new").exists())

    def test_a_link_at_a_log_is_not_written_through(self) -> None:
        """Mutant: the log opened for writing where a link stands."""
        p = Project(self)
        p.write("key.txt", "PLANTED\n")
        p.config({"leaks": p.command()})
        p.stage()
        victim = p.tmp / "victim"
        victim.write_text("untouched")
        p.log("leaks").parent.mkdir(parents=True)
        for name in ("leaks.log", ".gitignore"):
            (p.log("leaks").parent / name).symlink_to(victim)
        scanners.lane(str(p.root))
        self.assertEqual(victim.read_text(), "untouched")
        self.assertFalse(p.log("leaks").is_symlink())
        self.assertFalse((p.log("leaks").parent / ".gitignore").is_symlink())

    def test_without_its_gitignore_no_output_is_kept_and_the_result_counts(self) -> None:
        """Mutant: a log written where the `.gitignore` could not be."""
        p = Project(self)
        p.write("key.txt", "PLANTED\n")
        p.config({"leaks": p.command()})
        p.stage()
        (p.log("leaks").parent / ".gitignore").mkdir(parents=True)
        lane = p.lane()
        self.assertIn("leaks: exit 1: findings, or it did not finish", lane["detail"])
        self.assertIn("output not kept", lane["detail"])
        self.assertFalse(p.log("leaks").exists())


class NoScannerTests(unittest.TestCase):

    def test_nothing_changes_where_no_scanner_is_configured(self) -> None:
        """US1409 AC3. Mutants: the lane listed in a run with no scanner; `--only` failing or
        unknown with none."""
        p = Project(self)
        plain = ["conformance", "reconcile", "index-derived", "validate", "integrity",
                 "duplicate-id", "doc-coverage", "engagement-floor", "window",
                 "changelog-fragments"]
        release = plain + ["verify", "review-legs", "versions", "full-suite",
                           "release-rehearsal", "module-alone"]
        for config in (None, {}):
            if config is not None:
                p.config(config)
            with only_the_scanners_real(), quiet.diagnostics():
                for kwargs, want in (({}, plain), ({"boundary": "push"}, plain + ["full-suite"]),
                                     ({"release": True, "boundary": "release"}, release)):
                    with self.subTest(config=config, kwargs=kwargs):
                        report = gate.run_gate(str(p.root), **kwargs)
                        self.assertEqual(sorted(c["check"] for c in report["checks"]),
                                         sorted(want))
        done = p.gate()
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertIn("no scanner is configured", done.stdout)
        self.assertFalse((p.root / "sdlc-studio" / ".local" / "scanners").exists())

    def test_a_configured_scanner_joins_the_plain_run(self) -> None:
        """Mutant: the lane left on demand where a scanner is named."""
        p = Project(self)
        p.config({"x": p.command(files=False)})
        with only_the_scanners_real(), quiet.diagnostics():
            report = gate.run_gate(str(p.root))
        self.assertIn("security-scan", [c["check"] for c in report["checks"]])


class UnreadableSettingsTests(unittest.TestCase):

    def test_a_broken_settings_file_that_may_name_scanners_is_not_run(self) -> None:
        """Mutant: the broken file read as none configured."""
        p = Project(self)
        config = p.root / "sdlc-studio" / ".config.yaml"
        for text in (b"gate:\n  scanners:\n    x: true\n  broken: [\n",
                     b"gate: {scanners: {x: true}\n", b"gate:\n  scanners:\n    x: \xff\n", None):
            with self.subTest(text=text):
                if text is None:
                    config.unlink()
                    config.mkdir()
                else:
                    config.write_bytes(text)
                with only_the_scanners_real(), quiet.diagnostics():
                    report = gate.run_gate(str(p.root))
                    found = [c for c in report["checks"] if c["check"] == "security-scan"]
                self.assertEqual([c["status"] for c in found], ["fail"])
                self.assertIn("NOT RUN: the settings file", found[0]["detail"])
                self.assertFalse(report["ok"])
        config.rmdir()
        config.write_text("# scanners: none\ngate:\n  broken: [\n", encoding="utf-8")
        with only_the_scanners_real(), quiet.diagnostics():
            report = gate.run_gate(str(p.root))
        self.assertNotIn("security-scan", [c["check"] for c in report["checks"]])


class ScannerScopeTests(unittest.TestCase):

    def _history(self, sub: str = "") -> Project:
        p = Project(self, sub)
        p.config({"leaks": p.command()})
        p.write("old.txt")
        p.write("dropped.txt")
        p.commit()
        p.pushed()
        p.write("caf\u00e9.txt", "PLANTED\n")
        p.commit()
        (p.root / "dropped.txt").unlink()
        p.write("new.txt")
        p.commit()
        return p

    def test_each_run_reads_its_own_range(self) -> None:
        """US1410 AC1. Mutants: the push scope read as staged; a release or an unchanged plain
        run reading only a change; a deleted file handed over."""
        every = ["caf\u00e9.txt", "new.txt", "old.txt"]
        p = self._history()
        lane = p.lane("--boundary", "push")
        self.assertEqual(p.seen(), ["caf\u00e9.txt", "new.txt"])
        self.assertEqual(lane["status"], "fail", "the bad file is in an earlier unpushed commit")
        self.assertIn("2 file(s) changed by the commits to push", lane["detail"])
        self.assertIn("3 tracked file(s)", p.lane()["detail"])
        self.assertEqual(p.seen(), every)
        p.write("untracked.txt")
        p.lane()
        self.assertEqual(p.seen(), ["untracked.txt"])
        p.lane("--boundary", "release")
        self.assertEqual(p.seen(), every)
        with only_the_scanners_real(), quiet.diagnostics():
            gate.run_gate(str(p.root), release=True)
        self.assertEqual(p.seen(), every)
        p.lane("--boundary", "push")
        self.assertEqual(p.seen(), ["caf\u00e9.txt", "new.txt", "untracked.txt"])

    def test_a_push_with_nothing_unpushed_reads_every_tracked_file(self) -> None:
        """Mutant: an empty range read as nothing to scan."""
        p = self._history()
        p.pushed()
        p.lane("--boundary", "push")
        self.assertEqual(len(p.seen()), 3)

    def test_a_tracked_file_gone_from_disk_fails_a_push_and_a_release(self) -> None:
        """Mutant: an unstaged deletion dropped silently at a boundary; a staged one counted."""
        p = self._history()
        (p.root / "old.txt").unlink()          # unchanged by the pushed commits
        (p.root / "new.txt").unlink()          # in the pushed range
        for boundary in ("push", "release"):
            with self.subTest(boundary=boundary):
                lane = p.lane("--boundary", boundary)
                self.assertIn("NOT SCANNED", lane["detail"])
                for name in ("old.txt", "new.txt"):
                    self.assertIn(name, lane["detail"])
        p.git("rm", "-q", "old.txt", "new.txt")
        for boundary in ("push", "release"):
            with self.subTest(boundary=boundary, staged=True):
                self.assertNotIn("NOT SCANNED", p.lane("--boundary", boundary)["detail"])

    def test_a_file_outside_a_sparse_checkout_is_counted_and_not_failed(self) -> None:
        """Mutants: such a file failing the lane; such a file unmentioned."""
        p = self._history()
        p.git("update-index", "--skip-worktree", "old.txt", "new.txt")
        (p.root / "old.txt").unlink()
        (p.root / "new.txt").unlink()
        (p.root / "caf\u00e9.txt").write_text("fine\n")
        for boundary, count in (("push", 1), ("release", 2)):   # a push reads its range only
            with self.subTest(boundary=boundary):
                lane = p.lane("--boundary", boundary)
                self.assertEqual(lane["status"], "pass", lane["detail"])
                self.assertIn(f"{count} file(s) outside the sparse checkout not read", lane["detail"])

    def test_a_staged_file_outside_a_sparse_checkout_fails_the_lane(self) -> None:
        """Mutant: the sparse exemption given to a file the commit changes."""
        p = self._history()
        p.write("new.txt", "PLANTED\n")
        p.stage()
        p.git("update-index", "--skip-worktree", "new.txt")
        (p.root / "new.txt").unlink()
        lane = p.lane()
        self.assertEqual(lane["status"], "fail", lane["detail"])
        self.assertIn("NOT SCANNED", lane["detail"])
        self.assertIn("new.txt", lane["detail"])

    def test_a_root_commit_is_pushed_whatever_log_show_root_says(self) -> None:
        """Mutant: `-c log.showRoot=true` dropped."""
        p = Project(self)
        p.config({"leaks": p.command()})
        p.write("first.txt", "PLANTED\n")
        p.commit()
        p.write("second.txt")
        p.commit()
        p.git("config", "log.showRoot", "false")
        p.lane("--boundary", "push")
        self.assertEqual(p.seen(), ["first.txt", "second.txt"])

    def test_a_root_below_the_repository_reads_its_own_files(self) -> None:
        """Mutants: names relative to the repository top; `--relative` dropped."""
        p = self._history("web")
        (p.repo / "outside.txt").write_text("PLANTED\n")
        p.commit()
        p.lane("--boundary", "push")
        self.assertEqual(p.seen(), ["caf\u00e9.txt", "new.txt"])
        p.write("staged.txt")
        p.stage()
        p.lane()
        self.assertEqual(p.seen(), ["staged.txt"])
        # as a hook runs it in a linked worktree
        hook = gitutil.git_env(GIT_DIR=str(p.repo / ".git"))
        with mock.patch.dict(os.environ, hook, clear=True):
            scanners.lane(str(p.root))
        self.assertEqual(p.seen(), ["staged.txt"])

    def test_a_merges_own_change_is_pushed(self) -> None:
        """Mutant: `-c` dropped, so a file changed only in the merge commit is not read."""
        p = self._history()
        p.pushed()
        p.git("checkout", "-q", "-b", "side")
        p.write("side.txt")
        p.commit()
        p.git("checkout", "-q", "-")
        p.write("main.txt")
        p.commit()
        p.git("merge", "-q", "--no-commit", "side")
        p.write("merged.txt")
        p.commit()
        p.lane("--boundary", "push")
        self.assertIn("merged.txt", p.seen())

    def test_staged_deletions_alone_are_said_to_be_nothing_to_scan(self) -> None:
        """Mutant: a deletion-only commit widened to every file, or a deleted file read."""
        p = self._history()
        (p.root / "old.txt").unlink()
        p.stage()
        lane = p.lane()
        self.assertEqual(lane["status"], "pass")
        self.assertIn("staged deletions only, nothing to scan", lane["detail"])
        self.assertEqual(p.runs(), [])

    def test_an_unanswered_probe_is_never_an_empty_scan(self) -> None:
        """US1410 AC2. Mutants: a failed probe read as an empty list; an unlistable tree
        passing."""
        p = self._history()
        real = scanners._git

        def no_ranges(root, *args):
            return None if {"diff", "log"} & set(args) else real(root, *args)

        for scope in (scanners.PLAIN, scanners.PUSH):
            with self.subTest(scope=scope), mock.patch.object(scanners, "_git", no_ranges), \
                    mock.patch.dict(os.environ, gitutil.git_env(), clear=True):
                lane = scanners.lane(str(p.root), scope)
                self.assertEqual(len(p.seen()), 3)
                self.assertIn("git could not say", lane["detail"])
            with self.subTest(scope=scope), mock.patch.object(scanners, "_git",
                                                              lambda *a: None):
                lane = scanners.lane(str(p.root), scope)
                self.assertEqual(lane["count"], 1)
                self.assertIn("leaks: NOT RUN: git could not list the files", lane["detail"])
                self.assertEqual(p.runs(), [])

    def test_a_repository_with_no_file_to_list_is_not_a_pass(self) -> None:
        """Mutant: an empty listing passing."""
        p = Project(self)
        p.config({"leaks": p.command()})
        p.write(".gitignore", "*\n")
        lane = p.lane()
        self.assertEqual(lane["status"], "fail")
        self.assertIn("NOT RUN: git lists no tracked file", lane["detail"])

    def test_a_long_list_is_split_and_every_part_counts(self) -> None:
        """US1410 AC3. Mutants: the list passed whole; only the first part, or only the last,
        run or counted."""
        p = Project(self)
        p.config({"leaks": p.command()})
        names = [f"{n:04d}-{'x' * 180}.txt" for n in range(700)]
        for name in names:
            p.write(name)
        p.stage()
        for planted in (names[0], names[-1]):
            with self.subTest(planted=planted[:4]):
                p.write(planted, "PLANTED\n")
                p.git("add", planted)
                lane = p.lane()
                runs = p.runs()
                self.assertGreater(len(runs), 1)
                for run in runs:
                    self.assertLess(sum(len(n) + 1 for n in run), 100_000)
                self.assertEqual(p.seen(), names)
                self.assertEqual(lane["status"], "fail", lane["detail"])
                self.assertIn(f"exit 1: findings, or it did not finish (of {len(runs)} runs)", lane["detail"])
                p.write(planted)
                p.git("add", planted)


class ScannerDocsTests(unittest.TestCase):

    def test_the_pages_and_defaults_name_what_the_code_reads(self) -> None:
        """US1409 AC5. Mutants: a key, the lane or the default timeout missing from a page."""
        def read(path: Path) -> str:
            return path.read_text(encoding="utf-8")

        def row(text: str, start: str) -> str:
            found = [ln for ln in text.splitlines() if ln.startswith(start)]
            self.assertEqual(len(found), 1, start)
            return found[0]

        keys, default = (scanners.KEY, scanners.TIMEOUT_KEY), str(scanners.DEFAULT_TIMEOUT)
        helped = read(SKILL / "help" / "gate.md")
        for word in (scanners.LANE, scanners.LOG_DIR, scanners.FILES, default, *keys):
            self.assertIn(word, helped)
        reference = read(SKILL / "reference-config.md")
        self.assertIn(scanners.LANE, row(reference, f"| `{scanners.KEY}`"))
        self.assertIn(f"| `{default}` |", row(reference, f"| `{scanners.TIMEOUT_KEY}`"))
        defaults = read(SKILL / "templates" / "config-defaults.yaml")
        self.assertIn("scanners: {}", row(defaults, "  scanners:"))
        self.assertIn(f"scanner_timeout_seconds: {default}",
                      row(defaults, "  scanner_timeout_seconds:"))
        prd = SKILL.parents[2] / "sdlc-studio" / "prd.md"
        if not prd.exists():
            self.skipTest("an installed copy holds no PRD")
        text = read(prd)
        self.assertIn(scanners.LANE, row(text, "| Quality gate (`gate`)"))
        self.assertIn(scanners.LANE, row(text, "| Boundary gates"))
        self.assertIn(f"`{default}`", row(text, f"| `{scanners.TIMEOUT_KEY}`"))


if __name__ == "__main__":
    unittest.main()
