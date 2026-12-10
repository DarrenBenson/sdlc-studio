---

id: LL0047
title: A verifier the staleness sweep cannot resolve is one whose test can vanish unnoticed
tags: [verification, acceptance-criteria, tooling, staleness]
added: 2026-07-27
origin: Round-one adversarial review of the discovery-backlog refine, 2026-07-27: all 21 acceptance criteria in one proposed group were authored as shell unittest invocations, caught by reading verify_ac.py rather than by running them.
---

**Lesson.** The executable-AC checker answers two different questions, and only one of them survives the choice of verb. Running a verifier tells you whether it passes NOW. Resolving its selector tells you whether it still points at anything at all. `verify_ac.selector_resolves()` decides that second question by COLLECTION, and collection is only attempted for verbs in `_COLLECTABLE`, which is `{"pytest"}`. Every other form - `shell`, `grep`, `manual` - returns None, meaning unanswerable, and unanswerable is correctly never reported as stale. So a `shell` verifier is permanently invisible to the sweep that exists to catch a rotted stamp.

That is not hypothetical. Four Done stories carried verifiers naming a test file a later rename had deleted; the stamps read `Verified: yes`, drift detection reported zero, and nothing noticed until an adversarial audit read the files by hand. A `shell python3 -m unittest ...` line and a `pytest path::Class::test` line can run the identical test today and differ completely in whether their rot is detectable tomorrow.

The rule: prefer a collectable node id for any verifier that can be expressed as one, and reach for `shell` only when no node id could express the check - then say in the criterion why, so a reader knows the staleness sweep is blind there by choice rather than by accident. Before adopting a verifier form across a batch of new work, check which questions the tooling can still ask about it. A batch authored in an unanswerable form buys a whole tranche of undetectable rot at once.
