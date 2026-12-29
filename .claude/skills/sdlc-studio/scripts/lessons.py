#!/usr/bin/env python3
"""SDLC Studio lessons manager (both tiers).

Two lesson tiers (see help/lessons.md and reference-agentic-lessons.md):

  Project tier  `sdlc-studio/retros/LESSONS.md` in the consuming project, committed -
                the DEFAULT tier: agentic-wave failure memory for this repo,
                reverse-chronological `## L-NNNN:` entries.
  Skill tier    the skill's own `lessons/` folder - durable, generalisable
                `LL{NNNN}-{slug}.md` lessons indexed in `_index.md`. Reached
                with `--global`, the deliberate promotion, never the reflex.
  Class store   `sdlc-studio/lessons.jsonl`, committed: one row per failure CLASS,
                fed by the retro's classed Try items (`retro.py extract`). A repeat
                is a hit on its class, and the plan, build and review outputs carry
                the active classes injected at that phase (`phase_digest`).
                The two prose tiers above are kept as history.

`add --global` only ever writes where git will actually hold the file: the lessons
registry it appends to must be version-controlled (not merely sitting inside a work
tree - a gitignored vendored install passes that and is still invisible to git). An
installed or vendored copy is a deployment artefact, replaced wholesale by the next
skill update, so a lesson authored there is deleted; the write is refused rather than
falsely reported. Set `skill_source_repo` in the project's `sdlc-studio/.config.yaml`
to give `--global` the skill SOURCE checkout to write to.

Subcommands:
  list        Print project-tier lessons (newest first); --global for the skill tier.
  add         Append a project-tier entry, stamped with a validity horizon; --global
              promotes into the skill tier (next LL id, file from _template.md, index
              row appended).
  prune       Drop project-tier entries tied to old epics.
  recall      Surface skill-tier lessons matching tags or a query; --all searches
              both tiers.
  revalidate  List open lessons with their horizon; --close / --extend / --stamp them;
              --unjudged-since lists the open ones no pass has judged since a date.
  summary     Regenerate the committed LESSONS-SUMMARY.md, the digest read at sprint start.

The close loop is a mechanism, not doctrine: `summary` is DERIVED output of the lessons log,
so `gate --require-retro` (the sprint-close gate) recomputes the digest and fails loud when
the committed summary no longer matches, or when an open lesson has passed its validity
horizon without being closed or extended. What reaches the plan an agent reads at sprint start
is the class store's plan phase (`phase_digest`), or the bundled seed while a project has none.

Output: text by default, or JSON with --format json.
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import os
import posixpath
import re
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import outside_text, sdlc_md  # noqa: E402
# The family root resolver, not a second path-joining idiom: `resolve_root` honours a root
# the caller NAMED and discovers upward from the family default `.`, `under_root` anchors a
# relative path on the result. Reached through the module, per the monkeypatch rule.
import verify_ac  # noqa: E402  (sibling)

#: The project-tier log, COMMITTED beside the summary built from it. It lived in the
#: gitignored `.local/`, so it existed only on the machine that wrote it, while the committed
#: summary was regenerated from it by every close: on any other machine the close rebuilt the
#: digest from an empty log, and one repository's 441 lessons were a single close away from
#: becoming three. A record kept in a gitignored working directory is not a record.
DEFAULT_PROJECT_FILE = "sdlc-studio/retros/LESSONS.md"
#: Where the log lived before it was committed. Read only to move it, once, to DEFAULT_PROJECT_FILE.
LEGACY_PROJECT_FILE = "sdlc-studio/.local/lessons.md"
DEFAULT_SUMMARY_FILE = "sdlc-studio/retros/LESSONS-SUMMARY.md"
SKILL_LESSONS_DIR = Path(__file__).resolve().parent.parent / "lessons"
# How long a project lesson stays valid before it must be re-validated (closed or extended).
# Override per project with `lessons.validity_days` in sdlc-studio/.config.yaml.
DEFAULT_VALIDITY_DAYS = 90
VALIDITY_DAYS_KEY = "lessons.validity_days"
SOURCE_REPO_KEY = "skill_source_repo"
RUNNING_SKILL = "the running skill"
# Repo-only files a release is cut from: present in the sdlc-studio SOURCE checkout, absent
# from every installed or vendored copy of the skill payload.
SOURCE_MARKERS = ("install.sh", "tools/validate_skill.py")

PROJECT_ENTRY_RE = re.compile(r"^##\s+(L-\d{4}):\s*(.+?)\s*$")
#: The full-width marks markdownlint's MD026 refuses with its default settings, which the shared
#: heading helper (`sdlc_md.heading_title`) does not strip; its ASCII set covers the rest.
FULL_WIDTH_PUNCTUATION = "\u3002\uff0c\uff1b\uff1a\uff01"
#: How an elided lesson title ends in its heading: MD026 does not count it as punctuation.
ELLIPSIS = "\u2026"
FIELD_BULLET_RE = re.compile(r"^-\s+\*\*([^*]+):\*\*\s*(.*)$")
# A rendered digest line, read back out of LESSONS-SUMMARY.md: `- **L-0001: title** - gist`.
# The bold delimiters make the split unambiguous even when the gist itself contains " - ".
SUMMARY_LINE_RE = re.compile(r"^-\s+\*\*(L-\d{4}):\s*(.+?)\*\*\s*(?:-\s*(.*))?$")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
#: The bullet `revalidate --extend` writes: `- **Revalidated:** <date> - <reason>`, the latest
#: judgement that the lesson still holds. Without it an extension made after a check against the
#: tree reads exactly like a horizon moved with no judgement at all.
REVALIDATED_FIELD = "Revalidated"
#: `--range L-NNNN:L-NNNN`, both ends inclusive.
LESSON_RANGE_RE = re.compile(r"^(L-\d{4}):(L-\d{4})$")
INDEX_ROW_RE = re.compile(
    r"^\|\s*\[(LL\d{4})\]\(([^)]+)\)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*$"
)
LL_FILE_RE = re.compile(r"^LL(\d{4})-")

PROJECT_HEADER = """# Project Lessons

**Last Updated:** {date}

<!-- Append new entries at the top. Keep each entry under 10 lines. -->
"""


# -----------------------------------------------------------------------------
# Project tier
# -----------------------------------------------------------------------------


def parse_project_lessons(text: str, entry_re: re.Pattern = PROJECT_ENTRY_RE) -> list[dict]:
    """Entries from a project lessons file, in file order (newest first).

    `entry_re` is the heading an entry opens with, its id and title as groups 1 and 2. It
    defaults to the lessons log's `## L-NNNN:`; another log in the same shape (a persona's
    memory, `## M-NNNN:`) passes its own, so one parser reads both and their fields agree."""
    entries: list[dict] = []
    current: dict | None = None
    body: list[str] = []
    for line in text.splitlines():
        m = entry_re.match(line)
        if m:
            if current:
                current["body"] = "\n".join(body).strip()
                entries.append(current)
            current = {"id": m.group(1), "title": heading_title(m.group(2)), "fields": {}}
            body = []
            continue
        if current is None:
            continue
        body.append(line)
        f = FIELD_BULLET_RE.match(line)
        if f:
            current["fields"][f.group(1).strip().lower()] = f.group(2).strip()
    if current:
        current["body"] = "\n".join(body).strip()
        entries.append(current)
    return entries


def heading_title(title: str) -> str:
    """A lesson's title as its `## L-NNNN:` heading carries it: without the trailing punctuation
    markdownlint's MD026 refuses (on by default), so the committed log passes a markdown lane that
    enforces it. The body keeps the whole sentence.

    Built on `sdlc_md.heading_title`, the one definition of a heading made from prose, rather
    than a copy of it: that collapses whitespace and strips the trailing ASCII punctuation (`?`
    included, which MD026 allows). This adds the full-width marks MD026 also refuses, and repeats
    until nothing more comes off, so `Try this: !` loses both marks and the result is the same
    however often it is applied. An elided title keeps its marker as an ellipsis character,
    which MD026 accepts, so a heading cut mid-sentence still says it was cut. Titles are read back
    through this too, so a log written before it, whose headings end in their sentence's full
    stop, holds the same titles and does not churn."""
    text = " ".join(str(title).split())
    elided = text.endswith(("...", ELLIPSIS))
    if elided:
        text = text[:-3] if text.endswith("...") else text[:-1]
    while True:
        cut = sdlc_md.heading_title(text).rstrip(FULL_WIDTH_PUNCTUATION)
        if cut == text:
            break
        text = cut
    return text + ELLIPSIS if elided and text else text


def project_header_of(text: str, entry_re: re.Pattern = PROJECT_ENTRY_RE) -> str:
    """Everything before the first entry heading (the file header); `entry_re` as in
    `parse_project_lessons`."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if entry_re.match(line):
            return "\n".join(lines[:i]).rstrip() + "\n"
    return text.rstrip() + "\n" if text.strip() else ""


def refresh_last_updated(header: str) -> str:
    """Set the header's `**Last Updated:**` line to today when present (the PROJECT_HEADER template
    always carries it); a header without the line is returned unchanged."""
    today = sdlc_md.now_date()
    if "**Last Updated:**" in header:
        return re.sub(r"\*\*Last Updated:\*\*.*", f"**Last Updated:** {today}", header)
    return header


def render_entry(entry: dict) -> str:
    """One project-tier entry back as markdown."""
    out = [f"## {entry['id']}: {heading_title(entry['title'])}", ""]
    if entry["body"]:
        out.append(entry["body"])
    return "\n".join(out).rstrip() + "\n"


def write_project_file(path: Path, header: str, entries: list[dict]) -> None:
    """Rewrite the lessons file: refreshed header, then entries newest first."""
    parts = [refresh_last_updated(header).rstrip() + "\n"]
    parts.extend("\n" + render_entry(e) for e in entries)
    path.parent.mkdir(parents=True, exist_ok=True)
    sdlc_md.atomic_write(path, "".join(parts))


def next_project_id(entries: list[dict]) -> str:
    """Next free L-NNNN, scanning existing entry IDs for the maximum."""
    nums = [sdlc_md.id_number(e["id"]) or 0 for e in entries]
    return f"L-{(max(nums) if nums else 0) + 1:04d}"


# -----------------------------------------------------------------------------
# Skill tier
# -----------------------------------------------------------------------------


def parse_index_rows(index_path: Path) -> list[dict]:
    """Lesson rows from the skill tier's `_index.md` table."""
    rows: list[dict] = []
    if not index_path.is_file():
        return rows
    for line in index_path.read_text(encoding="utf-8").splitlines():
        m = INDEX_ROW_RE.match(line)
        if m:
            rows.append({
                "id": m.group(1),
                "file": m.group(2),
                "title": m.group(3),
                "tags": [t.strip() for t in m.group(4).split(",") if t.strip()],
            })
    return rows


def next_global_id(lessons_dir: Path) -> str:
    """Next free LL{NNNN}, scanning existing LL files for the maximum."""
    nums = [0]
    for p in sdlc_md.walk_glob(lessons_dir, "LL*.md"):
        m = LL_FILE_RE.match(p.name)
        if m:
            nums.append(int(m.group(1)))
    return f"LL{max(nums) + 1:04d}"


PLACEHOLDER_RE = re.compile(r"\{\{.*?\}\}", re.DOTALL)
_FILLED_PREFIXES = ("id:", "title:", "tags:", "added:", "origin:", "**Lesson.**")
SECTION_LABEL_RE = re.compile(r"^\*\*[^*]+\*\*$")
# A backtick fence is read as a block first, so its body may hold blank lines; only an inline
# span stops at a blank line. A fence closes on the first later line of at least as many
# backticks, so an empty fence closes on the line straight after its opener.
_FENCE_OPEN_RE = re.compile(r"[ ]{0,3}(`{3,})([^`\n]*)\n")
_FENCE_CLOSE_RE = re.compile(r"[ ]{0,3}(`{3,})[ \t]*")
_INLINE_SPAN_RE = re.compile(
    r"(?<![`\\])(?P<tick>`+)(?!`)(?:(?!\n[ \t]*\n).)+?(?<!`)(?P=tick)(?!`)", re.DOTALL)


def _code_spans(content: str) -> list[tuple[int, int, str, str]]:
    """The code spans of `content`, left to right, each as (start, end, info, code).

    A span is a backtick fence or an inline span, whichever opens first; at the same offset the
    fence wins. `info` is a fence's info string, which is prose rather than code, and is empty
    for an inline span; `code` is the text the span quotes. A fence whose opener has no closing
    line is found in constant time from the longest closing line below it, so the scan is
    linear in the number of lines however many fences are left unclosed.
    """
    lines = content.split("\n")
    starts, offset = [], 0
    for line in lines:
        starts.append(offset)
        offset += len(line) + 1
    closer = [len(m.group(1)) if (m := _FENCE_CLOSE_RE.fullmatch(line)) else 0 for line in lines]
    longest_below = [0] * (len(lines) + 1)
    for i in range(len(lines) - 1, -1, -1):
        longest_below[i] = max(closer[i], longest_below[i + 1])
    spans: list[tuple[int, int, str, str]] = []
    pos, row = 0, 0
    inline = _INLINE_SPAN_RE.search(content)
    while True:
        while row < len(lines) and starts[row] < pos:
            row += 1
        fence = None
        while row < len(lines) and not (inline and starts[row] > inline.start()):
            opener = _FENCE_OPEN_RE.match(content, starts[row])
            if opener and longest_below[row + 1] >= len(opener.group(1)):
                fence = opener
                break
            row += 1
        if fence:
            width, close = len(fence.group(1)), row + 1
            while closer[close] < width:
                close += 1
            end = starts[close] + len(lines[close])
            spans.append((starts[row], end, fence.group(2), content[fence.end():starts[close]]))
        elif inline:
            end = inline.end()
            spans.append((inline.start(), end, "", inline.group(0)))
        else:
            return spans
        pos = end
        if inline and inline.start() < end:
            inline = _INLINE_SPAN_RE.search(content, end)


def _outside_code(content: str) -> str:
    """`content` less every code span, keeping each fence's info string, which is not code."""
    kept, pos = [], 0
    for start, end, info, _ in _code_spans(content):
        kept += [content[pos:start], info]
        pos = end
    return "".join(kept) + content[pos:]


def unfilled_placeholders(content: str, template: str) -> list[str]:
    """The `{{...}}` placeholders in `content` that mark a section left unfilled.

    A placeholder inside a code span, which includes a triple-backtick fence, is a quotation of
    template syntax and passes, unless it is one of the template's own placeholders: those are
    refused wherever they appear. Every placeholder outside a code span is refused, as is one in
    a fence's info string, in a tilde fence or in an indented code block, which are not read as
    code here. A triple-backtick fence is read as one block, blank lines included, up to a
    closing line of at least as many backticks; a fence with no such line is not code. An
    inline span does not cross a blank line and does not open at a backslash-escaped backtick.
    """
    own = {" ".join(m.split()) for m in PLACEHOLDER_RE.findall(template)}
    found = PLACEHOLDER_RE.findall(_outside_code(content))
    for _, _, _, code in _code_spans(content):
        found.extend(m for m in PLACEHOLDER_RE.findall(code) if " ".join(m.split()) in own)
    return found


def _kept_template_blocks(template: str) -> list[str]:
    """The template's blank-line separated blocks, less every HTML comment, bare section
    label and block that holds a `{{placeholder}}`; the frontmatter and Lesson lines stay."""
    blocks: list[list[str]] = [[]]
    for line in re.sub(r"<!--.*?-->", "", template, flags=re.DOTALL).splitlines():
        if line.strip():
            blocks[-1].append(line)
        elif blocks[-1]:
            blocks.append([])
    kept = []
    for block in blocks:
        if not block:
            continue
        text = "\n".join(block)
        if SECTION_LABEL_RE.match(text.strip()):
            continue
        if PLACEHOLDER_RE.search(text) and not any(ln.startswith(_FILLED_PREFIXES) for ln in block):
            continue
        kept.append(text)
    return kept


def render_global_lesson(template: str, id_: str, title: str, tags: list[str],
                         body: str, origin: str, date: str) -> str:
    """Fill `_template.md` for a new skill-tier lesson.

    Fills the frontmatter and the Lesson paragraph and omits every other section: a
    section the author did not supply is left out, never written as a `{{placeholder}}`.
    """
    out: list[str] = []
    for block in _kept_template_blocks(template):
        for line in block.splitlines():
            if line.startswith("id:"):
                out.append(f"id: {id_}")
            elif line.startswith("title:"):
                out.append(f"title: {title}")
            elif line.startswith("tags:"):
                out.append(f"tags: [{', '.join(tags)}]")
            elif line.startswith("added:"):
                out.append(f"added: {date}")
            elif line.startswith("origin:"):
                out.append(f"origin: {origin}")
            elif line.startswith("**Lesson.**"):
                out.append(f"**Lesson.** {body}")
            else:
                out.append(line)
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def append_index_row(index_path: Path, id_: str, filename: str, title: str,
                     tags: list[str]) -> None:
    """Append a lesson row to the `_index.md` table (after the last row)."""
    row = f"| [{id_}]({filename}) | {title} | {', '.join(tags)} |"
    lines = index_path.read_text(encoding="utf-8").splitlines()
    last_row = None
    separator = None
    for i, line in enumerate(lines):
        if INDEX_ROW_RE.match(line):
            last_row = i
        elif separator is None and re.match(r"^\|\s*-{3,}", line.replace(" ", "")):
            separator = i
    anchor = last_row if last_row is not None else separator
    if anchor is None:
        raise ValueError(f"no lessons table found in {index_path}")
    lines.insert(anchor + 1, row)
    sdlc_md.atomic_write(index_path, "\n".join(lines) + "\n")


# -----------------------------------------------------------------------------
# Skill tier: a tracked destination, or nothing
# -----------------------------------------------------------------------------


class ResolveError(Exception):
    """The skill-tier destination could not be resolved to a real lessons registry."""


def _git(args: list[str], cwd: Path) -> subprocess.CompletedProcess | None:
    """Run git in `cwd`, or None when it cannot be run at all."""
    # Scrub repo-redirecting env: a run from inside another repo's hook would otherwise make
    # git answer for THAT repo, not for the destination directory.
    env = {k: v for k, v in os.environ.items()
           if k not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE")}
    try:
        return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True,
                              timeout=10, env=env, check=False)
    except (OSError, subprocess.SubprocessError):
        return None


def _git_ok(args: list[str], cwd: Path) -> bool:
    """True when git ran and exited 0."""
    proc = _git(args, cwd)
    return proc is not None and proc.returncode == 0


def untracked_reason(lessons_dir: Path) -> str | None:
    """Why a lesson written into `lessons_dir` would not survive, or None when git holds it.

    Work-tree MEMBERSHIP is not enough: a gitignored directory inside a work tree passes
    `rev-parse --is-inside-work-tree` while git never sees a single file in it, so the next
    update deletes the lesson exactly as an install would. The proof that git will hold the
    write is that git already holds the registry the write joins - the `_index.md` this
    lesson's row is appended to must be in the index. Anything unprovable (git absent, git
    erroring) counts as unheld: the write is refused, never reported as a success it cannot
    stand behind.
    """
    if not lessons_dir.is_dir():
        return f"{lessons_dir} does not exist"
    inside = _git(["rev-parse", "--is-inside-work-tree"], lessons_dir)
    if inside is None or inside.returncode != 0 or inside.stdout.strip() != "true":
        return "it is not inside a git work tree"
    if _git_ok(["check-ignore", "-q", "."], lessons_dir):
        return ("git ignores it (a gitignore rule matches the directory), so a file written "
                "there is invisible to git")
    if not _git_ok(["ls-files", "--error-unmatch", "_index.md"], lessons_dir):
        return (f"git does not track its registry ({lessons_dir / '_index.md'}), so a lesson "
                "written beside it is not version-controlled either")
    return None


def ignored_reason(repo_root: Path, rel: str) -> str | None:
    """Why a file written at `rel` under `repo_root` would never reach git, or None when git
    would see it. The reason names the ignore rule that matches (its source file, line and
    pattern), so the operator can see what to change. Unprovable counts as unheld: outside a
    work tree, or with git unable to run, the reason says so rather than passing."""
    root = Path(repo_root)
    inside = _git(["rev-parse", "--is-inside-work-tree"], root)
    if inside is None or inside.returncode != 0 or inside.stdout.strip() != "true":
        return f"{root} is not inside a git work tree, so nothing written there is committed"
    proc = _git(["check-ignore", "-v", "--no-index", "--", rel], root)
    if proc is None:
        return "git could not be run to prove the file would be committed"
    if proc.returncode == 0:
        rule = proc.stdout.strip().split("\t", 1)[0] or "a gitignore rule"
        return (f"git ignores {rel} (rule {rule}), so a learning written there is never "
                "committed; remove the rule or commit the directory")
    return None


