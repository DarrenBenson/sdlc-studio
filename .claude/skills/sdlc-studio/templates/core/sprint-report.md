# Sprint Report: {{run_id}}

<!-- repeat: invalidation -->
> **INVALIDATED** - signed at fingerprint `{{signed_fingerprint}}`; re-deriving this report from
> the tree now yields `{{current_fingerprint}}`. Moved: {{moved_figures}}. The sign-off below
> records what WAS signed and is left standing; re-prepare the report to sign the tree as it is.
<!-- end -->

## Goal

{{sprint_goal}}

**Verdict: {{goal_verdict}}** - {{goal_verdict_note}}
<!-- when: cost_lead_rule -->

**Cost:** {{cost_line}}
<!-- end -->

> **Run:** {{started_at}} to {{ended_at}} ({{duration_hours}})
> **Verified on:** {{verified_sha}}   **Fingerprint:** {{report_fingerprint}}

## Estimates

<!-- unless: minutes_measured_rule -->
How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes and tokens over the whole run, its span and its meter. Ratio is actual
over forecast.
<!-- end -->
<!-- when: minutes_measured_rule -->
How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.
<!-- end -->

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
<!-- repeat: estimates -->
| {{est_measure}} | {{est_forecast}} | {{est_actual}} | {{est_ratio}} | {{est_basis}} |
<!-- end -->

<!-- when: estimates_units -->
<!-- unless: minutes_measured_rule -->
Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. Spans of
units open at the same time overlap, so no per-unit figure is added up into the run's figures
above.
<!-- end -->
<!-- when: minutes_measured_rule -->
Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.
<!-- end -->

<!-- unless: usd_rule -->
<!-- unless: priced_unit_rule -->
| Unit | Forecast minutes | Minutes | Forecast tokens | Tokens |
| --- | --- | --- | --- | --- |
<!-- repeat: estimates_units -->
| {{unit_id}} | {{eu_forecast_minutes}} | {{eu_minutes}} | {{eu_forecast_tokens}} | {{eu_tokens}} |
<!-- end -->
<!-- end -->
<!-- when: priced_unit_rule -->
| Unit | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- |
<!-- repeat: estimates_units -->
| {{unit_id}} | {{eu_forecast_minutes}} | {{eu_minutes}} | {{eu_forecast_tokens}} | {{eu_tokens}} | {{eu_priced}} |
<!-- end -->
<!-- end -->
<!-- end -->
<!-- when: usd_rule -->
<!-- unless: priced_unit_rule -->
| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens |
| --- | --- | --- | --- | --- | --- |
<!-- repeat: estimates_units -->
| {{unit_id}} | {{eu_usd}} | {{eu_forecast_minutes}} | {{eu_minutes}} | {{eu_forecast_tokens}} | {{eu_tokens}} |
<!-- end -->
<!-- end -->
<!-- when: priced_unit_rule -->
| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
<!-- repeat: estimates_units -->
| {{unit_id}} | {{eu_usd}} | {{eu_forecast_minutes}} | {{eu_minutes}} | {{eu_forecast_tokens}} | {{eu_tokens}} | {{eu_priced}} |
<!-- end -->
<!-- end -->
<!-- end -->
<!-- end -->

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | {{planned_units}} | {{planned_points}} |
| Delivered of the plan | {{plan_delivered_units}} | {{plan_delivered_points}} |
| Added mid-run and delivered | {{added_delivered_units}} of {{added_units}} added | {{added_points}} |
| Dropped | {{dropped_units}} | {{dropped_points}} |
| Carried undelivered | {{carried_units}} | {{carried_points}} |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: {{points_delivered}}.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
<!-- repeat: plan_units -->
| {{unit_id}} | {{unit_planned_points}} | {{unit_points}} | {{unit_outcome}} | {{unit_rounds}} |
<!-- end -->

## Known issues handed over

{{findings_scan}}

<!-- unless: handover_rule -->
<!-- when: known_issues_rows -->
| Issue | Priority | Detail |
| --- | --- | --- |
<!-- repeat: issues -->
| {{issue_id}} | {{issue_priority}} | {{issue_detail}} |
<!-- end -->
<!-- end -->
<!-- end -->

<!-- when: handover_rule -->
<!-- when: known_issues_next_run_rows -->
### For the next run

| Issue | Priority | Detail |
| --- | --- | --- |
<!-- repeat: issues_next_run -->
| {{issue_id}} | {{issue_priority}} | {{issue_detail}} |
<!-- end -->
<!-- end -->

