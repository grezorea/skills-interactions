# Field guide — Nonprofit Calculator

Entity: donation record (nonprofit). Key field: `donation_id`
(duplicates are surfaced). Grouping field: `fund_type`.

## Required fields
- `donation_id` (required): donation record field; blank counts as missing.
- `donor_ref` (required): donation record field; blank counts as missing.
- `amount` (required): donation record field; blank counts as missing.
- `received_at` (required): donation record field; blank counts as missing.

## Metrics
- `retention_rate` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `admin_cost_rate` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `days_to_acknowledge` (metric): numeric; text/blank reads as unknown, never zero-filled.

## Optional fields
- `notes`: free text scanned for amounts, dates, counts, percents and the
  risk phrases restricted fund misuse; consent missing.
- `owner`: used by planner/sequencer output; absent reads as unassigned.

## Conventions
- Dates as `YYYY-MM-DD`; periods as `YYYY-MM` where the pack requires it.
- Rates may be fractions (0.05) or percents (5) where documented; the pack
  normalises values above 1 for rate metrics and shows its working.
- Counts may be numbers or lists (a list counts its items) where documented.
- Unknown extra fields are preserved in record echoes and ignored by rules.
- Personal data: export only what the task needs; outputs stay local.
