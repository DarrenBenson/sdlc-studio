---

id: LL0042
title: Derive a message from the guard; never restate it beside it
tags: [design, guards]
added: 2026-07-22
origin: RUN-01KY3MFX
---

**Lesson.** A user-facing sentence describing what a gate will do must be COMPUTED from the gate's own predicate. RUN-01KY3MFX got one such sentence wrong five times running, each repair written by an author who believed they understood the last failure, and all five were restatements - the fifth enumerated the matcher's literal spellings and missed the fnmatch glob family, getting `*` right only by accident. The sixth PROBES the real predicate and is the first that cannot drift.
