# BG1642: config.py show prints a RuntimeError traceback without PyYAML instead of the one-line refusal

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/config.py, .claude/skills/sdlc-studio/scripts/tests/test_config.py, tools/tests/test_config_refusal_pages.py, changelog.d/BG1642.md
> **Created:** 2026-11-20
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-11-20T00:40:07Z

## Summary

US1297 made every config-reading command refuse in one stderr line (PyYamlRequired, exit 1) when PyYAML will not import. config.py keeps its own `_yaml` helper (config.py:31), which raises RuntimeError('config loading needs PyYAML (pip install pyyaml)'), so 'config.py show' in a project with no .config.yaml and PyYAML hidden ends in a full traceback, exit 1. Reproduced 2026-11-20. Found by BG1634's qa review (verdict 165644a30b29-e9ece581, pre-existing to that unit). The same review found BG1634's reference-page check accepts a sentence that denies the refusal ('does not refuse') and its `_EXIT_1` and negation-adjacency rules are unpinned.

## Steps to Reproduce

In an empty directory, put a yaml.py that raises ImportError on PYTHONPATH and run python3 .claude/skills/sdlc-studio/scripts/config.py show: exit 1 with a traceback ending in RuntimeError: config loading needs PyYAML.

## Proposed Fix

Route config.py's `_yaml` through `sdlc_md.require_pyyaml` so show refuses in one line, pin it in `test_config.py` with stderr asserted to hold no 'Traceback', and make the reference-page check refuse a negated refusal with a test on the `_EXIT_1` and negation-adjacency rules.

## Acceptance Criteria

- [ ] **AC1** Given a project with no `.config.yaml` and PyYAML hidden (a `yaml.py` raising ImportError on PYTHONPATH), when `config.py show` runs, then it exits 1 with nothing on stdout and one stderr line naming PyYAML and `pip install pyyaml`, with no `Traceback`.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_config.py::RequiredPyYamlTests::test_show_without_a_project_config_refuses_in_one_line
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** `config.get` with no project config and PyYAML hidden still degrades to the supplied default with its one-line warning (BG0093 kept), with the import hidden for real rather than by patching `_yaml`.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_config.py::GracefulDegradeTests::test_get_degrades_without_pyyaml_and_no_project_config
  - **Verified:** yes (2026-12-11)
- [ ] **AC3** The reference-page check in `tools/tests/test_config_refusal_pages.py` reports a paragraph whose PyYAML sentence denies the refusal ("does not refuse", "never refuses") as a finding, and its `_EXIT_1` rule and negation-adjacency window are each pinned by a case that fails when the rule is loosened.
  - **Verify:** pytest tools/tests/test_config_refusal_pages.py::ReferencePagesPyYamlTests::test_a_denied_refusal_and_the_exit_and_negation_rules_are_pinned
  - **Verified:** yes (2026-12-11)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-20 | sdlc-studio | Filed |
| 2026-11-23 | sdlc-studio | Renamed the tools-side page check to tools/tests/test_config_refusal_pages.py in Affects, so unittest discovery over tools/tests no longer clashes with the skill test module of the old name (BG1730) |
| 2026-12-10 | orchestrator | Groomed: criteria with Verify lines |
