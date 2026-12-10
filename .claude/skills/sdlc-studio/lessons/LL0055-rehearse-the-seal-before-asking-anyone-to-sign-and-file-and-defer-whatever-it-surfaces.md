---

id: LL0055
title: Rehearse the seal before asking anyone to sign, and file-and-defer whatever it surfaces
tags: [sprint, close, signoff, report, gating, verification]
added: 2026-09-20
origin: sdlc-studio
---

**Lesson.** The signature is the only step that re-running something cannot undo, and it is usually the only step nobody has rehearsed. Before handing an operator `sprint sign`, run the WHOLE act on a throwaway copy of the run - close, sign, then check - and only then ask.

RUN-01M2SPNS signed a report that was correct, gate-clear and VALID, and `check` reported it INVALIDATED one second later: the seal writes `ended_at`, the DORA window was bounded by it, so signing widened the window and moved the very figures the signature had just frozen. No run could ever have held a valid signature over its own report. Nine units, two review rounds and 33 passing criteria missed it, because every fixture wrote a signature block WITHOUT ending the run - the one state the real seal always produces. Fixtures agree with each other; only the shipped command disagrees with them.

The general rule: for any irreversible act, the state it CREATES is the state no test has. Build the fixture that reaches it, or rehearse the act itself.

The second half is a discipline, not a check. Once the operator has signed, anything the seal surfaces is FILED AND DEFERRED, never repaired in flight. The same run filed and deferred two findings correctly and then repaired the third in place; that pulled in two review rounds, a repair that twice relocated the defect rather than removing it, and an escalation the operator should never have been shown. The close's fixed point is what makes a close mean anything, and it is worth more than the finding you happen to be looking at.
