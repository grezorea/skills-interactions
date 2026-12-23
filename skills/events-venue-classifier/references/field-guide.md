# Field guide — Events Venue Classifier

Entity: event booking (events venue). Key field: `booking_ref`
(duplicates are surfaced). Grouping field: `space`.

## Required fields
- `booking_ref` (required): event booking field; blank counts as missing.
- `space` (required): event booking field; blank counts as missing.
- `event_date` (required): event booking field; blank counts as missing.
- `guests` (required): event booking field; blank counts as missing.

## Metrics
- `capacity_utilisation` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `deposit_paid_rate` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `days_to_event` (metric): numeric; text/blank reads as unknown, never zero-filled.

## Optional fields
- `notes`: free text scanned for amounts, dates, counts, percents and the
  risk phrases double booking; deposit unpaid.
- `owner`: used by planner/sequencer output; absent reads as unassigned.

## Conventions
- Dates as `YYYY-MM-DD`; periods as `YYYY-MM` where the pack requires it.
- Rates may be fractions (0.05) or percents (5) where documented; the pack
  normalises values above 1 for rate metrics and shows its working.
- Counts may be numbers or lists (a list counts its items) where documented.
- Unknown extra fields are preserved in record echoes and ignored by rules.
- Personal data: export only what the task needs; outputs stay local.
