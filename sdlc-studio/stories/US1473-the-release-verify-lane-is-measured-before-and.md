# US1473: The release verify lane is measured before and after CR0793 and the figures are recorded beside the CR's evidence

> **Status:** Done
> **Risk-class:** standard
> **Delivers:** CR0793
> **Created:** 2026-12-20
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** sdlc-studio/change-requests/CR0793-write-tests-that-are-cheap-to-run-at.md, changelog.d/US1473.md
> **Epic:** EP0417
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** The release verify lane is measured before and after CR0793 and the figures are recorded beside the CR's evidence
**So that** CR0793 serves Abena Osei's End goal named while grooming (none could be picked from a persona card)

## Acceptance Criteria

### AC1: A before figure for the release verify lane is recorded in the CR file

- **Given** a consuming project's release gate, run before CR0793's stories land (the evidence project's logs, or a fixture corpus of known size)
- **When** the lane's wall-clock, criteria run and host core count are read
- **Then** they are written into `CR0793` beside its Evidence, with date, host and commit. Fails on: a figure claimed in prose with no run behind it
- **Verify:** manual read the before figures in CR0793 and check each has a date, host, commit and criteria count
- **Verified:** yes (2026-12-22, read by Claude (qa), verdict c792e68a0990)

### AC2: An after figure is recorded in the same shape for changed-only, solo retry and CI reuse

- **Given** the stories US1466 to US1471 are landed
- **When** the same measurement is repeated on the same corpus
- **Then** the after figures sit beside the before, with the mode (changed-only or full), the count not run and the count reused by reference, so the two are comparable. Fails on: an after figure without its mode
- **Verify:** manual read the after figures in CR0793 and compare them with the before
- **Verified:** yes (2026-12-22, read by Claude (qa), verdict c792e68a0990)

### AC3: A release-lane figure that needs a release gate waits for one, and says so

- **Given** the release-lane after figures need a release gate on devserver1, and a release gate records a release green, so none is run for a measurement alone
- **When** no release gate has run since US1466 to US1471 landed, or devserver1 cannot be reached
- **Then** the CR file records those figures as pending, naming the release gate they will be taken from (the v6.8 cut), rather than substituting a laptop or push-gate figure as if equal, and any figure taken elsewhere names its host. Fails on: a pending measurement presented as done
- **Verify:** manual read CR0793 and confirm any release-lane figure names devserver1 or is marked pending with the release gate it waits for
- **Verified:** yes (2026-12-22, read by Claude (qa), verdict c792e68a0990)

### AC4: The figures are recorded, not asserted

- **Given** the before and after sections
- **When** a reader checks each figure
- **Then** every figure names its source (log or command) and no figure is rounded into a claim such as tens of minutes without it. Fails on: an estimate recorded as a measurement
- **Verify:** manual read each recorded figure and confirm it names its source
- **Verified:** yes (2026-12-22, read by Claude (qa), verdict c792e68a0990)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-20 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-22 | Claude (orchestrator) | AC3 reworded after the round-one qa REJECT: a release-lane figure may stay pending until a release gate actually runs (the v6.8 cut), not only while devserver1 is unreachable. A provisional pick made for Darren Benson by the coordinator while he was away, not his ruling; he may change it before the cut. The after figures are owed to a run 5 item |
| 2026-12-22 | Claude (v6.8 run 5) | AC3's rewording is no longer provisional: Darren Benson ruled it kept (D0744) |
