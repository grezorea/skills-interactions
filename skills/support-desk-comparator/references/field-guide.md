# Field guide — Support Desk Comparator

Entity: support ticket (support desk). Key field: `ticket_id`
(duplicates are surfaced). Grouping field: `priority`.

## Required fields
- `ticket_id` (required): support ticket field; blank counts as missing.
- `priority` (required): support ticket field; blank counts as missing.
- `status` (required): support ticket field; blank counts as missing.
- `created_at` (required): support ticket field; blank counts as missing.

## Metrics
- `first_response_hours` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `resolution_hours` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `csat` (metric): numeric; text/blank reads as unknown, never zero-filled.

## Optional fields
- `notes`: free text scanned for amounts, dates, counts, percents and the
  risk phrases sla breach; customer waiting.
- `owner`: used by planner/sequencer output; absent reads as unassigned.

## Conventions
- Dates as `YYYY-MM-DD`; periods as `YYYY-MM` where the pack requires it.
- Rates may be fractions (0.05) or percents (5) where documented; the pack
  normalises values above 1 for rate metrics and shows its working.
- Counts may be numbers or lists (a list counts its items) where documented.
- Unknown extra fields are preserved in record echoes and ignored by rules.
- Personal data: export only what the task needs; outputs stay local.
