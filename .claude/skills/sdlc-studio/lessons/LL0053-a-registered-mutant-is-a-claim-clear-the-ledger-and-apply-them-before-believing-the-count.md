---

id: LL0053
title: A registered mutant is a claim; clear the ledger and apply them before believing the count
tags: [mutation, evidence, false-green, self-report, bug-class]
added: 2026-08-07
origin: RUN-01KZEF9M, 2026-08-07
---

**Lesson.** Recording a mutant as killed is self-report, and the record is indistinguishable from a measured one once written. In RUN-01KZEF9M an eight-unit batch carried 61 registrations, written in batches as the criteria were authored rather than after each mutant was applied. Clearing all 61 and applying 47 for real took under ten minutes and turned up TWO SURVIVORS that the paperwork had recorded as kills.

Both survivors were the same shape - a test asserting on something the mutant does not decide. One asserted on a sentence composed in the same branch that sets the field the criterion is about, so clearing the field left the sentence standing; the other was a whole-section substring satisfied by words elsewhere in the same document.

Two practices follow. Register AFTER the last edit to a file, because a later edit silently drops every registration on the earlier content. And never register from intent: run a script that applies each mutant, runs the named test, restores from a saved copy, and registers ONLY on a genuine red. The difference between the two is exactly the difference this gate exists to enforce, and an author who skips it is asking a reviewer to discover it instead.
