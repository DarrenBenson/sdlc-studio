# test-selection: reaches tools/release_body.py .github/workflows/release.yml
"""BG0575: the release assets, and the verified install that consumes them.

README and the website offer `SDLC_STUDIO_REQUIRE_CHECKSUM=1` with a pinned tag as the path for a
reader who will not accept an unverified download. It could never complete: `install.sh` looked
for a `.sha256` beside GitHub's GENERATED source archive, and GitHub serves no such sidecar at any
version, so the digest resolved empty and the requirement made empty fatal.

WHY THESE TESTS INVOKE THE SCRIPT. A unit test of `verify_download` cannot see the defect - that
function is correct and always was, and the bug is the URL handed to it. The wiring is the part a
library test does not exercise, which is this repository's own scar, so the checks drive
`install.sh` end to end as a script.

WHY THEY READ THE WORKFLOW. Three things have to agree: the command the workflow builds an asset
with, the name it uploads it under, and the URL the installers fetch. A test that hardcodes its
own `git archive` asserts that git honours `--prefix` - a property of git, not of this repo - and
stays green while the workflow drifts. So `release_assets.build_commands` reads the real workflow
and the tests execute what it returns.

HOW THEY RUN OFFLINE. `install.sh` resolves its downloader with `command -v curl`, so a stub `curl`
earlier on PATH answers from a local origin keyed by URL. No base-URL argument is added to
production for a test's benefit: an override existing only to make a test passable is a hole in the
thing under test. The technique follows `test_install_atomic.py`, which shadows `cp` the same way.
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import release_assets  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
INSTALL_SH = REPO / "install.sh"
TAG = "v9.9.9"
BASE = "https://github.com/DarrenBenson/sdlc-studio"
ASSET_URL = f"{BASE}/releases/download/{TAG}/sdlc-studio-{TAG}.tar.gz"
ARCHIVE_URL = f"{BASE}/archive/refs/tags/{TAG}.tar.gz"

#: A stub `curl` answering from a directory of files named by their URL. It honours only the flags
#: install.sh passes, and reports an HTTP status the way real curl does under `-w`.
#: `HTTP_STATUS` lets a test say which status a given URL should answer with, so the difference
#: between 404 (absent, fall back) and 503 (a fault, refuse) is exercised rather than assumed.
WORKFLOW = REPO / ".github" / "workflows" / "release.yml"
BASH = shutil.which("bash") or "/bin/bash"

CURL_STUB = r"""#!/usr/bin/env bash
url=""; dest=""; want_code=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    -o) dest="$2"; shift 2 ;;
    -w) [[ "$2" == *http_code* ]] && want_code=1; shift 2 ;;
    -*) shift ;;
    *)  url="$1"; shift ;;
  esac
done
key="$ORIGIN/$(printf '%s' "$url" | tr -c 'A-Za-z0-9._-' '_')"
code=200
[[ -f "$key" ]] || code=404
if [[ -n "${FORCE_STATUS:-}" && "$url" == *"${FORCE_STATUS_URL:-/releases/download/}"* ]]; then
  code="$FORCE_STATUS"
fi
if [[ "${FORCE_TRANSPORT:-}" == 1 && "$url" == *"/releases/download/"* ]]; then exit 7; fi
if [[ "$code" == 200 ]]; then
  if [[ -n "$dest" ]]; then cp "$key" "$dest"; else cat "$key"; fi
