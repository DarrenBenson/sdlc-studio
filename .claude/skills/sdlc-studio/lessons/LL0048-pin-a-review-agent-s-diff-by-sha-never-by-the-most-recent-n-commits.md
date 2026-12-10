---

id: LL0048
title: Pin a review agent's diff by sha, never by 'the most recent N commits'
tags: [review, agents, git, scoping]
added: 2026-07-27
origin: RUN-01KYHVWK closing review, 2026-07-27: operator asked what the diff was and exposed a floating reference in the reviewer brief.
---

**Lesson.** A review brief that scopes the work as 'the two most recent commits' is a floating reference evaluated when the agent runs, not when the brief was written. Any commit landing in between silently shifts the window, and the work under review slides out of it while the agent reports confidently on what remains. There is no error: the agent reads a valid diff, just not the one it was asked to judge.

Caught on RUN-01KYHVWK before it bit, and only because the operator asked what the diff actually was. Three reviewers were running against 'the two most recent commits' while the review record they would feed was sitting uncommitted; committing it would have pushed the 104-file delivery commit out of their window entirely.

The rule: resolve the range to explicit shas BEFORE launching, and put the literal range in the brief (`git show <sha>` or `git diff <base>..<head>`). Then a commit landing mid-review changes nothing about what is judged. The same applies to any agent instruction naming HEAD, 'latest', 'current' or a branch tip: the agent evaluates it later than you wrote it. If the range cannot be pinned, do not commit while the review runs - but pinning is the fix and abstaining is only the workaround.
