---

id: LL0026
title: A model's fit against the data it was fitted to is not validation, and a forecast re-derived at judgement time is not a prediction
tags: []
added: 2026-07-14
origin: sdlc-studio
---

**Lesson.** A calibration loop that recomputes its own past forecasts from the current constants cannot be falsified. Change the constants and every past sprint is retroactively deemed to have predicted something else, so the accuracy ratio always drifts toward 1.0x and the history stops being evidence. Seen here: a 5.2x miss, the entire evidence that drove a recalibration, re-read as 1.57x once the recalibration landed - the error erased by the fix it caused. Record the forecast when it is MADE and judge it against that number. Corollary, and the more common trap: reporting a model's fit against the same data it was fitted to is TRAINING ERROR, not validation. It lands near 1.0x by construction. Here the in-sample fit read 1.09x while the out-of-sample fit on the very next sprint read 0.55x, and the planner was quoting the 1.09x back to the operator as evidence the estimator worked. The number that reassures is the one that cannot be wrong.
