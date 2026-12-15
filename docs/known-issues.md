# Known issues

The defects SDLC Studio knows about and has chosen to ship. This page is the disclosure
half of the release bar: a project that hides its open findings is asking to be trusted
rather than read.

## The bar v6.6 is held to

**Fewer than 50 open bugs at the tag, and none at Medium or above.** The release waits for
that target rather than for a date. A finding either reaches a terminal status or ships open at
Low severity, listed below by id.

**Low findings ship open, listed here by id, triaged to v6.7.** Each is a real
defect with a reproduction and, in most cases, a proposed fix. None of them stops the
lifecycle running. They are listed rather than closed, because closing a bug to make a
release look clean is the practice this tool exists to prevent.

Each id below is a file in `sdlc-studio/bugs/` in the source repository, carrying the
evidence, the reproduction and the proposed fix in full.

## The bar v6.0 was held to, kept as history

**Zero open Critical or High finding at the tag, and every open Medium ruled by one triage
decision.** A finding either reaches a terminal status with its own verifiers passing, or it
stays open under the triage target below, which one recorded decision rules for the whole list
rather than a waiver per finding.

## The bar v5.1 was held to, kept as history

**Zero open High-severity bugs at the tag, and every Medium disposed of or ruled.** A
finding either reaches a terminal status with its own verifiers passing, or it stays open
carrying a dated ruling that says why it ships.

## The bar v5.0.0 was held to, kept as history

**Zero open High-severity bugs at the tag.** Every High finding raised against v5 was
fixed and closed before the tag was cut. The bar was originally zero open bugs of any
severity; it moved on 2026-08-11, because holding a release for findings that are real
but not release-blocking had cost a month and was buying nothing a disclosure could not
buy honestly.

## Triaged to v6.7

| Id | Severity | Finding |
| --- | --- | --- |
| `BG1945` | Low | close --dry-run previews STOP for every failing chain step the real close carries to the report |
| `BG1968` | Low | BG1962 follow-ups: a `round_refusal` mutant survives, seven triple blank lines were added, and AC18 and Affects name the wrong places |
| `BG1971` | Low | The carve-out's code reader still over-reads indented heading and break lines, its lazy-continuation guard is unpinned, and the BG1927 fragment ove... |
| `BG1972` | Low | The test-selection head's 40-line boundary is unpinned and three test-selection comments overstate or run long |
| `BG1974` | Low | lessons close takes its Status marker from a line inside a raw HTML block, and skips a four-space-indented <!-- as a comment |
| `BG1975` | Low | The lessons fence opener's no-backtick info string is unpinned, so widening it to any text survives |
| `BG1976` | Low | A status alias that matches another recognised column name fills that column with the wrong value and drops the status |
| `BG1977` | Low | Paperwork left stale by the sweep: PRD annex row, EP0387 link title, BG0646 AC1 wording, BG1930 AC2 stamp, and two unpinned annex and changelog paths |
| `BG1978` | Low | Two transition tests are looser than the behaviour they guard: the sealed-run reopen check and the Ready-to-Done downgraded-miss claim |
| `BG1980` | Low | critic.py record and self-check record accept the git user as a unit's Author, so a unit built outside a lane is attributed to the operator and the... |

10 findings: 0 Medium, 10 Low.

## Not carried

40 findings at a barred severity were ruled `Won't Fix` on their own merits: `BG0124`,
`BG0139`, `BG0421`, `BG0537`, `BG0547`, `BG0583`, `BG0634`, `BG0691`, `BG0696`, `BG0699`,
`BG0700`, `BG0701`, `BG0703`, `BG0705`, `BG0706`, `BG0707`, `BG0708`, `BG0712`, `BG0713`,
`BG0714`, `BG0721`, `BG0723`, `BG0728`, `BG0729`, `BG0734`, `BG0739`, `BG0741`, `BG0752`,
`BG0754`, `BG0828`, `BG0830`, `BG0836`, `BG0838`, `BG0840`, `BG0857`, `BG0863`, `BG0864`,
`BG0951`, `BG1281`, `BG1509`.

32 findings at a barred severity were superseded by later work: `BG0271`, `BG0534`,
`BG0620`, `BG0632`, `BG0638`, `BG0639`, `BG0679`, `BG0680`, `BG0683`, `BG0684`, `BG0685`,
`BG0686`, `BG0688`, `BG0689`, `BG0690`, `BG0693`, `BG0694`, `BG0697`, `BG0698`, `BG0702`,
`BG0704`, `BG0710`, `BG0720`, `BG0724`, `BG0727`, `BG0732`, `BG0735`, `BG0738`, `BG0740`,
`BG0841`, `BG1052`, `BG1087`.

They are not in the list above because they are not open, and a disclosure that pads
its count is as misleading as one that trims it.

## How this list is kept

It is derived from the bug corpus by `tools/known_issues.py` when a release is cut, not
maintained by hand, and the pre-push hook refuses a tag whose page disagrees with the corpus.
Any open bug whose severity is Medium or Low appears here; a bug that reaches a terminal
status leaves at the next cut. Cut it with
`python3 tools/known_issues.py write --release <version>`.
