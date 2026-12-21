"""The lean subagent definitions a builder or reviewer is spawned as (US1131).

`AgentDefinitionTests` pins the definitions themselves: the restricted tool line, the hand-back
contract they and the amigo seats' review renders carry, and this repository's copies matching
the templates a consuming project receives (AC1, AC3 and AC4; AC2 lives in test_init.py). A class
added here for the spawn sites keeps these three tests as they stand; DEFINITIONS and the helpers
below are shared for that purpose.

`SpawnSiteTests` pins where they are spawned (US1132): every spawn site the references name, the
wave that launches its first agent alone, and the builder traps the lane brief's lessons carry.

US1361 adds to `AgentDefinitionTests` the builder's one-hour prompt cache: the nested
`experimental.cacheTtl` key in the shipped builder and in the copy `init` seeds, none in the
reviewer, and the Build step's reason for the difference.
"""
# test-census-subject: .claude/skills/sdlc-studio/templates/agents/sdlc-builder.md
# test-census-subject: .claude/skills/sdlc-studio/templates/agents/sdlc-reviewer.md
# test-census-subject: .claude/skills/sdlc-studio/reference-epic.md
# test-census-subject: .claude/skills/sdlc-studio/reference-agent-prompt-template.md
# test-census-subject: .claude/skills/sdlc-studio/reference-sprint.md
from __future__ import annotations

import contextlib
import io
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

SKILL = Path(__file__).resolve().parents[2]
REPO = SKILL.parents[2]
TEMPLATES = SKILL / "templates" / "agents"
DEFINITIONS = ("sdlc-builder.md", "sdlc-reviewer.md")
SEATS = ("engineering", "product", "qa")
# Exactly the tools run six's 1,432 builder and reviewer calls used: Write because reviewers write
# verdict files, Monitor because lanes wait on long commands. Anything more re-grows the start.
TOOLS = ["Bash", "Read", "Edit", "Write", "Monitor"]
FORBIDDEN = re.compile(r"^(Skill|Agent|Task|WebFetch|WebSearch|mcp__.*)$")
# The hand-back contract, one pattern per clause, matched over whitespace-joined text.
CONTRACT = {
    "foreground": re.compile(r"run every command in the foreground, or wait for it", re.I),
    "three lines": re.compile(r"hand back in at most three lines: the unit, the outcome\b"
                              r"[^.]*, the hand-in path", re.I),
    "no progress": re.compile(r"no progress message unless (you are )?blocked", re.I),
}
# The builder's clean-up rule, one pattern per clause, matched over whitespace-joined text: a
# rule general enough to cover any glob over any shared directory, not the one command run
# fifteen's builder ran over the shared TMPDIR.
CLEAN_UP = {
    "only the paths it created and recorded": re.compile(
        r"remove only the paths you created and recorded\b", re.I),
    "never a glob over a shared directory": re.compile(
        r"never delete by a glob over a shared directory such as `TMPDIR`"),
}


def clean_up_missing(text: str) -> list[str]:
    """The clean-up clauses the builder card's `## How you work` section omits, every clause
    when the section is absent."""
    body = section(text, "How you work") or ""
    return [clause for clause, pattern in CLEAN_UP.items() if not pattern.search(body)]


def frontmatter(text: str) -> dict:
    """The block between a definition's opening `---` fences read with `yaml.safe_load`, so a
    nested key such as `experimental.cacheTtl` keeps its nesting; {} with no block."""
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}
    return yaml.safe_load(m.group(1)) or {}


def cache_ttl(meta: dict) -> object:
    """The `cacheTtl` under a definition's `experimental` map, None when the map or the key is
    absent. A top-level `cacheTtl` is not read: Claude Code takes the key only inside the map."""
    experimental = meta.get("experimental")
    return experimental.get("cacheTtl") if isinstance(experimental, dict) else None