def is_tracked_destination(lessons_dir: Path) -> bool:
    """True when git version-controls the lessons registry in `lessons_dir`."""
    return untracked_reason(Path(lessons_dir)) is None


def is_skill_source_checkout(lessons_dir: Path) -> bool:
    """True when `lessons_dir` is the registry of an sdlc-studio SOURCE checkout - the repo a
    release is cut from - rather than a copy vendored into some other project.

    A vendored install (`install.sh --local` puts one inside the consuming project's work
    tree) can be a perfectly tracked git directory, and committing a lesson into it still
    ships that lesson with no release at all, and the next install replaces the folder. Only
    the source repo carries the repo-only release machinery, so that is what is checked.
    """
    top = _git(["rev-parse", "--show-toplevel"], lessons_dir)
    if top is None or top.returncode != 0:
        return False
    root = Path(top.stdout.strip())
    if not all((root / marker).is_file() for marker in SOURCE_MARKERS):
        return False
    try:
        canonical = root / ".claude" / "skills" / "sdlc-studio" / "lessons"
        return lessons_dir.resolve() == canonical.resolve()
    except OSError:
        return False


def resolve_global_dir(explicit: str | None, repo_root) -> tuple[Path, str]:
    """The skill-tier lessons directory to write to, plus a label naming where it came from.

    Order: an explicit `--lessons-dir`; then the project's `skill_source_repo` config key
    (the skill source checkout, which is version-controlled); then the running skill's own
    `lessons/` folder - which is the INSTALLED copy in normal use, and is caught by the
    tracked-destination guard.
    """
    if explicit:
        return Path(explicit).expanduser(), "--lessons-dir"
    configured = sdlc_md.project_override(repo_root, SOURCE_REPO_KEY)
    if configured:
        base = Path(str(configured)).expanduser()
        for cand in (base / ".claude" / "skills" / "sdlc-studio" / "lessons",
                     base / "lessons", base):
            if (cand / "_index.md").is_file():
                return cand, SOURCE_REPO_KEY
        raise ResolveError(
            f"{SOURCE_REPO_KEY} is set to {base}, but no lessons registry (a directory with "
            "an _index.md) was found under it. Point it at the root of your sdlc-studio "
            "source checkout.")
    return SKILL_LESSONS_DIR, RUNNING_SKILL


def refusal(lessons_dir: Path, source: str, reason: str) -> str:
    """The refusal: where the write was aimed, why it would not survive, and how to fix it."""
    return (
        f"error: refusing to write a skill-tier lesson into {lessons_dir}\n"
        f"  Source: {source}.\n"
        f"  Why: {reason}. The lesson would be lost with nothing to warn you.\n"
        "  Remedies:\n"
        "    1. Record it as a PROJECT lesson (drop --global). That is the default tier and "
        f"the right\n       home for most lessons: {DEFAULT_PROJECT_FILE}.\n"
        "    2. Promote deliberately: point the project at the skill SOURCE checkout in "
        "sdlc-studio/.config.yaml\n"
        f"         {SOURCE_REPO_KEY}: /path/to/sdlc-studio\n"
        "       then re-run; the lesson lands in a version-controlled file that `git status` "
        "shows, and\n       ships with the next skill release once committed.\n"
        "    3. Or pass that checkout directly: "
        "--lessons-dir <checkout>/.claude/skills/sdlc-studio/lessons"
    )


NOT_SOURCE_REASON = (
    "it is the running skill's own lessons/ folder and that is not an sdlc-studio source "
    "checkout, so it is an installed or vendored copy - the next skill update replaces the "
    "folder wholesale, and a commit there ships the lesson with no release"
)


# -----------------------------------------------------------------------------
# Subcommands
# -----------------------------------------------------------------------------


def cmd_list(args: argparse.Namespace) -> int:
    """Print lessons: project tier by default, skill tier with --global."""
    if args.global_:
        rows = parse_index_rows(Path(args.lessons_dir or SKILL_LESSONS_DIR) / "_index.md")
        if args.format == "json":
            print(json.dumps({"tier": "skill", "lessons": rows, "count": len(rows)},
                             indent=2))
            return 0
        if not rows:
            print("No skill-tier lessons found.")
            return 0
        for r in rows:
            print(f"{r['id']}  {r['title']}  [{', '.join(r['tags'])}]")
        print(f"{len(rows)} lesson(s)")
        return 0
    path = _project_file(args)
    if not path.is_file():
        if args.format == "json":
            print(json.dumps({"tier": "project", "lessons": [], "count": 0}, indent=2))
        else:
            print(f"No lessons recorded yet ({path} does not exist).")
        return 0
    entries = parse_project_lessons(path.read_text(encoding="utf-8"))
    if args.format == "json":
        print(json.dumps({"tier": "project", "lessons": entries,
                          "count": len(entries)}, indent=2))
        return 0
    if not entries:
        print(f"No lessons recorded yet in {path}.")
        return 0
    for e in entries:
        print(f"## {e['id']}: {e['title']}")
        if e["body"]:
            print(e["body"])
        print()
    print(f"{len(entries)} lesson(s), newest first")
    return 0


def resolve_prose(args: argparse.Namespace, keys: tuple[str, ...],
                  required: tuple[str, ...] = ()) -> None:
    """Resolve the subcommand's free-prose fields through the ONE shared loader and put them
    back on `args`, so the rest of the command reads them exactly as before.

    A lesson's body is the field most likely to quote a command, which is precisely what a
    shell eats out of an argument. Raises ValueError when a required field is in neither the
    document nor the flags."""
    import file_finding  # noqa: PLC0415 - the shared prose-fields loader, as elsewhere
    fields = file_finding.resolve_prose_fields(
        getattr(args, "fields_file", None),
        {k: getattr(args, k, None) for k in keys}, allowed=keys)
    for key in keys:
        setattr(args, key, fields.get(key))
    missing = [k for k in required if not str(fields.get(k) or "").strip()]
    if missing:
        raise ValueError(f"no {'/'.join(missing)} - pass --{missing[0]}, or a "
                         f"\"{missing[0]}\" key in the --fields-file document")


def _add_fields_file_arg(sp: argparse.ArgumentParser, example: str) -> None:
    """Declare the non-shell input path on a subparser, spelled the same way everywhere."""
    sp.add_argument("--fields-file", dest="fields_file", metavar="FIELDS.json",
                    help=f"read the prose from a JSON object ({example}) instead of the flags, "
                         f"so text carrying shell metacharacters is stored verbatim rather than "
                         f"interpreted by the shell; `-` reads the document from stdin")


def cmd_add(args: argparse.Namespace) -> int:
    """Append a project-tier entry, or promote to the skill tier with --global."""
    try:
        resolve_prose(args, ("title", "body"), required=("title", "body"))
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    tags = [t.strip() for t in (args.tags or "").split(",") if t.strip()]
    if args.global_:
        try:
            lessons_dir, source = resolve_global_dir(args.lessons_dir, getattr(args, "root", "."))
        except ResolveError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        # Structural checks first (they write nothing), so a malformed registry reports the
        # part that is missing rather than being masked by the survival guard below.
        template_path = lessons_dir / "_template.md"
        index_path = lessons_dir / "_index.md"
        if not template_path.is_file():
            print(f"error: template not found: {template_path}", file=sys.stderr)
            return 1
        if not index_path.is_file():
            print(f"error: index not found: {index_path}", file=sys.stderr)
            return 1
        # Then: nothing is authored until git provably holds the destination...
        reason = untracked_reason(lessons_dir)
        if reason:
            print(refusal(lessons_dir, source, reason), file=sys.stderr)
            return 1
        # ...and, when the destination was not chosen deliberately, until it is the skill
        # SOURCE repo. A vendored copy can be tracked and still reach no release.
        if source == RUNNING_SKILL and not is_skill_source_checkout(lessons_dir):
            print(refusal(lessons_dir, source, NOT_SOURCE_REASON), file=sys.stderr)
            return 1
        id_ = next_global_id(lessons_dir)
        filename = f"{id_}-{sdlc_md.slug(args.title)}.md"
        dest = lessons_dir / filename
        if dest.exists():
            print(f"error: refusing to overwrite {dest}", file=sys.stderr)
            return 1
        origin = args.origin or Path.cwd().name
        template_text = template_path.read_text(encoding="utf-8")
        content = render_global_lesson(
            template_text,
            id_, args.title, tags, args.body, origin, sdlc_md.now_date(),
        )
        refused = unfilled_placeholders(content, template_text)
        if refused:
            outside = PLACEHOLDER_RE.findall(_outside_code(content))
            hint = ("quote template syntax inside a code span" if outside else
                    "a placeholder the lesson template itself carries is refused even inside "
                    "a code span")
            print("error: refusing to write a lesson carrying an unfilled {{...}} placeholder "
                  "(" + hint + "): " + ", ".join(refused), file=sys.stderr)
            return 2
        sdlc_md.atomic_write(dest, content)
        append_index_row(index_path, id_, filename, args.title, tags)
        print(f"Wrote {id_} to {dest} and appended the index row")
        print("git version-controls that registry, so `git status` there shows the lesson; "
              "commit it to ship it with the next skill release.")
        return 0
    path = _project_file(args)
    if path.is_file():
        text = path.read_text(encoding="utf-8")
    else:
        text = PROJECT_HEADER.format(date=sdlc_md.now_date())
    entries = parse_project_lessons(text)
    header = project_header_of(text)
    entry: dict = {"id": next_project_id(entries), "title": args.title, "fields": {}}
    bullets = []
    if args.epic:
        bullets.append(f"- **Epic:** {args.epic}")
    if args.wave is not None:
        bullets.append(f"- **Wave:** {args.wave}")
    if tags:
        bullets.append(f"- **Tags:** {', '.join(tags)}")
    # Every new lesson carries a validity horizon, so the close gate's re-validation step has
    # something to judge and the log cannot silently accrue lessons no one has re-read.
    today = sdlc_md.now_date()
    days = resolve_validity_days(getattr(args, "root", "."), getattr(args, "validity_days", None))
    bullets.append(f"- **Added:** {today}")
    bullets.append(f"- **Review-by:** {add_days(today, days)}")
    body_parts = []
    if bullets:
        body_parts.append("\n".join(bullets))
    if args.body:
        body_parts.append(args.body)
    entry["body"] = "\n\n".join(body_parts)
    write_project_file(path, header, [entry] + entries)
    print(f"Wrote {entry['id']} to {path}")
    return 0


def cmd_prune(args: argparse.Namespace) -> int:
    """Drop project-tier entries tied to epics <= --older, or == --epic."""
    path = _project_file(args)
    if not path.is_file():
        print(f"No lessons file at {path}; nothing to prune.")
        return 0
    text = path.read_text(encoding="utf-8")
    entries = parse_project_lessons(text)
    target = args.older or args.epic
    target_num = sdlc_md.id_number(target)
    if target_num is None:
        print(f"error: '{target}' is not a valid epic ID (expected EP000N)",
              file=sys.stderr)
        return 2

    def drops(e: dict) -> bool:
        epic = e["fields"].get("epic")
        num = sdlc_md.id_number(epic) if epic else None
        if num is None:
            return False
        return num <= target_num if args.older else num == target_num

    dropped = [e for e in entries if drops(e)]
    kept = [e for e in entries if not drops(e)]
    if not dropped:
        print("Nothing to prune.")
        return 0
    write_project_file(path, project_header_of(text), kept)
    for e in dropped:
        epic = e["fields"].get("epic", "?")
        print(f"Pruned {e['id']}: {e['title']} ({epic})")
    print(f"{len(dropped)} pruned, {len(kept)} kept")
    # Pruning deletes lessons on purpose, so the committed digest drops them too: the summary
    # refuses to regenerate over lessons its log lacks, and a pruned lesson is one it lacks.
    summary = _default_summary_out(path)
    removed = drop_from_summary(summary, {e["id"] for e in dropped})
    if removed:
        print(f"dropped {removed} pruned lesson(s) from {summary.name}")
    return 0


def drop_from_summary(summary: Path, ids: set) -> int:
    """Remove the digest lines for `ids` from `summary`, with any hard-wrapped continuation lines.
    Returns how many lessons it removed."""
    if not ids or not summary.is_file():
        return 0
    out, removed, skipping = [], 0, False
    for line in summary.read_text(encoding="utf-8").splitlines():
        m = SUMMARY_LINE_RE.match(line.strip()) or re.match(r"^-\s+\*\*(L-\d{4}):", line.strip())
        if m:
            skipping = m.group(1) in ids
            removed += skipping
        elif not (line[:1].isspace() and line.strip()):
            skipping = False
        if not skipping:
            out.append(line)
    if removed:
        sdlc_md.atomic_write(summary, "\n".join(out) + "\n")
    return removed


def _matches(title: str, tags: list[str], want_tags: list[str], query: str | None) -> bool:
    """Case-insensitive substring match of tags/query against title and tags."""
    hay_title = title.lower()
    hay_tags = [t.lower() for t in tags]
    if want_tags:
        ok = any(w in t for w in want_tags for t in hay_tags)
        if not ok:
            return False
    if query:
        q = query.lower()
        if q not in hay_title and not any(q in t for t in hay_tags):
            return False
    return True


def cmd_recall(args: argparse.Namespace) -> int:
    """Print skill-tier lessons matching --tags/--query (both tiers with --all)."""
    want_tags = [t.strip().lower() for t in (args.tags or "").split(",") if t.strip()]
    rows = parse_index_rows(Path(args.lessons_dir or SKILL_LESSONS_DIR) / "_index.md")
    matches = [
        {**r, "tier": "skill"}
        for r in rows if _matches(r["title"], r["tags"], want_tags, args.query)
    ]
    if args.all:
        path = _project_file(args)
        if path.is_file():
            for e in parse_project_lessons(path.read_text(encoding="utf-8")):
                tags = [t.strip() for t in e["fields"].get("tags", "").split(",") if t.strip()]
                if _matches(e["title"], tags, want_tags, args.query):
                    matches.append({"id": e["id"], "file": str(path),
                                    "title": e["title"], "tags": tags,
                                    "tier": "project"})
    if args.format == "json":
        print(json.dumps({"matches": matches, "count": len(matches)}, indent=2))
        return 0
    if not matches:
        print("No matching lessons.")
        return 0
    for m in matches:
        tier = "" if m["tier"] == "skill" else "  (project tier)"
        print(f"{m['id']}  {m['title']}  [{', '.join(m['tags'])}]  -> {m['file']}{tier}")
    print(f"{len(matches)} match(es)")
    return 0


# -----------------------------------------------------------------------------
# Re-validation + rolling summary
# -----------------------------------------------------------------------------


def is_closed(entry: dict) -> bool:
    """A lesson is closed (no longer valid) when it carries a Status field starting 'Closed'."""
    if entry["fields"].get("status", "").strip().lower().startswith("closed"):
        return True
    # A close written after a star or plus item takes that marker, which the field reader
    # (dash bullets only) does not see, so the body is read for it too.
    return bool(re.search(r"^[*+]\s+\*\*Status:\*\*\s*closed", entry["body"] or "",
                         re.IGNORECASE | re.MULTILINE))


def upsert_field(entry: dict, name: str, value: str) -> None:
    """Set `- **Name:** value` on an entry, in place: replace the existing bullet, or insert
    one at the end of the entry's leading bullet block (so field bullets stay together and a
    prose paragraph never gets a bullet stranded after it)."""
    key = name.strip().lower()
    lines = entry["body"].splitlines() if entry["body"] else []
    bullet = f"- **{name}:** {value}"
    for i, line in enumerate(lines):
        m = FIELD_BULLET_RE.match(line)
        if m and m.group(1).strip().lower() == key:
            lines[i] = bullet
            break
    else:
        last = -1  # end of the leading run of bullets/blanks
        for i, line in enumerate(lines):
            if FIELD_BULLET_RE.match(line):
                last = i
            elif line.strip():
                break
        lines.insert(last + 1, bullet)
        # An entry whose body is a bare paragraph gets its first bullet inserted above prose.
        # Without a blank line the paragraph renders as a lazy continuation of the list item.
        nxt = last + 2
        if nxt < len(lines) and lines[nxt].strip() and not FIELD_BULLET_RE.match(lines[nxt]):
            lines.insert(nxt, "")
    entry["body"] = "\n".join(lines).strip()
    entry["fields"][key] = value


def _is_iso_date(value: str) -> bool:
    return bool(ISO_DATE_RE.match(value.strip()))


def _real_date(value: str) -> bool:
    """A YYYY-MM-DD string naming a day the calendar has (`2026-13-01` matches the shape only)."""
    if not _is_iso_date(value):
        return False
    try:
        date.fromisoformat(value.strip())
    except ValueError:
        return False
    return True


def revalidated_of(entry: dict) -> tuple[str | None, str | None]:
    """The entry's `Revalidated:` record as (date, reason); (None, None) when it carries none, or
    when the value is not a real date, alone or followed by ` - <reason>`."""
    stamp, _, reason = entry["fields"].get("revalidated", "").strip().partition(" - ")
    if not _real_date(stamp):
        return None, None
    return stamp, reason.strip() or None


def add_days(iso: str, days: int) -> str:
    """`iso` + `days`, as a YYYY-MM-DD string."""
    return (date.fromisoformat(iso.strip()) + timedelta(days=days)).isoformat()


def resolve_validity_days(repo_root, explicit: int | None = None) -> int:
    """The validity window: an explicit flag, else the project's `lessons.validity_days`,
    else the default. A non-integer config value degrades to the default rather than
    crashing the gate that reads it."""
    if explicit is not None:
        return int(explicit)
    configured = sdlc_md.project_override(repo_root, VALIDITY_DAYS_KEY)
    try:
        return int(configured) if configured is not None else DEFAULT_VALIDITY_DAYS
    except (TypeError, ValueError):
        return DEFAULT_VALIDITY_DAYS


def horizon_of(entry: dict, validity_days: int = DEFAULT_VALIDITY_DAYS) -> str | None:
    """The date an open lesson must be re-validated by: its explicit `Review-by`, else its
    `Added` date plus the validity window. None when the entry carries neither, or carries an
    unparseable date - an UNPROVABLE horizon, which the close gate reports rather than waves
    through (unproven is not proof; a legacy log must not pass vacuously)."""
    review_by = entry["fields"].get("review-by", "").strip()
    if review_by:
        return review_by if _is_iso_date(review_by) else None
    added = entry["fields"].get("added", "").strip()
    if added and _is_iso_date(added):
        return add_days(added, validity_days)
    return None


def default_project_file(repo_root) -> Path:
    """The project log a READER should open: the committed one, or - until a writer has moved it -
    a legacy `.local/lessons.md`, so a project mid-upgrade keeps its gate lanes and plan digest.
    Every writer moves the legacy file first (`migrate_legacy_log`), so writes land committed."""
    root = Path(repo_root)
    committed, legacy = root / DEFAULT_PROJECT_FILE, root / LEGACY_PROJECT_FILE
    if not committed.exists() and legacy.is_file():
        return legacy
    return committed


def migrate_legacy_log(repo_root) -> dict:
    """Move a legacy `.local/lessons.md` to the committed path, once.

    `{"moved": True, "from", "to"}` when it moved; `{"conflict": True, "legacy", "committed"}`
    when BOTH exist - two machines' logs that only a person can merge, so nothing is written and
    the caller refuses; `{}` when there is nothing to move. Never overwrites the committed log.
    """
    root = Path(repo_root)
    legacy, committed = root / LEGACY_PROJECT_FILE, root / DEFAULT_PROJECT_FILE
    if not legacy.is_file():
        return {}
    if committed.exists():
        return {"conflict": True, "legacy": str(legacy), "committed": str(committed)}
    committed.parent.mkdir(parents=True, exist_ok=True)
    # The headings are normalised on the way. A legacy log was written when each heading ended in
    # its sentence's punctuation, and the committed path is linted: moved byte for byte, it was a
    # file its own first commit refused, until some later rewrite happened to clean it.
    lines = legacy.read_text(encoding="utf-8").split("\n")
    for i, line in enumerate(lines):
        m = PROJECT_ENTRY_RE.match(line)
        if m:
            lines[i] = f"## {m.group(1)}: {heading_title(m.group(2))}"
    sdlc_md.atomic_write(committed, "\n".join(lines))
    legacy.unlink()
    return {"moved": True, "from": str(legacy), "to": str(committed)}


