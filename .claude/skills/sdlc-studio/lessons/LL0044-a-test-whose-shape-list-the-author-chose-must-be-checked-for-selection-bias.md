---

id: LL0044
title: A test whose shape list the author chose must be checked for selection bias
tags: [review, testing]
added: 2026-07-22
origin: RUN-01KY3MFX
---

**Lesson.** Round 5 of RUN-01KY3MFX found an agreement test whose 15 shapes were drawn from exactly the families where the two implementations agree by construction, while its comment asserted they 'cannot diverge again'. A test selected around the shapes it will pass is worse than no test, because it is evidence. Reviewers should mutation-test the AUTHOR'S TESTS, not only the code.
