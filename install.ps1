# Install SDLC Studio - a standard Agent Skill (SKILL.md) - into one or more
# coding agents (Claude Code, Codex, Gemini CLI, GitHub Copilot, Grok Build, opencode).
# Usage: irm https://raw.githubusercontent.com/DarrenBenson/sdlc-studio/main/install.ps1 | iex
#        .\install.ps1 [-Target <list>] [-Global|-Local] [-Uninstall] [-ListTargets] [-DryRun] [-Version <tag>]

[CmdletBinding()]
param(
    [string]$Target = 'claude',
    [switch]$Global,
    [switch]$Local,
    [switch]$Uninstall,
    [switch]$ListTargets,
    [switch]$DryRun,
    [switch]$NoSweep,
    [string]$Version = '',
    [switch]$Help
)

# Body lives in a function so it works both as a downloaded script and when
# piped via `irm ... | iex` (see the note kept from the original installer).
function Invoke-Install {
    [CmdletBinding()]
    param(
        [string]$Target, [switch]$Global, [switch]$Local, [switch]$Uninstall,
        [switch]$ListTargets, [switch]$DryRun, [switch]$NoSweep, [string]$Version,
        [switch]$Help
    )

    $ErrorActionPreference = 'Stop'
    $Repo = 'DarrenBenson/sdlc-studio'
    $SkillName = 'sdlc-studio'
    $AllTargets = @('claude', 'codex', 'gemini', 'opencode', 'copilot', 'agents')

    # Per-tool skills directory map (global / local). opencode's Windows global
    # path follows its cross-platform ~/.config/opencode convention; adjust if a
    # future opencode release uses %APPDATA% on Windows.
    $Map = @{
        claude   = @{ global = (Join-Path $HOME '.claude\skills');          local = '.claude\skills' }
        codex    = @{ global = (Join-Path $HOME '.agents\skills');          local = '.agents\skills' }
        gemini   = @{ global = (Join-Path $HOME '.gemini\skills');          local = '.gemini\skills' }
        opencode = @{ global = (Join-Path $HOME '.config\opencode\skills'); local = '.opencode\skills' }
        copilot  = @{ global = (Join-Path $HOME '.agents\skills');          local = '.github\skills' }
        agents   = @{ global = (Join-Path $HOME '.agents\skills');          local = '.agents\skills' }
    }

    if ($Help) {
        @'
SDLC Studio Installer (Windows)

SDLC Studio is a standard Agent Skill (SKILL.md); this installs it into each
chosen tool's skills folder.

Usage:
    irm https://raw.githubusercontent.com/DarrenBenson/sdlc-studio/main/install.ps1 | iex
    .\install.ps1 [options]

Options:
    -Target LIST    Comma-separated tools: claude,codex,gemini,opencode,
                    copilot,agents (generic .agents/skills - read by Codex,
                    Gemini, Copilot, Grok Build) or "all" or "auto". Default: claude
    -Global         Per-user skills dir (default)
    -Local          Current project's skills dir
    -Uninstall      Remove SDLC Studio from the resolved target dirs
    -ListTargets    Print the target/directory map and what is detected
    -DryRun         Show what would be done without making changes
    -NoSweep        Skip refreshing sdlc-studio copies found in other tool
                    locations (default: refresh them all; -Local refreshes
                    only this project's, never the personal copies)
    -Version VER    Install a specific version/tag, or main for the moving
                    branch (default: the latest published release, or main
                    when it cannot be looked up)
    -Help           Show this help

Native alternatives (sdlc-studio is a standard skill):
    gh skills install DarrenBenson/sdlc-studio sdlc-studio   # Copilot (gh >= 2.90)
    gemini skills install https://github.com/DarrenBenson/sdlc-studio   # Gemini
'@
        return
    }

    if ($Global -and $Local) { throw 'Cannot use -Global and -Local together' }
    $Scope = if ($Local) { 'local' } else { 'global' }

    function Write-Info($m) { Write-Host '==> ' -ForegroundColor Blue -NoNewline; Write-Host $m }
    function Write-Ok($m) { Write-Host '==> ' -ForegroundColor Green -NoNewline; Write-Host $m }
    function Write-Warn2($m) { Write-Host 'Warning: ' -ForegroundColor Yellow -NoNewline; Write-Host $m }

    # Ship CHANGELOG.md alongside the payload so `project upgrade`'s capability digest works
    # offline (parity with install.sh's ship_changelog; without it the Windows install
    # permanently degrades to "no CHANGELOG.md shipped").
    function Ship-Changelog($src, $dest) {
        $repoRoot = $src -replace [regex]::Escape("\.claude\skills\$SkillName") + '$', ''
        $cl = Join-Path $repoRoot 'CHANGELOG.md'
        if (Test-Path $cl) { Copy-Item -Path $cl -Destination (Join-Path $dest 'CHANGELOG.md') -Force }
    }

    function Test-Detected($t) {
        switch ($t) {
            'claude'   { [bool](Get-Command claude   -ErrorAction SilentlyContinue) -or (Test-Path (Join-Path $HOME '.claude')) }
            'codex'    { [bool](Get-Command codex    -ErrorAction SilentlyContinue) -or (Test-Path (Join-Path $HOME '.codex')) -or (Test-Path (Join-Path $HOME '.agents')) }
            'gemini'   { [bool](Get-Command gemini   -ErrorAction SilentlyContinue) -or (Test-Path (Join-Path $HOME '.gemini')) }
            'opencode' { [bool](Get-Command opencode -ErrorAction SilentlyContinue) -or (Test-Path (Join-Path $HOME '.config\opencode')) }
            # gh and a .github folder are repo signals, so they count only for a -Local install: a
            # global one must not be steered by the directory it happens to run from.
            'copilot'  { [bool](Get-Command copilot  -ErrorAction SilentlyContinue) -or (Test-Path (Join-Path $HOME '.copilot')) -or ($Scope -eq 'local' -and ([bool](Get-Command gh -ErrorAction SilentlyContinue) -or (Test-Path '.github'))) }
            'agents'   { (Test-Path (Join-Path $HOME '.agents')) -or [bool](Get-Command codex -ErrorAction SilentlyContinue) -or [bool](Get-Command cursor -ErrorAction SilentlyContinue) -or [bool](Get-Command grok -ErrorAction SilentlyContinue) }
            default    { $false }
        }
    }

    function Resolve-Targets($raw) {
        if ([string]::IsNullOrWhiteSpace($raw)) { $raw = 'claude' }
        $req = $raw -split ',' | ForEach-Object { $_.Trim().ToLower() } | Where-Object { $_ }
        $expanded = @()
        foreach ($t in $req) {
            switch ($t) {
                'all'  { $expanded += $AllTargets }
                'auto' { $expanded += ($AllTargets | Where-Object { Test-Detected $_ }) }
                { $AllTargets -contains $_ } { $expanded += $t }
                default { throw "Unknown target: $t (valid: $($AllTargets -join ' ') all auto)" }
            }
        }
        $expanded | Select-Object -Unique
    }

    # Version recorded inside an installed copy (templates/version.yaml).
    function Get-InstalledVersion($dir) {
        $vy = Join-Path $dir 'templates\version.yaml'
        if (Test-Path $vy) {
            $line = Select-String -Path $vy -Pattern '^skill_version:' | Select-Object -First 1
            if ($line) {
                $v = ($line.Line -replace '^skill_version:\s*"?([^"#\s]*)"?.*$', '$1')
                if ($v) { return $v }
            }
        }
        return 'unknown'
    }

    # Identity guard: only ever touch a directory that is genuinely this skill.
    function Test-SkillCopy($dir) {
        $sm = Join-Path $dir 'SKILL.md'
        (Test-Path $sm) -and [bool](Select-String -Path $sm -Pattern '^name: sdlc-studio\s*$' -Quiet)
    }

    # The skill's scripts read a project's configuration with PyYAML, and without it every gate
    # the project switched on falls back to the shipped default (CR0731). True when a Python on
    # PATH (python3, python, or the py launcher) imports yaml. A native command's stderr must not
    # stop the script here, so this function runs with the Continue preference.
    function Test-PyYaml {
        $ErrorActionPreference = 'Continue'
        foreach ($cand in @(@('python3'), @('python'), @('py', '-3'))) {
            $exe = Get-Command $cand[0] -CommandType Application -ErrorAction SilentlyContinue |
                Select-Object -First 1
            if (-not $exe) { continue }
            $rest = @($cand | Select-Object -Skip 1)
            try { & $exe.Source @rest -c 'import yaml' 2>$null | Out-Null } catch { continue }
            if ($LASTEXITCODE -eq 0) { return $true }
        }
        return $false
    }

    # The directory a path reaches, its final link or junction followed where PowerShell 7 reports
    # the target (Windows PowerShell 5.1 compares the path as written).
    function Get-RealPath($p) {
        $item = Get-Item -LiteralPath $p -Force
        if ($item.LinkType -and $item.ResolvedTarget) { return $item.ResolvedTarget }
        $item.FullName
    }

    # Claude Code loads a personal skill ahead of a project skill of the same name, so a -Local
    # install under a personal copy is not the copy it runs. Named here, never changed: the
    # personal copy is the user's. One directory reached by both paths (a -Local install run from
    # the home directory) shadows nothing. $version is the project copy's when none can be read.
    function Show-ShadowNote($version) {
        $personal = Join-Path $Map['claude'].global $SkillName
        if (-not (Test-SkillCopy $personal)) { return }
        $personal = Get-RealPath $personal
        $project = Join-Path $Map['claude'].local $SkillName
        if (Test-Path $project) {
            $project = Get-RealPath $project
            if ($project -eq $personal) { return }
            if (-not $DryRun -and (Test-SkillCopy $project)) { $version = Get-InstalledVersion $project }
        } else { $project = Join-Path (Get-Location).Path $project }
        Write-Warn2 ("Claude Code loads the personal copy $personal ($(Get-InstalledVersion $personal)) " +
            "ahead of this project's copy $project ($version), so this project runs the personal " +
            "one. Remove or update it to run this project's.")
    }

    function Invoke-Note($t) {
        switch ($t) {
            'claude'   { 'Claude Code: run /sdlc-studio (or it is model-invoked).' }
            'codex'    { 'Codex: auto-discovered by description, or mention $sdlc-studio / run /skills.' }
            'gemini'   { 'Gemini CLI: run /skills to confirm discovery; then it is used automatically.' }
            'opencode' { 'opencode: discovered automatically via the skill tool.' }
            'copilot'  { 'Copilot: Copilot CLI reads ~/.agents/skills, and .github/skills in a repo; run `copilot skill list` to confirm, then invoke from chat.' }
            'agents'   { 'Generic .agents/skills: read by Codex, Gemini CLI, Copilot, and Grok Build (Claude Code does NOT read it).' }
        }
    }

    Write-Host ''
    Write-Host 'SDLC Studio Installer' -ForegroundColor Blue
    Write-Host ''

    if ($ListTargets) {
        Write-Host ('  {0,-9} {1,-30} {2,-18} {3}' -f 'TARGET', 'GLOBAL DIR', 'LOCAL DIR', 'DETECTED')
        foreach ($t in $AllTargets) {
            $g = if ($Map[$t].global) { $Map[$t].global.Replace($HOME, '~') } else { '(repo-scoped)' }
            $d = if (Test-Detected $t) { 'yes' } else { 'no' }
            Write-Host ('  {0,-9} {1,-30} {2,-18} {3}' -f $t, $g, $Map[$t].local, $d)
        }
        return
    }

    # Refused before the release lookup, any download or any copy, as install.sh refuses.
    if (-not $Uninstall -and -not $DryRun -and -not (Test-PyYaml)) {
        throw "PyYAML is required, and no Python on PATH (python3, python or py -3) can import it. Install it with: python -m pip install pyyaml, then re-run the installer."
    }

    # No -Version: install the latest published release, as install.sh does, which goes down
    # the tagged path and is verified against its published sha256. `main` publishes none, so it
    # is installed only when asked for by name, or when the lookup fails (an offline machine
    # still installs). A tag goes into download URLs, so anything but [A-Za-z0-9._-] is no answer.
    if (-not $Uninstall -and -not $Version) {
        $latest = $null
        try {
            $rel = Invoke-RestMethod -Uri "https://api.github.com/repos/$Repo/releases/latest" `
                -UseBasicParsing -TimeoutSec 15
            if ("$($rel.tag_name)" -match '^[A-Za-z0-9._-]+$') { $latest = "$($rel.tag_name)" }
        } catch { $latest = $null }
        if ($latest) { $Version = $latest }
        else {
            $Version = 'main'
            Write-Warn2 'could not resolve the latest release (offline or rate-limited?) - installing main'
        }
    }

    $targets = Resolve-Targets $Target
    Write-Info "Targets: $($targets -join ' ')"
    Write-Info "Scope: $Scope"
    if (-not $Uninstall) { Write-Info "Version: $Version" }
    Write-Host ''

    # Resolve each target to a destination parent directory.
    $resolved = [ordered]@{}
    foreach ($t in $targets) {
        $dir = $Map[$t].$Scope
        if (-not $dir) { Write-Warn2 "no $Scope dir for $t; skipping"; continue }
        if ($resolved.Values -contains $dir) { continue }   # codex/agents share a dir
        $resolved[$t] = $dir
    }
    if ($resolved.Count -eq 0) { throw 'No installable targets resolved.' }

    # Uninstall removes only a folder that is an sdlc-studio copy or is empty, as install.sh's
    # does (BG1547, BG1631): any other folder of that name is the user's and is left alone.
    if ($Uninstall) {
        $removed = 0; $kept = 0
        foreach ($t in $resolved.Keys) {
            $dest = Join-Path $resolved[$t] $SkillName
            if (-not (Test-Path $dest)) { Write-Info "not present: $dest"; continue }
            if (-not (Test-SkillCopy $dest) -and @(Get-ChildItem -Force -LiteralPath $dest).Count -gt 0) {
                Write-Warn2 "skipping $dest (no sdlc-studio SKILL.md - not an sdlc-studio copy, so it is left alone)"
                $kept++
                continue
            }
            $removed++
            if ($DryRun) { Write-Info "[dry run] would remove: $dest" }
            else { Remove-Item -Path $dest -Recurse -Force; Write-Ok "removed: $dest" }
        }
        Write-Host ''
        if ($removed -gt 0) { Write-Ok 'Uninstall complete.' }
        elseif ($kept -gt 0) { Write-Info "Nothing was removed: $kept folder(s) named $SkillName are not an sdlc-studio copy and were left alone." }
        else { Write-Info 'Nothing was removed: no sdlc-studio copy was present.' }
        return
    }

    # Download + extract once (skipped on dry run).
    $SourceDir = $null
    $TmpDir = Join-Path ([System.IO.Path]::GetTempPath()) "sdlc-studio-install-$([System.IO.Path]::GetRandomFileName())"
    try {
        if (-not $DryRun) {
            New-Item -ItemType Directory -Path $TmpDir -Force | Out-Null
            # A tagged version prefers the RELEASE ASSET over GitHub's generated source archive,
            # because the asset and its '.sha256' are published together by this project's release
            # workflow - so the digest belongs to bytes we produced and the pair cannot drift.
            # GitHub serves no sidecar beside a generated archive at any version, which is why the
            # documented REQUIRE_CHECKSUM path could never complete before BG0575.
            #
            # A 404 on the asset means the tag predates the workflow, and we fall back. Any OTHER
            # failure must NOT fall back: reading a network fault as "no asset published" silently
            # downgrades the user from bytes we published to bytes we did not.
            $Url = "https://github.com/$Repo/archive/refs/heads/$Version.zip"
            $AssetUrl = $null
            if ($Version -ne 'main') {
                $Url = "https://github.com/$Repo/archive/refs/tags/$Version.zip"
                $AssetUrl = "https://github.com/$Repo/releases/download/$Version/sdlc-studio-$Version.zip"
            }
            Write-Info "Downloading SDLC Studio ($Version)..."
            $ZipPath = Join-Path $TmpDir 'archive.zip'
            $Fetched = $false
            if ($AssetUrl) {
                try {
                    Invoke-WebRequest -Uri $AssetUrl -OutFile $ZipPath -UseBasicParsing
                    $Url = $AssetUrl
                    $Fetched = $true
                } catch {
                    $code = $null
                    if ($_.Exception.Response) { $code = [int]$_.Exception.Response.StatusCode }
                    if ($code -ne 404) {
                        throw ("Failed to reach $AssetUrl - a transport error, not a missing " +
                               "asset. Refusing to fall back to an unverified download.`n" +
                               $_.Exception.Message)
                    }
                    Write-Info "No release asset for $Version - falling back to the source archive"
                }
            }
            if (-not $Fetched) {
                try { Invoke-WebRequest -Uri $Url -OutFile $ZipPath -UseBasicParsing }
                catch { throw "Failed to download from $Url`n$($_.Exception.Message)" }
            }
            # Verify the artefact against a published sha256 BEFORE extraction, so a swapped
            # zip cannot inject code. Expected digest: SDLC_STUDIO_SHA256 (an explicit pin),
            # else a best-effort sidecar '<url>.sha256'. With none we warn and proceed unless
            # SDLC_STUDIO_REQUIRE_CHECKSUM=1 makes a missing digest fatal.
            # GitHub serves the sidecar as application/octet-stream, for which .Content is a byte
            # array; split as it stands, its first field is a byte's decimal value, not the digest.
            # Only a 404 is an absence (BG1543): a 503, a 429 or a dropped connection on the
            # sidecar is a fault and refuses, naming it, as does a 404 beside the release asset,
            # whose sidecar is published with it. A 404 beside the source archive or `main`,
            # where none is published, falls through to the warning below.
            $expected = $env:SDLC_STUDIO_SHA256
            if (-not $expected) {
                try {
                    $sc = (Invoke-WebRequest -Uri "$Url.sha256" -UseBasicParsing).Content
                    if ($sc -is [byte[]]) { $sc = [System.Text.Encoding]::UTF8.GetString($sc) }
                    $expected = ("$sc".Trim() -split '\s+')[0]
                    if (-not $expected) { throw 'the sidecar was empty' }
                } catch {
                    $code = $null
                    if ($_.Exception.Response) { $code = [int]$_.Exception.Response.StatusCode }
                    $fault = if ($code) { "HTTP $code" } else { $_.Exception.Message }
                    if ($code -ne 404 -or $Url -eq $AssetUrl) {
                        throw ("Could not fetch the published sha256 for $Version from $Url.sha256: " +
                               "$fault. Refusing to install unverified. Retry, or set " +
                               "SDLC_STUDIO_SHA256 to pin the digest.")
                    }
                    $expected = $null
                }
            }
            if ($expected) {
                $actual = (Get-FileHash -Path $ZipPath -Algorithm SHA256).Hash
                if ($actual -ine $expected) {
                    throw "Checksum mismatch for ${Version}: expected $expected, got $actual - aborting before extraction"
                }
                Write-Info "Checksum verified (sha256 $actual)"
            } elseif ($env:SDLC_STUDIO_REQUIRE_CHECKSUM -eq '1') {
                throw "No published sha256 for $Version and SDLC_STUDIO_REQUIRE_CHECKSUM=1 - refusing to install"
            } else {
                Write-Warn2 "No published sha256 for $Version - installing unverified (set SDLC_STUDIO_SHA256 to pin)"
            }
            Write-Info 'Extracting...'
            Expand-Archive -Path $ZipPath -DestinationPath $TmpDir -Force
            $Extracted = Get-ChildItem -Path $TmpDir -Directory -Filter 'sdlc-studio-*' | Select-Object -First 1
            if (-not $Extracted) { throw 'Failed to find extracted directory' }
            $SourceDir = Join-Path $Extracted.FullName ".claude\skills\$SkillName"
            if (-not (Test-Path $SourceDir)) { throw "Skill files not found in archive at $SourceDir" }
        }

        Write-Host ''
        # A folder of that name holding something that is not an sdlc-studio copy is the user's,
        # not ours to replace: skipped and named, as install.sh skips it (BG1632). An empty folder
        # holds nothing and is installed into. Only a written target is named in the banner, and
        # a run that wrote none refuses, as install.sh's does (BG1546).
        $installedDests = @()
        $skippedDests = @()
        $skipped = @()
        $writtenDirs = @()
        foreach ($t in $resolved.Keys) {
            $parent = $resolved[$t]
            $dest = Join-Path $parent $SkillName
            if ((Test-Path $dest) -and -not (Test-SkillCopy $dest) -and @(Get-ChildItem -Force -LiteralPath $dest).Count -gt 0) {
                Write-Warn2 "skipping $dest (no sdlc-studio SKILL.md - not touching it)"
                $skipped += "${t}: $dest holds no sdlc-studio SKILL.md, so it was not touched"
                $skippedDests += (Join-Path (Resolve-Path $parent).Path $SkillName)
                continue
            }
            $writtenDirs += $parent
            if ($DryRun) { Write-Info "[dry run] would install to: $dest" }
            else {
                New-Item -ItemType Directory -Path $parent -Force | Out-Null
                if (Test-Path $dest) { Write-Warn2 "Removing existing installation at $dest"; Remove-Item -Path $dest -Recurse -Force }
                Copy-Item -Path $SourceDir -Destination $dest -Recurse
                Ship-Changelog $SourceDir $dest
                Write-Ok "installed: $dest"
            }
            if (Test-Path $parent) { $installedDests += (Join-Path (Resolve-Path $parent).Path $SkillName) }
        }
        $installedTargets = @($targets | Where-Object { $writtenDirs -contains $Map[$_].$Scope })

        # Refresh every sdlc-studio copy found in a known location of the install's reach that was
        # not written this run, so no stale version lingers. A -Local install reaches this project
        # only: it pins a version here, and the personal copies are what every other project loads.
        if (-not $NoSweep) {
            Write-Host ''
            Write-Info 'Sweep: checking other tool locations for stale copies...'
            $newVer = if ($DryRun) { $Version } else { Get-InstalledVersion $SourceDir }
            $found = $false
            $sweepScopes = if ($Local) { @('local') } else { @('global', 'local') }
            foreach ($t in $AllTargets) {
                foreach ($sweepScope in $sweepScopes) {
                    $parent = $Map[$t].$sweepScope
                    if (-not $parent -or -not (Test-Path $parent)) { continue }
                    $parent = (Resolve-Path $parent).Path
                    $dest = Join-Path $parent $SkillName
                    # A skipped target was reported above; it is not written, only not re-reported.
                    if ($installedDests -contains $dest -or $skippedDests -contains $dest) { continue }
                    if (-not (Test-Path $dest)) { continue }
                    $installedDests += $dest
                    if (-not (Test-SkillCopy $dest)) {
                        Write-Warn2 "sweep: skipping $dest (no sdlc-studio SKILL.md - not touching it)"
                        continue
                    }
                    $old = Get-InstalledVersion $dest
                    $found = $true
                    if ($DryRun) { Write-Info "[dry run] would refresh: $dest ($old -> $newVer)" }
                    else {
                        Remove-Item -Path $dest -Recurse -Force
                        Copy-Item -Path $SourceDir -Destination $dest -Recurse
                        Ship-Changelog $SourceDir $dest
                        Write-Ok "refreshed: $dest ($old -> $newVer)"
                    }
                }
            }
            if (-not $found) { Write-Info 'sweep: no other sdlc-studio copies found' }
        }
        if ($Local -and $targets -contains 'claude') { Write-Host ''; Show-ShadowNote $Version }

        Write-Host ''
        if ($DryRun) {
            Write-Ok 'Dry run complete - no changes made'
        } elseif ($installedTargets.Count -eq 0) {
            foreach ($s in $skipped) { Write-Warn2 "not installed for $s" }
            throw "Nothing was installed. $($skipped -join ' ')"
        } else {
            Write-Ok "SDLC Studio installed for: $($installedTargets -join ' ')"
            foreach ($s in $skipped) { Write-Warn2 "not installed for $s" }
            Write-Host ''
            Write-Host 'Next steps:'
            foreach ($t in $installedTargets) { Write-Host "  - $(Invoke-Note $t)" }
            Write-Host ''
            Write-Host 'Then: status / hint / help (e.g. Claude: /sdlc-studio status).'
        }
    } finally {
        Remove-Item -Path $TmpDir -Recurse -Force -ErrorAction SilentlyContinue
    }
}

Invoke-Install -Target $Target -Global:$Global -Local:$Local -Uninstall:$Uninstall `
    -ListTargets:$ListTargets -DryRun:$DryRun -NoSweep:$NoSweep -Version $Version -Help:$Help