<!-- when: known_issues_backlog_rows -->
### Low, left in the backlog for the next planned sweep

| Issue | Priority | Detail |
| --- | --- | --- |
<!-- repeat: issues_backlog -->
| {{issue_id}} | {{issue_priority}} | {{issue_detail}} |
<!-- end -->
<!-- end -->
<!-- end -->
<!-- unless: known_issues_rows -->
No open finding, close gap or carried unit is recorded.
<!-- end -->

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| {{principal}} | {{signed_at}} | {{signed_fingerprint}} |

Signing records the principal, the date and this report's fingerprint against {{run_id}}.

## Appendix

<!-- when: goal_judgement_present -->
### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
<!-- repeat: goal_judgement -->
| {{judged_item}} | {{judged_ruling}} | {{judged_detail}} |
<!-- end -->
<!-- end -->

### Tokens by model

<!-- when: cost_measured -->
| Model | Tokens |
| --- | --- |
<!-- repeat: models -->
| {{model_name}} | {{model_tokens}} |
<!-- end -->

Total {{tokens_total}}, of which delegated {{tokens_delegated}}. Coverage: {{token_coverage}};
{{token_shape}}.
<!-- when: harnesses_rule -->

Harnesses the meter read: {{harnesses}}.
<!-- end -->
<!-- end -->
<!-- unless: cost_measured -->
NOT MEASURED - {{cost_reason}}

Delegated: {{tokens_delegated}}.
<!-- end -->
<!-- when: effort_rule -->

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder {{effort_builder}}; reviewer {{effort_reviewer}}.
<!-- end -->
<!-- when: cost_prices_present -->
<!-- when: cost_prices_measured -->

**Prices.** Each model the Dollar cost row priced, at the prices this page was filed with (its
own price table), in US dollars per million tokens, beside that model's dollars.

| Model | Input | Output | Cache write 5m | Cache write 1h | Cache read | Effective | Source | Dollars |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
<!-- repeat: cost_prices -->
| {{price_model}} | {{price_input}} | {{price_output}} | {{price_cache_write_5m}} | {{price_cache_write_1h}} | {{price_cache_read}} | {{price_effective}} | {{price_source}} | {{price_usd}} |
<!-- end -->
<!-- end -->
<!-- unless: cost_prices_measured -->

**Prices: NOT MEASURED** - {{cost_prices_reason}}
<!-- end -->
<!-- end -->
<!-- when: cost_roles_present -->
<!-- when: cost_roles_measured -->

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from {{roles_session}}; total {{roles_total}}. Priced in input-equivalent tokens; split is each
<!-- when: cost_lead_rule -->
part's share of the role's weighted comparison figure; context is input + cache write + cache read per call.
<!-- end -->
<!-- unless: cost_lead_rule -->
part's share of the role's priced cost; context is input + cache write + cache read per call.
<!-- end -->

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
<!-- repeat: cost_roles -->
| {{role_name}} | {{role_agents}} | {{role_calls}} | {{role_priced}} | {{role_share}} | {{role_cache_read}} | {{role_cache_write}} | {{role_output}} | {{role_first_context}} | {{role_avg_context}} |
<!-- end -->
<!-- when: roles_models_present -->

**Spend by role and model.** {{roles_models}}.
<!-- end -->
<!-- end -->
<!-- unless: cost_roles_measured -->

**Cost by role: NOT MEASURED** - {{cost_roles_reason}}
<!-- end -->
<!-- end -->
<!-- when: cache_read_trend_present -->
<!-- when: cache_read_trend_measured -->

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over {{trend_basis}}. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
<!-- repeat: cache_read_trend -->
| {{trend_role}} | {{trend_share}} | {{trend_mean}} | {{trend_change}} | {{trend_runs}} | {{trend_pages}} |
<!-- end -->
<!-- end -->
<!-- unless: cache_read_trend_measured -->

**Cache-read trend: NOT MEASURED** - {{cache_read_trend_reason}}
<!-- end -->
<!-- end -->
<!-- when: cost_cache_writes_present -->
<!-- when: cost_cache_writes_measured -->

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: {{writes_basis}}. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
<!-- repeat: cost_cache_writes -->
| {{writes_role}} | {{writes_growth}} | {{writes_rewrite_5m}} | {{writes_rewrite_1h}} | {{writes_rewrite_share}} |
<!-- end -->
<!-- end -->
<!-- unless: cost_cache_writes_measured -->