def migration_message(res: dict) -> str | None:
    """The line a caller prints for a `migrate_legacy_log` result, or None when it did nothing."""
    if res.get("conflict"):
        return (f"refused: two project lessons logs exist - {res['committed']} (committed) and "
                f"{res['legacy']} (the legacy, gitignored one). They are two machines' records "
                "and only a person can merge them: fold the legacy entries into the committed "
                "log, delete the legacy file, and run this again. Nothing was written.")
    if res.get("moved"):
        return (f"moved the project lessons log from {res['from']} to {res['to']}, where git "
                "keeps it - commit it, or another machine's close cannot see it")
    return None


def default_summary_path(repo_root) -> Path:
    return Path(repo_root) / DEFAULT_SUMMARY_FILE


def digest_items(entries: list[dict]) -> list[dict]:
    """The still-valid lessons, in log order (newest first): id, title, and the one-line gist
    the summary carries. The single source of the digest's content - the renderer, the
    staleness check, and the sprint plan all read this, so they cannot drift apart."""
    items = []
    for e in entries:
        if is_closed(e):
            continue
        gist = (e["fields"].get("rule") or e["fields"].get("fix")
                or e["fields"].get("applies to") or "").strip()
        items.append({"id": e["id"], "title": e["title"].strip(), "gist": gist})
    return items


def _canon(item: dict) -> str:
    """One digest item as a comparable string, with runs of whitespace collapsed and EMPHASIS
    MARKERS REMOVED. The comparison unit for staleness: it is insensitive to how the summary is
    laid out (blank lines, indentation, trailing spaces, boilerplate prose) and sensitive to
    every part of a lesson the digest actually carries (id, title, gist).

    Asterisks are dropped because the round trip through the file is not stable across them. The
    renderer writes `- **{id}: {title}**`, and `SUMMARY_LINE_RE` finds the title by scanning to
    the first `**` - so a lesson whose OWN text starts with bold splits at the wrong marker, and
    the same lesson reads back with the emphasis in a different place. The parts are all still
    there and still compared; only the markers move. Comparing on markup made the blocking
    `lessons-summary` lane report one lesson as BOTH added and removed, with no edit that could
    satisfy it - `lessons summary` regenerated the identical file every time.

    ONLY asterisks. Underscores and backticks are NOT stripped: the renderer emits neither, so
    neither can move in the round trip, and both are load-bearing in the identifiers these
    lessons carry - stripping them made `two_role_after` compare equal to `tworoleafter`, so the
    digest would have stopped noticing a real edit. A normalisation wider than the instability it
    corrects buys nothing and blinds the check.

    The title is compared as its heading carries it (`heading_title`): a summary written before
    the log's headings dropped their trailing punctuation lists the same lessons, not new ones.
    """
    text = f"{item['id']}: {heading_title(item['title'])}"
    if item["gist"]:
        text += f" - {item['gist']}"
    text = re.sub(r"\*+", "", text)
    return re.sub(r"\s+", " ", text).strip()


def expected_digest(entries: list[dict]) -> list[str]:
    """What the summary must say, computed from the lessons log."""
    return [_canon(i) for i in digest_items(entries)]


def _unwrapped_lines(text: str) -> list[str]:
    """The summary's lines, with hard-wrapped bullets folded back into one line.

    A consuming project whose markdown linter enforces a line length wraps a long digest
    bullet onto a second, INDENTED line. That is the same lesson, so it must read as the same
    lesson - otherwise the project's linter and this gate are in permanent, unfixable
    disagreement. The join is anchored on the indentation: a flush-left paragraph after the
    bullets (someone's footer note) is left alone rather than folded into the last lesson's
    gist, where it would corrupt the comparison instead of being ignored by it.
    """
    out: list[str] = []
    for raw in text.splitlines():
        stripped = raw.strip()
        if not stripped:
            out.append("")
            continue
        if (out and raw[:1].isspace() and out[-1].startswith("- ")
                and not stripped.startswith("- ")):
            out[-1] += " " + stripped
        else:
            out.append(stripped)
    return out


def summary_items(text: str) -> list[dict]:
    """The digest items a LESSONS-SUMMARY.md actually carries (its bullet lines)."""
    items = []
    for line in _unwrapped_lines(text):
        m = SUMMARY_LINE_RE.match(line)
        if m:
            items.append({"id": m.group(1), "title": m.group(2).strip(),
                          "gist": (m.group(3) or "").strip()})
    return items


def parse_summary_digest(text: str) -> list[str]:
    """What the summary says, in the same comparable form as `expected_digest`."""
    return [_canon(i) for i in summary_items(text)]


def _as_summarised(entry: dict) -> dict:
    """An entry as the summary would read it back: rendered with the renderer's line and parsed
    with the summary's own parser. A title with a bold lead-in (`**Rule** - text`) splits at the
    inner `**` on the way back, so the log and the summary are only comparable after the same
    round trip, never as raw title against parsed title."""
    gist = (entry["fields"].get("rule") or entry["fields"].get("fix")
            or entry["fields"].get("applies to") or "").strip()
    line = f"- **{entry['id']}: {entry['title'].strip()}**" + (f" - {gist}" if gist else "")
    parsed = summary_items(line)
    return parsed[0] if parsed else {"id": entry["id"], "title": entry["title"].strip(), "gist": gist}


def lessons_the_log_lacks(summary_path: Path, entries: list[dict]) -> list[str]:
    """The lessons `summary_path` lists that `entries` does not hold, open or closed.

    A listed lesson is held when the log has its id and, read back through the summary's own
    round trip, the same title or the same gist: an edited rule or a retitled lesson is still the
    same lesson. A fresh log on another machine allocates L-0001 again, to a different lesson
    whose title AND gist both differ, and that is not held.
    """
    if not summary_path.is_file():
        return []
    held: dict[str, list[dict]] = {}
    for e in entries:
        held.setdefault(e["id"], []).append(_as_summarised(e))

    def same(listed: dict, mine: dict) -> bool:
        canon = lambda i, part: _canon({"id": i["id"], "title": i[part] if part == "title" else "",
                                        "gist": i["gist"] if part == "gist" else ""})
        return canon(listed, "title") == canon(mine, "title") or (
            bool(listed["gist"]) and canon(listed, "gist") == canon(mine, "gist"))

    return [_canon(i) for i in summary_items(summary_path.read_text(encoding="utf-8"))
            if not any(same(i, m) for m in held.get(i["id"], []))]


def _elide(names: list[str]) -> str:
    """Name up to three digest items by id, bound the line."""
    return ", ".join(n.split(" - ")[0] for n in names[:3]) + \
        (f" (+{len(names) - 3} more)" if len(names) > 3 else "")


def _drift_reason(summary: Path, added: list[str], removed: list[str]) -> str:
    """Name what changed, bounded. Reordering (same lessons, different order) is drift too:
    the generator's order is deterministic, so a differently-ordered file was not generated
    from this log."""
    elide = _elide
    parts = []
    if added:
        parts.append(f"{len(added)} lesson(s) added since it was regenerated: {elide(added)}")
    if removed:
        parts.append(f"{len(removed)} closed or removed since: {elide(removed)}")
    if not parts:
        parts.append("its lessons are out of order")
    return (f"{summary.name} is STALE - {'; '.join(parts)}. "
            f"Regenerate it: {sdlc_md.script_command('lessons.py')} summary")


def summary_status(repo_root, project_file=None, summary_path=None) -> dict:
    """Is the committed LESSONS-SUMMARY.md the digest of the CURRENT lessons log?

    The summary is derived output, like an `_index.md`: the check recomputes the digest from
    the log and compares it with the digest parsed back out of the file. Nothing is stamped
    and nothing is trusted - the only way to a green verdict is for the file to actually say
    what the log implies. That is what makes it robust to a lesson being CLOSED (its line
    must disappear) as well as added, and to the count staying level while the membership
    changes; and what stops it false-firing on how the file is laid out.
    """
    log = Path(project_file) if project_file else default_project_file(repo_root)
    summary = Path(summary_path) if summary_path else default_summary_path(repo_root)
    if not log.is_file():
        # An absent log is only "nothing to summarise" when the COMMITTED summary agrees that
        # there is nothing. A summary still listing lessons with no log behind it is a
        # contradiction the gate must not pass over: otherwise deleting the log is a
        # one-command defeat of the whole close gate (and on a machine whose log was never
        # migrated out of the gitignored legacy path, absence is the normal state). The asymmetry is checkable without tracking
        # the log - the summary is the tracked half, and it is the one making a claim.
        listed = parse_summary_digest(summary.read_text(encoding="utf-8")) \
            if summary.is_file() else []
        if not listed:
            return {"applicable": False, "stale": False, "open": 0, "added": [], "removed": [],
                    "log": str(log), "summary": str(summary),
                    "reason": f"no lessons log at {log} and no lessons in the summary - "
                              "nothing to summarise"}
        return {
            "applicable": True, "stale": True, "open": len(listed), "added": [],
            "removed": listed, "log": str(log), "summary": str(summary),
            "reason": (f"{summary.name} lists {len(listed)} lesson(s) ({_elide(listed)}) but "
                       f"the log they are derived from ({log}) does not exist - the lessons "
                       "cannot be re-validated or the digest regenerated. Restore the log at "
                       f"{DEFAULT_PROJECT_FILE} from the machine that ran the last close (a "
                       f"legacy {LEGACY_PROJECT_FILE} there is moved by any `lessons` command), "
                       "and commit it. Do not regenerate the summary without it: that replaces "
                       "the listed lessons with whatever this machine holds."),
        }
    entries = parse_project_lessons(log.read_text(encoding="utf-8"))
    expected = expected_digest(entries)
    base = {"applicable": True, "open": len(expected), "log": str(log),
            "summary": str(summary)}
    if not summary.is_file():
        return {**base, "stale": True, "added": expected, "removed": [],
                "reason": (f"{summary} does not exist, but {len(expected)} still-valid "
                           f"lesson(s) are logged in {log.name} - the sprint-start digest was "
                           f"never generated. Create it: {sdlc_md.script_command('lessons.py')} summary")}
    actual = parse_summary_digest(summary.read_text(encoding="utf-8"))
    if actual == expected:
        return {**base, "stale": False, "added": [], "removed": [],
                "reason": f"{summary.name} is current ({len(expected)} still-valid lesson(s))"}
    added = [e for e in expected if e not in actual]
    removed = [a for a in actual if a not in expected]
    return {**base, "stale": True, "added": added, "removed": removed,
            "reason": _drift_reason(summary, added, removed)}


def validity_status(repo_root, project_file=None, validity_days: int | None = None,
                    today: str | None = None) -> dict:
    """Which open lessons are past their validity horizon, and which have none at all.

    Both are findings. An expired lesson must be closed (`revalidate --close`) or extended
    (`revalidate --extend`); an unstamped one has no horizon to judge, so it is unprovable
    rather than proven, and is stamped (`revalidate --stamp`). Reporting only the expired
    ones would pass every legacy log vacuously.
    """
    log = Path(project_file) if project_file else default_project_file(repo_root)
    if not log.is_file():
        return {"applicable": False, "open": 0, "expired": [], "unstamped": [],
                "log": str(log), "reason": f"no lessons log at {log} - nothing to re-validate"}
    days = resolve_validity_days(repo_root, validity_days)
    now = today or sdlc_md.now_date()
    open_entries = [e for e in parse_project_lessons(log.read_text(encoding="utf-8"))
                    if not is_closed(e)]
    expired, unstamped = [], []
    for e in open_entries:
        horizon = horizon_of(e, days)
        if horizon is None:
            unstamped.append(e["id"])
        elif horizon < now:
            expired.append({"id": e["id"], "title": e["title"], "horizon": horizon})
    return {"applicable": True, "open": len(open_entries), "expired": expired,
            "unstamped": unstamped, "validity_days": days, "today": now, "log": str(log),
            "reason": _validity_reason(expired, unstamped, len(open_entries))}


def _validity_reason(expired: list[dict], unstamped: list[str], open_count: int) -> str:
    parts = []
    if expired:
        ids = ", ".join(f"{e['id']} (horizon {e['horizon']})" for e in expired[:3])
        more = f" (+{len(expired) - 3} more)" if len(expired) > 3 else ""
        parts.append(f"{len(expired)} open lesson(s) past their validity horizon: {ids}{more}"
                     " - close them (revalidate --close) or extend them (revalidate --extend)")
    if unstamped:
        ids = ", ".join(unstamped[:3]) + (f" (+{len(unstamped) - 3} more)"
                                          if len(unstamped) > 3 else "")
        parts.append(f"{len(unstamped)} open lesson(s) carry no validity horizon: {ids}"
                     " - stamp them (revalidate --stamp)")
    return "; ".join(parts) if parts else f"{open_count} open lesson(s), all within validity"


def plan_digest(repo_root, project_file=None, summary_path=None) -> dict:
    """The still-valid lessons to READ at sprint start, carried in the plan itself.

    Source order: the project log (the source of truth), else the committed summary - the log
    is gitignored, so a fresh clone has only the summary, and a plan built there must still
    carry the lessons rather than silently carry none.
    """
    log = Path(project_file) if project_file else default_project_file(repo_root)
    summary = Path(summary_path) if summary_path else default_summary_path(repo_root)
    if log.is_file():
        items = digest_items(parse_project_lessons(log.read_text(encoding="utf-8")))
        status = summary_status(repo_root, log, summary)
        return {"source": "log", "lessons": items, "count": len(items),
                "stale": status["stale"], "reason": status["reason"], "path": str(log)}
    if summary.is_file():
        items = summary_items(summary.read_text(encoding="utf-8"))
        return {"source": "summary", "lessons": items, "count": len(items), "stale": False,
                "reason": f"read from {summary.name} (no local lessons log)",
                "path": str(summary)}
    return {"source": "none", "lessons": [], "count": 0, "stale": False,
            "reason": "no lessons recorded yet", "path": str(log)}


# -----------------------------------------------------------------------------
# The carried set: a fixed-size curation, held by construction
# -----------------------------------------------------------------------------
#
# 252 open lessons sat in the summary, ranked and printed at the top of every plan, and were
# still not applied - the recorded scar 'a test rename is cross-unit coupling' was violated four
# times in one repair by the author who had filed it that same night. A ranking of 252 is a fact
# about the past; nobody reads it and nobody holds it.
#
# So the retro CURATES a small set for the NEXT batch, and the size is held BY CONSTRUCTION rather
# than by discipline: a lesson earns a place only by displacing one, named with the reason. A set
# that can grow is the 252-entry summary again, and 'we will keep it short' is exactly the promise
# that produced 252. Displaced is NOT deleted - the lesson stays in the full registry, which this
# file never writes to; what changes is only what is carried forward.

#: The carried set lives beside the retros and is COMMITTED, like LESSONS-SUMMARY.md: the log is
#: gitignored, and a curation a fresh clone cannot read is a curation nobody reads.
#: THE carried-lessons file. One constant, read by the writer (`lessons`) and by every
#: reader (`sprint`'s plan digest and every lane brief). It named CARRIED-LESSONS.md
#: while the readers named - and the tree carried - LESSONS-TOP.md, so the curation a
#: retro wrote and the set a lane was briefed on were two different files, and neither
#: side had any way to notice. One truth held in two places diverges, and the looser
#: copy is the one that runs.
CARRIED_FILE = "sdlc-studio/retros/LESSONS-TOP.md"
DEFAULT_CARRIED_MAX = 5
CARRIED_MAX_KEY = "lessons.carried_max"

CARRIED_HEADING = "## Carried"
DISPLACED_HEADING = "## Displaced"
DECLINED_HEADING = "## Declined proposals"
_DISPLACED_ROW_RE = re.compile(
    r"^\|\s*([0-9-]{10})\s*\|\s*(L-\d{4})\s*\|\s*(L-\d{4}|-)\s*\|\s*(.+?)\s*\|\s*$")
_DECLINE_ROW_RE = re.compile(
    r"^\|\s*([0-9-]{10})\s*\|\s*(L-\d{4})\s*\|\s*(\d+|-)\s*\|\s*(.+?)\s*\|\s*$")

CARRIED_HEADER = """# Carried Lessons

**Last Updated:** {date}

The fixed-size set carried into the next batch, re-decided each retro. A lesson earns a place
only by displacing one, named with the reason; the displaced lesson stays in the full registry.
"""


def default_carried_path(repo_root) -> Path:
    return Path(repo_root) / CARRIED_FILE


def carried_max(repo_root, explicit: int | None = None) -> int:
    """How many lessons the carried set holds. THE reader of that number - `retro.carried_max`
    delegates here - so the writer that enforces the size and the check that judges it cannot
    drift. A non-positive or unparseable override falls back to the default rather than
    silently disabling the rule."""
    if explicit is not None:
        return explicit if explicit > 0 else DEFAULT_CARRIED_MAX
    raw = sdlc_md.project_override(repo_root, CARRIED_MAX_KEY, DEFAULT_CARRIED_MAX)
    try:
        n = int(raw)
    except (TypeError, ValueError):
        return DEFAULT_CARRIED_MAX
    return n if n > 0 else DEFAULT_CARRIED_MAX


def _section_lines(text: str, heading: str) -> list[str]:
    """The lines under a `## Heading`, to the next heading of the same level."""
    out: list[str] = []
    inside = False
    for line in text.splitlines():
        if line.startswith("## "):
            inside = line.strip() == heading
            continue
        if inside:
            out.append(line)
    return out


#: The carried set's rendered shape: `## N. Title`, one section per lesson. The readers
#: (`sprint.carried_lessons`, and every lane brief through it) have always read this; the
#: writer read a bullet list under a `## Carried` heading that the file does not use. Two
#: parsers over one file is the same defect as two paths to one fact - and the writer's
#: reading was the one that silently returned nothing.
CARRIED_HEADING_RE = re.compile(r"^##\s+(\d+)\.\s+(.+?)\s*$", re.M)


def parse_carried(text: str) -> list[dict]:
    """The carried set the file holds, in order.

    Reads the NUMBERED-SECTION shape the file actually uses, and falls back to the bullet form
    under a `## Carried` heading for a file written in the older shape. Both are read by one
    function so the writer and the readers cannot disagree about what the file says - which
    they did: this returned [] over a file the lane briefs were reading five lessons out of.
    """
    items = [{"id": "", "title": m.group(2).strip(), "gist": "", "n": int(m.group(1))}
             for m in CARRIED_HEADING_RE.finditer(text or "")]
    if items:
        return items
    for line in _section_lines(text, CARRIED_HEADING):
        m = SUMMARY_LINE_RE.match(line.strip())
        if m:
            items.append({"id": m.group(1), "title": m.group(2).strip(),
                          "gist": (m.group(3) or "").strip()})
    return items


def parse_displaced(text: str) -> list[dict]:
    """Every recorded displacement: what was dropped, what displaced it, and why."""
    out = []
    for line in _section_lines(text, DISPLACED_HEADING):
        m = _DISPLACED_ROW_RE.match(line.strip())
        if m:
            out.append({"date": m.group(1), "id": m.group(2),
                        "by": None if m.group(3) == "-" else m.group(3),
                        "reason": m.group(4).strip()})
    return out


def parse_declines(text: str) -> list[dict]:
    """Every declined proposal: which lesson, at what violation count, and why."""
    out = []
    for line in _section_lines(text, DECLINED_HEADING):
        m = _DECLINE_ROW_RE.match(line.strip())
        if m:
            out.append({"date": m.group(1), "id": m.group(2),
                        "count": int(m.group(3)) if m.group(3) != "-" else 0,
                        "reason": m.group(4).strip()})
    return out


