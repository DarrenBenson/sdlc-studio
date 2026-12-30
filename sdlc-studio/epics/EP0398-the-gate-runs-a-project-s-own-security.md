# EP0398: The gate runs a project's own security scanners at commit and at push

> **Status:** Done
> **Derived Point Total:** 5
> **Parent:** CR0766
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Size:** M

## Summary

Decomposed from CR0766. Delivers the work CR0766 requested.

## Story Breakdown

- [x] [US1409: Scanner commands named in config run as a gate lane at commit over the staged files, an unset key skips with a note, a command that cannot run reads unrunnable, and the help and defaults name the key](../stories/US1409-scanner-commands-named-in-config-run-as-a.md)
- [x] [US1410: The scanner lane runs at the push boundary over the pushed range](../stories/US1410-the-scanner-lane-runs-at-the-push-boundary.md)

## Acceptance Criteria (Epic Level)

- [x] A project names its scanner commands in .config.yaml and `gate.py` runs each as a lane at commit over the staged files and at the push boundary over the pushed range, failing the lane on a non-zero exit
- [x] An unset key leaves the lane out of a run, and `--only security-scan` says none is configured; a scanner command that cannot run reports the lane unrunnable, never passed
- [x] `help/gate.md` and the shipped config defaults name the lane and its key

> Carried from the request. Author each story's own ACs against its
> slice while grooming - these are the epic's completion bar, not any
> single story's.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
