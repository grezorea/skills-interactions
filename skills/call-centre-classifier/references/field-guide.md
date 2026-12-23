# Field guide — Call Centre Classifier

Entity: agent shift (call centre). Key field: `agent_id`
(duplicates are surfaced). Grouping field: `queue`.

## Required fields
- `agent_id` (required): agent shift field; blank counts as missing.
- `queue` (required): agent shift field; blank counts as missing.
- `shift_date` (required): agent shift field; blank counts as missing.
- `status` (required): agent shift field; blank counts as missing.

## Metrics
- `occupancy` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `adherence` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `avg_handle_seconds` (metric): numeric; text/blank reads as unknown, never zero-filled.

## Optional fields
- `notes`: free text scanned for amounts, dates, counts, percents and the
  risk phrases abandoned spike; recording missing.
- `owner`: used by planner/sequencer output; absent reads as unassigned.

## Conventions
- Dates as `YYYY-MM-DD`; periods as `YYYY-MM` where the pack requires it.
- Rates may be fractions (0.05) or percents (5) where documented; the pack
  normalises values above 1 for rate metrics and shows its working.
- Counts may be numbers or lists (a list counts its items) where documented.
- Unknown extra fields are preserved in record echoes and ignored by rules.
- Personal data: export only what the task needs; outputs stay local.