def render_carried(carried: list[dict], displaced: list[dict], declines: list[dict]) -> str:
    """The whole CARRIED-LESSONS.md, rewritten from its parts. Derived output, like an
    `_index.md`: it is regenerated rather than edited in place, so the file can never hold a
    carried set and a displacement record that disagree."""
    parts = [CARRIED_HEADER.format(date=sdlc_md.now_date()).rstrip() + "\n",
             f"\n{CARRIED_HEADING}\n\n"]
    if carried:
        for c in carried:
            gist = f" - {c['gist']}" if c.get("gist") else ""
            parts.append(f"- **{c['id']}: {c['title']}**{gist}\n")
    else:
        parts.append("Nothing carried yet.\n")
    parts.append(f"\n{DISPLACED_HEADING}\n\n| Date | Lesson | Displaced by | Reason |\n"
                 f"| --- | --- | --- | --- |\n")
    for d in displaced:
        parts.append(f"| {d['date']} | {d['id']} | {d.get('by') or '-'} | {d['reason']} |\n")
    parts.append(f"\n{DECLINED_HEADING}\n\n| Date | Lesson | At repeats | Reason |\n"
                 f"| --- | --- | --- | --- |\n")
    for d in declines:
        parts.append(f"| {d['date']} | {d['id']} | {d.get('count') or 0} | {d['reason']} |\n")
    return "".join(parts)


def read_carried_file(path: Path) -> tuple[list[dict], list[dict], list[dict]]:
    """(carried, displaced, declines) from the file, or three empty lists when it is absent."""
    if not Path(path).is_file():
        return [], [], []
    text = Path(path).read_text(encoding="utf-8")
    return parse_carried(text), parse_displaced(text), parse_declines(text)


def registry_item(repo_root, lesson_id: str, project_file=None) -> dict | None:
    """One still-valid lesson from the project log, in digest form, or None when the id names
    nothing. Read from the log itself so a carried lesson is always one that exists: a set
    listing an id nobody can open is a curation of nothing."""
    log = Path(project_file) if project_file else default_project_file(repo_root)
    if not log.is_file():
        return None
    want = str(lesson_id).strip()
    for item in digest_items(parse_project_lessons(log.read_text(encoding="utf-8"))):
        if item["id"] == want:
            return item
    return None


def carry(repo_root, lesson_id: str, displaces: str | None = None, reason: str | None = None,
          carried_path=None, project_file=None, max_carried: int | None = None) -> dict:
    """Put a lesson in the carried set, displacing one when the set is full.

    Raises ValueError - having written nothing - when the id names no still-valid lesson, when
    the set is full and no displacement is named, when a displacement carries no reason, or when
    the named displacement is not in the set. The project log is never touched, so a displaced
    lesson stays in the full registry: it stopped being carried, it did not stop being true.
    """
    path = Path(carried_path) if carried_path else default_carried_path(repo_root)
    limit = carried_max(repo_root, max_carried)
    item = registry_item(repo_root, lesson_id, project_file)
    if item is None:
        raise ValueError(
            f"{lesson_id} names no still-valid lesson in "
            f"{project_file or default_project_file(repo_root)} - a carried set listing an id "
            f"nobody can open is a curation of nothing. Record the lesson first "
            f"(`lessons add`), or name one that is open.")
    carried, displaced, declines = read_carried_file(path)
    if any(c["id"] == item["id"] for c in carried):
        return {"changed": False, "id": item["id"], "displaced": None,
                "carried": [c["id"] for c in carried], "path": str(path)}
    if displaces is not None:
        gone = str(displaces).strip()
        if not any(c["id"] == gone for c in carried):
            raise ValueError(
                f"{gone} is not in the carried set, so it cannot be displaced - the set holds "
                f"{', '.join(c['id'] for c in carried) or 'nothing'}")
        if not (reason or "").strip():
            raise ValueError(
                f"displacing {gone} needs a reason - the whole point of a displacement is the "
                f"judgement it records, and a swap nobody justified is a swap nobody made a "
                f"decision about. Pass --reason.")
    elif len(carried) >= limit:
        raise ValueError(
            f"the carried set is full at {limit} - refused. A lesson earns a place only by "
            f"DISPLACING one: say which of {', '.join(c['id'] for c in carried)} matters less "
            f"than {item['id']} for the next batch, and why (--displaces <id> --reason <why>). "
            f"A set that can grow is a set nobody reads, which is the condition the full "
            f"registry is already in.")
    if displaces is not None:
        gone = str(displaces).strip()
        carried = [c for c in carried if c["id"] != gone]
        displaced = [*displaced, {"date": sdlc_md.now_date(), "id": gone, "by": item["id"],
                                  "reason": " ".join(str(reason).split())}]
    carried = [*carried, item]
    path.parent.mkdir(parents=True, exist_ok=True)
    sdlc_md.atomic_write(path, render_carried(carried, displaced, declines))
    return {"changed": True, "id": item["id"],
            "displaced": str(displaces).strip() if displaces is not None else None,
            "carried": [c["id"] for c in carried], "path": str(path)}


def carried_digest(repo_root, carried_path=None) -> dict:
    """The carried set as the sprint plan and the delivery briefs read it. The read point that
    makes curation worth doing - a set nobody reads is a shorter list nobody reads."""
    path = Path(carried_path) if carried_path else default_carried_path(repo_root)
    carried, _displaced, _declines = read_carried_file(path)
    return {"lessons": carried, "count": len(carried), "path": str(path)}


# -----------------------------------------------------------------------------
# Repeats: a lesson violated AFTER it was carried
# -----------------------------------------------------------------------------
#
# A repeat is not a memory failure, it is a missing guard - and the only way to argue that is to
# be able to point at the unit that repeated it. So violations are recorded as they are found
# (by a reviewer, by the author, by a lane checking itself) and the close reports the ones whose
# lesson was in the CARRIED set.
#
# The scoping is the whole claim. 'You were given five lessons to hold and this one still
# happened' is evidence. 'One of 252 lessons was violated' is not, and folding the two together
# would make the repeat count mean nothing - which is how the 252 got there.

#: An append-only ledger, one JSON object per line, under `.local/`: it is working state for the
#: current cycle, and the durable record is the retro and whatever the repeat causes to be filed.
VIOLATIONS_FILE = "sdlc-studio/.local/lesson-violations.jsonl"


def default_violations_path(repo_root) -> Path:
    return Path(repo_root) / VIOLATIONS_FILE


def record_violation(repo_root, lesson_id: str, unit: str, note: str = "",
                     path=None, project_file=None, run: str | None = None) -> dict:
    """Record that `unit` violated `lesson_id`. Refuses an id that names no still-valid lesson and
    a violation with no unit: 'somebody did this somewhere' cannot be acted on, and an unattached
    repeat is exactly the shape of finding that gets absorbed into a retro and forgotten."""
    unit = str(unit or "").strip()
    if not unit:
        raise ValueError(
            "a violation needs the unit that produced it - the point of reporting a repeat is "
            "that the evidence stays attached to the work, and 'it happened somewhere' is not "
            "something an operator can act on")
    if registry_item(repo_root, lesson_id, project_file) is None:
        raise ValueError(
            f"{lesson_id} names no still-valid lesson - refusing to record a violation of "
            f"something nobody can read. Record the lesson first (`lessons add`).")
    p = Path(path) if path else default_violations_path(repo_root)
    row = {"lesson": str(lesson_id).strip(), "unit": unit,
           "note": " ".join(str(note or "").split()), "date": sdlc_md.now_date()}
    if run:
        row["run"] = str(run)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


def violations(repo_root, path=None) -> list[dict]:
    """Every recorded violation, in the order it was recorded. A malformed line is skipped rather
    than fatal: a ledger one bad append cannot be read from would lose the whole record."""
    p = Path(path) if path else default_violations_path(repo_root)
    if not p.is_file():
        return []
    out: list[dict] = []
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if isinstance(row, dict) and row.get("lesson") and row.get("unit"):
            out.append(row)
    return out


def repeats(repo_root, carried_path=None, violations_path=None) -> list[dict]:
    """The carried lessons that were violated anyway, each naming the units that repeated them.

    A violation of a lesson OUTSIDE the carried set is deliberately not here. Most-repeated
    first, so the one nearest a guard is read first."""
    carried, _displaced, _declines = read_carried_file(
        Path(carried_path) if carried_path else default_carried_path(repo_root))
    by_id = {c["id"]: c for c in carried}
    grouped: dict[str, dict] = {}
    for v in violations(repo_root, violations_path):
        lid = v["lesson"]
        if lid not in by_id:
            continue
        entry = grouped.setdefault(lid, {"id": lid, "title": by_id[lid]["title"],
                                         "units": [], "notes": [], "count": 0})
        entry["count"] += 1
        if v["unit"] not in entry["units"]:
            entry["units"].append(v["unit"])
        if v.get("note"):
            entry["notes"].append(v["note"])
    return sorted(grouped.values(), key=lambda r: (-r["count"], r["id"]))


def repeat_report(repo_root, carried_path=None, violations_path=None,
                  found: list[dict] | None = None) -> str:
    """The close's repeat report, or "" when nothing repeated. Names the lesson AND every unit, so
    the reader can go and look rather than take the count on trust.

    `found` PINS the read. The report and the proposal path both act on the repeat counts, and
    each taking its own read meant a violation recorded between them gave two answers to one
    question - the report naming a count the proposal had not seen, or the reverse. A caller
    that reads once and passes the same list to both cannot produce that disagreement."""
    found = repeats(repo_root, carried_path, violations_path) if found is None else found
    if not found:
        return ""
    lines = [f"{len(found)} carried lesson(s) were violated anyway - a repeat is evidence the "
             f"lesson needs a guard, not a louder note:"]
    for r in found:
        lines.append(f"  {r['id']}: {r['title']}")
        lines.append(f"    repeated {r['count']}x by {', '.join(r['units'])}")
        for note in r["notes"][:3]:
            lines.append(f"    - {note}")
    return "\n".join(lines)


# -----------------------------------------------------------------------------
# Proposals: a repeat that keeps happening becomes work
# -----------------------------------------------------------------------------
#
# The loop has to END somewhere other than in a longer list. A lesson violated once after being
# carried is a repeat; a lesson violated repeatedly is a missing guard, and the honest response to
# a missing guard is a change request or a bug, not a better-worded note.
#
# The operator decides. Nothing is filed on the tool's own authority: a proposal is offered with
# its evidence attached, and a DECLINE is recorded against the lesson at the repeat count it was
# declined on. That last part is what stops the proposal becoming nagging - it cannot return on
# the same evidence, and it can return on new evidence, which is exactly the distinction a
# 'dismiss' button loses.

#: How many repeats it takes before a carried lesson proposes work. Strictly MORE than this, so
#: the default of 2 means 'three times is a pattern'. Override with `lessons.repeat_threshold`.
DEFAULT_REPEAT_THRESHOLD = 2
REPEAT_THRESHOLD_KEY = "lessons.repeat_threshold"


def repeat_threshold(repo_root, explicit: int | None = None) -> int:
    """The repeat count a carried lesson must exceed before it proposes work."""
    if explicit is not None:
        return explicit if explicit > 0 else DEFAULT_REPEAT_THRESHOLD
    raw = sdlc_md.project_override(repo_root, REPEAT_THRESHOLD_KEY, DEFAULT_REPEAT_THRESHOLD)
    try:
        n = int(raw)
    except (TypeError, ValueError):
        return DEFAULT_REPEAT_THRESHOLD
    return n if n > 0 else DEFAULT_REPEAT_THRESHOLD


def _proposal_evidence(rep: dict) -> str:
    """The violations, as the evidence a proposal carries. The units are named, not counted: a
    number is something to take on trust and a list is something to go and check."""
    lines = [f"{rep['id']} was carried and violated {rep['count']} time(s) by "
             f"{', '.join(rep['units'])}."]
    lines.extend(f"- {n}" for n in rep["notes"])
    return "\n".join(lines)


def proposals(repo_root, type_: str = "cr", threshold: int | None = None,
              carried_path=None, violations_path=None,
              found: list[dict] | None = None) -> list[dict]:
    """The carried lessons repeated often enough to be worth a guard, each with its evidence.

    A lesson already DECLINED at this repeat count or higher is not offered again - the operator
    settled that evidence. One more violation is new evidence, and it comes back."""
    limit = repeat_threshold(repo_root, threshold)
    path = Path(carried_path) if carried_path else default_carried_path(repo_root)
    _carried, _displaced, declines = read_carried_file(path)
    declined_at = {}
    for d in declines:
        declined_at[d["id"]] = max(declined_at.get(d["id"], 0), d.get("count") or 0)
    out = []
    # The SAME read the report used when the caller pins it - see `repeat_report`. Two reads of
    # one question is how the report and the proposal come to disagree about a count.
    for rep in (repeats(repo_root, carried_path, violations_path) if found is None else found):
        if rep["count"] <= limit or rep["count"] <= declined_at.get(rep["id"], 0):
            continue
        out.append({
            "id": rep["id"], "lesson_title": rep["title"], "count": rep["count"],
            "units": rep["units"], "type": type_,
            "title": (f"Guard the repeatedly violated lesson {rep['id']}: "
                      f"{rep['title'][:90]}"),
            "evidence": _proposal_evidence(rep),
        })
    return out


def _proposal_fields(prop: dict, affects: str, size: str | None, points: int | None) -> dict:
    """The finding-filer fields for an accepted proposal. The lesson and every unit that repeated
    it travel INTO the artefact, so whoever picks the work up reads the evidence, not a reference
    to it."""
    summary = (f"The lesson `{prop['id']}` ({prop['lesson_title']}) was carried into the batch "
               f"and violated anyway, {prop['count']} time(s). A lesson repeated after being "
               f"carried is a missing guard: a note that has already failed to work is not "
               f"improved by being written again.\n\n{prop['evidence']}")
    common = {"summary": summary, "affects": affects}
    if prop["type"] == "bug":
        return {**common, "severity": "Medium", "points": points or 3,
                "steps": prop["evidence"],
                "fix": (f"Make the class {prop['id']} describes mechanically impossible, or "
                        f"detectable at the moment it happens, rather than relying on the "
                        f"lesson being read.")}
    return {**common, "priority": "Medium", "ctype": "Improvement", "size": size or "M",
            "impact": (f"Every lane and every reviewer, in this project and any consuming one: "
                       f"the lesson is being read and violated anyway, so each repeat costs a "
                       f"review round and a repair cycle. Units so far: "
                       f"{', '.join(prop['units'])}."),
            "acs": [f"The class {prop['id']} describes is caught by a guard rather than by "
                    f"whoever remembers the lesson.",
                    "The guard is proven against the recorded violations above, not only "
                    "against a fresh example."]}


def accept_proposal(repo_root, lesson_id: str, type_: str = "cr", affects: str | None = None,
                    size: str | None = None, points: int | None = None,
                    threshold: int | None = None, carried_path=None, violations_path=None,
                    dry_run: bool = False) -> dict:
    """File the proposed unit for a repeatedly violated lesson, through the ordinary finding
    filer - so it gets a collision-free id, an index row and every creation guard, exactly like
    any other artefact.

    `affects` is REQUIRED and deliberately not guessed: the tool knows the lesson kept being
    violated, it does not know where the guard belongs, and inventing a footprint is the fictional
    `Affects` the filer refuses anyway."""
    found = [p for p in proposals(repo_root, type_, threshold, carried_path, violations_path)
             if p["id"] == str(lesson_id).strip()]
    if not found:
        raise ValueError(
            f"no open proposal for {lesson_id} - it is not carried, has not been repeated more "
            f"than {repeat_threshold(repo_root, threshold)} time(s), or was already declined at "
            f"this repeat count")
    if not (affects or "").strip():
        raise ValueError(
            "accepting a proposal needs --affects: the guard has to land somewhere, and the tool "
            "knows the lesson kept being violated, not where the guard belongs. A footprint the "
            "tool invented is the fictional Affects the filer refuses anyway")
    prop = found[0]
    import file_finding  # noqa: PLC0415 - deferred: the filer imports the world, this does not
    res = file_finding.file_finding(repo_root, prop["type"], prop["title"],
                                    _proposal_fields(prop, affects, size, points),
                                    dry_run=dry_run)
    return {**res, "lesson": prop["id"], "count": prop["count"], "type": prop["type"]}


def decline_proposal(repo_root, lesson_id: str, reason: str, threshold: int | None = None,
                     carried_path=None, violations_path=None) -> dict:
    """Decline a proposal: file NOTHING, and record the decline against the lesson at the repeat
    count it was declined on.

    Recorded rather than merely dropped, for the reason a decline is recorded anywhere else in
    this workspace: a decision nobody wrote down comes back as the same question next week. The
    count is the evidence the operator ruled on - a further violation is new evidence and the
    proposal returns."""
    lid = str(lesson_id).strip()
    if not (reason or "").strip():
        raise ValueError(
            f"declining the proposal for {lid} needs a reason - a decline with no reason is "
            f"silence wearing a decision's clothes, and the next reader cannot tell whether the "
            f"guard was judged unnecessary or the question was just closed")
    found = [p for p in proposals(repo_root, "cr", threshold, carried_path, violations_path)
             if p["id"] == lid]
    if not found:
        raise ValueError(f"no open proposal for {lid} to decline")
    path = Path(carried_path) if carried_path else default_carried_path(repo_root)
    carried, displaced, declines = read_carried_file(path)
    row = {"date": sdlc_md.now_date(), "id": lid, "count": found[0]["count"],
           "reason": " ".join(str(reason).split())}
    sdlc_md.atomic_write(path, render_carried(carried, displaced, [*declines, row]))
    return {"filed": None, "lesson": lid, "count": row["count"], "path": str(path),
            "reason": row["reason"]}


def cross_digest(repo_root, lessons_dir=None) -> dict:
    """The ranked cross-project tier, in the shape the plan renders. One walk, not two."""
    ranked = rank_lessons(repo_root, lessons_dir)
    return {"lessons": ranked, "count": len(ranked)}


def cross_project_digest(repo_root, lessons_dir=None) -> dict:
    """The CROSS-PROJECT lessons, one line each, for the read points that must not miss them.

    The project tier had a reader - the sprint plan carries its digest. The cross-project
    registry had NONE: it was reachable only by explicitly running `recall`, which is a prose
    instruction, and prose instructions get skipped. So the class we already knew about could
    be written down and still bite the next project, and the one after that.

    A new project inherits this registry as its day-one lens - that is what "cross-project"
    means. It is the only tier that can help a team before they have made the mistake.

    One line per lesson: the whole registry costs a few hundred tokens in this form, so there
    is no budget argument for filtering it down to a tag and silently exempting the rest.
    Bodies are pulled on demand, never injected wholesale.
    """
    try:
        d, _src = resolve_global_dir(lessons_dir, repo_root)
    except ResolveError:
        return {"lessons": [], "count": 0, "path": None}
    rows = parse_index_rows(d / "_index.md") if (d / "_index.md").is_file() else []
    items = [{"id": r["id"], "title": r["title"], "tags": r.get("tags", [])} for r in rows]
    return {"lessons": items, "count": len(items), "path": str(d)}


# How often a lesson's id is cited across the workspace's artefacts. A class that keeps
# biting is the one to put in front of the next person, and a flat list cannot say so.
CITATION_RE_TMPL = r"\b{id}\b"


def recurrence(repo_root, lesson_ids: list[str]) -> dict[str, int]:
    """How many artefacts cite each lesson. Counted from the files, never asserted.

    This is the signal a flat log cannot carry: one lesson has been paid for once, another
    has been paid for three times in three repos. Ranking by it puts the class that keeps
    recurring in front of the person about to repeat it.

    The lesson's own file and the registry index do not count as citations of themselves.
    """
    root = Path(repo_root)
    counts = {i: 0 for i in lesson_ids}
    for p in (root / "sdlc-studio").rglob("*.md"):
        if p.name == "_index.md":
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for lid in lesson_ids:
            if re.search(CITATION_RE_TMPL.format(id=re.escape(lid)), text):
                counts[lid] += 1
    return counts


def is_guarded(entry_body: str) -> bool:
    """A lesson with a shipped structural guard stops shouting.

    Once a test or gate makes the class mechanically impossible, the lesson has done its job:
    it is history, not a live hazard, and it should not crowd out the ones that can still bite
    you. Demoted, never deleted - the history is why the guard exists.

    Declared by the lesson itself with a `Guard:` field naming what defends it.
    """
    return bool(re.search(r"^\s*-?\s*\*\*Guard:\*\*\s*\S", entry_body or "", re.MULTILINE))


_THEMATIC_BREAK_RE = re.compile(r"([-*_])(?:[ \t]*\1){2,}[ \t]*$")


