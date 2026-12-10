---

id: LL0039
title: A symlink farm turns any shell redirect into a write into the source tree
tags: [safety, tooling, review]
added: 2026-07-21
origin: RUN-01KY321Q closing review
---

**Lesson.** Building a throwaway working directory with `ln -sf <src>/*.py .` and then redirecting onto one of those names - `git show <rev>:<path> > file.py`, or any `> file`, `tee`, or `cp` - follows the symlink and OVERWRITES THE SOURCE. In RUN-01KY321Q's closing review this silently reverted two delivered units in the live working tree; it was caught by `git status`, restored from HEAD and disclosed, but nothing about the command looked dangerous and the directory had been built specifically to keep work away from the live tree. This is the L-0158 class arriving by a new route: the isolation was believed rather than verified. Copy the files instead of linking them when anything will be written, or link into a directory you only ever READ from. If a sandbox is meant to be isolated, prove it: write a probe through the intended path and confirm the source is unchanged BEFORE doing the work that matters. Related failure from the same incident: three diagnoses were announced from a `git diff` before the state was established, and the first was closest - a diff taken while another process is mid-edit describes a moment, not a fact.