**Cache writes by role: NOT MEASURED** - {{cost_cache_writes_reason}}
<!-- end -->
<!-- end -->

### DORA

<!-- when: dora_measured -->
| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
<!-- repeat: dora -->
| {{dora_key}} | {{dora_value}} | {{dora_mapping}} | {{dora_band}} | {{dora_source}} |
<!-- end -->
<!-- end -->
<!-- unless: dora_measured -->
NOT MEASURED - {{dora_reason}}
<!-- end -->
<!-- when: release_cfr_present -->

### Release change failure rate

<!-- when: release_cfr_measured -->
{{cfr_rate}}. The rate is the releases with an incident linked to them over the releases counted,
as `escape.py failure-rate` derives it, not the share of push-triggered CI runs on main the DORA
table counts; with no incident recorded anywhere it reads not measured, never zero. Each release
counted, as `sdlc-studio/reports/releases.jsonl` records it, with the incident issues and escaped
bugs that failed it:

<!-- repeat: release_cfr -->
- {{cfr_release}}
<!-- end -->
<!-- end -->
<!-- unless: release_cfr_measured -->
NOT MEASURED - {{release_cfr_reason}}
<!-- end -->
<!-- end -->

### Calibration

| Rate | Value | Source |
| --- | --- | --- |
| Tokens per point | {{cal_tokens_per_point}} | {{cal_tokens_source}} |
| Minutes per point | {{cal_minutes_per_point}} | {{cal_minutes_source}} |
<!-- when: solution_review_present -->
<!-- when: solution_review_measured -->

**Solution review.** First-round approval and rounds per unit for the units that took a seat's
review of their approach before any code, beside the units that did not. A unit counts once the
delivery review has judged it in the run, a dropped or carried unit too, and is approved at its
first round when none of its delivery verdicts in the run is a REJECT. Delivery rounds count
verdict rows, as the Delivered table does, so a unit two seats approve counts two; solution review
rounds count the most verdicts any one seat recorded on a unit's approach in the run, so a panel
whose seats each give one verdict counts one. Priced tokens per unit is the mean, over the group's
units, of the priced tokens of the agents recorded against each unit.

| Group | Units | First-round approvals | Rate | Delivery rounds per unit | Solution review rounds per unit | Priced tokens per unit |
| --- | --- | --- | --- | --- | --- | --- |
<!-- repeat: solution_review -->
| {{sr_group}} | {{sr_units}} | {{sr_first_round}} | {{sr_rate}} | {{sr_delivery_rounds}} | {{sr_solution_rounds}} | {{sr_priced}} |
<!-- end -->
<!-- end -->
<!-- unless: solution_review_measured -->

**Solution review: NOT MEASURED** - {{solution_review_reason}}
<!-- end -->
<!-- end -->
<!-- when: review_yield_present -->

**Review yield.** What the run's review spend bought, over every unit the delivery review judged
in the run. Rounds count verdict rows, one per seat per round, to two places; the Solution review
section splits its units by group to one place. A REJECT naming two kinds of finding counts under
both. A blocking new finding is a `[new]` marked BLOCKING. A [gap] never blocks, so the gap count is
of REJECTs that named one beside a blocking finding. Regressions caught counts each unit once, so a
regression named again after a failed repair does not count twice.

- Read from {{yield_ledger}}
- Units the delivery review judged: {{yield_units}}
- Verdict rows per judged unit: {{yield_rounds_per_unit}}
- REJECTs: {{yield_rejections}}, of which {{yield_rejections_regression}} name a [regression], {{yield_rejections_new}} a [new] marked BLOCKING and {{yield_rejections_gap}} a [gap]
- Units whose REJECTs named a [regression]: {{yield_regressions_caught}} of {{yield_units}}, {{yield_regressions_per_hundred}} per hundred judged units
<!-- when: yield_bugs_rule -->
- Bugs the run filed: {{yield_bugs_filed}}, {{yield_bugs_per_unit}} per judged unit; gaps left recorded rather than filed: {{yield_gaps_recorded}}
<!-- end -->

This run's dollars per point beside {{yield_cost_basis}}. Each earlier figure is shown as its page
filed it, under that run's own meter and price table, and is never re-priced, so part of a
difference can be measurement.

