# US1473: The release verify lane is measured before and after CR0793 and the figures are recorded beside the CR's evidence

> **Status:** Ready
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

### AC2: An after figure is recorded in the same shape for changed-only, solo retry and CI reuse

- **Given** the stories US1466 to US1471 are landed
- **When** the same measurement is repeated on the same corpus
- **Then** the after figures sit beside the before, with the mode (changed-only or full), the count not run and the count reused by reference, so the two are comparable. Fails on: an after figure without its mode
- **Verify:** manual read the after figures in CR0793 and compare them with the before

### AC3: A measurement that needs the gate host waits, and says so

- **Given** the release-lane before and after needs the gate host devserver1, which is unreachable at grooming time (2026-12-20)
- **When** that host cannot be reached
- **Then** the CR file records the release-lane figures as pending on devserver1 with the date tried, rather than substituting a laptop figure as if equal, and any figure taken elsewhere names its host. Fails on: a pending measurement presented as done
- **Verify:** manual read CR0793 and confirm any release-lane figure names devserver1 or is marked pending

### AC4: The figures are recorded, not asserted

- **Given** the before and after sections
- **When** a reader checks each figure
- **Then** every figure names its source (log or command) and no figure is rounded into a claim such as tens of minutes without it. Fails on: an estimate recorded as a measurement
- **Verify:** manual read each recorded figure and confirm it names its source

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-20 | sdlc-studio | Created via `new` (deterministic) |
