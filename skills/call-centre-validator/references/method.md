# Method — Call Centre Validator

## What this skill does
It validate records and list every defect for a call centre. Occupancy near 100% burns agents out and adherence gaps open queues: a shift can hit its handle-time target while quality and breaks quietly fail. The output is type, format, vocabulary and cross-field defects, no fixes invented.
Everything runs offline on the export you supply; no network, no sending,
no spending, and no value is ever invented to fill a gap.

## Inputs and provenance
Records come from your own system export (JSON). Required fields are
agent_id, queue, shift_date, status; metrics occupancy, adherence, avg_handle_seconds are read
when present and reported as unknown when absent. Keep the export's source
and date with the output so a reviewer can reproduce the run exactly.

## Severity model
Every agent shift record is assessed 0-3 by the domain pack:
0 clean (complete, no rule triggered), 1 watch (slow/minor signal),
2 at risk (missing required data or a risk phrase: abandoned spike; recording missing),
3 blocked (a hard call centre rule breached). Severity is the maximum of
all findings, and each finding carries a plain-language reason.

## Domain checks, in order
1. `queue_vocabulary` — queue must be a known call queue, not free text.
2. `status_vocabulary` — status must be scheduled/on-shift/on-break/absent/completed.
3. `shift_date_format` — shift_date must be YYYY-MM-DD so rotas sort.
4. `occupancy_band` — occupancy above breach leaves no recovery time between calls.
5. `adherence_band` — schedule adherence below breach means planned staffing did not happen.
6. `handle_time_band` — average handle time beyond breach needs call listening, not pressure.
7. `qa_floor` — QA score below floor on a completed shift needs coaching before solo work.
8. `break_overdue` — break overdue beyond watch minutes is a welfare and compliance flag.
9. `absent_with_calls` — absent status with calls handled recorded is a rota inconsistency.

## Thresholds (config.json, mirrored in scripts/domain.py)
- `occupancy_watch` = 0.9
- `occupancy_breach` = 0.95
- `adherence_watch` = 0.9
- `adherence_breach` = 0.8
- `aht_watch_seconds` = 480
- `aht_breach_seconds` = 720
- `qa_floor` = 80
- `break_overdue_watch_minutes` = 15
These are starting points from common call centre practice, not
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
- Duplicate `agent_id` keys: surfaced, since they double-count totals.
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
