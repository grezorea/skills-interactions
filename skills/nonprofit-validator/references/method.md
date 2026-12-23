# Method — Nonprofit Validator

## What this skill does
It validate records and list every defect for a nonprofit. Donor trust is the asset: a restricted gift without a recorded purpose, a thank-you sent a week late, or contact without consent each spend trust that fundraising cannot buy back. The output is type, format, vocabulary and cross-field defects, no fixes invented.
Everything runs offline on the export you supply; no network, no sending,
no spending, and no value is ever invented to fill a gap.

## Inputs and provenance
Records come from your own system export (JSON). Required fields are
donation_id, donor_ref, amount, received_at; metrics retention_rate, admin_cost_rate, days_to_acknowledge are read
when present and reported as unknown when absent. Keep the export's source
and date with the output so a reviewer can reproduce the run exactly.

## Severity model
Every donation record record is assessed 0-3 by the domain pack:
0 clean (complete, no rule triggered), 1 watch (slow/minor signal),
2 at risk (missing required data or a risk phrase: restricted fund misuse; consent missing),
3 blocked (a hard nonprofit rule breached). Severity is the maximum of
all findings, and each finding carries a plain-language reason.

## Domain checks, in order
1. `fund_type_vocabulary` — fund_type must be unrestricted/restricted/endowment/in-kind.
2. `received_format` — received_at must be YYYY-MM-DD so periods reconcile.
3. `amount_sanity` — a recorded donation must have a positive amount.
4. `restricted_purpose` — restricted gift without a recorded purpose cannot be spent compliantly.
5. `acknowledgement_speed` — days to acknowledge beyond breach means the thank-you failed.
6. `consent_gate` — donor contact planned without consent recorded is blocked.
7. `recurring_failed` — failed recurring gift needs a save attempt before it lapses silently.
8. `admin_cost_band` — admin cost rate above breach needs board-level explanation.
9. `retention_band` — donor retention below watch means stewardship, not acquisition, is the leak.

## Thresholds (config.json, mirrored in scripts/domain.py)
- `ack_watch_days` = 3
- `ack_breach_days` = 7
- `admin_watch` = 0.25
- `admin_breach` = 0.4
- `retention_watch` = 0.45
- `large_gift` = 10000
These are starting points from common nonprofit practice, not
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
- Duplicate `donation_id` keys: surfaced, since they double-count totals.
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
