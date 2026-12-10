---

id: LL0052
title: A repair is right on the path it was written for and wrong on the path beside it
tags: [testing, mutation, review, repair]
added: 2026-08-01
origin: sdlc-studio
---

**Lesson.** Observed twice independently in one sprint, by different seats, on different units.

Round 3 named it: *each repair is behaviourally right on the path it was written for, and silently wrong on the path where its helper is absent, broken, or never ran.* Three examples in one batch: an exit-code contract pinned in python and untested in the shell that consumes it; a preflight whose early returns never reach the gate, reported as a gate that passed; an exception handler falling through to the fail-OPEN direction while every other uncertainty path in the same function returned fail-closed.

Then again on the next unit: a fix to a two-half gate that repaired the signature half and left the evidence half unchecked, so the same silent-loss the bug was filed to end came back through its own repair.

The habit: when repairing a rule, enumerate every path the rule governs BEFORE writing the fix - the other half of the pair, the caller in another language, the branch where the helper is missing, the id form you do not use - and state which of them the fix covers. A repair scoped to the reproduction you were handed will pass its own test and leave the sibling path broken.