def section(text: str, heading: str) -> str | None:
    """The body under the first `## <heading>...` line, up to the next `## ` heading, with its
    wrapped lines joined; None when no such heading exists."""
    m = re.search(rf"^## {re.escape(heading)}[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return " ".join(m.group(1).split()) if m else None


class AgentDefinitionTests(unittest.TestCase):

    def _read(self, name: str) -> str:
        path = TEMPLATES / name
        self.assertTrue(path.is_file(), f"{path} is not shipped")
        return path.read_text(encoding="utf-8")

    def test_each_definition_restricts_its_tools(self) -> None:
        """AC1. MUTANTS: the `tools` line deleted (Claude Code then grants every tool); Write or
        Monitor dropped; Skill, Agent or an MCP tool added; the name not the file's stem."""
        for name in DEFINITIONS:
            with self.subTest(definition=name):
                meta = frontmatter(self._read(name))
                self.assertEqual(Path(name).stem, meta.get("name", "").strip())
                self.assertTrue(meta.get("description", "").strip(), "no description")
                self.assertIn("tools", meta, "no tools line - the definition would grant every tool")
                tools = [t.strip() for t in meta["tools"].split(",")]
                self.assertEqual(sorted(TOOLS), sorted(tools))
                self.assertEqual([], [t for t in tools if FORBIDDEN.match(t)])

    def test_the_hand_back_contract_is_carried(self) -> None:
        """AC3. MUTANTS: any one clause deleted from either definition or any one seat; a seat's
        contract placed outside its review render."""
        sources = [(name, self._read(name), "Hand-back") for name in DEFINITIONS]
        for seat in SEATS:
            card = SKILL / "templates" / "personas" / "amigos" / f"{seat}.md"
            sources.append((f"{seat} seat", card.read_text(encoding="utf-8"),
                            "Hand-back *(review render)*"))
        for label, text, heading in sources:
            with self.subTest(source=label):
                body = section(text, heading)
                self.assertIsNotNone(body, f"{label} has no '## {heading}' section")
                for clause, pattern in CONTRACT.items():
                    self.assertRegex(body, pattern, f"{label} omits the {clause} clause")

    def test_the_hand_back_is_capped_in_words_and_names_where_the_detail_goes(self) -> None:
        """US1456 AC3, over each template and this repository's copy under `.claude/agents/`.
        MUTANTS: the word cap dropped from any one of the four; the detail's destination
        dropped or swapped between the cards; a copy edited away from its template."""
        destination = {"sdlc-builder.md": "write any further detail to the hand-in files under "
                                          "`sdlc-studio/.local/lane/`, not into your return",
                       "sdlc-reviewer.md": "write any further detail to the verdict file the "
                                           "brief names, not into your return"}
        for name in DEFINITIONS:
            template = (TEMPLATES / name).read_text(encoding="utf-8")
            copy_path = REPO / ".claude" / "agents" / name
            self.assertTrue(copy_path.is_file(), f"{copy_path} is missing")
            self.assertEqual(template, copy_path.read_text(encoding="utf-8"),
                             f"{name}: the copy differs from its template")
            for label, text in (("template", template),
                                ("copy", copy_path.read_text(encoding="utf-8"))):
                with self.subTest(card=name, source=label):
                    body = section(text, "Hand-back")
                    self.assertIsNotNone(body)
                    self.assertRegex(body, r"at most three lines: the unit")
                    self.assertIn("about 120 words", body)
                    self.assertIn(destination[name], body)

    def test_the_builder_card_states_the_question_outcome_and_its_bar(self) -> None:
        """US1459 AC1, over the template and this repository's copy. MUTANTS: QUESTION dropped
        from the outcomes; the stop rule dropped; the carry-on rule dropped; the HANDOFF
        sentence dropped; the copy edited away from its template."""
        template = (TEMPLATES / "sdlc-builder.md").read_text(encoding="utf-8")
        copy = (REPO / ".claude" / "agents" / "sdlc-builder.md").read_text(encoding="utf-8")
        self.assertEqual(template, copy, "the copy differs from its template")
        for label, text in (("template", template), ("copy", copy)):
            with self.subTest(source=label):
                back = " ".join((section(text, "Hand-back") or "").split())
                self.assertIn("(DONE, BLOCKED, HANDOFF or QUESTION)", back)
                how = " ".join((section(text, "How you work") or "").split())
                self.assertIn("A sibling instance of the unit's own defect class outside its "
                              "Affects, without which a criterion would be false, stops the "
                              "build before staging", how)
                self.assertIn("hand back QUESTION", how)
                self.assertIn("A sibling outside the class is listed in the hand-in and the "
                              "build carries on", how)
                self.assertIn("HANDOFF stays the approach-review and call-budget path", how)

    def test_both_cards_forbid_writing_the_global_git_identity(self) -> None:
        """BG1507 AC1. Each shipped card and each installed copy, read on its own, tells the agent
        how to give a fixture a git identity without writing the operator's. MUTANTS: the rule
        dropped from any one of the four files; `-c user.email` or the `GIT_CONFIG_GLOBAL` route
        dropped; the file not confined to the throwaway directory; the ban on `git config
        --global` dropped; the HOME warning dropped."""
        rules = {
            "-c user.name": re.compile(r"`git -c user\.name=\S* -c user\.email=\S*`"),
            "a GIT_CONFIG_GLOBAL file of its own": re.compile(
                r"`GIT_CONFIG_GLOBAL` at a file inside your throwaway directory"),
            "never the global configuration": re.compile(
                r"never run `git config --global` or otherwise write the global git configuration"),
            "HOME alone does not isolate git": re.compile(r"redirecting HOME alone does not "
                                                          r"isolate git", re.I),
        }
        for name in DEFINITIONS:
            for label, path in (("template", TEMPLATES / name),
                                ("installed copy", REPO / ".claude" / "agents" / name)):
                with self.subTest(definition=name, copy=label):
                    body = section(path.read_text(encoding="utf-8"), "How you work")
                    self.assertIsNotNone(body, f"{path} has no '## How you work' section")
                    missing = [rule for rule, pattern in rules.items() if not pattern.search(body)]
                    self.assertEqual([], missing, f"{path} is silent on git isolation")

    def test_the_reviewer_mutates_in_a_worktree_and_removes_it(self) -> None:
        """BG1265 AC1. The shipped reviewer and this repository's copy, each read on its own,
        tell the reviewer where to mutate, how to run the suites there and to remove the copy
        before handing back: archive copies under the scratchpad were never removed and filled
        the temp volume. MUTANTS: any one of the three instructions dropped from either file;
        an archive copy allowed; the two copies differing."""
        rules = {
            "a detached worktree under the scratchpad": re.compile(
                r"detached worktree under your scratchpad \(`git worktree add --detach "),
            "never an archive copy": re.compile(r"never an archive copy of the tree"),
            "suites run as the gate runs them": re.compile(
                r"run suites there the way the project's gate runs them", re.I),
            "removed before hand-back": re.compile(
                r"remove the worktree with `git worktree remove --force <path>` before you hand "
                r"back"),
        }
        texts = []
        for label, path in (("template", TEMPLATES / "sdlc-reviewer.md"),
                            ("installed copy", REPO / ".claude" / "agents" / "sdlc-reviewer.md")):
            with self.subTest(copy=label):
                text = path.read_text(encoding="utf-8")
                texts.append(text)
                body = section(text, "How you work")
                self.assertIsNotNone(body, f"{path} has no '## How you work' section")
                missing = [rule for rule, pattern in rules.items() if not pattern.search(body)]
                self.assertEqual([], missing, f"{path} omits a worktree instruction")
        self.assertEqual(texts[0], texts[1], "the installed reviewer differs from the template")

    def test_the_builder_card_confines_clean_up_to_paths_the_builder_created(self) -> None:
        """BG1504 AC1. The shipped builder card tells a builder to remove only what it created
        and recorded, and never to delete by a glob over a shared directory: run fifteen's
        builder ran `rm -rf` over `tmp.*` in the TMPDIR every lane shares. MUTANTS: either
        clause dropped; the rule moved out of `## How you work`; the rule narrowed to the one
        command the run met. The controls: the section with no rule, and a card forbidding only
        that one command, are each refused."""
        self.assertEqual([], clean_up_missing(self._read("sdlc-builder.md")))
        self.assertEqual(list(CLEAN_UP), clean_up_missing(
            "## How you work\n\n- Read the brief.\n\n## Hand-back\n\n- Remove only the paths "
            "you created and recorded; never delete by a glob over a shared directory such as "
            "`TMPDIR`.\n"))
        self.assertEqual(list(CLEAN_UP), clean_up_missing(
            "## How you work\n\n- Never run `rm -rf ~/.cache/sdlc-tmp/tmp.*`.\n"))

    def test_this_repository_s_copies_match_the_templates(self) -> None:
        """AC4, and BG1504 AC2. MUTANTS: a hand edit to this repository's `.claude/agents/` copy,
        or a copy missing; the clean-up rule in the template while the builder copy this
        repository's builders load stays silent, or both copies silent on it."""
        shipped = sorted(p.name for p in TEMPLATES.glob("*.md"))
        self.assertEqual(sorted(DEFINITIONS), shipped)
        for name in shipped:
            with self.subTest(definition=name):
                ours = REPO / ".claude" / "agents" / name
                self.assertTrue(ours.is_file(), f"{ours} is missing")
                self.assertEqual((TEMPLATES / name).read_bytes(), ours.read_bytes(),
                                 f"{ours} has drifted from the shipped template")
        ours = REPO / ".claude" / "agents" / "sdlc-builder.md"
        self.assertEqual([], clean_up_missing(ours.read_text(encoding="utf-8")),
                         f"{ours} is silent on the clean-up rule")

    def test_the_builder_keeps_its_cache_for_an_hour_and_the_reviewer_does_not(self) -> None:
        """US1361 AC1. The builder's frontmatter carries `experimental: {cacheTtl: 1h}`, the
        nested key Claude Code's sub-agents page documents, and no top-level `cacheTtl`; the
        reviewer's carries neither, so it keeps the five-minute default. MUTANTS: the key
        dropped, set to `5m`, or moved to the top level; the key copied to the reviewer. The
        controls: a top-level `cacheTtl: 1h` reads as no cache key, a nested one as `1h`."""
        builder = frontmatter(self._read("sdlc-builder.md"))
        reviewer = frontmatter(self._read("sdlc-reviewer.md"))
        self.assertEqual({"cacheTtl": "1h"}, builder.get("experimental"),
                         "the builder keeps no one-hour cache under `experimental`")
        self.assertNotIn("cacheTtl", builder, "a top-level `cacheTtl` is ignored by Claude Code")
        self.assertIsNone(cache_ttl(reviewer), "the reviewer must keep the five-minute default")
        self.assertNotIn("cacheTtl", reviewer)
        self.assertIsNone(cache_ttl(frontmatter("---\nname: x\ncacheTtl: 1h\n---\n")))
        self.assertEqual("1h", cache_ttl(frontmatter(
            "---\nname: x\nexperimental:\n  cacheTtl: 1h\n---\n")))

    def test_init_seeds_the_builder_s_one_hour_cache(self) -> None:
        """US1361 AC2. `init`'s agents stage, run on a project with no `.claude/agents/`, seeds
        a builder carrying the nested one-hour key and a reviewer carrying none, and this
        repository's builder copy matches the template byte for byte. MUTANTS: the key dropped
        from the template; this repository's copy left without it; the key added to the
        reviewer."""
        sys.path.insert(0, str(SKILL / "scripts"))
        import init  # noqa: PLC0415 - the agents stage a new project is seeded by
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "consumer"
            root.mkdir()
            agents = root / ".claude" / "agents"
            self.assertFalse(agents.exists())
            created = init.stage_agents(root)["created"]
            for name in DEFINITIONS:
                self.assertIn(f".claude/agents/{name}", created)
            builder = frontmatter((agents / "sdlc-builder.md").read_text(encoding="utf-8"))
            reviewer = frontmatter((agents / "sdlc-reviewer.md").read_text(encoding="utf-8"))
        self.assertEqual({"cacheTtl": "1h"}, builder.get("experimental"),
                         "the seeded builder keeps no one-hour cache")
        self.assertNotIn("cacheTtl", builder)
        self.assertIsNone(cache_ttl(reviewer), "the seeded reviewer carries a cache key")
        ours = REPO / ".claude" / "agents" / "sdlc-builder.md"
        self.assertEqual((TEMPLATES / "sdlc-builder.md").read_bytes(), ours.read_bytes(),
                         f"{ours} has drifted from the shipped template")

    def test_the_build_step_says_why_builders_cache_for_an_hour(self) -> None:
        """US1361 AC3. reference-sprint.md's Build step says why the builder caches for an hour
        and the reviewer for five minutes, the version and billing limits, and the two overrides.
        MUTANTS: any one clause dropped; the write-cost ratio misstated; the version misstated;
        one override's name dropped."""
        build = " ".join(passage(*SPAWN_SITES["reference-sprint.md Build step"]).split())
        self.assertTrue(build, "reference-sprint.md has no Build step")
        missing = [clause for clause, pattern in BUILD_CACHE.items() if not pattern.search(build)]
        self.assertEqual([], missing, "the Build step omits these cache clauses")


# US1132: the references that spawn a builder or reviewer, each with the passage that does it, from
# its opening marker to the marker after it. reference-sprint.md's wave step is its Build step.
SPAWN_SITES = {
    "reference-epic.md wave example": ("reference-epic.md", r"c\. \*\*Execute Stories in Parallel",
                                       r"d\. \*\*Wait for All Stories"),
    "reference-agent-prompt-template.md": ("reference-agent-prompt-template.md",
                                           r"\*\*Spawning a lane\.\*\*", r"\n\n"),
    "reference-sprint.md Build step": ("reference-sprint.md", r"^2\. \*\*Build\.\*\*",
                                       r"^3\. \*\*Review\.\*\*"),
    "reference-sprint.md Review step": ("reference-sprint.md", r"^3\. \*\*Review\.\*\*",
                                        r"^4\. \*\*Close\.\*\*"),
}
#: the definition each site must spawn
SPAWNS = {"reference-epic.md wave example": ("sdlc-builder",),
          "reference-agent-prompt-template.md": ("sdlc-builder", "sdlc-reviewer"),
          "reference-sprint.md Build step": ("sdlc-builder",),
          "reference-sprint.md Review step": ("sdlc-reviewer",)}
LEAN = {"sdlc-builder", "sdlc-reviewer"}
#: US1361: the Build step's cache clauses, one pattern per clause, over whitespace-joined text.
BUILD_CACHE = {
    "the builder caches for an hour so a repair reads its context": re.compile(
        r"`sdlc-builder`[^.]*one-hour prompt cache[^.]*so a repair resumed within the hour reads "
        r"its context instead of writing it again"),
    "the reviewer keeps five minutes, and why": re.compile(
        r"`sdlc-reviewer` keeps the five-minute default[^.]*because a round-two resume usually "
        r"comes later than an hour and a one-hour write costs 1\.6 times a five-minute one"),
    "the version and the usage-credit limit": re.compile(
        r"needs Claude Code 2\.1\.248 or later and is ignored while a subscription draws on "
        r"usage credits"),
    "the two overrides": re.compile(
        r"`subagentPromptCacheTtl` or `CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL` overrides it for "
        r"every subagent"),
}
SUBAGENT_TYPE = re.compile(r'subagent_type="([^"]+)"')
FALLBACK = re.compile(r"`general-purpose`[^.]*\b(fallback|no agent config)\b", re.I)
#: the durable builder traps (run six's builder brief, run seven's builder notes), each by a
#: phrase its rule carries; the lane brief's lessons block must carry every one.
BUILDER_TRAPS = {
    "a test not importing its subject names it": re.compile(r"test-census-subject"),
    "a changed CLI regenerates the surface": re.compile(r"docgen\.py surface"),
    "a new sprint verb is in its help": re.compile(r"help/sprint\.md"),
    "a test's git call is confined": re.compile(r"gitutil\.git_env\(\)"),
    "a scrubbing script registers": re.compile(r"SCRUB_SITES"),
    "a reference at its ceiling cuts a line": re.compile(r"line (budget|ceiling)", re.I),
    "a fragment opens with its section": re.compile(r"<!-- section:"),
    "self-check rulings are bare": re.compile(r"TRUE, FALSE or UNVERIFIABLE"),
    "tests never touch a real harness store": re.compile(r"harness store", re.I),
}


def passage(name: str, start: str, end: str) -> str:
    """The text of reference `name` from the first `start` match up to the next `end` match, or
    "" when either is missing."""
    text = (SKILL / name).read_text(encoding="utf-8")
    m = re.search(rf"({start}.*?)(?={end})", text, re.M | re.S)
    return m.group(1) if m else ""


class SpawnSiteTests(unittest.TestCase):

    def _sites(self) -> dict[str, str]:
        got = {label: passage(*spec) for label, spec in SPAWN_SITES.items()}
        for label, text in got.items():
            self.assertTrue(text, f"{label}: the spawn passage is not where SPAWN_SITES says")
        return got

    def test_every_spawn_site_names_the_lean_definition(self) -> None:
        """AC1. MUTANTS: reference-epic.md's wave example (or any Agent call in the three files)
        spawning `general-purpose`; the Build step not naming `sdlc-builder`, or the Review step
        `sdlc-reviewer`; a site's fallback sentence dropped; the template's fallback not naming
        Codex CLI, or not saying Copilot CLI and OpenCode keep their own."""
        sites = self._sites()
        for name in sorted({spec[0] for spec in SPAWN_SITES.values()}):
            with self.subTest(file=name):
                spawned = SUBAGENT_TYPE.findall((SKILL / name).read_text(encoding="utf-8"))
                self.assertEqual([], [t for t in spawned if t not in LEAN],
                                 f"{name} spawns a definition other than the lean two")
        for label, text in sites.items():
            flat = " ".join(text.split())
            with self.subTest(site=label):
                for agent in SPAWNS[label]:
                    self.assertRegex(flat, rf"`{agent}`|subagent_type=\"{agent}\"",
                                     f"{label} does not spawn {agent}")
                self.assertRegex(flat, FALLBACK, f"{label} names no general-purpose fallback")
        template = " ".join(sites["reference-agent-prompt-template.md"].split())
        self.assertRegex(template, r"no agent config \(Codex CLI\)")
        self.assertRegex(template, r"Copilot CLI and OpenCode keep their own")

    def test_the_wave_launches_its_first_agent_first(self) -> None:
        """AC2. MUTANTS: the Build step launching the wave in one message, or dropping the
        first-alone clause or the warm-prefix reason; reference-epic.md's example back to one
        message with every Agent call, or its later calls not marked as sent after the first has
        started."""
        sites = self._sites()
        build = " ".join(sites["reference-sprint.md Build step"].split())
        self.assertRegex(build, r"launches its first agent alone and the rest after it has started")
        self.assertRegex(build, r"warm shared prefix")
        example = sites["reference-epic.md wave example"]
        for label, text in (("Build step", build), ("epic example", example)):
            with self.subTest(site=label):
                self.assertNotRegex(text, r"(?i)\b(single|one) message\b")
        lines = example.splitlines()
        calls = [n for n, line in enumerate(lines) if "Agent(" in line]
        self.assertGreaterEqual(len(calls), 2, "the example launches fewer than two agents")
        self.assertRegex(" ".join(lines[calls[0] + 1:calls[1]]), r"after the first has started",
                         "the example's second agent is not sent after the first has started")

    def test_the_lane_brief_carries_the_builder_traps(self) -> None:
        """AC3. MUTANTS: a trap filed only in the cross-project registry (`lessons/`), which no
        lane brief reads; its class injected at plan or review but not build; its class pushed
        past the build digest's cap. Each leaves its rule out of the exported lane file."""
        sys.path.insert(0, str(SKILL / "scripts"))
        import sprint  # noqa: PLC0415 - the writer `sprint plan --export-lanes` drives
        with tempfile.TemporaryDirectory() as tmp:
            [path] = sprint._write_lane_worklists([["US1132"]], tmp, REPO)
            lane = Path(path).read_text(encoding="utf-8")
        carried = " ".join(line[1:].strip() for line in lane.splitlines() if line.startswith("#"))
        self.assertIn("Lessons for build", carried)
        missing = [trap for trap, rule in BUILDER_TRAPS.items() if not rule.search(carried)]
        self.assertEqual([], missing, "the lane brief's lessons block omits these builder traps")


class RenderedAgentTests(unittest.TestCase):
    """`init` writes the agents in each selected harness's native format, keeps a file the user
    edited, and names no model."""

    def _project(self, config_text: str) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / "sdlc-studio").mkdir()
        (root / "sdlc-studio" / ".config.yaml").write_text(config_text, encoding="utf-8")
        return root

    def _init(self, root: Path) -> dict:
        sys.path.insert(0, str(SKILL / "scripts"))
        import init  # noqa: PLC0415
        return init.init(root)

    def test_only_selected_harnesses_are_written(self) -> None:
        """US1478 AC1. A project selecting Codex and Copilot gets both agents under
        `.codex/agents/` and `.github/agents/`, no other harness folder, and `.claude/agents`
        as before; a project selecting none gets none. MUTANTS: every harness written; a
        selected harness skipped."""
        root = self._project("agents:\n  harnesses: [codex, copilot]\n")
        self._init(root)
        for name in ("sdlc-builder", "sdlc-reviewer"):
            self.assertTrue((root / ".codex" / "agents" / f"{name}.toml").is_file())
            self.assertTrue((root / ".github" / "agents" / f"{name}.agent.md").is_file())
            self.assertTrue((root / ".claude" / "agents" / f"{name}.md").is_file())
        for folder in (".gemini", ".opencode"):
            self.assertFalse((root / folder).exists(), folder)
        bare = self._project("{}\n")
        self._init(bare)
        for folder in (".codex", ".gemini", ".opencode", ".github"):
            self.assertFalse((bare / folder).exists(), folder)

    def _rerun(self, root: Path) -> dict:
        import init  # noqa: PLC0415
        return init.write_rendered_agents(root)

    def _stale(self, path: Path) -> None:
        """Make `path` an older render: body changed, marker re-hashed to match as an older
        init would have left it."""
        import init  # noqa: PLC0415
        text = path.read_text(encoding="utf-8")
        m = init._MARKER_RE.search(text)
        body = text[:m.start()] + text[m.end():] + "old\n"
        harness = "codex" if path.suffix == ".toml" else "md"
        path.write_text(init._stamp(body, harness), encoding="utf-8")

    def test_rerun_refreshes_its_own_file_and_keeps_an_edited_one(self) -> None:
        """US1478 AC2. After a second run a file init wrote and nobody touched is rewritten
        from the source, and an edited one is unchanged and named as kept. MUTANTS: the edited
        file overwritten; the untouched file never refreshed; the kept file not named; no
        marker written after a write."""
        root = self._project("agents:\n  harnesses: [gemini, opencode, codex]\n")
        self._init(root)
        untouched = root / ".gemini" / "agents" / "sdlc-builder.md"
        stale_toml = root / ".codex" / "agents" / "sdlc-builder.toml"
        edited = root / ".opencode" / "agents" / "sdlc-reviewer.md"
        sibling = root / ".opencode" / "agents" / "sdlc-builder.md"
        for path in (untouched, stale_toml, sibling, edited):
            self.assertRegex(path.read_text(encoding="utf-8"),
                             r"sdlc-studio:generated sha256=[0-9a-f]{64}")
        self.assertFalse((root / "sdlc-studio" / ".local" / "rendered-agents.json").exists())
        self._stale(untouched)
        self._stale(stale_toml)
        edited.write_text(edited.read_text(encoding="utf-8") + "my own line\n", encoding="utf-8")
        mine = edited.read_text(encoding="utf-8")
        before = sibling.read_text(encoding="utf-8")
        result = self._rerun(root)
        self.assertNotIn("old", untouched.read_text(encoding="utf-8"))
        self.assertNotIn("old", stale_toml.read_text(encoding="utf-8"))
        self.assertEqual(mine, edited.read_text(encoding="utf-8"))
        self.assertEqual([".opencode/agents/sdlc-reviewer.md"], result["kept"])
        self.assertIn(".gemini/agents/sdlc-builder.md", result["refreshed"])
        self.assertEqual(before, sibling.read_text(encoding="utf-8"))

    def test_fresh_clone_with_no_local_state_still_refreshes_and_keeps(self) -> None:
        """A checkout with no `.local` at all refreshes an outdated generated file and keeps an
        edited or unmarked one, because each file carries its own marker. MUTANTS: the
        decision read from `.local`; a markerless file refreshed; an edit under a valid marker
        refreshed."""
        root = self._project("agents:\n  harnesses: [gemini, copilot, opencode]\n")
        self._init(root)
        shutil.rmtree(root / "sdlc-studio" / ".local", ignore_errors=True)
        outdated = root / ".gemini" / "agents" / "sdlc-builder.md"
        self._stale(outdated)
        edited = root / ".github" / "agents" / "sdlc-builder.agent.md"
        edited.write_text(edited.read_text(encoding="utf-8") + "mine\n", encoding="utf-8")
        unmarked = root / ".opencode" / "agents" / "sdlc-builder.md"
        unmarked.write_text("no marker here\n", encoding="utf-8")
        result = self._rerun(root)
        self.assertNotIn("old", outdated.read_text(encoding="utf-8"))
        self.assertIn(".gemini/agents/sdlc-builder.md", result["refreshed"])
        self.assertEqual({".github/agents/sdlc-builder.agent.md",
                          ".opencode/agents/sdlc-builder.md"}, set(result["kept"]))
        self.assertEqual("no marker here\n", unmarked.read_text(encoding="utf-8"))
        self.assertFalse((root / "sdlc-studio" / ".local" / "rendered-agents.json").exists())

    def test_a_rerun_with_nothing_changed_writes_nothing_and_names_nothing(self) -> None:
        """Positive control: an untouched, current file is neither refreshed nor kept."""
        root = self._project("agents:\n  harnesses: [codex]\n")
        self._init(root)
        result = self._rerun(root)
        self.assertEqual([], result["created"] + result["refreshed"] + result["kept"])

    def test_cmd_run_names_a_kept_file_in_its_output(self) -> None:
        """The text a user sees names the kept file. MUTANT: the kept line dropped."""
        root = self._project("agents:\n  harnesses: [codex]\n")
        self._init(root)
        path = root / ".codex" / "agents" / "sdlc-reviewer.toml"
        path.write_text(path.read_text(encoding="utf-8") + "# mine\n", encoding="utf-8")
        sys.path.insert(0, str(SKILL / "scripts"))
        import init  # noqa: PLC0415
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            init.main(["run", "--root", str(root)])
        self.assertIn(".codex/agents/sdlc-reviewer.toml kept - you edited it", out.getvalue())

    def test_a_bare_string_harness_selects_that_harness_and_a_scalar_none(self) -> None:
        """`agents.harnesses: codex` selects codex; a non-list, non-string value selects none.
        MUTANT: the bare-string branch treated as none."""
        sys.path.insert(0, str(SKILL / "scripts"))
        import init  # noqa: PLC0415
        self.assertEqual(["codex"], init.selected_harnesses(self._project("agents:\n  harnesses: codex\n")))
        self.assertEqual([], init.selected_harnesses(self._project("agents:\n  harnesses: 7\n")))

    def test_dry_run_writes_no_rendered_file(self) -> None:
        """A dry run reports the file as created and writes none. MUTANT: dry run writes."""
        root = self._project("agents:\n  harnesses: [codex]\n")
        sys.path.insert(0, str(SKILL / "scripts"))
        import init  # noqa: PLC0415
        result = init.write_rendered_agents(root, dry_run=True)
        self.assertEqual(2, len(result["created"]))
        self.assertFalse((root / ".codex").exists())

    def test_single_model_harness_writes_agents_without_a_model(self) -> None:
        """US1478 AC3. Copilot on grok-4.7 with routing off and no tier map: init returns,
        writes the agents with no model field and no vendor model id, and the two pages say so.
        MUTANTS: a model field written; a refusal raised for want of a tier map; a page's
        sentence dropped."""
        root = self._project("agents:\n  harnesses: [copilot]\nmodel: grok-4.7\n")
        result = self._init(root)
        self.assertEqual([], result["unwritable"])
        for name in ("sdlc-builder", "sdlc-reviewer"):
            text = (root / ".github" / "agents" / f"{name}.agent.md").read_text(encoding="utf-8")
            head = text.split("\n---\n")[0]
            self.assertNotRegex(head, r"(?im)^model\s*:")
            self.assertNotRegex(text, r"claude-(opus|sonnet|haiku|fable)|gpt-\d|gemini-\d")
        for page in ("reference-config.md", "docs/harnesses.md"):
            base = SKILL if page.startswith("reference") else REPO
            body = " ".join((base / page).read_text(encoding="utf-8").split())
            self.assertIn("names no model", body, page)


if __name__ == "__main__":
    unittest.main()
