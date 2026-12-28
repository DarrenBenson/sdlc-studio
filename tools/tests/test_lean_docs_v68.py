"""BG2156: the PRD, TRD and TSD, the help pages, the small-change runbook and the install page
describe what 6.8 ships.

Each specification holds a listed set of names, each looked for in the section or table row that
owns it, never in the revision history: a name found elsewhere on the page does not count. The
flags' defaults are read from the shipped defaults file, the options from each script's parser,
and the runbook's triage row is run as the table prints it in a schema 3 project.

Run from the repo root:
    python3 -m pytest tools/tests/test_lean_docs_v68.py
"""
# test-census-subject: sdlc-studio/prd.md
# test-census-subject: sdlc-studio/trd.md
# test-census-subject: sdlc-studio/tsd.md
# test-census-subject: docs/INSTALL.md
# test-census-subject: .claude/skills/sdlc-studio/reference-sprint-toolchain.md
# test-census-subject: .claude/skills/sdlc-studio/reference-scripts-verify.md
# test-census-subject: .claude/skills/sdlc-studio/help/init.md
# test-census-subject: .claude/skills/sdlc-studio/help/sprint.md
# test-census-subject: .claude/skills/sdlc-studio/help/review.md
# test-census-subject: .claude/skills/sdlc-studio/help/verify.md
from __future__ import annotations

import json
import re
import shlex
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]
SKILL = REPO / ".claude" / "skills" / "sdlc-studio"
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS / "tests"))
import gitutil  # noqa: E402 - git with the confined environment

#: (specification, owning heading, start of the owning line or "" for the whole section) -> names.
OWNED = {
    ("prd", "### v5 and v6 capabilities", "| Small-change path |"): (
        "small_change.py start", "small_change.py check", "`Small-change`", "evidence pack"),
    ("prd", "### v5 and v6 capabilities", "| Outside text as data |"): (
        "never instructions", "--confirm-external", "scripts/refine.py"),
    ("prd", "### v5 and v6 capabilities", "| Reviewer model and family |"): (
        "lib/model_family.py", "review.reviewer_family", "review.cross_family",
        "--family-waiver", "escapes by family"),
    ("prd", "### v5 and v6 capabilities", "| Joint briefs and review dispatch |"): (
        "`--unit` repeated", "sprint.py lane review"),
    ("prd", "### v5 and v6 capabilities", "| Release verify modes |"): (
        "`--full`", "lone retry", "CI reuse", "tag-check"),
    ("prd", "### v5 and v6 capabilities", "| Whole-suite and live-identifier lint |"): (
        "verify_ac.py lint", "quality.refuse_whole_suite_verify",
        "quality.live_identifier_patterns"),
    ("prd", "### v5 and v6 capabilities", "| Host-load probe |"): (
        "sprint.py drive step", "sprint.drive_load_threshold", "timeout"),
    ("prd", "### v5 and v6 capabilities", "| Plugin packages |"): (
        "Claude Code plugin", "`plugin.json`", "gemini-extension.json", "untested",
        "tools/plugin_manifest_check.py"),
    ("prd", "### v5 and v6 capabilities", "| Lean subagent definitions |"): (
        "agents.harnesses", "`codex`", "`gemini`", "`copilot`", "`opencode`"),
    ("prd", "### Security", ""): ("the release gate reads the CI runs", "gate.ci_reuse.enabled"),
    ("prd", "### External Services", ""): ("GitHub Actions", "gate.ci_reuse.enabled"),
    ("trd", "### Script CLI contract", ""): ("`small_change.py start`", "`Small-change`"),
    ("trd", "#### The run lifecycle", ""): ("`Small-change` field", "`code:` tokens"),
    ("trd", "#### Committed evidence and records", "| Delivery verdicts |"): (
        "`harness:`", "`reviewer-model:`", "`author-model:`", "`family-waiver:`", "`code:`",
        "lib/model_family.py", "review.reviewer_family", "review.cross_family"),
    ("trd", "#### JSON state files (under `.local/`)", "| `run-state.json` |"): (
        "external_confirmed", "--confirm-external"),
    ("trd", "#### JSON state files (under `.local/`)",
     "- `lane/landed/<worktree>.verdict-rows.json`:"): ("lib/lanes.py", "delivery verdict rows"),
    ("trd", "#### The gate tier", ""): (
        "gate.full_verify_every", "lone retry", "CI reuse", "gate.ci_reuse"),
    ("trd", "### Deployment Topology", ""): (
        "agents.harnesses", "lib/agent_render.py", ".codex/agents/", ".gemini/agents/",
        ".github/agents/", ".opencode/agents/", ".claude-plugin/", "`plugin.json`",
        "gemini-extension.json"),
    ("trd", "### Threat Model", "| Instructions carried in outside text |"): (
        "fence", "never instructions", "--confirm-external", "The limit:"),
    ("trd", "### Threat Model", "| Supply-chain risk from third-party deps |"): (
        "markdown-it-py",),
    ("tsd", "## Differential and push-stage mechanisms", ""): (
        "markdown-it-py", "`test_gate_changed_only_release.py`", "`test_gate_solo_retry.py`",
        "`test_gate_ci_reuse.py`", "`test_small_change_terminal.py`",
        "`test_external_text_fence.py`"),
    ("tsd", "## Tools and Infrastructure", ""): (
        "`markdown-it-py`, else `node`", "tools/plugin_manifest_check.py",
        "tools/prd_changelog_row.py"),
}