<!-- when: trend_basis_rule -->
| Run | Report | Signed | Dollars per point | Qualifiers | Basis | Source |
| --- | --- | --- | --- | --- | --- | --- |
<!-- repeat: review_yield -->
| {{yield_run}} | {{yield_report}} | {{yield_signed}} | {{yield_usd_per_point}} | {{yield_qualifiers}} | {{yield_basis}} | {{yield_source}} |
<!-- end -->
<!-- end -->
<!-- unless: trend_basis_rule -->
| Run | Report | Signed | Dollars per point | Qualifiers | Source |
| --- | --- | --- | --- | --- | --- |
<!-- repeat: review_yield -->
| {{yield_run}} | {{yield_report}} | {{yield_signed}} | {{yield_usd_per_point}} | {{yield_qualifiers}} | {{yield_source}} |
<!-- end -->
<!-- end -->
<!-- end -->

<!-- when: reviewer_family_present -->
<!-- when: reviewer_family_measured -->

**Reviews by model family.** The run's delivery verdict rows by the family of the model that
reviewed, read from each row's `reviewer-model` through the one family table. Reviews are verdict
rows, so the families' reviews sum to {{rf_rows}}; rejections upheld are the REJECT rows no
supersession retires as recorded in error; escapes are the later bugs `retro.py seats` charges to
a family's approvals as missed. A row naming no model, or one the table does not list, is counted
as unknown and never as a guessed family, so a harness with one model and no tier map reads unknown
throughout: {{rf_unknown}}.

| Family | Reviews | Rejections upheld | Escapes |
| --- | --- | --- | --- |
<!-- repeat: reviewer_family -->
| {{rf_family}} | {{rf_reviews}} | {{rf_upheld}} | {{rf_escapes}} |
<!-- end -->

High-risk units reviewed by a different family: {{rf_high_risk}}. Same family: {{rf_high_risk_same}}.
Family unknown: {{rf_high_risk_unknown}}. Each unit counts once, by its latest delivery verdict.
<!-- end -->
<!-- unless: reviewer_family_measured -->

**Reviews by model family: NOT MEASURED** - {{reviewer_family_reason}}
<!-- end -->
<!-- end -->

### Rulings

<!-- when: rulings_measured -->
Persona seats ruled {{persona_rulings}} time(s), {{cited_rulings}} of them by citing a
precedent; the operator ruled {{operator_rulings}} time(s).
<!-- end -->
<!-- unless: rulings_measured -->
NOT MEASURED - {{rulings_reason}}
<!-- end -->

### Waivers in force

<!-- when: waivers_measured -->
{{waivers_note}}

<!-- repeat: waivers -->
- **{{waiver_id}}** - {{waiver_subject}} ({{waiver_date}}): {{waiver_reason}}
<!-- end -->
<!-- end -->
<!-- unless: waivers_measured -->
NOT MEASURED - {{waivers_reason}}
<!-- end -->

<!-- when: lane_yield_present -->
### Lane yield

<!-- when: lane_yield_measured -->
{{lane_yield_note}} A measure, not a gate: listing a lane for deletion refuses nothing and
files nothing.

<!-- when: lane_yield_rows -->
| Lane | Refusals | Candidate catches | Paperwork | Last three runs |
| --- | --- | --- | --- | --- |
<!-- repeat: lane_yield -->
| {{yield_lane}} | {{yield_refusals}} | {{yield_catches}} | {{yield_paperwork}} | {{yield_verdict}} |
<!-- end -->
<!-- end -->
<!-- end -->
<!-- unless: lane_yield_measured -->
NOT MEASURED - {{lane_yield_reason}}
<!-- end -->
<!-- end -->

<!-- when: lessons_present -->
### Lessons

<!-- when: lessons_measured -->
{{lessons_note}}

<!-- when: lessons_rows -->
| Lesson | Class | State | Hits this run | Hits in total |
| --- | --- | --- | --- | --- |
<!-- repeat: lessons -->
| {{lesson_id}} | {{lesson_class}} | {{lesson_state}} | {{lesson_hits_run}} | {{lesson_hits_total}} |
<!-- end -->
<!-- end -->
<!-- end -->
<!-- unless: lessons_measured -->
NOT MEASURED - {{lessons_reason}}
<!-- end -->
<!-- end -->

<!-- when: unmeasured_present -->
### Not measured

Close checklist rows this run gave nothing to measure. Nothing is known to be wrong, so none is
a known issue; nothing is known to be right, so none reads as done.

| Row | State | Why |
| --- | --- | --- |
<!-- repeat: unmeasured -->
| {{unmeasured_item}} | {{unmeasured_state}} | {{unmeasured_reason}} |
<!-- end -->
<!-- end -->