def _top_level_item(line: str) -> bool:
    """True when `line` opens an unordered list item at column zero, not a thematic break."""
    return bool(re.match(r"[-*+]\s", line)) and not _THEMATIC_BREAK_RE.match(line)


_BLOCK_FENCE_RE = re.compile(r"(`{3,}|~{3,})")
_LIST_ITEM_START_RE = re.compile(r"([-*+]|\d{1,9}[.)])([ \t]+|$)")
_HTML_TAG_NAMES_6 = frozenset((
    "address article aside base basefont blockquote body caption center col colgroup dd details "
    "dialog dir div dl dt fieldset figcaption figure footer form frame frameset h1 h2 h3 h4 h5 h6 "
    "head header hr html iframe legend li link main menu menuitem nav noframes ol optgroup option "
    "p param search section summary table tbody td tfoot th thead title tr track ul").split())
_HTML_ATTR = r"""\s+[A-Za-z_:][A-Za-z0-9_.:-]*(?:\s*=\s*(?:[^\s"'=<>`]+|'[^']*'|"[^"]*"))?"""
_HTML_TYPE6_RE = re.compile(r"</?([A-Za-z][A-Za-z0-9]*)(?:\s|/?>|$)")
_HTML_TYPE7_RE = re.compile(
    rf"(?:<[A-Za-z][A-Za-z0-9-]*(?:{_HTML_ATTR})*\s*/?>|</[A-Za-z][A-Za-z0-9-]*\s*>)\s*$")
# CommonMark's raw HTML block kinds 1 to 5: the opener and the text whose line ends the block.
_HTML_CLOSED_BLOCKS = (
    (re.compile(r"<(?:script|pre|style|textarea)(?:[\s>]|$)", re.I),
     re.compile(r"</(?:script|pre|style|textarea)>", re.I)),
    (re.compile(r"<!--"), re.compile(r"-->")),
    (re.compile(r"<\?"), re.compile(r"\?>")),
    (re.compile(r"<![A-Za-z]"), re.compile(r">")),
    (re.compile(r"<!\[CDATA\["), re.compile(r"\]\]>")),
)


def _html_block_opener(text: str, para: bool) -> tuple[re.Pattern | None] | None:
    """The end pattern of the raw HTML block `text` opens (None for a block that ends at a blank
    line), or None when `text` opens no HTML block. `para` is whether a paragraph is open, which
    only CommonMark's seventh kind, a lone complete tag, cannot interrupt."""
    for start, end in _HTML_CLOSED_BLOCKS:
        if start.match(text):
            return (end,)
    six = _HTML_TYPE6_RE.match(text)
    if six and six.group(1).lower() in _HTML_TAG_NAMES_6:
        return (None,)
    return (None,) if not para and _HTML_TYPE7_RE.match(text) else None


def _unfenced_mask(body: str) -> list[bool]:
    """For each line of `body`, False when it sits in a backtick or tilde fence, an HTML comment
    or another CommonMark raw HTML block (the delimiting lines included), else True.

    An opener counts only at most three columns into its container (the body, or the top-level
    list item whose content column the line reaches), so a `<!--` or a fence indented four
    columns past it is code or paragraph text, not an opener. A fence runs to a closing line of the same character at
    least as long; a comment, `<pre>`, `<script>`, `<style>`, `<textarea>`, `<?`, `<!X` or
    CDATA block to the line holding its end text; a block-level tag such as `<div>` or
    `<details>`, or a lone complete tag after no paragraph, to the next blank line. Each also
    ends where its list item does, at a non-blank line indented less than the item's content,
    and otherwise at the end of the body."""
    mask: list[bool] = []
    item: int | None = None  # content column of the open top-level list item
    block: tuple[str, re.Pattern | None, int] | None = None  # (fence, end, container column)
    para = False
    for line in body.splitlines():
        stripped = line.lstrip(" \t")
        indent = len(line[:len(line) - len(stripped)].expandtabs(4))
        blank = not stripped
        if block and (blank or indent >= block[2]):
            fence, end, container = block
            if fence:
                close = _BLOCK_FENCE_RE.match(stripped)
                if (indent - container <= 3 and close and close.group(1)[0] == fence[0]
                        and len(close.group(1)) >= len(fence)
                        and not stripped[close.end():].strip()):
                    block = None
            elif end.search(line) if end else blank:
                block = None
            mask.append(False)
            continue
        if block:  # a line left of the block's list item ends the item and the block with it
            block, item, para = None, None, False
        opener_here = indent - (item if item is not None and indent >= item else 0) <= 3
        starts_block = not blank and opener_here and (
            bool(_BLOCK_FENCE_RE.match(stripped))
            or _html_block_opener(stripped, para) is not None
            or bool(_LIST_ITEM_START_RE.match(stripped))
            or bool(re.match(r"#{1,6}(?:\s|$)|>", stripped))
            or bool(_THEMATIC_BREAK_RE.match(stripped)))
        if item is not None and not blank and indent < item and not (para and not starts_block):
            item, para = None, False
        container = item if item is not None else 0
        if blank:
            para = False
            mask.append(True)
            continue
        if indent - container >= 4:
            mask.append(True)  # a paragraph continuation, or indented code
            continue
        fence = _BLOCK_FENCE_RE.match(stripped)
        if fence and not (fence.group(1)[0] == "`" and "`" in stripped[fence.end():]):
            block, para = (fence.group(1), None, container), False
            mask.append(False)
            continue
        html = _html_block_opener(stripped, para)
        if html is not None:
            end = html[0]
            block = None if end and end.search(stripped) else ("", end, container)
            para = False
            mask.append(False)
            continue
        listed = _LIST_ITEM_START_RE.match(stripped)
        if container == 0 and listed and not _THEMATIC_BREAK_RE.match(stripped):
            width = len(listed.group(2).expandtabs(4))
            gap = width if 1 <= width <= 4 and stripped[listed.end():] else 1
            item = indent + len(listed.group(1)) + gap
            para = bool(stripped[listed.end():].strip())
        else:
            # A heading, a thematic break or an empty quote line leaves no paragraph open.
            para = not (re.match(r"#{1,6}(?:\s|$)|>\s*$", stripped)
                        or _THEMATIC_BREAK_RE.match(stripped))
        mask.append(True)
    return mask


def _unfenced_lines(body: str) -> list[str]:
    """The lines of `body` that `_unfenced_mask` keeps, in order: outside every fence, HTML
    comment and raw HTML block."""
    return [ln for ln, kept in zip(body.splitlines(), _unfenced_mask(body)) if kept]


def close_entry(entry: dict, reason: str | None) -> bool:
    """Mark an entry closed by appending a Status bullet. Idempotent - returns False if it
    was already closed (so re-running closes nothing new)."""
    if is_closed(entry):
        return False
    label = f"Closed - {reason}" if reason else "Closed"
    body = (entry["body"] or "").rstrip()
    last = body.splitlines()[-1] if body else ""
    # The Status bullet stays tight only under a top-level unordered item it can continue. After
    # an ordered item, an indented continuation line, a nested item, a thematic break such as
    # `* * *` or a paragraph, a bullet straight underneath fails markdownlint MD032, so a blank
    # line goes first. It takes the marker of the nearest top-level unordered item above it,
    # since a dash in a star or plus list fails MD004; a body with no such item takes a dash.
    # A line inside a fence, an HTML comment or a raw HTML block such as `<details>` is not an
    # item, so it sets no marker and keeps no bullet tight. An unclosed fence runs to the end of
    # the body, so the bullet written after it still falls inside that fence.
    tight = bool(body) and _unfenced_mask(body)[-1] and _top_level_item(last)
    owner = next((ln for ln in reversed(_unfenced_lines(body)) if _top_level_item(ln)), "-")
    marker = owner[0]
    bullet = f"{marker} **Status:** {label}"
    entry["body"] = (body + ("\n" if tight else "\n\n") + bullet).strip() if body else bullet
    entry["fields"]["status"] = label
    return True


def _unknown_ids(wanted: list[str], known: set[str]) -> bool:
    """True (having printed the refusal) when an id names no lesson in the log. A typo'd id
    that reports '0 closed' and exits 0 is a no-op wearing a success: the operator believes
    the lesson was closed and the close gate is then judging something nobody looked at."""
    unknown = sorted(set(wanted) - known)
    if not unknown:
        return False
    print(f"error: unknown lesson id(s): {', '.join(unknown)} - the log holds "
          f"{', '.join(sorted(known)) if known else 'no lessons'}", file=sys.stderr)
    return True


def _revalidate_write(args: argparse.Namespace, path: Path, text: str,
                      entries: list[dict], changed: list[str], verb: str) -> int:
    """Persist a close/extend/stamp pass and report it."""
    if changed:
        write_project_file(path, project_header_of(text), entries)
    if args.format == "json":
        print(json.dumps({verb: changed}, indent=2))
    else:
        for cid in changed:
            print(f"{verb.capitalize()} {cid}")
        print(f"{len(changed)} {verb}")
    return 0


def cmd_revalidate(args: argparse.Namespace) -> int:
    """List open project lessons with their validity horizon, or act on them: `--close` the
    ones no longer true, `--extend` the ones still true past their horizon, `--stamp` the ones
    carrying no horizon at all. Deterministic; the judgement stays the operator's, the record
    is mechanical - and the close gate reads that record.

    `--extend` requires a reason and writes it, dated, as the lesson's `Revalidated:` bullet;
    `--unjudged-since DATE` reads those bullets back, so a re-validation pass is checked by one
    command rather than by trusting that the dates moved for a reason."""
    try:
        resolve_prose(args, ("reason",),
                      required=("reason",) if getattr(args, "extend", None) else ())
    except ValueError as exc:
        print(f"error: --extend records why the lesson still holds: {exc}", file=sys.stderr)
        return 2
    since = getattr(args, "unjudged_since", None)
    if getattr(args, "range", None) is not None and since is None:
        print("error: --range scopes --unjudged-since; pass --unjudged-since DATE with it",
              file=sys.stderr)
        return 2
    path = _project_file(args)
    if since is not None:
        return _report_unjudged(args, path, since)
    if not path.is_file():
        if args.format == "json":
            print(json.dumps({"open": [], "closed": []}, indent=2))
        else:
            print(f"No lessons file at {path}; nothing to re-validate.")
        return 0
    text = path.read_text(encoding="utf-8")
    entries = parse_project_lessons(text)
    days = resolve_validity_days(getattr(args, "root", "."), getattr(args, "days", None))
    today = sdlc_md.now_date()
    known = {e["id"] for e in entries}
    if args.close:
        if _unknown_ids(args.close, known):
            return 2
        wanted = set(args.close)
        closed = [e["id"] for e in entries if e["id"] in wanted and close_entry(e, args.reason)]
        return _revalidate_write(args, path, text, entries, closed, "closed")
    if getattr(args, "extend", None):
        if _unknown_ids(args.extend, known):
            return 2
        wanted = set(args.extend)
        shut = [e["id"] for e in entries if e["id"] in wanted and is_closed(e)]
        if shut:
            print(f"error: cannot extend closed lesson(s): {', '.join(sorted(shut))} - a closed "
                  "lesson is no longer valid; record a new one instead of reviving it",
                  file=sys.stderr)
            return 2
        extended = []
        record = f"{today} - {' '.join(args.reason.split())}"   # one line, so it parses back
        for e in entries:
            if e["id"] in wanted:
                upsert_field(e, "Review-by", add_days(today, days))
                upsert_field(e, REVALIDATED_FIELD, record)
                extended.append(e["id"])
        return _revalidate_write(args, path, text, entries, extended, "extended")
    if getattr(args, "stamp", False):
        stamped = []
        for e in entries:
            if is_closed(e) or horizon_of(e, days) is not None:
                continue
            if not _is_iso_date(e["fields"].get("added", "")):
                upsert_field(e, "Added", today)
            upsert_field(e, "Review-by", add_days(today, days))
            stamped.append(e["id"])
        return _revalidate_write(args, path, text, entries, stamped, "stamped")
    open_entries = [{"id": e["id"], "title": e["title"], "horizon": horizon_of(e, days),
                     **_revalidated_row(e)}
                    for e in entries if not is_closed(e)]
    if args.format == "json":
        print(json.dumps({"open": open_entries, "count": len(open_entries),
                          "today": today, "validity_days": days}, indent=2))
        return 0
    if not open_entries:
        print("No open lessons.")
        return 0
    for e in open_entries:
        horizon = e["horizon"]
        mark = ("no horizon" if horizon is None
                else f"EXPIRED {horizon}" if horizon < today else f"valid to {horizon}")
        print(f"{e['id']}  {e['title']}  [{mark}]")
    print(f"{len(open_entries)} open lesson(s) - close the stale ones with "
          "`lessons revalidate --close L-NNNN`, keep the still-true ones with `--extend "
          "L-NNNN --reason R`, give the undated ones a horizon with `--stamp`")
    return 0


def _revalidated_row(entry: dict) -> dict:
    """The latest revalidation as the JSON rows carry it."""
    stamp, reason = revalidated_of(entry)
    return {"revalidated": stamp, "revalidated_reason": reason}


def _report_unjudged(args: argparse.Namespace, path: Path, since: str) -> int:
    """`revalidate --unjudged-since DATE [--range A:B]`: exit 1 listing each open lesson in scope
    with no `Revalidated:` date on or after DATE, 0 when there is none, 2 on a malformed date or
    range, or a scope holding no lesson at all (a typo'd range must not pass as judged)."""
    if not _real_date(since):
        print(f"error: --unjudged-since takes a date as YYYY-MM-DD, not {since!r}",
              file=sys.stderr)
        return 2
    span = getattr(args, "range", None)
    lo, hi = 0, 9999
    if span is not None:
        m = LESSON_RANGE_RE.match(span.strip())
        if not m:
            print(f"error: --range takes L-NNNN:L-NNNN, not {span!r}", file=sys.stderr)
            return 2
        lo, hi = sdlc_md.id_number(m.group(1)), sdlc_md.id_number(m.group(2))
        if lo > hi:
            print(f"error: --range {span} runs backwards; name the lower id first",
                  file=sys.stderr)
            return 2
    scope_name = span.strip() if span is not None else "the log"
    entries = (parse_project_lessons(path.read_text(encoding="utf-8"))
               if path.is_file() else [])
    scope = [e for e in entries if lo <= (sdlc_md.id_number(e["id"]) or 0) <= hi]
    if not scope:
        where = f"{scope_name} in {path}" if span is not None else str(path)
        print(f"error: no lesson in {where} - a scope holding nothing proves nothing judged",
              file=sys.stderr)
        return 2
    open_ = [e for e in scope if not is_closed(e)]
    unjudged = [e for e in open_ if (revalidated_of(e)[0] or "") < since]
    rows = [{"id": e["id"], "title": e["title"], **_revalidated_row(e)} for e in unjudged]
    if args.format == "json":
        print(json.dumps({"unjudged": rows, "count": len(rows), "open": len(open_),
                          "since": since, "range": span}, indent=2))
    else:
        for r in rows:
            last = (f"last revalidated {r['revalidated']}" if r["revalidated"]
                    else "never revalidated")
            print(f"{r['id']}  {r['title']}  [{last}]")
        print(f"{len(rows)} of {len(open_)} open lesson(s) in {scope_name} unjudged since "
              f"{since}" + (" - close each with `--close L-NNNN --reason R` or keep it with "
                            "`--extend L-NNNN --reason R`" if rows else ""))
    return 1 if rows else 0


# -----------------------------------------------------------------------------
# The class store: one committed row per failure class, counted and injected
# -----------------------------------------------------------------------------
#
# The prose tiers above record a lesson each time it is written, so a class that recurs is
# written again as a new lesson and its repeats are never counted. The store keeps one row per
# failure CLASS: a repeat appends a hit to the row, and each row names the phases whose output
# carries it (plan, build, review), so the rule reaches the agent doing the work rather than a
# digest nobody opens. Committed, unlike `.local/`, so every clone reads the same classes.
#
# Row: {id, class, rule, behaviour, inject, hits, state, recorded_run, recorded_source}. `id` is
# the stable class code (`LC-001`) a Try item or a finding cites; `class` is its short name;
# `recorded_source` is the document that recorded it (`retro:RETRO0012`). A hit is
# {run, unit, source}. A row is never deleted: the close moves it to `graduating` (with the
# `cr` asking for its path to be fixed) or `retired`; when that CR closes, the close moves the row
# to `graduated` if the CR shipped (Complete or Superseded) and to `retired` if it was Rejected,
# since nothing was fixed. A retired class's next repeat puts it back in force.

STORE_FILE = "sdlc-studio/lessons.jsonl"
#: The generic classes bundled with the skill (D0261). A project with no store of its own reads
#: them, so a greenfield plan and review carry lessons; its first write creates its own store
#: from them, so the codes it cites stay the codes it was shown. Never written.
SEED_FILE = Path(__file__).resolve().parent.parent / "templates" / "lessons-seed.jsonl"
SEED_LABEL = "the skill's bundled seed, templates/lessons-seed.jsonl"
PHASES = ("plan", "build", "review")
STATES = ("active", "graduating", "graduated", "retired")
#: The states still injected and reported. A `graduating` class has its CR filed, not its
#: fix landed, so its rule still has to reach the work.
LIVE_STATES = ("active", "graduating")
#: Repeats after recording that make a class a request to fix its path, not a note to reread.
GRADUATE_AT = 2
#: A class with no hit in this many of the most recent runs retires, unless it is injected at
#: build: a builder trap reaches every lane brief, so it is quiet because it works, and it leaves
#: the briefs only when its graduation CR closes.
QUIET_RUNS = 5
#: How many lessons the plan carries, and how many general ones a review brief fills up to. Five
#: is what a reader holds while working.
#: The lane brief is not capped: a build class leaves only when its graduation CR closes, so a cap
#: would drop the oldest builder traps from the brief while they are still live.
INJECT_MAX = 5
#: How many build lessons a lane brief carries: the classes with hits are about seven, so
#: a brief that fits them all is kept whole and a store that has grown is cut to the most relevant.
LANE_MAX = 8
#: A class applies to the units whose Affects names one of its `files`. Past this many files it
#: has struck too widely for them to say where it applies, so it stays general.
SCOPE_MAX = 8
#: Files gained from hits scope a class only once this many units back them: one hit is as
#: likely to say where a unit happened to be working as what the class is about.
SCOPE_MIN_UNITS = 2
#: The row keys of a scope: the units whose hits gave a class its files (absent when a person
#: set them), and the mark that holds a class general whatever it gains.
FILES_FROM_HITS, GENERAL_MARK = "files_from_hits", "general"
#: The most a unit's lessons block may take, in tokens estimated at CHARS_PER_TOKEN characters.
LESSON_TOKEN_CAP = 1500
CHARS_PER_TOKEN = 4
CLASS_CODE_RE = re.compile(r"^LC-(\d{3,})$")


def store_path(repo_root) -> Path:
    return Path(repo_root) / STORE_FILE


def store_source(repo_root) -> str:
    """Where `load_store` reads this project's classes from: its own store, else the seed."""
    return STORE_FILE if store_path(repo_root).is_file() else SEED_LABEL


def load_store(repo_root) -> list[dict]:
    """Every row of the project's store, in file order, or of the bundled seed when the project
    has none yet (an empty store is a store: it replaces the seed). A line that is not a JSON
    object raises ValueError naming the line, because a lesson silently skipped is a lesson that
    stops reaching the work; a missing seed raises OSError naming it, as a broken install."""
    path = store_path(repo_root)
    if not path.is_file():
        path = SEED_FILE
    label = STORE_FILE if path != SEED_FILE else SEED_LABEL
    rows = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{label} line {n} is not JSON: {exc.msg}") from exc
        if not isinstance(row, dict) or not CLASS_CODE_RE.match(str(row.get("id") or "")):
            raise ValueError(f"{label} line {n} is not a lesson row with an LC-NNN id")
        rows.append(row)
    return rows


def _norm_path(path: str) -> str:
    """One spelling of an Affects path: no surrounding space or backticks, no leading `./`."""
    text = str(path or "").strip().strip("`").strip()
    return posixpath.normpath(text) if text else ""