fi
[[ "$want_code" == 1 ]] && printf '%s' "$code"
exit 0
"""


def _url_key(url: str) -> str:
    """The stub's filename for a URL, mirroring its `tr -c 'A-Za-z0-9._-' '_'` exactly.

    If the two ever drift the origin serves nothing and every fetch 404s. That failure is caught
    rather than silent: `test_the_origin_actually_serves` asserts the mapping round-trips, so a
    drift reddens THERE instead of quietly turning every other test vacuous.
    """
    return "".join(c if (c.isalnum() or c in "._-") else "_" for c in url)


class ReleaseAssetNaming(unittest.TestCase):
    """The names the workflow uploads must be the names the installers fetch."""

    def test_the_installers_fetch_exactly_the_names_the_workflow_publishes(self) -> None:
        """AC6. Mutant: change the asset filename in release.yml (or in either installer).
        Must redden.

        A rename breaks nothing visibly - the install just 404s, falls back to the generated
        archive, finds no digest and refuses. Nothing else in the suite would notice.
        """
        names = release_assets.asset_names(TAG)
        self.assertEqual(
            names,
            [f"sdlc-studio-{TAG}.tar.gz", f"sdlc-studio-{TAG}.tar.gz.sha256",
             f"sdlc-studio-{TAG}.zip", f"sdlc-studio-{TAG}.zip.sha256"])

        sh = INSTALL_SH.read_text(encoding="utf-8")
        ps = (REPO / "install.ps1").read_text(encoding="utf-8")
        # The URL each installer builds, with its shell/PowerShell variables resolved.
        self.assertIn("releases/download/$VERSION/sdlc-studio-$VERSION.tar.gz", sh)
        self.assertIn("releases/download/$Version/sdlc-studio-$Version.zip", ps)

        # Taken from each build command's own `-o` path, NOT from anywhere the name appears in
        # the workflow: the filename is repeated on the digest line, so a rename in the `-o`
        # alone leaves the string present and an "it is mentioned" assertion green while the
        # build writes something the installers will never find.
        self.assertEqual(
            release_assets.built_names(TAG),
            [f"sdlc-studio-{TAG}.tar.gz", f"sdlc-studio-{TAG}.zip"])


class WorkflowBuildCommands(unittest.TestCase):
    """The workflow's own build commands must produce what the installers extract."""

    def setUp(self) -> None:
        if not shutil.which("git"):
            self.skipTest("git not available")
        self.commands = release_assets.build_commands()

    def test_the_workflow_declares_a_build_command_per_published_format(self) -> None:
        """AC5a. Mutant: delete the zip build line from release.yml. Must redden."""
        self.assertEqual(len(self.commands), len(release_assets.FORMATS),
                         f"expected one git archive per format, got: {self.commands}")

    def test_each_workflow_command_builds_the_layout_the_installers_extract(self) -> None:
        """AC5b. Mutant: drop `--prefix` from either git archive line in release.yml.
        Must redden.

        The commands are READ FROM THE WORKFLOW and executed, not restated here. install.sh finds
        the tree with `find -maxdepth 1 -type d -name 'sdlc-studio-*'` and ship_changelog reads
        CHANGELOG.md as its sibling; install.ps1 does the equivalent with Get-ChildItem. A
        prefix-less archive explodes into the temp directory with no such directory and the
        install dies at the user with 'Failed to find extracted directory'.
        """
        with tempfile.TemporaryDirectory() as d:
            for command in self.commands:
                # The workflow's own line, with only the output path and the revision rewritten:
                # a fixture tag does not exist, and `dist/` is not this test's to write.
                resolved = release_assets.expand(command, TAG, outdir=d, ref="HEAD")
                self.assertIn("--prefix", resolved,
                              "expand() dropped the prefix, so this test would pass vacuously")
                proc = subprocess.run(["bash", "-c", resolved], cwd=str(REPO),
                                      capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, f"{resolved}\n{proc.stderr}")

            built = sorted(Path(d).iterdir())
            self.assertEqual(len(built), len(release_assets.FORMATS), f"built: {built}")
            for path in built:
                names = (tarfile.open(path).getnames() if path.name.endswith(".tar.gz")
                         else zipfile.ZipFile(path).namelist())
                tops = {n.split("/")[0] for n in names if n.strip("/")}
                self.assertEqual(tops, {f"sdlc-studio-{TAG.lstrip('v')}"},
                                 f"{path.name} must hold exactly one top directory")
                joined = "\n".join(names)
                self.assertIn(f"sdlc-studio-{TAG.lstrip('v')}/CHANGELOG.md", joined)
                self.assertIn(
                    f"sdlc-studio-{TAG.lstrip('v')}/.claude/skills/sdlc-studio/SKILL.md", joined)


