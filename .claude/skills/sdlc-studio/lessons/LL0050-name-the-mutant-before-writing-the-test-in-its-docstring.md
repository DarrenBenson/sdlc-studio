---

id: LL0050
title: Name the mutant before writing the test, in its docstring
tags: [testing, mutation, evidence, vacuous-test, review]
added: 2026-08-01
origin: sdlc-studio
---

**Lesson.** Five reviews in one sprint returned REJECT and the production code was right in most of them. That distinction is the finding: it was an EVIDENCE problem, not a code-quality one, and the two need different remedies. The dominant class - about two thirds of every finding - was a test that passes identically whether the feature is present or absent.

EIGHT mechanisms produced one, named separately because each needs a different habit to catch:

1. Bypassing the surface under test - a hand-built `argparse.Namespace`, so a required-flag defect was invisible.
2. Asserting text the code under test supplies for free - a `def` line containing the call site's own string.
3. Using a fixture shape the product cannot produce.
4. Using a TYPE that lacks the state being tested.
5. Asserting an exception type where two different guards raise the same one.
6. Testing the helper rather than the caller - five times in one sprint, against a project whose own recorded scar says a library test is not a lane test.
7. Applying an assertion to a whole file, so an unrelated sentence satisfies it.
8. A positive control written against an input already in the passing state.

Every one is visible ON THE PAGE, before any mutation run, if the question is asked in the right order: state in the docstring the production change the test must fail on, then write the test to fail on it. If the mutant cannot be named, there is nothing to test yet.

Two smaller classes are structural and a design review does catch them, which is worth knowing because it is cheap: a guard placed in the library while the unguarded read stayed in the command, and a reader changed to require a key no writer emits. One question each - which surface does the user actually invoke, and who writes what I am reading. The honest limit is that such a review addresses those classes and cannot see a test that does not exist yet, so it is not a general cure.
