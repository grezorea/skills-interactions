# Method — Field Service Validator

## What this skill does
It validate records and list every defect for a field service. Field work fails on logistics: a technician dispatched without parts, an SLA clock already negative, or a completion with no customer signoff each turns one visit into two. The output is type, format, vocabulary and cross-field defects, no fixes invented.
Everything runs offline on the export you supply; no network, no sending,
no spending, and no value is ever invented to fill a gap.

## Inputs and provenance
Records come from your own system export (JSON). Required fields are
job_id, site, scheduled_at, technician; metrics travel_minutes, first_time_fix_rate, sla_hours_left are read
when present and reported as unknown when absent. Keep the export's source
and date with the output so a reviewer can reproduce the run exactly.

## Severity model
Every work order record is assessed 0-3 by the domain pack:
0 clean (complete, no rule triggered), 1 watch (slow/minor signal),
2 at risk (missing required data or a risk phrase: parts missing; repeat visit),
3 blocked (a hard field service rule breached). Severity is the maximum of
all findings, and each finding carries a plain-language reason.

## Domain checks, in order
1. `status_vocabulary` — status must be scheduled/en-route/on-site/completed/cancelled/on-hold.
2. `priority_vocabulary` — priority must be low/normal/high/emergency.
3. `scheduled_format` — scheduled_at must be an ISO date/datetime so the day board sorts.
4. `parts_gate` — en-route/on-site job whose parts are not ready is a wasted visit in motion.
5. `sla_clock` — negative SLA hours left means the promise is already broken.
6. `travel_band` — travel beyond breach minutes means routing, not the technician, is the problem.
7. `first_time_fix_band` — first-time-fix below breach means diagnostics or parts kitting is failing.
8. `signoff_gate` — completed job without customer signoff cannot be invoiced cleanly.
9. `hazard_permit` — hazardous work without a recorded permit is blocked.

## Thresholds (config.json, mirrored in scripts/domain.py)
- `travel_watch_minutes` = 90
- `travel_breach_minutes` = 150
- `ftf_watch` = 0.8
- `ftf_breach` = 0.65
- `sla_watch_hours` = 8
These are starting points from common field service practice, not
universal truth. A high-volume business and a boutique firm should tune
them differently; change the config, re-run the tests, and note the change
with the output so results stay comparable over time.

## How the validate uses severity
The engine (`scripts/engine.py`) is specific to the validate task: it consumes
severity, reasons, missing fields and metric verdicts from the domain pack
and shapes them into type, format, vocabulary and cross-field defects, no fixes invented. Weights in the domain pack differ per task,
so a sibling skill's output is not interchangeable with this one.

## Edge cases handled
- Blank/absent required fields: reported, severity raised, never filled.
- Wrong types (text where a number belongs): metric verdict `unknown`,
  defect listed by the validator, no crash anywhere.
- Non-object rows: severity blocked with an explicit reason.
- Duplicate `job_id` keys: surfaced, since they double-count totals.
- Rates as percents vs fractions: normalised only where the pack documents.
- Empty input: a valid empty result, not an error.
- Invalid JSON / wrong shape: exit code 2, error on stderr, no partial output.

## Verification
`tests/test_tool.py` covers the normal example, the edge example, empty
input, domain-rule firing (clean and blocked samples), and invalid-input
exit codes. Run `python3 -m unittest discover -s tests -v` after any
threshold or rule change; a red suite means do not trust the output.

## Human approval points
Review reasons before acting; approve any external message, charge or
publish separately and explicitly. Record outcomes (corrections, replies,
opt-outs) and feed them back before the next run.

## Limitations
Literal risk-phrase matching, threshold-based judgement, and export quality
bound the result. This skill explains its reasoning so a human can overrule
it — that overrule, recorded, is part of the method.
