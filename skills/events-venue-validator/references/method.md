# Method — Events Venue Validator

## What this skill does
It validate records and list every defect for a events venue. A venue sells dates, not rooms: guests above licensed capacity, an unpaid deposit inside the due window and catering counts that disagree with guest counts each break the event before it starts. The output is type, format, vocabulary and cross-field defects, no fixes invented.
Everything runs offline on the export you supply; no network, no sending,
no spending, and no value is ever invented to fill a gap.

## Inputs and provenance
Records come from your own system export (JSON). Required fields are
booking_ref, space, event_date, guests; metrics capacity_utilisation, deposit_paid_rate, days_to_event are read
when present and reported as unknown when absent. Keep the export's source
and date with the output so a reviewer can reproduce the run exactly.

## Severity model
Every event booking record is assessed 0-3 by the domain pack:
0 clean (complete, no rule triggered), 1 watch (slow/minor signal),
2 at risk (missing required data or a risk phrase: double booking; deposit unpaid),
3 blocked (a hard events venue rule breached). Severity is the maximum of
all findings, and each finding carries a plain-language reason.

## Domain checks, in order
1. `space_vocabulary` — space must be a known bookable space.
2. `status_vocabulary` — status must be enquiry/provisional/confirmed/completed/cancelled.
3. `event_date_format` — event_date must be YYYY-MM-DD so the diary sorts.
4. `capacity_ceiling` — guests above the space capacity is a licensing block, not a squeeze.
5. `deposit_gate` — confirmed event inside deposit window with deposit below watch rate is unsecured.
6. `catering_mismatch` — catering count far from guest count means someone pays for wrong covers.
7. `setup_time` — setup hours below minimum on a confirmed event risks a late doors-open.
8. `large_event_permit` — large events need permit/insurance recorded before confirmation.

## Thresholds (config.json, mirrored in scripts/domain.py)
- `capacity_watch` = 0.9
- `deposit_watch_rate` = 0.5
- `deposit_due_days` = 14
- `setup_min_hours` = 1
- `large_event_guests` = 200
These are starting points from common events venue practice, not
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
- Duplicate `booking_ref` keys: surfaced, since they double-count totals.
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
