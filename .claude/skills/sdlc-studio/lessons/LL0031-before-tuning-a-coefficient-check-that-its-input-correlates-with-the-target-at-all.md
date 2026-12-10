---

id: LL0031
title: Before tuning a coefficient, check that its input correlates with the target at all
tags: []
added: 2026-07-14
origin: sdlc-studio
---

**Lesson.** A cost model was recalibrated TWICE - the coefficient moved 5,000 then 600, each time fitted to a fresh sprint of measured actuals, each time failing on the next sprint (3.3x over, then 0.55x and 0.39x under). Both refits were wasted work, and worse than wasted: each produced a number that looked freshly evidence-based and was noise. Nobody had computed the one statistic that decides whether tuning is even the right operation. When it was finally computed, the input correlated with the target at r = -0.006 - and with the underlying quantity at r = -0.001. The predictor was INERT. No coefficient could ever have worked, because you cannot scale zero.

Recalibrating is the reflex when a model misses, and it is the wrong reflex when the model has the wrong INPUT. A miss tells you the output is wrong; it does not tell you whether the fault is the SCALE or the AXIS, and those need opposite fixes - one is a number, the other is a rewrite. The diagnostic is cheap and it is one line: correlate the predictor against the outcome you already measured. High r and a bad ratio means recalibrate. Low r means stop tuning and change what you are measuring.

Corollary, and the thing that made this expensive: a fitted coefficient always LOOKS calibrated, because it was fitted. In-sample it will hug 1.0x whatever the axis is worth. The fit is not the check.