class VerifiedInstall(unittest.TestCase):
    """Drive the real install.sh with REQUIRE_CHECKSUM=1 against a local origin."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)

        self.origin = self.root / "origin"
        self.origin.mkdir()
        self.home = self.root / "home"
        self.home.mkdir()
        self.tar_marker = self.root / "tar-was-called"

        self.asset = self._payload("MARKER-FROM-THE-ASSET", "asset.tar.gz")
        self.digest = hashlib.sha256(self.asset.read_bytes()).hexdigest()
        # A DIFFERENT payload behind the generated-archive URL, so "what was installed came from
        # the asset" is proven directly rather than inferred from a missing sidecar.
        self.decoy = self._payload("MARKER-FROM-THE-GENERATED-ARCHIVE", "decoy.tar.gz")
        self.decoy_digest = hashlib.sha256(self.decoy.read_bytes()).hexdigest()

        stub_dir = self.root / "bin"
        stub_dir.mkdir()
        (stub_dir / "curl").write_text(CURL_STUB)
        (stub_dir / "curl").chmod(0o755)
        # A `tar` that records that it ran, then delegates. This is what makes "aborts BEFORE
        # extraction" observable: install.sh removes its temp directory on exit, so the absence of
        # an extracted tree proves nothing on its own.
        real_tar = shutil.which("tar")
        (stub_dir / "tar").write_text(
            f'#!/usr/bin/env bash\nprintf ran >> "{self.tar_marker}"\nexec {real_tar} "$@"\n')
        (stub_dir / "tar").chmod(0o755)
        self.stub_dir = stub_dir

    def _payload(self, marker: str, name: str) -> Path:
        stage = self.root / f"stage-{name}" / f"sdlc-studio-{TAG.lstrip('v')}"
        skill = stage / ".claude" / "skills" / "sdlc-studio"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text(f"name: sdlc-studio\n{marker}\n")
        (stage / "CHANGELOG.md").write_text("# Changelog\n")
        out = self.root / name
        with tarfile.open(out, "w:gz") as tar:
            tar.add(stage, arcname=stage.name)
        return out

    def serve(self, url: str, payload) -> None:
        data = payload.encode() if isinstance(payload, str) else payload
        (self.origin / _url_key(url)).write_bytes(data)

    def serve_asset(self) -> None:
        self.serve(ASSET_URL, self.asset.read_bytes())
        self.serve(ASSET_URL + ".sha256", f"{self.digest}  sdlc-studio-{TAG}.tar.gz\n")

    def serve_decoy_archive(self) -> None:
        """The generated archive, with a VALID sidecar of its own.

        A fallback that reached this would succeed, so a test asserting only 'the install worked'
        cannot tell the two apart. That is the point.
        """
        self.serve(ARCHIVE_URL, self.decoy.read_bytes())
        self.serve(ARCHIVE_URL + ".sha256", f"{self.decoy_digest}\n")

    def run_install(self, require: str = "1", **extra_env) -> subprocess.CompletedProcess:
        env = dict(os.environ)
        env.update({"PATH": f"{self.stub_dir}:{env['PATH']}", "ORIGIN": str(self.origin),
                    "HOME": str(self.home), "SDLC_STUDIO_REQUIRE_CHECKSUM": require})
        env.pop("SDLC_STUDIO_SHA256", None)
        env.update({k: str(v) for k, v in extra_env.items()})
        return subprocess.run(
            ["bash", str(INSTALL_SH), "--version", TAG, "--target", "claude", "--no-sweep"],
            capture_output=True, text=True, env=env, cwd=str(self.root))

    @property
    def installed(self) -> Path:
        return self.home / ".claude" / "skills" / "sdlc-studio" / "SKILL.md"

    # ---------------------------------------------------------------- the criteria

    def test_the_origin_actually_serves(self) -> None:
        """Guards the harness itself: if CURL_STUB and _url_key drift, every fetch 404s and the
        tests below would pass for the wrong reason. This reddens instead."""
        self.serve_asset()
        proc = subprocess.run(["bash", str(self.stub_dir / "curl"), "-fsSL", ASSET_URL + ".sha256"],
                              capture_output=True, text=True,
                              env={**os.environ, "ORIGIN": str(self.origin)})
        self.assertIn(self.digest, proc.stdout, "the stub and _url_key disagree on the filename")

    def test_the_documented_verified_install_completes_from_the_release_asset(self) -> None:
        """AC1. Mutant: drop the release-asset branch from prepare_source. Must redden.

        Asserts three things, because 'Checksum verified' alone also passes when the installer
        verified the WRONG bytes correctly: exit 0, the digest printed is the ASSET's, and the
        installed file carries the asset's marker rather than the decoy's.
        """
        self.serve_asset()
        self.serve_decoy_archive()

        proc = self.run_install()

        self.assertEqual(proc.returncode, 0, f"{proc.stdout}\n{proc.stderr}")
        self.assertIn(f"Checksum verified (sha256 {self.digest})", proc.stdout)
        self.assertIn("MARKER-FROM-THE-ASSET", self.installed.read_text())
        self.assertNotIn("GENERATED-ARCHIVE", self.installed.read_text())

    def test_a_transport_error_on_the_asset_never_downgrades_to_the_unverified_archive(self) -> None:
        """AC2. Mutant: fall back on any non-zero from the asset fetch instead of only on absence.
        Must redden. The decoy is served WITH a valid sidecar, so a wrong fallback succeeds."""
        self.serve_asset()
        self.serve_decoy_archive()

        proc = self.run_install(FORCE_TRANSPORT=1)

        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("transport error", (proc.stdout + proc.stderr).lower())
        self.assertFalse(self.installed.exists())

    def test_a_server_error_on_the_asset_is_not_read_as_a_missing_asset(self) -> None:
        """AC2b. Mutant: treat any HTTP status >= 400 as absence. Must redden.

        `curl -f` exits 22 for 403, 429, 500 and 503 as well as 404, so a rate limit or a CDN
        blip would otherwise be read as 'no asset published' and silently take the unverified
        archive. This is the difference between a fault and an absence.
        """
        self.serve_asset()
        self.serve_decoy_archive()

        proc = self.run_install(FORCE_STATUS=503)

        self.assertNotEqual(proc.returncode, 0, f"a 503 was treated as absence:\n{proc.stdout}")
        self.assertFalse(self.installed.exists())

    def test_a_tag_with_no_asset_falls_back_and_then_refuses_honestly(self) -> None:
        """AC3. Mutant: make the missing-digest branch warn and proceed. Must redden.

        Tags cut before the release workflow have no assets and no digest. A 404 SHOULD fall back;
        what must not happen is inventing verification for what it finds there.
        """
        self.serve(ARCHIVE_URL, self.decoy.read_bytes())   # no sidecar beside it

        proc = self.run_install()

        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("No published sha256", proc.stderr)
        self.assertFalse(self.installed.exists())

    def test_a_corrupted_sidecar_aborts_before_extraction(self) -> None:
        """AC4. Mutant: remove the digest comparison, OR verify AFTER extraction. Must redden.

        The second mutant is the reason for the `tar` stub. install.sh deletes its temp directory
        on exit, so 'nothing was installed' cannot distinguish 'never extracted' from 'extracted
        then cleaned up' - and a docstring naming a mutant its test cannot kill is exactly the
        defect this repository blocks on.
        """
        self.serve(ASSET_URL, self.asset.read_bytes())
        self.serve(ASSET_URL + ".sha256", "deadbeef\n")

        proc = self.run_install()

        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("Checksum mismatch", proc.stderr)
        self.assertFalse(self.tar_marker.exists(),
                         "tar ran despite a digest mismatch - verification is not before extraction")
        self.assertFalse(self.installed.exists())

    def test_the_positive_control_does_reach_tar(self) -> None:
        """Without this, the assertion above passes for a build where tar is never called at all,
        which would make AC4 vacuous."""
        self.serve_asset()
        self.assertEqual(self.run_install().returncode, 0)
        self.assertTrue(self.tar_marker.exists(), "the successful install never invoked tar")


class WgetBranch(unittest.TestCase):
    """The wget half of `download_to`, which the curl-stubbed tests above never reach.

    A wget-only host is an ordinary minimal Linux image. This exercises the function directly
    rather than end to end: `command -v curl` is shadowed so install.sh takes the wget path. That
    is a NARROWER claim than the install-level tests above and is stated as such - it pins the
    status mapping and the partial-file cleanup, not the whole install.
    """

    def _run(self, script: str, **env) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as d:
            stub = Path(d) / "wget"
            stub.write_text(
                '#!/usr/bin/env bash\n'
                'dest=""\n'
                'while [[ $# -gt 0 ]]; do case "$1" in -O) dest="$2"; shift 2 ;; '
                '-*) shift ;; *) shift ;; esac; done\n'
                '[[ -n "$dest" ]] && printf partial > "$dest"\n'
                'echo "  HTTP/1.1 ${WGET_STATUS:-404} Not Found" >&2\n'
                'exit "${WGET_RC:-8}"\n')
            stub.chmod(0o755)
            driver = (
                f'source "{INSTALL_SH}"\n'
                'set +e\n'
                # Report curl as absent so download_to takes the wget branch.
                'command() { if [[ "$1" == "-v" && "$2" == "curl" ]]; then return 1; fi\n'
                '            builtin command "$@"; }\n'
                f'{script}\n')
            return subprocess.run(
                ["bash", "-c", driver], capture_output=True, text=True,
                env={**os.environ, "PATH": f"{d}:{os.environ['PATH']}", **{k: str(v) for k, v in env.items()}})

    def test_wget_reports_absence_as_absence_and_leaves_no_partial_file(self) -> None:
        """Mutant: drop the `rm -f "$dest"` from the wget branch. Must redden.

        wget -O writes a zero-length or partial file even when it fails; leaving it behind means a
        later `tar` reads a corrupt archive rather than seeing the absence it is.
        """
        proc = self._run(
            'd=$(mktemp -d); download_to "http://x/a.tar.gz" "$d/f"; echo "RC=$?"; '
            '[[ -e "$d/f" ]] && echo LEFTOVER || echo CLEAN', WGET_STATUS=404, WGET_RC=8)
        self.assertIn("RC=22", proc.stdout, proc.stdout + proc.stderr)
        self.assertIn("CLEAN", proc.stdout, "a partial file survived a failed wget")

    def test_wget_does_not_report_a_server_error_as_absence(self) -> None:
        """Mutant: return 22 for any wget exit 8. Must redden."""
        proc = self._run(
            'd=$(mktemp -d); download_to "http://x/a.tar.gz" "$d/f"; echo "RC=$?"',
            WGET_STATUS=503, WGET_RC=8)
        self.assertIn("RC=1", proc.stdout, proc.stdout + proc.stderr)


#: The workflow step that decides what a release page says, run as the release runs it.
PUBLISH_STEP = "Publish the Release with its assets"
SLUG = "owner/name"
AT = f"https://github.com/{SLUG}"

#: A stub `gh`: a Release exists only when `GH_EXISTS` is set, an upload is recorded, and a
#: create copies the body it was handed.
GH_BODY_STUB = r"""#!/usr/bin/env bash
if [[ "$1 $2" == "release view" ]]; then [[ -n "${GH_EXISTS:-}" ]]; exit; fi
if [[ "$1 $2" == "release upload" ]]; then echo uploaded > "$BODY_OUT.upload"; exit 0; fi
while [[ $# -gt 0 ]]; do
  if [[ "$1" == --notes-file ]]; then cp "$2" "$BODY_OUT"; fi
  shift
done
"""

#: The files the fixture tag holds beside its notes.
TAGGED = {
    "CHANGELOG.md": "# Log\n\n## [9.9.9] - 2030-01-02\n",
    "docs/other page.md": "# Other\n",
    "docs/other.md": ("# Other\n\n## A `code` [linked](x.md) heading\n\n## Twice\n\n## Twice\n\n"
                      "```text\n## Fenced\n```\n\n````\n```\n## Inner\n````\n\n"
                      "Underlined\n----------\n\nTwo line\nheading\n===\n\n## An _emphatic_ __one__ "
                      "keeps snake_case\n\n<!--\n## Hidden\n-->\n\n## <!-- n --> Noted\n\n"
                      "- item\n\n---\n\n<a id=\"named\"></a>\n"),
    "docs/shot.png": "png\n",
    "src/tool.py": "x = 1\n",
}

#: Each relative link form as the notes write it, and what the published body must say.
RELATIVE = (
    ("[a](other.md)", f"[a]({AT}/blob/{TAG}/docs/other.md)"),
    ("[b](../CHANGELOG.md#999---2030-01-02)",
     f"[b]({AT}/blob/{TAG}/CHANGELOG.md#999---2030-01-02)"),
    ("[c](other.md#a-code-linked-heading)",
     f"[c]({AT}/blob/{TAG}/docs/other.md#a-code-linked-heading)"),
    ("[d](other.md#twice-1)", f"[d]({AT}/blob/{TAG}/docs/other.md#twice-1)"),
    ("[`e`\nwrapped](../src/tool.py#L1)", f"[`e`\nwrapped]({AT}/blob/{TAG}/src/tool.py#L1)"),
    ("[f](<other%20page.md> \"title\")", f"[f](<{AT}/blob/{TAG}/docs/other%20page.md> \"title\")"),
    ("![g](shot.png)", f"![g]({AT}/raw/{TAG}/docs/shot.png)"),
    ("[h](../src/)", f"[h]({AT}/tree/{TAG}/src)"),
    ("[i](/src/tool.py)", f"[i]({AT}/blob/{TAG}/src/tool.py)"),
    ("[j](#notes)", f"[j]({AT}/blob/{TAG}/docs/release-notes-{TAG}.md#notes)"),
    ("[k]: other.md", f"[k]: {AT}/blob/{TAG}/docs/other.md"),
    ('<a href="other.md">l</a>', f'<a href="{AT}/blob/{TAG}/docs/other.md">l</a>'),
    ("<a href='other.md'>s</a>", f"<a href='{AT}/blob/{TAG}/docs/other.md'>s</a>"),
    ("<a href=other.md>u</a>", f"<a href={AT}/blob/{TAG}/docs/other.md>u</a>"),
    ('<A HREF="other.md">U</a>', f'<A HREF="{AT}/blob/{TAG}/docs/other.md">U</a>'),
    ('[t](other.md "a \\" quote")', f'[t]({AT}/blob/{TAG}/docs/other.md "a \\" quote")'),
    ("> [bq]: other.md", f"> [bq]: {AT}/blob/{TAG}/docs/other.md"),
    ("- [li]: other.md", f"- [li]: {AT}/blob/{TAG}/docs/other.md"),
    ("```one line``` opens\n\n[after](other.md)",
     f"```one line``` opens\n\n[after]({AT}/blob/{TAG}/docs/other.md)"),
    ("[s](other.md#underlined) [w](other.md#two-lineheading)",
     f"[s]({AT}/blob/{TAG}/docs/other.md#underlined) "
     f"[w]({AT}/blob/{TAG}/docs/other.md#two-lineheading)"),
    ("[v](other.md#an-emphatic-one-keeps-snake_case) [x](other.md#-noted) [y](other.md#named)",
     f"[v]({AT}/blob/{TAG}/docs/other.md#an-emphatic-one-keeps-snake_case) "
     f"[x]({AT}/blob/{TAG}/docs/other.md#-noted) [y]({AT}/blob/{TAG}/docs/other.md#named)"),
)
#: What must reach the page as written.
AS_WRITTEN = ("[m](https://example.invalid/x.md)", "[n](mailto:someone@example.invalid)",
              "[o](//example.invalid/y)", "`[p](https://example.invalid/p.md)`",
              "```text\n[q](HTTP://example.invalid/q.md)\n```", "[t](tel:+440000000000)")
#: Forms a relative link can take that the rewrite may not reach, `T` standing for its target.
HIDDEN = {
    "between escaped backticks": "\\`[a](T) and \\`",
    "a title holding an escaped quote": '[a](T "a \\" q")',
    "a definition in a blockquote": "[a][k]\n\n> [k]: T",
    "a definition in a list item": "[a][k]\n\n- [k]: T",
    "a definition's target on the next line": "[a][k]\n\n[k]:\n  T",
    "a definition's label over two lines": "[a b]\n\n[a\nb]: T",
    "an unquoted href": "<a href=T>x</a>",
    "an upper-case href": '<A HREF="T">x</A>',
    "after a one-line triple-backtick span": "```x``` y\n\n[a](T)",
    "a fence opened inside a comment": "<!--\n```\n-->\n[a](T)\n```",
    "backticks inside a pre block": "<pre>\n\n`<a href=T>`\n</pre>",
    "a fence inside an HTML block": "<div>\n```\n<a href=T>x</a>\n```\n</div>",
    "a fence its list item ends": "- a\n\n  ```\n[a](T)\n  ```",
    "a fence on a list marker's line": "- ```\n  c\n  ```\n\n  [a](T)\n  ```",
    "a fence on a quoted line": "> ```\n```\nc\n```\n[a](T)",
    "a fence never closed": "```\n[a](T)",
    "a span opened on the line before": "x ` y\nz` [a](T) `w`",
    "a backtick in a link's title": '[a](https://x.invalid "`") [b](T "`")',
    "a backtick in a tag": '<a title="`" href="T">x</a> `',
    "backticks across table cells": "| h | i |\n|---|---|\n| `| ` a ` [x](T) ` |",
    "the second of a srcset": '<source srcset="https://x.invalid/a.png 1x, T 2x">',
    "a quoted link broken before its target": "> [a](\n> T)",
    "after a full address on the same line": "![i](https://x.invalid/i.png)[a](T)",
    "a fence after a line separator": "x\u2028```\n[a](T)\n```",
    "HTML on a numbered list line, then a fence": "1. <div>\n\n   ```\n   <a href=T>x</a>\n   ```",
    "the same under a bracketed number": "1) <div>\n   ```\n   <a href=T>x</a>\n   ```",
    "a list's fence closed further in": "- ```\n  c\n        ```\n[k]:\n  T\n\n```\n```",
    "a label and a title holding one backtick each": '[a`]: T "`"\n\n[a`]',
}


def _step(name: str) -> dict:
    steps = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))["jobs"]["publish"]["steps"]
    matches = [s for s in steps if s.get("name") == name]
    if len(matches) != 1:
        raise AssertionError(f"expected one step named {name!r}, found {len(matches)}")
    return matches[0]


def _git_fixture(work: Path, env: dict, *argv: str) -> None:
    subprocess.run(["git", "-c", "core.hooksPath=/dev/null", "-c", "user.name=t", "-c",
                    "user.email=t@example.invalid", "-c", "commit.gpgsign=false", "-c",
                    "tag.gpgsign=false", *argv], cwd=work, env=env, check=True,
                   capture_output=True)


def _tagged(work: Path, notes: str) -> dict:
    """A repository at `work` holding `notes` and the fixture's files, tagged; its environment."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    files = {**TAGGED, f"docs/release-notes-{TAG}.md": notes,
             "tools/release_body.py": (REPO / "tools" / "release_body.py").read_text("utf-8")}
    for rel, text in files.items():
        (work / rel).parent.mkdir(parents=True, exist_ok=True)
        (work / rel).write_text(text, encoding="utf-8")
    _git_fixture(work, env, "init", "-q")
    _git_fixture(work, env, "add", "-A")
    _git_fixture(work, env, "commit", "-qm", "fixture")
    _git_fixture(work, env, "tag", TAG)
    return env


def _release(root: Path, notes: str, after_tag: dict | None = None, exists: bool = False):
    """Tag a fixture holding `notes`, commit `after_tag` on top of it, and run the publish step
    with a Release already there or not. Returns (step result, published body or None)."""
    work, bindir, out = root / "work", root / "bin", root / "body.md"
    env = _tagged(work, notes)
    if after_tag:
        for rel, text in after_tag.items():
            (work / rel).write_text(text, encoding="utf-8")
        _git_fixture(work, env, "add", "-A")
        _git_fixture(work, env, "commit", "-qm", "after the tag")
    (work / "dist").mkdir()
    (work / "dist" / "asset").write_bytes(b"asset")
    bindir.mkdir()
    (bindir / "gh").write_text(GH_BODY_STUB, encoding="utf-8")
    (bindir / "gh").chmod(0o755)
    env.update(PATH=f"{bindir}{os.pathsep}{env['PATH']}", BODY_OUT=str(out), REPO=SLUG,
               GH_TOKEN="stub", GH_EXISTS="1" if exists else "")
    script = _step(PUBLISH_STEP)["run"].replace("${{ steps.tag.outputs.tag }}", TAG)
    done = subprocess.run([BASH, "-c", script], cwd=work, env=env, capture_output=True,
                          text=True, timeout=60)
    return done, out.read_text(encoding="utf-8") if out.exists() else None


class ReleaseBodyLinkTests(unittest.TestCase):
    """BG2233: the notes are written from `docs/`, and GitHub reads a release body from the
    repository root."""

    def test_every_relative_link_is_pinned_to_the_tag(self) -> None:
        notes = "# Notes\n\n" + "\n\n".join([w for w, _ in RELATIVE] + list(AS_WRITTEN)) + "\n"
        want = "# Notes\n\n" + "\n\n".join([p for _, p in RELATIVE] + list(AS_WRITTEN)) + "\n"
        with tempfile.TemporaryDirectory() as d:
            pin, body = _release(Path(d), notes)
        self.assertEqual(pin.returncode, 0, pin.stderr)
        self.assertEqual(body, want)

    def test_a_link_to_a_file_or_heading_the_tag_lacks_stops_the_publish(self) -> None:
        cases = {
            "no such file": ("[a](missing.md)", None),
            "no such heading": ("[a](other.md#nothing)", None),
            "a heading only inside a fence": ("[a](other.md#fenced)", None),
            "a third of two": ("[a](other.md#twice-2)", None),
            "outside the repository": ("[a](../../x.md)", None),
            "a heading of a folder": ("[a](../src#x)", None),
            "a heading of a file that is not markdown": ("[a](../src/tool.py#nothing)", None),
            "a heading inside a fence a shorter fence does not close": ("[a](other.md#inner)", None),
            "a heading inside a comment": ("[a](other.md#hidden)", None),
            "a heading of a list item": ("[a](other.md#item)", None),
            "an empty target": ("[a]()", None),
            "a name and a line number": ("[a](missing.md:12)", None),
            "a scheme with no slashes": ("[a](https:missing.md)", None),
            "a link in a code span": ("`[a](other.md)`", None),
            "a link in a fenced block": ("```\n[a](other.md)\n```", None),
            "a file written after the tag": ("[a](late.md)", {"docs/late.md": "# Late\n"}),
            "a heading written after the tag": (
                "[a](other.md#late)", {"docs/other.md": "## Late\n"}),
        }
        for name, (link, after) in cases.items():
            with self.subTest(case=name), tempfile.TemporaryDirectory() as d:
                pin, body = _release(Path(d), f"# Notes\n\n{link}\n", after)
                self.assertEqual(pin.returncode, 1, pin.stderr)
                self.assertIn("release notes link:", pin.stderr)
                self.assertIsNone(body, "a body was published past the refusal")
        self.assertNotIn("continue-on-error", _step(PUBLISH_STEP))
        self.assertNotIn("if", _step(PUBLISH_STEP), "the publish step runs whatever failed")
        with tempfile.TemporaryDirectory() as d:        # the control: a good link publishes,
            done, body = _release(Path(d), "# Notes\n\n[a](other.md#twice)\n",   # read at the tag
                                  {"docs/other.md": "# Gone\n"})
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn(f"{AT}/blob/{TAG}/docs/other.md#twice", body)

    def test_a_form_the_rewrite_may_miss_is_pinned_or_refused(self) -> None:
        """MUTANTS: the final check dropped; it consumes a target and so hides the next; it
        passes over text it takes for code."""
        with tempfile.TemporaryDirectory() as d:
            work = Path(d)
            _tagged(work, "# Notes\n")
            for name, form in HIDDEN.items():
                for target in ("other.md", "missing.md"):
                    with self.subTest(form=name, target=target):
                        rel = f"docs/release-notes-{TAG}.md"
                        notes = "# Notes\n\n" + re.sub(r"\bT\b", target, form) + "\n"
                        (work / rel).write_text(notes, encoding="utf-8")
                        done = subprocess.run(
                            [sys.executable, str(work / "tools" / "release_body.py"), "--tag",
                             TAG, "--notes", rel, "--repo", SLUG, "--root", str(work),
                             "--out", str(work / "body.md")], capture_output=True, text=True)
                        body = work / "body.md"
                        if done.returncode:
                            self.assertEqual(1, done.returncode, done.stderr)
                            self.assertFalse(body.exists(), "written past a refusal")
                            self.assertRegex(done.stderr, r"line \d+ may still|holds no .*missing")
                        else:
                            self.assertEqual("other.md", target, "a missing file passed")
                            text = body.read_text(encoding="utf-8")
                            self.assertIn(f"{AT}/blob/{TAG}/docs/other.md", text)
                            self.assertNotRegex(text, r"(?<![/\w])other\.md")
                            body.unlink()

    def test_the_refusal_names_the_line(self) -> None:
        """MUTANTS: the line number counted from nought, or the line left unnamed; the author is
        not told what to do."""
        with tempfile.TemporaryDirectory() as d:
            done, _body = _release(Path(d), "# Notes\n\ntext\n[k]:\n  other.md\n")
        self.assertEqual(1, done.returncode, done.stderr)
        self.assertIn("release notes link: line 4 may still hold a relative link; write the "
                      "address in full, or take the link out: [k]:", done.stderr)

    def test_an_existing_release_is_completed_without_reading_the_notes(self) -> None:
        """MUTANT: the tool run before the branch that only uploads, so a bad link in an old
        tag's notes stops its assets being uploaded."""
        with tempfile.TemporaryDirectory() as d:
            done, body = _release(Path(d), "# Notes\n\n[a](missing.md)\n", exists=True)
            self.assertEqual(0, done.returncode, done.stderr)
            self.assertTrue((Path(d) / "body.md.upload").exists(), "nothing was uploaded")
        self.assertIsNone(body)
        steps = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))["jobs"]["publish"]["steps"]
        running = [s for s in steps if "release_body.py" in s.get("run", "")]
        self.assertEqual([PUBLISH_STEP], [s["name"] for s in running])
        script = running[0]["run"]
        self.assertEqual(1, script.count("release_body.py"))
        branch = script.split('elif [ -f "$notes" ]; then', 1)[1].split("\n          else", 1)[0]
        branch = branch.split("\nelse", 1)[0]
        self.assertIn("release_body.py", branch)
        self.assertLess(branch.index("release_body.py"), branch.index("gh release create"))

if __name__ == "__main__":
    unittest.main()