#: The config keys 6.8 ships that the PRD's flags table owns.
FLAGS = ("small_change.max_production_files", "small_change.protected", "review.reviewer_family",
         "review.cross_family", "agents.harnesses", "gate.full_verify_every",
         "gate.solo_retry_timeout_factor", "gate.flake_bug_after", "gate.ci_reuse.enabled",
         "gate.ci_reuse.jobs", "quality.refuse_whole_suite_verify",
         "quality.live_identifier_patterns", "quality.refuse_live_identifiers",
         "sprint.drive_load_mode", "sprint.drive_load_threshold")

#: Each help page's names, under the heading that owns them.
HELP = {
    ("init", "## What Happens"): ("agents.harnesses", "`codex`", "`gemini`", "`copilot`",
                                  "`opencode`"),
    ("sprint", "## Flags"): ("--confirm-external",),
    ("review", "## The review brief"): (
        "--unit <id> --unit <id>", "review.reviewer_family", "review.cross_family",
        "--family-waiver"),
    ("verify", "## Whole suites and live identifiers"): (
        "quality.refuse_whole_suite_verify", "**Whole-suite:**",
        "quality.live_identifier_patterns", "quality.refuse_live_identifiers"),
}
#: The commands `--confirm-external` is given to, as the sprint help's row names them.
CONFIRMERS = (("plan",), ("batch", "add"), ("batch", "swap"), ("batch", "add-epic"),
              ("boundary",))
RUNBOOK = "## 0. A small change, outside a run"
_FINDING = {
    "type": "bug", "title": "The app says broken", "summary": "The app prints broken.",
    "severity": "Low", "steps": "Run the app.", "fix": "Print fixed.", "reach": ["src/app.py"],
    "invariant": "The app prints fixed.", "origin": "pre-existing", "origin_source": "2026",
    "affects": "src/app.py, tests/test_app.py", "points": 1,
    "acs": ["The app says fixed"], "verify": ["shell python3 tests/test_app.py"]}


def section(text: str, heading: str) -> str:
    """The body under `heading`, up to the next heading of its level or higher outside a fence."""
    level, fenced, inside, body = len(heading.split(" ")[0]), False, False, []
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
        elif not fenced and line.rstrip() == heading:
            inside = True
            continue
        elif inside and not fenced and re.match(rf"#{{1,{level}}} ", line):
            break
        if inside:
            body.append(line)
    return "\n".join(body)


def flat(text: str) -> str:
    return " ".join(text.split())


def owner(text: str, heading: str, start: str) -> str:
    """What owns a name: the one line of the section that opens with `start`, or all of it."""
    body = section(text, heading)
    if not start:
        return flat(body)
    lines = [ln for ln in body.splitlines() if ln.startswith(start)]
    return flat(lines[0]) if len(lines) == 1 else ""


def missing(where: str, names: tuple[str, ...]) -> list[str]:
    return [n for n in names if n not in where]


