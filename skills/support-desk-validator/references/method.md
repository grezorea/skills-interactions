# Method — Support Desk Validator

## What this skill does
It validate records and list every defect for a support desk. A ticket queue is a promise list: first response slower than the priority SLA, urgent tickets with no assignee, and reopened tickets each say the promise was kept on paper only. The output is type, format, vocabulary and cross-field defects, no fixes invented.
Everything runs offline on the export you supply; no network, no sending,
no spending, and no value is ever invented to fill a gap.

## Inputs and provenance
Records come from your own system export (JSON). Required fields are
ticket_id, priority, status, created_at; metrics first_response_hours, resolution_hours, csat are read
when present and reported as unknown when absent. Keep the export's source
and date with the output so a reviewer can reproduce the run exactly.

## Severity model
Every support ticket record is assessed 0-3 by the domain pack:
0 clean (complete, no rule triggered), 1 watch (slow/minor signal),
2 at risk (missing required data or a risk phrase: sla breach; customer waiting),
3 blocked (a hard support desk rule breached). Severity is the maximum of
all findings, and each finding carries a plain-language reason.

## Domain checks, in order
1. `priority_vocabulary` — priority must be low/normal/high/urgent.
2. `status_vocabulary` — status must be new/open/pending/resolved/closed.
3. `created_format` — created_at must be an ISO date/datetime so the queue sorts by age.
4. `first_response_sla` — first response hours beyond the priority SLA is a broken promise.
5. `unassigned_urgent` — urgent/high ticket with no assignee has no owner to escalate.
6. `reopen_band` — reopened count beyond breach means fixes are not holding.
7. `waiting_band` — days waiting on customer beyond breach needs a nudge or closure decision.
8. `csat_floor` — CSAT below floor on a resolved ticket needs a follow-up, not a close.
9. `resolved_without_response` — resolved with no first response recorded is a data inconsistency.

## Thresholds (config.json, mirrored in scripts/domain.py)
- `csat_floor` = 4.0
- `reopen_watch` = 1
- `reopen_breach` = 3
- `waiting_watch_days` = 3
- `waiting_breach_days` = 7
These are starting points from common support desk practice, not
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
- Duplicate `ticket_id` keys: surfaced, since they double-count totals.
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
