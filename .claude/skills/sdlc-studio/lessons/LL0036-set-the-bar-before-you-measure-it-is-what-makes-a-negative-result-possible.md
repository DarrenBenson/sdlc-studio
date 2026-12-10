---

id: LL0036
title: Set the bar before you measure - it is what makes a negative result possible
tags: []
added: 2026-07-14
origin: sdlc-studio
---

**Lesson.** A model was replaced only because the bar was written down BEFORE the data was looked at: leave-one-out r >= 0.50, must beat the single best raw signal, ratio within 0.5x-2.0x for most units. Nothing cleared it. The best composite reached 0.415 - and even that was flattered, because its coefficients were refitted inside every fold and its features chosen with hindsight. So the per-unit forecast was DROPPED rather than replaced with a mediocre one.

Without a bar set in advance, 0.415 is a success story: it is three times better than what it replaced, and the temptation to ship it is enormous. With a bar, it is a failure, and the honest move is to stop predicting and start counting. 'No predictor exists' is a RESULT, and a tool that says so is more use than one that quotes a number it has never tested.

The corollary: counting is not a worse estimator than modelling. It is the honest one when no signal exists - and here the forecast that gave up on prediction outperformed everything built to predict.