def flag_defaults(prd: str) -> dict[str, str]:
    """Each key the PRD's flags table lists, with its default as the table states it."""
    out = {}
    for line in section(prd, "### Feature Flags").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split(" | ")]
        keys, values = (re.findall(r"`([^`]+)`", c) for c in cells[:2]) if len(cells) > 2 \
            else ([], [])
        if len(keys) == len(values):
            out.update(zip(keys, values))
    return out


def shipped_default(key: str):
    """The default the shipped defaults file holds for a dotted key."""
    node = yaml.safe_load((SKILL / "templates" / "config-defaults.yaml").read_text("utf-8"))
    for part in key.split("."):
        node = node[part]
    return node


def route_claims(text: str) -> list[str]:
    """Each sentence or table row that calls a Gemini CLI or Agent Plugins route tested,
    supported, verified or working, without saying it is untested."""
    prose = re.sub(r"```.*?```", " ", text, flags=re.S)
    units = [ln for ln in prose.splitlines() if ln.startswith("|")]
    for para in re.split(r"\n\s*\n", "\n".join(
            "" if ln.startswith("|") else ln for ln in prose.splitlines())):
        units += re.split(r"(?<=[.:;])\s+", flat(para))
    route = re.compile(r"gemini skills install|gemini-extension\.json|Gemini CLI extension|"
                       r"Agent Plugins", re.I)
    claim = re.compile(r"\b(?:tested|supported|verified|also works)\b", re.I)
    return [u for u in units if route.search(u) and claim.search(u)
            and not re.search(r"\buntested\b", u)]


def runbook_commands() -> list[str]:
    """The command cell of each row of the small-change table, in order."""
    text = (SKILL / "reference-sprint-toolchain.md").read_text(encoding="utf-8")
    rows = [ln.strip().strip("|").split(" | ") for ln in section(text, RUNBOOK).splitlines()
            if ln.startswith("| ")]
    return [r[1].strip().strip("`") for r in rows if r[1].strip().startswith("`")]


def run(root: Path, command: str, fill: dict[str, str]) -> subprocess.CompletedProcess:
    """One runbook command, run in the project at `root` with its placeholders filled."""
    for key, value in fill.items():
        command = command.replace(key, value)
    script, *args = shlex.split(command)
    return subprocess.run([sys.executable, "-B", str(SCRIPTS / script), *args, "--root",
                           str(root)], capture_output=True, text=True, check=False, timeout=120)


