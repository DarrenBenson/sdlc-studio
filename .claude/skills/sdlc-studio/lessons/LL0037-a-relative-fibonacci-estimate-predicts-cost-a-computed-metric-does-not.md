---

id: LL0037
title: A relative Fibonacci estimate predicts cost; a computed metric does not
tags: []
added: 2026-07-14
origin: sdlc-studio
---

**Lesson.** Two days were spent building an absolute cost model from code metrics. The seed scored r = 0.03 against measured cost and the forecast was dropped. A blind experiment then took the SAME 21 units, recovered each as originally filed, stripped the existing size field, and asked three independent estimators to size them in modified Fibonacci points RELATIVE TO EACH OTHER, with no access to outcomes.

Points scored r = 0.68 pooled, and 0.78 on units of 8 or below. They stayed POSITIVE within every sprint, where the best computed signal had flipped sign between cohorts. Twelve of nineteen units landed within 0.75x-1.25x on a flat 25,000-tokens-per-point rate with no fitting at all - against an old estimator that missed every single unit, monotonically. The three estimators agreed exactly on 14 of 21.

Why it works, and why the computed metric could not: a metric measures the CONTAINER (how complicated is this file), while a relative estimate measures the JOB (is this bigger than that one) - and it integrates complexity, uncertainty and effort in a way no single number derived from the code can.

And the scale knows its own limits. A point was a stable unit of cost from 2 to 8 (22k-27k tokens per point) and then broke: the 13s came in at 14k per point, systematically over-estimated - exactly where the literature says estimator consistency collapses. All three estimators flagged them LOW confidence and 'should be split', unprompted. So the rule is not a ceremony bolted on: ANYTHING ABOVE 8 POINTS MUST BE SPLIT, because that is the range in which the estimate is worth having.
