---

id: LL0035
title: A signal that flips sign between cohorts is not a predictor, whatever its pooled correlation says
tags: []
added: 2026-07-14
origin: sdlc-studio
---

**Lesson.** A candidate predictor scored r = +0.45 pooled across three sprints and was recommended on that basis. Split by sprint it runs +0.72, -0.34, +0.87. It REVERSES DIRECTION. The pooled figure was a between-cohort artefact: later sprints touched more files AND cost more, for unrelated reasons, and the correlation was measuring that coincidence rather than any causal link.

The sibling trap, from the same data: scoring a MISSING value as zero turns 'when this field was invented' into a predictor. The mere PRESENCE of an Effort field scored r = +0.43 against cost - because the field only existed on later, larger units. The calendar will happily correlate with anything that grew over time.

Before trusting an average ACROSS groups, compute it WITHIN each group. If the sign flips, or if the signal is really 'which cohort is this', there is no predictor there - only a coincidence that a pooled statistic is too coarse to see.
