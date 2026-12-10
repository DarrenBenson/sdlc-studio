---

id: LL0030
title: A plausible story fitted to a real pattern is not a finding - test it against the data already on disk
tags: []
added: 2026-07-14
origin: sdlc-studio
---

**Lesson.** A forecasting model missed badly on consecutive sprints. The explanation recorded at the time was that the standard of work had risen beneath it - a story that fitted every observation and was WRONG. One correlation, computable from telemetry already sitting on disk, refuted it: the cost per action was flat across all three sprints, so nothing about the work had changed. The real cause was that the predictor itself was inert (r = 0.00 against both cost and work), which no amount of recalibration could fix. The trap is specific and seductive: a narrative that explains the data feels like a diagnosis, and it survives because nobody asks what number would prove it false. Before recording WHY something failed, ask what measurement would refute the explanation, then check whether that measurement is already in reach. It usually is.