def _source_paths(paths) -> list[str]:
    """The source files among `paths`, normalised, each once: tests, changelog fragments and
    the project's own `sdlc-studio/` records are left out."""
    from file_finding import is_test_path  # noqa: PLC0415 - sibling; only a hit pays for it
    out: list[str] = []
    for raw in paths:
        path = _norm_path(raw)
        parts = path.split("/")
        if (not path or path in out or is_test_path(path) or parts[0] in ("sdlc-studio",
                "changelog.d") or {"tests", "__tests__"} & set(parts[:-1])):
            continue
        out.append(path)
    return out


def unit_source_files(repo_root, unit: str) -> list[str]:
    """The source files of `unit`'s Affects, or [] for no unit, one that does not resolve, or
    one that cannot be read."""
    if not unit:
        return []
    try:
        found = sdlc_md.find_by_id(repo_root, unit)
        if not found:
            return []
        text = Path(found[0]).read_text(encoding="utf-8")
    except (OSError, ValueError):
        return []
    return _source_paths(sdlc_md.affects_files(text))


def _from_hits(row: dict) -> bool:
    """Whether the class's files were gathered by a tool rather than set by a person: from
    its hits, or by `escape.py to-class` from the one bug it was read from."""
    return FILES_FROM_HITS in row or str(row.get("recorded_source") or "").startswith("escape:")


def _gain_from_hit(repo_root, row: dict, unit: str) -> list[str]:
    """Add the source files of a hit's `unit` to the class's `files`, note the unit as backing
    them unless a person set them, and return the files gained."""
    files = unit_source_files(repo_root, unit)
    if not files:
        return []
    held = list(row.get("files") or ())
    if not held or _from_hits(row):
        units = list(row.get(FILES_FROM_HITS) or ())
        if unit not in units:
            row[FILES_FROM_HITS] = units + [unit]
    have = {_norm_path(f) for f in held}
    gained = [f for f in files if f not in have]
    if gained:
        row["files"] = held + gained
    return gained


def _files_of_new_hits(repo_root, rows: list[dict]) -> None:
    """Every hit `rows` holds that the store on disk does not adds its unit's source files to
    the class. Done at the write, so each command that records a hit does it."""
    try:
        before = {r["id"]: r for r in load_store(repo_root)}
    except (OSError, ValueError):
        return
    for row in rows:
        old = {(h.get("source"), h.get("unit"))
               for h in before.get(row.get("id"), {}).get("hits") or ()}
        for hit in row.get("hits") or ():
            if (hit.get("source"), hit.get("unit")) not in old:
                _gain_from_hit(repo_root, row, hit.get("unit"))


def _general_why(row: dict) -> str:
    """Why a class is general, or "" when its files scope it."""
    held = len({_norm_path(f) for f in row.get("files") or ()} - {""})
    if row.get(GENERAL_MARK):
        return "marked general"
    if not held:
        return "no files"
    units = len(row.get(FILES_FROM_HITS) or ())
    if _from_hits(row) and units < SCOPE_MIN_UNITS:
        return (f"{held} files backed by hits of {units} unit(s), "
                f"scoped from {SCOPE_MIN_UNITS}")
    if held > SCOPE_MAX:
        return f"{held} files, over the limit of {SCOPE_MAX}"
    return ""


def scope_of(row: dict) -> set:
    """The files that scope a class, or an empty set for a general one (`_general_why`)."""
    return set() if _general_why(row) else (
        {_norm_path(f) for f in row.get("files") or ()} - {""})


def _glob_matches(path: str, pattern: str) -> bool:
    """`fnmatch`, where a whole `**/` segment may also stand for no folder."""
    *heads, tail = re.split(r"(?<![^/])\*\*/", pattern)
    starts = {0}    # where in `path` the next part may begin; a set, so no choice is tried twice
    for head in heads:
        ends = {e for s in starts for e in range(s, len(path) + 1)
                if fnmatch.fnmatchcase(path[s:e], head)}
        if not ends:
            return False
        # the double star after `head` stands for no folder, or for anything ending in `/`
        starts = ends | {i + 1 for i in range(min(ends), len(path)) if path[i] == "/"}
    return any(fnmatch.fnmatchcase(path[s:], tail) for s in starts)


def _paths_meet(one: str, other: str) -> bool:
    """Whether two paths can name the same file: either is the other, a folder holding it, or a
    glob matching it."""
    return any(a == b or b.startswith(a + "/")
               or (("*" in a or "?" in a) and _glob_matches(b, a))
               for a, b in ((one, other), (other, one)))


def _scope_meets(scope: set, named: set) -> bool:
    return any(_paths_meet(f, a) for f in scope for a in named)


def scoped_matches(repo_root, affects_by_unit: dict) -> dict:
    """`{unit: [class codes]}`: the live classes whose own `files` each unit's Affects names.
    General classes are not listed, and an unreadable store matches nothing (the phase digest
    beside it reports the error)."""
    try:
        rows = [r for r in load_store(repo_root) if r.get("state") in LIVE_STATES]
    except (OSError, ValueError):
        return {}
    out = {}
    for unit, affects in affects_by_unit.items():
        named = {_norm_path(a) for a in affects}
        out[unit] = [r["id"] for r in rows if _scope_meets(scope_of(r), named)]
    return out


def fill_class_files(repo_root) -> dict:
    """Give each live class the source files of the units its hits name, and return
    `{gained: {code: [files]}, general: [codes], changed: bool}`. A second run gains nothing
    and writes nothing."""
    rows = load_store(repo_root)
    gained, general, changed = {}, [], False
    for row in rows:
        if row.get("state") not in LIVE_STATES:
            continue
        before = (list(row.get("files") or ()), list(row.get(FILES_FROM_HITS) or ()))
        for hit in row.get("hits") or ():
            new = _gain_from_hit(repo_root, row, hit.get("unit"))
            if new:
                gained.setdefault(row["id"], []).extend(new)
        changed |= before != (list(row.get("files") or ()), list(row.get(FILES_FROM_HITS) or ()))
        if not scope_of(row):
            general.append(row["id"])
    if changed:
        save_store(repo_root, rows)
    return {"gained": gained, "general": general, "changed": changed}


def mark_general(repo_root, code: str, general: bool) -> None:
    """Hold the class `code` general whatever files it gains, or with `general` False let its
    files scope it again. An unknown code raises ValueError and writes nothing."""
    rows = load_store(repo_root)
    row = find_class(rows, code)
    if row is None:
        raise ValueError(f"no class {code} in {store_source(repo_root)}")
    if bool(row.get(GENERAL_MARK)) == general:
        return
    if general:
        row[GENERAL_MARK] = True
    else:
        row.pop(GENERAL_MARK, None)
    save_store(repo_root, rows)


