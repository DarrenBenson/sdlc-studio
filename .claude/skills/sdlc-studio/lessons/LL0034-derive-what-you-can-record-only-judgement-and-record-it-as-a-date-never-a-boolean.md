---

id: LL0034
title: Derive what you can; record only judgement - and record it as a date, never a boolean
tags: []
added: 2026-07-14
origin: sdlc-studio
---

**Lesson.** Three kinds of state, and each has exactly one honest representation.

DERIVED state must never be stamped. Whether a unit is groomed (does it declare the files it touches and a size?) is computable from the artefact, so compute it. A stamp creates a fact that can be true in the stamp and false in the file, and under a gate somebody will set the stamp to get past the gate.

JUDGEMENT cannot be derived, so it must be recorded - but a BOOLEAN is satisfiable by reflex. 'Triaged: yes' is the same defect as a gate that checks a file EXISTS rather than what is in it: it is satisfied by touch, and under pressure it becomes a tick nobody thought about.

Record judgement as a DATE, and derive its staleness from the world moving underneath it. A triage decision ('this is not a duplicate, it is still wanted') is a judgement made against a SNAPSHOT: it was true when it was made and says nothing about what was filed an hour later. So it does not expire after thirty days - it expires the moment something is filed that could invalidate it. A date can be compared against the world; a boolean cannot.

The test for any status field: can this be true in the record and false in reality? If yes, either derive it or give it a date that the world can falsify.
