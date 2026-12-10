---

id: LL0033
title: A population average is not a ceiling, and a compulsory estimate is not an estimate
tags: []
added: 2026-07-14
origin: sdlc-studio
---

**Lesson.** Two errors, one root. A large study found human story points correlate only medium-or-low with real effort in 93% of projects, and that finding was written up as 'roughly the industry ceiling' - a claim about what estimation CAN be, from evidence about what it TYPICALLY is. A population average hides its variance: 'most people are poor at this' has never implied 'nobody can be good at it'. Worse, the study cannot separate capability from ENGAGEMENT. An engineer does not want to estimate, they want to write code - so a survey of estimates in the wild measures, to an unknown degree, how much people could be bothered. Low effort and low ability produce an identical correlation.

Do not import a population statistic as a bound on the individual in front of you. If the loop records forecasts and actuals, it can measure THAT person's accuracy directly, and report it back to them - which is also the one intervention known to actually improve human estimation.

The corollary bites anything that makes an estimate MANDATORY. If sizing is a chore, a compulsory size produces a careless one, and a careless number is strictly worse than an absent one because it looks like data and gets averaged into a forecast. A gate that demands a number it never checks teaches people to supply a number that means nothing. Give 'unknown' a first-class value, and check the numbers you demand.