def save_store(repo_root, rows: list[dict]) -> None:
    """Write the project's store atomically, one row per line, so a diff shows the one class
    that moved. Always the project's: rows `load_store` read from the seed land here, which is
    how a project's first write creates its store from the seed. A hit being written for the
    first time adds its unit's source files to its class (`_files_of_new_hits`)."""
    _files_of_new_hits(repo_root, rows)
    sdlc_md.atomic_write(store_path(repo_root),
                         "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))


def _class_key(name: str) -> str:
    return " ".join(re.sub(r"[-_]", " ", str(name or "")).lower().split())


def find_class(rows: list[dict], ref: str) -> dict | None:
    """The row a Try item or a finding names: by its code (`LC-003`), else by its class name
    compared case- and spacing-blind, so the same class named twice is one class."""
    ref = str(ref or "").strip()
    if CLASS_CODE_RE.match(ref.upper()):
        return next((r for r in rows if r["id"] == ref.upper()), None)
    key = _class_key(ref)
    return next((r for r in rows if key and _class_key(r.get("class")) == key), None)


def next_class_id(rows: list[dict]) -> str:
    nums = [int(m.group(1)) for r in rows if (m := CLASS_CODE_RE.match(r["id"]))]
    return f"LC-{max(nums, default=0) + 1:03d}"


def new_lesson(rows: list[dict], cls: str, rule: str, behaviour: str,
               inject=PHASES, run: str = "", source: str = "") -> dict:
    """Append a new active class to `rows` and return it. Recording a class is not a repeat of
    it, so it starts with no hits; `recorded_run` is what "hits after recording" is read from,
    and `recorded_source` is how a second read of the recording item is told from a repeat."""
    bad = [p for p in inject if p not in PHASES]
    if bad or not inject:
        raise ValueError(f"inject must name one or more of {', '.join(PHASES)}, got "
                         f"{', '.join(inject) or 'nothing'}")
    row = {"id": next_class_id(rows), "class": " ".join(str(cls).split()),
           "rule": " ".join(str(rule).split()), "behaviour": " ".join(str(behaviour).split()),
           "inject": [p for p in PHASES if p in inject], "hits": [], "state": "active",
           "recorded_run": run, "recorded_source": source}
    rows.append(row)
    return row


def add_hit(row: dict, run: str, unit: str = "", source: str = "", finding: str = "") -> bool:
    """Record one repeat of the class, with the finding that named it when there is one.
    Idempotent on (source, unit), NOT on the run: the same retro item read twice is one repeat
    whatever run each read was told it belonged to, so a manual extract followed by the close's
    own cannot count it twice. A source that recurs across runs names its run itself (the
    close's `critic:<run>`). A repeat of a retired class puts it back in force: it retired
    because it had stopped recurring, and it has not. Returns whether a hit was added."""
    hits = row.setdefault("hits", [])
    if any(h.get("source") == source and h.get("unit") == unit for h in hits):
        return False
    key = {"run": run, "unit": unit, "source": source}
    hits.append({**key, "finding": finding} if finding else key)
    if row.get("state") == "retired":
        row["state"] = "active"
        row.pop("retired_run", None)
    return True


def active_for(repo_root, phase: str) -> list[dict]:
    """The live lessons injected at `phase`, most-repeated first (newest class on a tie), so
    a cap drops the quietest. Uncapped: `phase_digest` caps plan and review, never build, and
    the renderer says how many it dropped."""
    rows = [r for r in load_store(repo_root)
            if r.get("state") in LIVE_STATES and phase in (r.get("inject") or ())]
    return sorted(rows, key=lambda r: (-len(r.get("hits") or ()), -int(r["id"][3:])))


def phase_digest(repo_root, phase: str) -> dict:
    """What `phase`'s output carries: `{phase, lessons, active, source, error}`. Plan and review
    carry at most INJECT_MAX; build carries every live class injected at build, since a build
    class is never retired for being quiet and leaves only when its graduation CR closes
    (`close_pass`). An unreadable store is reported in `error`, never read as a store with
    nothing in it."""
    source = store_source(repo_root)
    try:
        rows = active_for(repo_root, phase)
    except (OSError, ValueError) as exc:
        return {"phase": phase, "lessons": [], "active": 0, "source": source, "error": str(exc)}
    return {"phase": phase, "lessons": rows if phase == "build" else rows[:INJECT_MAX],
            "active": len(rows), "source": source, "error": ""}


def render_phase(digest: dict) -> list[str]:
    """A phase digest as brief lines: each lesson's rule, then what to do differently."""
    phase = digest.get("phase") or "?"
    if digest.get("error"):
        return [f"LESSONS UNREADABLE for {phase}: {digest['error']}. Reported rather than "
                f"omitted: a brief that drops them cannot be told from one with none."]
    items = digest.get("lessons") or []
    source = digest.get("source") or STORE_FILE
    if not items:
        return [f"Lessons for {phase}: none active in {source}."]
    lines = [f"Lessons for {phase} ({len(items)} of {digest.get('active', len(items))} active"
             f"{', from ' + source if source != STORE_FILE else ''}) "
             f"- apply these while you work:"]
    for r in items:
        lines.append(f"  {r['id']} {r.get('class', '')} ({len(r.get('hits') or ())} hit(s)): "
                     f"{r.get('rule', '')}")
        lines.append(f"    Behaviour: {r.get('behaviour', '')}")
    if digest.get("active", 0) > len(items):
        lines.append(f"  (+{digest['active'] - len(items)} more active, fewer hits)")
    if phase == "review":
        # What turns a review into a hit: the close counts a REJECT that cites the code.
        lines.append("  A finding that repeats one of these cites its code after the origin "
                     "tag, `[new] ... [LC-NNN]`, and the close counts it as a hit.")
    return lines


_TOKEN_RE = re.compile(r"`([^`\s]{4,})`")


def _lesson_tokens(row: dict) -> set:
    """The backticked names a lesson's own text uses (`sprint.py`, `changelog.d/<id>.md`), the
    words that tie it to the files and commands a unit touches."""
    text = f"{row.get('rule', '')} {row.get('behaviour', '')}"
    return {t.strip(".,;:()").lower() for t in _TOKEN_RE.findall(text)}


def _token_in(token: str, blob: str) -> bool:
    """Whether a lesson's backticked name occurs in a unit's text: the whole name, its basename
    (`lib/lanes.py` reads `scripts/lanes.py`), or, for a name with a `<placeholder>` part, a path that
    fills it (`changelog.d/<id>.md` reads `changelog.d/BG2105.md`)."""
    if "<" in token:
        parts = re.split(r"<[^>]*>", token)
        if len("".join(parts)) < 3:
            return False
        pattern = r"[^/\s]+".join(re.escape(part) for part in parts)
        return re.search(pattern, blob) is not None
    base = token.rsplit("/", 1)[-1]
    return token in blob or (len(base) >= 4 and "." in base and base in blob)


def lane_digest(digest: dict, units: list, cap: int = LANE_MAX, affects=(),
                token_cap: int = LESSON_TOKEN_CAP) -> dict:
    """A digest narrowed to what some units bear on, for their briefs only (`phase_digest`
    still carries every live build class, BG1482). `affects` are the units' declared files and
    `units` is one text per unit that general classes are ranked against.

    A class scoped by `files` (`scope_of`) is carried only when `affects` names one of them.
    Those that match come first, most hits then newest, and are not held to `cap`. General
    classes fill what is left of `cap`, ranked by how many of their own backticked names occur
    in a unit's text, then hits, then newest. Each is taken in that order while the rendered
    block stays within `token_cap`, so one too long to fit is passed over and the next is
    still tried. What is left out is named in `rest` (it applies) and
    `elsewhere` (scoped to other files). A digest with an error is returned as it is."""
    rows = list(digest.get("lessons") or [])
    if digest.get("error") or not rows:
        return digest
    blob = "\n".join(units).lower()
    named = {_norm_path(a) for a in affects}
    matched, general, elsewhere = [], [], []
    for r in rows:
        scope = scope_of(r)
        if not scope:
            general.append(r)
        elif _scope_meets(scope, named):
            matched.append(r)
        else:
            elsewhere.append(r["id"])

    def weight(r: dict) -> tuple:
        return (-len(r.get("hits") or ()), -int(r["id"][3:]))

    matched.sort(key=weight)
    general.sort(key=lambda r: (-sum(1 for t in _lesson_tokens(r) if _token_in(t, blob)),
                                *weight(r)))
    ranked = matched + general[:max(0, cap - len(matched))]
    applies = [r for r in rows if r["id"] not in elsewhere]
    ids = {r["id"] for r in matched}
    def block(kept: list) -> dict:
        shown = {r["id"] for r in kept}
        return {**digest, "lessons": kept, "lane": True, "token_cap": token_cap,
                "matched": [r["id"] for r in kept if r["id"] in ids],
                "cut_matched": len(ids - shown), "elsewhere": elsewhere,
                "rest": [r["id"] for r in applies if r["id"] not in shown]}

    out = block([])
    for r in ranked:
        tried = block([*out["lessons"], r])
        if estimated_tokens(render_lane(tried)) <= token_cap:
            out = tried
    return out


def estimated_tokens(lines: list[str]) -> int:
    return -(-len("\n".join(lines)) // CHARS_PER_TOKEN)


def review_digest(repo_root, affects) -> dict:
    """The review brief's lessons for a unit (or several) declaring `affects`: `lane_digest`
    over every live review class, at most INJECT_MAX general ones."""
    digest = phase_digest(repo_root, "review")
    if digest.get("error"):
        return digest
    rows = active_for(repo_root, "review")
    return lane_digest({**digest, "lessons": rows}, [], INJECT_MAX, affects)


def render_lane(digest: dict) -> list[str]:
    """A unit's lesson block: the narrowed digest, the cap it is held to and a count of what it
    leaves out. Any other digest renders as `render_phase` does."""
    lines = render_phase(digest)
    if not digest.get("lane"):
        return lines
    lines = [ln for ln in lines if not ln.startswith("  (+")]
    if digest.get("lessons"):
        lines[0] = f"{lines[0][:-1]} (block capped at {digest['token_cap']} tokens):"
    elif digest.get("rest") or digest.get("elsewhere"):
        lines = [f"Lessons for {digest['phase']}: none of the {digest['active']} active is "
                 f"printed here."]
    cut = digest.get("cut_matched", 0)
    other = len(digest.get("rest") or ()) - cut
    left = [f"{n} {what}" for n, what in (
        (cut, "naming this unit's files, over the cap"),
        (other, "general, ranked below the cap"),
        (len(digest.get("elsewhere") or ()), "scoped to files it does not name")) if n]
    if left:
        note = f"  Not shown: {'; '.join(left)}. `lessons.py classes` lists every one with its rule."
        at = next((i for i, ln in enumerate(lines) if ln.startswith("  A finding that")),
                  len(lines))
        lines.insert(at, note)
    return lines


def repeats_after_recording(row: dict) -> int:
    """How many times the class recurred after the run that recorded it: distinct (run, unit)
    pairs, so a retro and a review naming the same repeat count it once. A hit naming no unit
    is one of its run's unit hits when that run has any - a retro Try item citing the class
    beside the REJECT that cited it on US0001 is one repeat, not two."""
    rec = row.get("recorded_run")
    units: dict[str, set] = {}
    for h in row.get("hits") or ():
        if h.get("run") != rec:
            units.setdefault(h.get("run"), set()).add(h.get("unit") or "")
    return sum(len(u - {""}) or 1 for u in units.values())


def _graduation_cr(row: dict, run: str) -> tuple[str, dict]:
    """The title and filer fields of the CR a recurring class files. It asks for the failing
    path to be fixed first, and admits a check only in exchange for a constraint it retires: a
    repeat that files one more check is how a process ratchets shut. The rule and every hit,
    with the finding that named it, travel into it, so whoever grooms it reads the evidence
    rather than a pointer to it."""
    hits = [f"{h.get('run')}{' on ' + h['unit'] if h.get('unit') else ''} "
            f"({h.get('source') or 'source unrecorded'})"
            f"{': ' + h['finding'] if h.get('finding') else ''}" for h in row.get("hits") or ()]
    where = [f"{h.get('run')} on {h['unit']}" if h.get("unit")
             else f"{h.get('run')} ({h.get('source') or 'source unrecorded'})"
             for h in row.get("hits") or ()]
    n = repeats_after_recording(row)
    summary = (f"The failure class {row['id']} ({row.get('class')}) recurred {n} time(s) after it "
               f"was recorded in {row.get('recorded_run') or 'an unrecorded run'}, while its rule "
               f"was injected into the work. A rule that is read and repeated anyway needs the "
               f"path it fails on fixed, not another reading and not one more check. This CR "
               f"carries the class and its evidence, not a design.\n\n"
               f"Rule: {row.get('rule')}\n\nBehaviour asked of the agent: {row.get('behaviour')}"
               f"\n\nHits:\n\n" + "\n".join(f"- {h}" for h in hits))
    return (f"Prevent or retire lesson {row['id']} ({row.get('class')})", {
        "summary": summary, "priority": "Medium", "ctype": "Improvement", "size": "M",
        # The row moves to `graduated` when this CR closes Complete or Superseded, and to
        # `retired` when it is Rejected. Where the fix lands is a grooming decision the close
        # cannot make, so it is not guessed here.
        "affects": STORE_FILE,
        "impact": (f"Every lane and review the class reaches: each repeat of {row['id']} has "
                   f"cost a review round, {n} so far."),
        # Each hit by run and unit only: its finding, already listed in the summary, is
        # reviewer prose, and a criterion carrying it verbatim could read to the filer as a
        # command-shaped `Verify:` and be refused.
        "acs": [f"The code path each recorded hit names (its finding is under Hits above) is "
                f"fixed, so the failure {row['id']} describes cannot recur there: "
                f"{'; '.join(where)}.",
                "Any check this CR proposes names the lane, refusal, baseline or pin it "
                "retires, and ships only in exchange for it; a check that retires nothing is "
                "not added.",
                f"Once the path is fixed and this CR closes Complete, {row['id']} reads "
                f"`graduated` in {STORE_FILE}; a class that no longer describes a live failure "
                f"is Rejected here instead, and the close then retires it until it recurs."],
        # The lean run opens no batch span, so without this the filer stamps the CR as raised
        # outside any batch, although the close of `run` raised it.
        "_batch": f"{run} close, {sdlc_md.now_iso8601()}"})


#: A class code cited in prose (`LC-019`, `(LC-021)`), not the tail of a longer token.
CITED_CLASS_RE = re.compile(r"(?<![\w-])LC-\d{3,}")
#: A bug's `## Summary` section, to the next heading.
_SUMMARY_RE = re.compile(r"(?ms)^##\s+Summary\s*$(.*?)(?=^##\s|\Z)")
#: The retro sections whose items state a repeat in prose; a Try item is counted by its tag.
CITING_SECTIONS = ("Stop", "Keep")


def run_citations(repo_root, state: dict, retro_id: str | None = None) -> list[tuple[str, str]]:
    """`(class code, finding)` for each class the run's own records cite outside a REJECT: a bug
    filed in the run whose Summary cites it (the finding is the bug's id), and the retro's Stop
    or Keep section citing it outside an HTML comment (the finding is `<retro> Stop|Keep`).

    A bug is the run's when the report places it in the run's window by its `Raised-in-batch`
    moment (`sprint_report._open_findings`, the placement the close reads); a run with no
    recorded start places none, so no bug is read."""
    import sprint_report  # noqa: PLC0415 - deferred: the sibling that owns finding placement
    out: list[tuple[str, str]] = []
    filed, _open = sprint_report._open_findings(Path(repo_root), state or {})
    placed = set(filed or ())
    for path in sdlc_md.artifact_files("bug", Path(repo_root)):
        bid = sdlc_md.extract_record_id(path.stem) or path.stem
        if sdlc_md.norm_id(bid) not in placed:
            continue
        m = _SUMMARY_RE.search(sdlc_md.read_text_safe(path))
        out += [(code, bid) for code in CITED_CLASS_RE.findall(m.group(1) if m else "")]
    if retro_id:
        import retro  # noqa: PLC0415 - deferred: retro imports this module at its top
        path = retro.find_retro(repo_root, retro_id)
        text = re.sub(r"<!--.*?-->", "", sdlc_md.read_text_safe(path) if path else "",
                      flags=re.S)
        found_in = retro.sections(text)
        for name in CITING_SECTIONS:
            out += [(code, f"{retro_id} {name}")
                    for code in CITED_CLASS_RE.findall("\n".join(found_in.get(name, [])))]
    return out


def recorded_with_no_run(value) -> bool:
    """Was a class whose `recorded_run` is `value` recorded with no run open? `class-add` then
    stamps "" (a blank label) and a manual `retro.py extract` the retro's id, as typed, in either
    key schema. Any other label names where the class was recorded, so it is not: a run
    (`RUN-...`), or the bundled seed's `back-to-basics-review`, another project's review."""
    label = str(value or "").strip()
    return not label or sdlc_md.norm_id(sdlc_md.stem_record_id(label) or "").startswith("RETRO")


def recent_runs(repo_root, run: str) -> list[str]:
    """Every run on record, oldest first, ending with `run`: the run archive (the cheapest
    source that names runs rather than retros), with the closing run last whether or not it
    has been archived yet."""
    from lib import run_state  # noqa: PLC0415 - deferred, like the other sibling imports
    return [r["run_id"] for r in run_state.archived(repo_root) if r["run_id"] != run] + [run]


#: The terminal statuses of a graduation CR that mean its fix SHIPPED, so the class graduates.
#: Any other terminal status (Rejected) fixed nothing, and the class retires instead: a retired
#: class is revived by its next repeat, a graduated one by nothing.
SHIPPED_CR_STATUSES = frozenset({"Complete", "Superseded"})


def _graduation_cr_closed(repo_root, row: dict) -> tuple[str, str] | None:
    """`(<CR id>, <status>)` when `row` is `graduating` and the CR it filed is at a terminal
    status, else None. The CR's own vocabulary decides what terminal means."""
    if row.get("state") != "graduating" or not row.get("cr"):
        return None
    found = sdlc_md.find_by_id(repo_root, str(row["cr"]))
    if not found:
        return None
    path, type_ = found
    status = sdlc_md.canonical_status(
        sdlc_md.extract_field(sdlc_md.read_text_safe(Path(path)), "Status"),
        sdlc_md.status_vocab(type_, repo_root))
    if not status or not sdlc_md.is_terminal_status(type_, status):
        return None
    return sdlc_md.extract_record_id(Path(path).stem) or str(row["cr"]), status


def close_pass(repo_root, run: str, state: dict | None = None,
               retro_id: str | None = None) -> dict:
    """What the close does to the store, with no operator step: count each REJECT this run
    recorded that cites a class as a hit (a hit on a retired class puts it back in force), count
    a class a bug filed in the run or the retro's Stop or Keep section cites (`run_citations`)
    as one hit for the run, unless something already hit it this run, file
    ONE CR for a class repeated GRADUATE_AT times after it was recorded (the row then reads
    `graduating`), close a `graduating` class whose CR reached a terminal status - `graduated`
    when the CR shipped (Complete or Superseded), `retired` when it was Rejected - and retire an
    active class quiet for the last QUIET_RUNS runs unless it is injected at build (a builder
    trap reaches every lane brief, so quiet is no sign it is obsolete: it leaves only when its
    graduation CR closes). A class with a hit recorded in this run - by a cited REJECT, by a
    retro Try item the close's extract lifted, by a bug or retro citation, or on an earlier pass
    of this same close - stays `graduating`: the repeat is evidence the fix has not held.
    Idempotent: a re-run close adds no hit, files no CR and moves nothing twice.

    Quiet is judged on the last QUIET_RUNS runs THIS clone's archive knows, and only once it
    knows more runs than that, so a fresh clone retires nothing. The archive is per clone while
    the store is committed, so a class recorded or hit in another clone's run names a run this
    archive has never seen; that run is not in this clone's window, and a class none of whose
    runs is in the window retires. Before US0977 an unknown run kept a class active for ever,
    which is how a class recorded in another clone (or under a label that names no run) never
    left the digest. A retirement made on another clone's evidence is undone by the next
    repeat: a hit on a retired class puts it back in force (`add_hit`).

    A class recorded with no run open (`recorded_with_no_run`: a blank label or a retro id) is
    recorded at the next run to close: the first close that finds it active stamps that run as
    its `quiet_from`, once, and the window counts it as one of the class's runs, so the class
    gets its full QUIET_RUNS rather than retiring at that close for naming no run this archive
    knows. Any other label, the bundled seed's included, is judged as another clone's run is.

    Returns `{hits, repeats: [(code, finding)], unknown, reactivated, quiet_from, graduating:
    [(code, cr)], graduated, retired, closed_by: {code: "<CR> <status>"}, errors}`: `hits`
    counts the cited REJECTs, `repeats` the classes a bug or the retro cited, `quiet_from` names
    each class this close stamped; a class retired by a Rejected CR is in `retired` and
    `closed_by`."""
    res = {"hits": 0, "repeats": [], "unknown": [], "reactivated": [], "quiet_from": [],
           "graduating": [], "graduated": [], "retired": [], "closed_by": {}, "errors": []}
    rows = load_store(repo_root)
    if not rows:
        return res
    import critic  # noqa: PLC0415 - deferred: the ledger reader is only needed at close
    hit_now: set[str] = set()
    for code, unit, finding in critic.cited_lessons(repo_root, state or {}):
        row = find_class(rows, code)
        if row is None:
            res["unknown"].append(code)
            continue
        was = row.get("state")
        if add_hit(row, run, unit, f"critic:{run}", finding):
            res["hits"] += 1
            hit_now.add(row["id"])
            if was == "retired":
                res["reactivated"].append(row["id"])
    # A repeat the land, the push gate or the retro caught rather than a REJECT. One hit per
    # class per run, so a bug and the retro citing one repeat count it once, a re-run close adds
    # nothing, and a class a REJECT or a Try item already hit this run keeps the hit it has.
    for code, finding in run_citations(repo_root, state or {}, retro_id):
        row = find_class(rows, code)
        if row is None:
            res["unknown"].append(code)
            continue
        if any(h.get("run") == run for h in row.get("hits") or ()):
            continue
        was = row.get("state")
        add_hit(row, run, "", f"cited:{run}", finding)
        res["repeats"].append((row["id"], finding))
        if was == "retired":
            res["reactivated"].append(row["id"])
    # Every class this run hit, whichever path recorded the hit - a REJECT or a citation just
    # above, a retro Try item the close's extract lifted before this pass, or an earlier pass of
    # this same close (a re-run adds no hit, but the class was still hit this run).
    hit_now |= {r["id"] for r in rows if any(h.get("run") == run for h in r.get("hits") or ())}
    for row in rows:
        if (row.get("state") == "active" and not row.get("quiet_from")
                and recorded_with_no_run(row.get("recorded_run"))):
            row["quiet_from"] = run
            res["quiet_from"].append(row["id"])
    known = recent_runs(repo_root, run)
    window = set(known[-QUIET_RUNS:])
    for row in rows:
        if row.get("state") != "active" or len(known) <= QUIET_RUNS:
            continue
        if "build" in (row.get("inject") or ()):
            continue
        named = ({row.get("recorded_run"), row.get("quiet_from")}
                 | {h.get("run") for h in row.get("hits") or ()})
        if not (named & window):
            row["state"], row["retired_run"] = "retired", run
            res["retired"].append(row["id"])
    for row in rows:
        closed = None if row["id"] in hit_now else _graduation_cr_closed(repo_root, row)
        if not closed:
            continue
        cr, status = closed
        res["closed_by"][row["id"]] = f"{cr} {status}"
        if status in SHIPPED_CR_STATUSES:
            row["state"] = "graduated"
            res["graduated"].append(row["id"])
        else:
            row["state"], row["retired_run"] = "retired", run
            res["retired"].append(row["id"])
    if res["hits"] or res["repeats"] or res["retired"] or res["graduated"] or res["quiet_from"]:
        save_store(repo_root, rows)
    import file_finding  # noqa: PLC0415 - deferred: the filer imports the world, this does not
    for row in rows:
        if row.get("state") != "active" or repeats_after_recording(row) < GRADUATE_AT:
            continue
        title, fields = _graduation_cr(row, run)
        try:
            filed = file_finding.file_finding(repo_root, "cr", title, fields)
        except (OSError, ValueError) as exc:
            res["errors"].append(f"{row['id']} recurred but its CR was not filed: {exc}")
            continue
        # Saved per filing: the state change is what stops a later close filing a second CR.
        row["state"], row["cr"] = "graduating", sdlc_md.norm_id(filed["id"])
        save_store(repo_root, rows)
        res["graduating"].append((row["id"], row["cr"]))
    return res


def close_pass_line(res: dict) -> str:
    """The close pass as one line of the close's output."""
    parts = [f"{res['hits']} hit(s) from cited REJECTs"]
    if res.get("repeats"):
        parts.append(f"{len(res['repeats'])} repeat(s) cited by the run's bugs or retro: "
                     + ", ".join(f"{code} ({finding})" for code, finding in res["repeats"]))
    if res["unknown"]:
        parts.append(f"cited but not in {STORE_FILE}: {', '.join(sorted(set(res['unknown'])))}")
    if res.get("reactivated"):
        parts.append(f"hit again, back in force: {', '.join(res['reactivated'])}")
    if res.get("quiet_from"):
        parts.append(f"recorded with no run, quiet window from this run: "
                     f"{', '.join(res['quiet_from'])}")
    parts += [f"{code} graduating -> {cr}" for code, cr in res["graduating"]]
    closed_by = res.get("closed_by") or {}
    parts += [f"{code} graduated ({closed_by.get(code, '')})"
              for code in res.get("graduated") or ()]
    parts += [f"{code} retired ({closed_by[code]}, nothing fixed)"
              for code in res["retired"] if code in closed_by]
    quiet = [code for code in res["retired"] if code not in closed_by]
    if quiet:
        parts.append(f"quiet for {QUIET_RUNS} runs, retired {', '.join(quiet)}")
    return "lessons: " + "; ".join(parts)


def build_summary_text(entries: list[dict]) -> str:
    """The rolling digest of still-valid lessons. Deterministic for a given input (no date),
    so the generator is reproducible - the byte-identical regeneration AC depends on it, and
    so does the staleness check, which recomputes this and compares."""
    items = digest_items(entries)
    out = [
        "# Lessons Summary", "",
        "Rolling digest of still-valid project lessons, read at sprint start. The full log "
        "with closed entries lives in the project tier (`sdlc-studio/retros/LESSONS.md`); regenerate this "
        "with `lessons summary`.", "",
    ]
    if not items:
        out.append("_No open lessons._")
    for item in items:
        line = f"- **{item['id']}: {item['title']}**"
        if item["gist"]:
            line += f" - {item['gist']}"
        out.append(line)
    return "\n".join(out).rstrip() + "\n"


def _root(args) -> Path:
    """The project root every path in this invocation anchors on.

    One answer per invocation, shared by the lessons log and the summary it writes: a run
    that reads its source from one root and writes its digest against another is how a
    summary comes to describe a project it did not read.
    """
    return verify_ac.resolve_root(args)


def _project_file(args) -> Path:
    """The project-tier lessons file, resolved against `--root`.

    `--project-file` defaults to a RELATIVE path, so taking it verbatim meant every subcommand
    read and wrote relative to the CURRENT DIRECTORY and ignored the root it was handed - then
    reported success naming the path it had used. `sprint close` passes `--root` correctly and
    inherited it: a close run from anywhere but the project root regenerated the digest in the
    wrong place and reported the step green. It worked from the repo root only because cwd
    happened to equal root.

    An ABSOLUTE `--project-file` is honoured as given, so pointing at another project's log
    still works; only the relative default is anchored.

    The root is RESOLVED, not taken verbatim: the family default `.` means "work it out from
    here", so a run from a subdirectory finds the project above it instead of summarising an
    empty log beside the cwd and reporting that as the truth.
    """
    p = Path(args.project_file)
    return p if p.is_absolute() else _root(args) / p


def _default_summary_out(project_file: Path) -> Path:
    """`<repo>/sdlc-studio/retros/LESSONS-SUMMARY.md` derived from the project-file location."""
    rf = project_file.resolve()
    root = rf.parents[2] if len(rf.parents) >= 3 else rf.parent
    return root / "sdlc-studio" / "retros" / "LESSONS-SUMMARY.md"


def rank_lessons(repo_root, lessons_dir=None) -> list[dict]:
    """The cross-project lessons, ordered by what is biting hardest RIGHT NOW.

    A flat, append-only list is what grows until someone has to evict it - and while it grows,
    the lesson that keeps costing you money sits in the middle of it, indistinguishable from
    the one you learned once and fixed. Ranking is what makes the store an instrument instead
    of a diary.

    Three signals, all computed from the files, none asserted:

      recurrence  how many artefacts cite this lesson. A class that has bitten three times in
                  three repos should be at the top of the list before anyone touches the code
                  that will make it four.
      recency     a lesson learned last week outranks one learned last year, at equal
                  recurrence. Ties break toward the newer id.
      guarded     a lesson whose class a shipped test or gate now makes impossible is DEMOTED,
                  not deleted. It has done its job; the history stays, the shouting stops.
                  Declared by the lesson with a `Guard:` field.

    Recomputed on every call, never trusted from a cached value - the same discipline the
    indexes are held to.
    """
    try:
        d, _src = resolve_global_dir(lessons_dir, repo_root)
    except ResolveError:
        return []
    index = d / "_index.md"
    if not index.is_file():
        return []
    rows = parse_index_rows(index)
    ids = [r["id"] for r in rows]
    cites = recurrence(repo_root, ids)

    out = []
    for r in rows:
        lid = r["id"]
        body = ""
        f = d / r["file"] if r.get("file") else None
        if f and f.is_file():
            body = f.read_text(encoding="utf-8", errors="ignore")
        guarded = is_guarded(body)
        # A guarded lesson sorts below every live one, whatever its recurrence: it cannot
        # bite you any more, so it must not crowd out something that can.
        out.append({
            "id": lid,
            "title": r["title"],
            "tags": r.get("tags", []),
            "recurrence": cites.get(lid, 0),
            "guarded": guarded,
            "rank_key": (0 if guarded else 1, cites.get(lid, 0), lid),
        })
    out.sort(key=lambda x: x["rank_key"], reverse=True)
    for i, item in enumerate(out, 1):
        item["rank"] = i
        del item["rank_key"]
    return out


def cmd_rank(args: argparse.Namespace) -> int:
    ranked = rank_lessons(getattr(args, "root", "."), getattr(args, "lessons_dir", None))
    if getattr(args, "limit", 0):
        ranked = ranked[:args.limit]
    if args.format == "json":
        print(json.dumps({"lessons": ranked, "count": len(ranked)}, indent=2))
        return 0
    if not ranked:
        print("no cross-project lessons to rank")
        return 0
    print("Cross-project lessons, by what is biting hardest now:\n")
    for it in ranked:
        mark = " (guarded)" if it["guarded"] else ""
        cited = f"cited x{it['recurrence']}" if it["recurrence"] else "not yet cited"
        print(f"  {it['rank']:2d}. {it['id']}  [{cited}]{mark}")
        print(f"      {it['title']}")
    live = sum(1 for i in ranked if not i["guarded"])
    print(f"\n{live} live, {len(ranked) - live} guarded (demoted - a shipped guard makes the "
          f"class impossible; the history stays, the shouting stops)")
    return 0


def cmd_summary(args: argparse.Namespace) -> int:
    """Refresh the committed rolling lessons summary from the still-valid project lessons."""
    path = _project_file(args)
    entries = parse_project_lessons(path.read_text(encoding="utf-8")) if path.is_file() else []
    # A relative --out anchors on the SAME resolved root the log was read from, so the digest
    # and its source cannot come from two different projects; an absolute one is honoured as
    # given. Taken verbatim, it landed beside whichever directory the run started in.
    out_path = verify_ac.under_root(_root(args), args.out) if args.out else _default_summary_out(path)
    missing = lessons_the_log_lacks(out_path, entries)
    if missing:
        # The summary is derived output, but it is also the only committed copy of what
        # the log held. A log that does not hold a lesson the summary lists is not the log the
        # summary came from - another machine's, a fresh one, or none - and regenerating from it
        # deletes those lessons. A CLOSED lesson is still in the log, so closing still shrinks
        # the digest, and `prune` removes what it deletes from the digest itself.
        print(f"refused: {out_path.name} lists {len(missing)} lesson(s) the log at {path} does "
              f"not hold ({_elide(missing)}), so this log is not the one the summary was built "
              f"from. Restore the log from the machine that ran the last close, or merge it, and "
              f"run this again. Nothing was written.", file=sys.stderr)
        return 1
    text = build_summary_text(entries)
    if not args.dry_run:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        sdlc_md.atomic_write(out_path, text)
    n = sum(1 for e in entries if not is_closed(e))
    if args.format == "json":
        print(json.dumps({"out": str(out_path), "open": n, "written": not args.dry_run}, indent=2))
        return 0
    print(f"{'would write' if args.dry_run else 'wrote'} {n} open lesson(s) -> {out_path}")
    return 0


# -----------------------------------------------------------------------------
# CLI
# -----------------------------------------------------------------------------


def _common(sp: argparse.ArgumentParser) -> None:
    """Flags shared by every subcommand (tier locations, project root, output format)."""
    sp.add_argument("--project-file", default=DEFAULT_PROJECT_FILE,
                    help=f"Project-tier lessons file (default: {DEFAULT_PROJECT_FILE})")
    sp.add_argument("--lessons-dir", default=None,
                    help="Skill-tier lessons directory (default: the running skill's lessons/; "
                         "for `add --global` the config key skill_source_repo wins over it)")
    sp.add_argument("--root", default=".",
                    help="Project root, read for config keys (skill_source_repo, "
                         f"{VALIDITY_DAYS_KEY}) (default: .)")
    sp.add_argument("--format", choices=("text", "json"), default="text")


def build_parser() -> argparse.ArgumentParser:
    """Construct the argparse parser for list, add, prune, and recall."""
    p = argparse.ArgumentParser(
        prog="lessons.py",
        description="Manage sdlc-studio lessons (project and skill tiers).",
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    ls = sub.add_parser("list", help="Print lessons (project tier; --global for skill tier).")
    ls.add_argument("--global", dest="global_", action="store_true",
                    help="List the skill tier from lessons/_index.md")
    _common(ls)
    ls.set_defaults(func=cmd_list)

    ad = sub.add_parser("add", help="Add a lesson (project tier; --global promotes).")
    ad.add_argument("--title", help="Short descriptive title (required unless the "
                                    "--fields-file document carries one)")
    ad.add_argument("--body", help="The lesson text (required unless the --fields-file "
                                   "document carries one)")
    _add_fields_file_arg(ad, "{\"title\": \"...\", \"body\": \"...\"}")
    ad.add_argument("--epic", help="Epic context, e.g. EP0004 (project tier)")
    ad.add_argument("--wave", type=int, help="Wave number (project tier)")
    ad.add_argument("--tags", help="Comma-separated tags")
    ad.add_argument("--origin", help="Origin note for --global (default: cwd name)")
    ad.add_argument("--validity-days", type=int, dest="validity_days",
                    help=f"Validity window for the Review-by horizon (default: "
                         f"{DEFAULT_VALIDITY_DAYS}, or the {VALIDITY_DAYS_KEY} config key)")
    ad.add_argument("--global", dest="global_", action="store_true",
                    help="Promote into the skill tier: a tracked destination is required")
    _common(ad)
    ad.set_defaults(func=cmd_add)

    pr = sub.add_parser("prune", help="Drop project-tier entries tied to old epics.")
    grp = pr.add_mutually_exclusive_group(required=True)
    grp.add_argument("--older", help="Drop entries with Epic <= this, e.g. EP0003")
    grp.add_argument("--epic", help="Drop entries with Epic == this, e.g. EP0004")
    _common(pr)
    pr.set_defaults(func=cmd_prune)

    rc = sub.add_parser("recall", help="Surface skill-tier lessons by tags/query.")
    rc.add_argument("--tags", help="Comma-separated tags to match (substring)")
    rc.add_argument("--query", help="Free-text match against title/tags")
    rc.add_argument("--all", action="store_true", help="Search both tiers")
    _common(rc)
    rc.set_defaults(func=cmd_recall)

    rv = sub.add_parser("revalidate",
                        help="List open project lessons with their validity horizon, or "
                             "--close / --extend / --stamp them.")
    act = rv.add_mutually_exclusive_group()
    act.add_argument("--close", nargs="+", metavar="L-NNNN",
                     help="Close these lesson ids (mark no longer valid)")
    act.add_argument("--extend", nargs="+", metavar="L-NNNN",
                     help="Still true: push the Review-by horizon out by the validity window")
    act.add_argument("--stamp", action="store_true",
                     help="Give every open lesson that has no validity horizon one (the "
                          "backfill for a log written before horizons existed)")
    act.add_argument("--unjudged-since", dest="unjudged_since", metavar="YYYY-MM-DD",
                     help="Exit 1 listing each open lesson with no Revalidated date on or after "
                          "this date; exit 0 when there is none")
    rv.add_argument("--range", metavar="L-NNNN:L-NNNN",
                    help="Scope --unjudged-since to these lesson ids, both ends inclusive")
    rv.add_argument("--reason", help="Why: recorded on each closed lesson's Status, or on each "
                                     "extended lesson's Revalidated line (required by --extend)")
    _add_fields_file_arg(rv, "{\"reason\": \"...\"}")
    rv.add_argument("--days", type=int,
                    help=f"Validity window in days for --extend/--stamp (default: "
                         f"{DEFAULT_VALIDITY_DAYS}, or the {VALIDITY_DAYS_KEY} config key)")
    _common(rv)
    rv.set_defaults(func=cmd_revalidate)

    sm = sub.add_parser("summary",
                        help="Refresh the committed rolling lessons summary (read at sprint start).")
    sm.add_argument("--out", help="Summary output path (default: sdlc-studio/retros/LESSONS-SUMMARY.md)")
    sm.add_argument("--dry-run", action="store_true", help="Report without writing")
    _common(sm)
    sm.set_defaults(func=cmd_summary)

    rk = sub.add_parser("rank",
                        help="Rank the cross-project lessons by what is biting hardest, now.")
    rk.add_argument("--dry-run", action="store_true", help="Report without writing")
    rk.add_argument("--limit", type=int, default=0, help="Show only the top N (0 = all)")
    _common(rk)
    rk.set_defaults(func=cmd_rank)

    cy = sub.add_parser("carry",
                        help="Put a lesson in the fixed-size carried set (displacing one when "
                             "the set is full).")
    cy.add_argument("--id", required=True, metavar="L-NNNN",
                    help="The lesson to carry into the next batch")
    cy.add_argument("--displaces", metavar="L-NNNN",
                    help="The carried lesson this one replaces - required once the set is full, "
                         "because the size is held by construction, not by good intentions")
    cy.add_argument("--reason", help="Why the displaced lesson matters less now (required with "
                                     "--displaces: the judgement IS the record)")
    _common(cy)
    cy.set_defaults(func=cmd_carry)

    cl = sub.add_parser("classes",
                        help=f"List every failure class in {STORE_FILE}: code, state, hits and "
                             f"name - the code a Try item or a finding cites.")
    _common(cl)
    cl.set_defaults(func=cmd_classes)

    ca = sub.add_parser("class-add",
                        help=f"Record one new failure class in {STORE_FILE} outside a retro: the "
                             f"next LC- code, the open run and the source.")
    ca.add_argument("--class", dest="class_name", required=True, metavar="NAME",
                    help="The class's short name; refused when the store already holds it")
    ca.add_argument("--rule", required=True, help="What the class is and the rule it breaks")
    ca.add_argument("--behaviour", required=True, help="What to do differently")
    ca.add_argument("--phase", action="append", required=True, choices=PHASES,
                    help="A phase whose brief carries the class; repeat for more than one")
    ca.add_argument("--source", required=True,
                    help="Where the class was found, e.g. finding:<unit> or run:<run id>")
    ca.add_argument("--file", action="append", metavar="PATH",
                    help="A path the class applies to; repeat for more than one")
    ca.add_argument("--evidence", action="append", metavar="ID",
                    help="A record the class was found from, e.g. a bug id; repeat for more")
    _common(ca)
    ca.set_defaults(func=cmd_class_add)

    cd = sub.add_parser("carried", help="Show the carried set (and what it displaced).")
    _common(cd)
    cd.set_defaults(func=cmd_carried)

    vi = sub.add_parser("violated",
                        help="Record that a unit violated a lesson (a repeat, if it was carried).")
    vi.add_argument("--id", required=True, metavar="L-NNNN", help="The lesson that was violated")
    vi.add_argument("--unit", required=True, metavar="US0123",
                    help="The unit that violated it - a repeat with no unit cannot be acted on")
    vi.add_argument("--note", help="What happened, in one line")
    vi.add_argument("--run", help="The run id, when there is one")
    _common(vi)
    vi.set_defaults(func=cmd_violated)

    rp = sub.add_parser("repeats",
                        help="Report carried lessons violated anyway, naming the units.")
    _common(rp)
    rp.set_defaults(func=cmd_repeats)

    ps = sub.add_parser("propose",
                        help="Offer a CR/bug for each repeatedly violated carried lesson, or "
                             "--accept / --decline one.")
    ps.add_argument("--id", metavar="L-NNNN",
                    help="The lesson to accept or decline a proposal for (omit to list)")
    act2 = ps.add_mutually_exclusive_group()
    act2.add_argument("--accept", action="store_true",
                      help="File the proposed unit (needs --affects)")
    act2.add_argument("--decline", action="store_true",
                      help="File nothing and record the decline against the lesson (needs "
                           "--reason)")
    ps.add_argument("--type", choices=("cr", "bug"), default="cr",
                    help="What to propose (default: cr - a repeat is usually a missing guard)")
    ps.add_argument("--affects", help="Where the guard will land (required with --accept: the "
                                      "tool knows the lesson was violated, not where to fix it)")
    ps.add_argument("--size", help="T-shirt size for an accepted cr")
    ps.add_argument("--points", type=int, help="Points for an accepted bug")
    ps.add_argument("--reason", help="Why the proposal is declined (required with --decline)")
    ps.add_argument("--dry-run", action="store_true", help="Preview the filing, write nothing")
    _common(ps)
    ps.set_defaults(func=cmd_propose)

    cf = sub.add_parser("class-files",
                        help="List the files each live failure class applies to.")
    how = cf.add_mutually_exclusive_group()
    how.add_argument("--fill", action="store_true",
                     help="Add the source files of the units each class's hits name")
    how.add_argument("--general", metavar="LC-NNN",
                     help="Hold a class general, whatever files it gains")
    how.add_argument("--scoped", metavar="LC-NNN",
                     help="Lift the general mark, so a class's files scope it again")
    _common(cf)
    cf.set_defaults(func=cmd_class_files)

    sdlc_md.add_global_root(p)
    return p


def cmd_carry(args: argparse.Namespace) -> int:
    """Carry a lesson, refusing loudly rather than growing the set."""
    try:
        res = carry(_root(args), args.id, displaces=args.displaces, reason=args.reason,
                    project_file=_project_file(args))
    except ValueError as exc:
        print(f"carry refused: {exc}", file=sys.stderr)
        return 1
    if args.format == "json":
        print(json.dumps(res, indent=2))
        return 0
    if not res["changed"]:
        print(f"{res['id']} is already carried ({len(res['carried'])} in the set)")
        return 0
    swap = f", displacing {res['displaced']}" if res["displaced"] else ""
    print(f"carried {res['id']}{swap} -> {res['path']} ({len(res['carried'])} in the set)")
    return 0


def cmd_classes(args: argparse.Namespace) -> int:
    """Every class in the store - code, state, hits, name - so a retro author can find the code
    to cite rather than recording the same class again under a new name."""
    try:
        rows = load_store(_root(args))
    except (OSError, ValueError) as exc:
        print(f"classes refused: {exc}", file=sys.stderr)
        return 1
    if args.format == "json":
        print(json.dumps([{"id": r["id"], "class": r.get("class"), "state": r.get("state"),
                           "inject": r.get("inject"), "hits": len(r.get("hits") or ()),
                           "rule": r.get("rule"), "files": r.get("files") or []}
                          for r in rows], indent=2))
        return 0
    if not rows:
        print(f"no classes in {STORE_FILE} yet - record one with a Try item "
              f"`[new: <class name>] Rule. Behaviour.`")
        return 0
    for r in rows:
        print(f"{r['id']}  {r.get('state', '?'):<9}  {len(r.get('hits') or ()):>2} hit(s)  "
              f"{r.get('class', '')}  [{', '.join(r.get('inject') or ())}]")
        print(f"        {r.get('rule', '')}")
        if scope_of(r):
            print(f"        applies to: {', '.join(sorted(scope_of(r)))}")
    source = store_source(_root(args))
    seeded = (f" from {source}; the first hit or new class creates {STORE_FILE} from it"
              if source != STORE_FILE else "")
    print(f"\n{len(rows)} class(es){seeded}. Cite one in a Try item as `[LC-NNN] what "
          f"happened`.")
    return 0


def cmd_class_files(args: argparse.Namespace) -> int:
    """List the files each live class applies to; `--fill` adds the source files of the units
    its hits name, `--general` and `--scoped` set and lift the general mark."""
    root = _root(args)
    try:
        if code := args.general or args.scoped:
            mark_general(root, code, bool(args.general))
        res = fill_class_files(root) if args.fill else None
        rows = [r for r in load_store(root) if r.get("state") in LIVE_STATES]
    except (OSError, ValueError) as exc:
        print(f"class-files refused: {exc}", file=sys.stderr)
        return 1
    listing = {r["id"]: sorted(scope_of(r)) for r in rows}
    if args.format == "json":
        out = {"classes": listing, "general": [c for c, f in listing.items() if not f]}
        if res:
            out["gained"] = res["gained"]
        print(json.dumps(out, indent=2))
        return 0
    for code, files in (res or {}).get("gained", {}).items():
        print(f"{code} gained {', '.join(files)}")
    for r in rows:
        if listing[r["id"]]:
            print(f"{r['id']} applies to {', '.join(listing[r['id']])}")
        else:
            print(f"{r['id']} general ({_general_why(r)})")
    if res and not res["changed"]:
        print("nothing changed")
    return 0


def _open_run_id(repo_root) -> str:
    """The open run's id, or "" with no run open. An unreadable run state raises
    `run_state.RunStateError`: a class stamped with no run when one is open is a repeat the
    close cannot count against it."""
    from lib import run_state  # noqa: PLC0415 - deferred, like the other sibling imports
    state = run_state.read(repo_root)
    return (state.get("run_id") or "") if state.get("outcome") == run_state.RUNNING else ""


def _distinct(values) -> list[str]:
    """`values` with each one's whitespace collapsed, blanks dropped and repeats kept once, in
    first-seen order."""
    out: list[str] = []
    for v in values or ():
        v = " ".join(str(v).split())
        if v and v not in out:
            out.append(v)
    return out


def class_add(repo_root, class_name: str, rule: str, behaviour: str, phases, source: str,
              files=(), evidence=()) -> dict:
    """Record one new class in the project's store outside a retro and return its row, through
    the same `new_lesson` and `save_store` a retro's `[new: <class name>]` Try item goes through.
    `files` are the paths the class applies to and `evidence` the records it was found from;
    each key is written only when given, so a row without them keeps its shape. Every check runs
    before the write, so a refusal (ValueError, OSError) leaves the store byte-identical."""
    from lib import run_state  # noqa: PLC0415 - deferred, like the other sibling imports
    fields = {"--class": class_name, "--rule": rule, "--behaviour": behaviour,
              "--source": source}
    blank = [flag for flag, value in fields.items() if not " ".join(str(value).split())]
    if blank:
        raise ValueError(f"{', '.join(blank)} must not be blank")
    if CLASS_CODE_RE.match(str(class_name).strip().upper()):
        raise ValueError(f"--class {class_name!r} is a class code, not a name; cite "
                         f"a recorded class by its code in a Try item instead")
    rows = load_store(repo_root)
    known = find_class(rows, class_name)
    if known:
        raise ValueError(f"{STORE_FILE} already holds this class as {known['id']} "
                         f"({known.get('class')}); cite {known['id']} instead")
    try:
        run = _open_run_id(repo_root)
    except run_state.RunStateError as exc:
        raise ValueError(str(exc)) from exc
    row = new_lesson(rows, class_name, rule, behaviour, phases, run, " ".join(source.split()))
    for key, values in (("files", files), ("evidence", evidence)):
        if _distinct(values):
            row[key] = _distinct(values)
    save_store(repo_root, rows)
    return row


def cmd_class_add(args: argparse.Namespace) -> int:
    """Record one new class in the project's store outside a retro, through `class_add`."""
    try:
        row = class_add(_root(args), args.class_name, args.rule, args.behaviour, args.phase,
                        args.source, args.file or (), args.evidence or ())
    except (OSError, ValueError) as exc:
        print(f"class-add refused: {exc}", file=sys.stderr)
        return 1
    if args.format == "json":
        print(json.dumps(row, indent=2))
        return 0
    run = f", run {row['recorded_run']}" if row["recorded_run"] else ""
    print(f"recorded {row['id']} {row['class']} [{', '.join(row['inject'])}] in {STORE_FILE}"
          f"{run}, from {row['recorded_source']}")
    return 0


def cmd_carried(args: argparse.Namespace) -> int:
    """Print the carried set - the read point curation exists to serve."""
    path = default_carried_path(_root(args))
    carried, displaced, declines = read_carried_file(path)
    if args.format == "json":
        print(json.dumps({"carried": carried, "displaced": displaced, "declined": declines,
                          "path": str(path)}, indent=2))
        return 0
    if not carried:
        print(f"nothing carried yet ({path})")
        return 0
    print(f"{len(carried)} carried lesson(s) - read these before the batch:")
    for c in carried:
        gist = f" - {c['gist']}" if c.get("gist") else ""
        print(f"  {c['id']}: {c['title']}{gist}")
    return 0


def cmd_violated(args: argparse.Namespace) -> int:
    """Record a violation against a lesson."""
    try:
        row = record_violation(_root(args), args.id, args.unit, note=args.note or "",
                               project_file=_project_file(args), run=args.run)
    except ValueError as exc:
        print(f"violation refused: {exc}", file=sys.stderr)
        return 1
    carried = {c["id"] for c in carried_digest(_root(args))["lessons"]}
    if args.format == "json":
        print(json.dumps({**row, "repeat": row["lesson"] in carried}, indent=2))
        return 0
    kind = "REPEAT of a carried lesson" if row["lesson"] in carried else "violation"
    print(f"recorded {kind}: {row['lesson']} by {row['unit']}")
    return 0


def cmd_repeats(args: argparse.Namespace) -> int:
    """Print the carried lessons that were violated anyway."""
    root = _root(args)
    if args.format == "json":
        print(json.dumps({"repeats": repeats(root)}, indent=2))
        return 0
    text = repeat_report(root)
    print(text if text else "no carried lesson was violated - nothing to report")
    return 0


def cmd_propose(args: argparse.Namespace) -> int:
    """List, accept or decline the proposals a repeatedly violated lesson raises."""
    root = _root(args)
    if args.accept or args.decline:
        if not args.id:
            print("propose refused: --accept/--decline needs --id", file=sys.stderr)
            return 1
        try:
            if args.accept:
                res = accept_proposal(root, args.id, type_=args.type, affects=args.affects,
                                      size=args.size, points=args.points, dry_run=args.dry_run)
                print(json.dumps(res, indent=2) if args.format == "json"
                      else f"{'would file' if args.dry_run else 'filed'} {res['id']} for "
                           f"{res['lesson']} -> {res['path']}")
                if args.format != "json" and res.get("note"):
                    print(res["note"])
            else:
                res = decline_proposal(root, args.id, args.reason or "")
                print(json.dumps(res, indent=2) if args.format == "json"
                      else f"declined the proposal for {res['lesson']} at {res['count']} "
                           f"repeat(s) - nothing filed, recorded in {res['path']}")
        except (ValueError, FileExistsError) as exc:
            print(f"propose refused: {exc}", file=sys.stderr)
            return 1
        return 0
    found = proposals(root, args.type)
    if args.format == "json":
        print(json.dumps({"proposals": found}, indent=2))
        return 0
    if not found:
        print("no lesson has been repeated often enough to propose work")
        return 0
    print(f"{len(found)} proposal(s) - accept or decline each:")
    for p in found:
        print(f"  {p['id']} ({p['count']} repeats by {', '.join(p['units'])}): {p['title']}")
        print(f"    accept:  lessons.py propose --id {p['id']} --accept "
              f"--affects \"path/to/file.py, path/to/test_file.py\"")
        print(f"    decline: lessons.py propose --id {p['id']} --decline --reason \"...\"")
    return 0


#: The verbs that read or write the project-tier log, and so must see one log, not two.
_PROJECT_TIER_VERBS = (cmd_list, cmd_add, cmd_carry, cmd_prune, cmd_recall, cmd_revalidate,
                       cmd_summary, cmd_violated)


def main(argv: list[str] | None = None) -> int:
    """Parse arguments and dispatch to the chosen subcommand."""
    parser = build_parser()
    args = parser.parse_args(argv)
    # Resolve the root ONCE and write it back, so every verb below anchors on the tree the
    # run belongs to, not on the cwd the run happened to start in. Per-verb resolution is
    # left in place; this makes the anchor true of a verb that forgets to ask.
    args.root = str(verify_ac.resolve_root(args))
    # Move a legacy gitignored log to the committed path before any verb that reads or
    # writes the project tier, so the close (which calls `summary` through here) and every add
    # see one log. A caller naming its own --project-file is left alone.
    if (not getattr(args, "global_", False)
            and getattr(args, "project_file", DEFAULT_PROJECT_FILE) == DEFAULT_PROJECT_FILE):
        res = migrate_legacy_log(args.root)
        msg = migration_message(res)
        if msg and (res.get("moved") or getattr(args, "func", None) in _PROJECT_TIER_VERBS):
            print(f"lessons: {msg}", file=sys.stderr)
        if res.get("conflict") and getattr(args, "func", None) in _PROJECT_TIER_VERBS:
            return 1
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(outside_text.run(main))
