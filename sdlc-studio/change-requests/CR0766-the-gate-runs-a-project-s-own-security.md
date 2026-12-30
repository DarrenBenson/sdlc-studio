# CR-0766: The gate runs a project's own security scanner as a lane, so code an agent wrote meets the same SAST and secret checks at commit and at push

> **Status:** Complete
> **Decomposed-into:** EP0398
> **Priority:** Medium
> **Type:** Feature
> **Size:** M
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/templates/config-defaults.yaml, .claude/skills/sdlc-studio/help/gate.md, .claude/skills/sdlc-studio/scripts/tests/test_gate.py
> **Evidence:** N-iX white paper 'AI in SDLC: A systematic approach to cutting development timelines' (PDF the operator shared 2026-12-03), p.15 (hard quality gates in the CI/CD pipeline); grep of gate.py and help/gate.md on 2026-12-03
> **Date:** 2026-12-03
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M8SNP2 - raised during the run, 2026-12-03T10:06:33Z

## Summary

The paper asks for hard quality gates that AI-generated code must pass before merge however it was produced, naming SAST tools and code analysers. gate.py's lanes cover tests, conformance, budgets and style, but no lane runs a security scanner: neither gate.py nor help/gate.md names one, and SAST appears only as a line in the deploy-readiness checklist. A consuming project's scanner runs only where its own CI calls it, after the push and outside the command LL0027 says a gate belongs in.

## Impact

Projects whose agents write code commit and push without a SAST or secret scan unless they wire one into CI themselves.

## Acceptance Criteria

- [x] A project names its scanner commands in .config.yaml and `gate.py` runs each as a lane at commit over the staged files and at the push boundary over the pushed range, failing the lane on a non-zero exit
- [x] An unset key leaves the lane out of a run, and `--only security-scan` says none is configured; a scanner command that cannot run reports the lane unrunnable, never passed
- [x] `help/gate.md` and the shipped config defaults name the lane and its key

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-03 | sdlc-studio | Raised |
| 2026-12-30 | Claude (v6.9 run 4) | AC2: an unset key changes nothing in a plain run, where it was to print a note |