class SpecsNameTheReleaseTests(unittest.TestCase):

    def test_each_spec_names_what_it_owns(self) -> None:
        """AC1. Mutants: any one listed name dropped from the row or section that owns it, or
        moved to the revision history; a flag's row dropped, or its default not the shipped one."""
        specs = {n: (REPO / "sdlc-studio" / f"{n}.md").read_text(encoding="utf-8")
                 for n in ("prd", "trd", "tsd")}
        for (spec, heading, start), names in OWNED.items():
            with self.subTest(spec=spec, owner=start or heading):
                where = owner(specs[spec], heading, start)
                self.assertTrue(where, "no one place owns these names")
                self.assertEqual([], missing(where, names))
        stated = flag_defaults(specs["prd"])
        for key in FLAGS:
            with self.subTest(flag=key):
                self.assertIn(key, stated)
                self.assertEqual(shipped_default(key), yaml.safe_load(
                    f'"{stated[key]}"' if stated[key] == "off" else stated[key]))
        for spec, history in (("prd", "## Changelog"), ("trd", "## Revision History"),
                              ("tsd", "## Revision History")):
            with self.subTest(history=spec):
                self.assertIn("BG2156", section(specs[spec], history))

    def test_the_specs_state_the_limits_as_they_are(self) -> None:
        """AC3. Mutants: the threat row leaves out that every brief fences the project's text,
        that no history is searched, or that the stamp is self-declared; the PRD says `tag-check`
        accepts a changed-only green, or that `--release` always runs every criterion."""
        trd = (REPO / "sdlc-studio" / "trd.md").read_text(encoding="utf-8")
        row = next(ln for ln in trd.splitlines() if ln.startswith("| Instructions carried in outside"))
        for phrase in ("Every brief of every project prints", "no history is searched",
                       "a reworded copy is fenced as a copied one is",
                       "the stamp is self-declared"):
            self.assertIn(phrase, row)
        self.assertNotIn("not fenced", row)
        self.assertNotIn("git history", row)
        prd = (REPO / "sdlc-studio" / "prd.md").read_text(encoding="utf-8")
        self.assertRegex(prd, r"tag-check` refuses a changed-only green")
        self.assertNotIn("EXECUTES every story's", prd)

    def test_the_runbook_help_and_install_pages(self) -> None:
        """AC2. Mutants: the triage row dropped, or put after `start`; a help page's new flag
        dropped; the sprint help naming a command that does not take `--confirm-external`; the
        install page calling `gemini skills install` a supported path, or a tool's own installer
        working. The start before the triage row is the control: it is refused for want of it."""
        commands = runbook_commands()
        triage = [c for c in commands if "--triaged-by" in c]
        self.assertEqual(1, len(triage), commands)
        self.assertIn("--triage-severity <", triage[0])
        start = next(c for c in commands if c.startswith("small_change.py start"))
        filed = next(c for c in commands if c.startswith("file_finding.py file"))
        self.assertLess(commands.index(filed), commands.index(triage[0]))
        self.assertLess(commands.index(triage[0]), commands.index(start))
        with tempfile.TemporaryDirectory() as work:
            root = gitutil.committed_repo(Path(work) / "repo", {
                "src/app.py": "broken\n", "sdlc-studio/.config.yaml": "schema_version: 3\n"})
            doc = Path(work) / "finding.json"
            doc.write_text(json.dumps(_FINDING), encoding="utf-8")
            done = run(root, filed, {"<doc>": str(doc)})
            self.assertEqual(0, done.returncode, done.stderr)
            fill = {"<id>": re.search(r"filed (BG\S+)", done.stdout).group(1), "<name>": "Quinn",
                    "<human, persona or agent>": "human", "<version>": "v1",
                    "<severity>": "Low"}
            refused = run(root, start, fill)
            self.assertNotEqual(0, refused.returncode, refused.stdout)
            self.assertIn("--triaged-by", refused.stdout + refused.stderr)
            for command in (triage[0], start):
                done = run(root, command, fill)
                self.assertEqual(0, done.returncode, f"{command}\n{done.stdout}{done.stderr}")
        catalogue = flat(section((SKILL / "reference-scripts-verify.md").read_text("utf-8"),
                                 "### `small_change.py`"))
        self.assertIn("a bug still at `inbox`, which `start` refuses until `transition.py set "
                      "<id> Open --triaged-by ... --triage-severity ...` has triaged it", catalogue)

        for (page, heading), names in HELP.items():
            with self.subTest(help=page):
                text = (SKILL / "help" / f"{page}.md").read_text(encoding="utf-8")
                self.assertEqual([], missing(flat(section(text, heading)), names))
        row = owner((SKILL / "help" / "sprint.md").read_text("utf-8"), "## Flags",
                    "| `--confirm-external")
        for verb in CONFIRMERS:
            with self.subTest(verb=verb):
                self.assertRegex(row, rf"`{' '.join(verb)}(?: --write)?`")
                usage = subprocess.run([sys.executable, "-B", str(SCRIPTS / "sprint.py"), *verb,
                                        "--help"], capture_output=True, text=True, check=False)
                self.assertIn("--confirm-external", usage.stdout)

        install = (REPO / "docs" / "INSTALL.md").read_text(encoding="utf-8")
        native = flat(section(install, "## Native installers"))
        self.assertIn("is the one supported path", native)
        self.assertIn("treat both as untested", native)
        self.assertIn("`gemini skills install` is untested too", flat(install))
        self.assertNotIn("own installer also works", flat(install))
        for old in ("Use `gemini skills install` or `install.sh` for the supported path.",
                    "| Agent Plugins 1.0 | `plugin.json` | Tested |"):
            self.assertEqual([old], route_claims(old), "the check reads the claim")
        for page in [*sorted((REPO / "docs").glob("*.md")), REPO / "README.md"]:
            with self.subTest(page=page.name):
                self.assertEqual([], route_claims(page.read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
