# Nonprofit Validator

Validate records and list every defect for a nonprofit, from exported donation record
records. Donor trust is the asset: a restricted gift without a recorded purpose, a thank-you sent a week late, or contact without consent each spend trust that fundraising cannot buy back. Output: type, format, vocabulary and cross-field defects, no fixes invented, with reasons a human can audit.

## Purpose
Turn a raw donation record export into a decision-ready validate without
inventing data: completeness, nonprofit domain rules and risk phrases
(restricted fund misuse; consent missing) are checked explicitly, and anything missing is
reported as missing.

## Inputs
JSON file: a list of records, or `{"records": [...],
"compare_records": [...]}` (compare set used by the comparator).
Required per record: `donation_id`, `donor_ref`, `amount`, `received_at`.
Metrics read when present: `retention_rate`, `admin_cost_rate`, `days_to_acknowledge`.
Optional: `notes` (free text), `owner`. See `references/field-guide.md`.

## Run
```bash
python3 scripts/tool.py examples/input.json
python3 scripts/tool.py examples/edge.json --out result.json
python3 -m unittest discover -s tests -v
```

## Output
Structured JSON: skill/domain/entity, records_in, the validate result with
per-record reasons, duplicate `donation_id` keys where relevant, and the
guardrails. Exit code 2 with a clear error on invalid JSON/shape.

## Domain checks
- `fund_type_vocabulary` — fund_type must be unrestricted/restricted/endowment/in-kind
- `received_format` — received_at must be YYYY-MM-DD so periods reconcile
- `amount_sanity` — a recorded donation must have a positive amount
- `restricted_purpose` — restricted gift without a recorded purpose cannot be spent compliantly
- `acknowledgement_speed` — days to acknowledge beyond breach means the thank-you failed
- `consent_gate` — donor contact planned without consent recorded is blocked
- `recurring_failed` — failed recurring gift needs a save attempt before it lapses silently
- `admin_cost_band` — admin cost rate above breach needs board-level explanation
- `retention_band` — donor retention below watch means stewardship, not acquisition, is the leak

## Example
`examples/input.json` holds three realistic donation record records (clean,
watch and blocked) plus a compare set; `examples/edge.json` holds missing
fields, wrong types, an unknown vocabulary value, a non-object row and a
duplicate key. Run both before trusting the skill on real data.

## Limitations
- Rules encode common nonprofit practice, not your firm's policy:
  tune `config.json` thresholds and re-run tests before production use.
- Risk-phrase detection is literal text matching, not judgement.
- It never sends, publishes, charges or messages; approval stays human.

## Layout
`SKILL.md` (agent instructions), `scripts/tool.py` (CLI),
`scripts/domain.py` (nonprofit rule pack), `scripts/engine.py`
(validate logic), `references/` (method + field guide), `examples/`
(normal + edge), `tests/` (normal/edge/invalid), `config.json` (thresholds).

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
