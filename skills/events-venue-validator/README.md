# Events Venue Validator

Validate records and list every defect for a events venue, from exported event booking
records. A venue sells dates, not rooms: guests above licensed capacity, an unpaid deposit inside the due window and catering counts that disagree with guest counts each break the event before it starts. Output: type, format, vocabulary and cross-field defects, no fixes invented, with reasons a human can audit.

## Purpose
Turn a raw event booking export into a decision-ready validate without
inventing data: completeness, events venue domain rules and risk phrases
(double booking; deposit unpaid) are checked explicitly, and anything missing is
reported as missing.

## Inputs
JSON file: a list of records, or `{"records": [...],
"compare_records": [...]}` (compare set used by the comparator).
Required per record: `booking_ref`, `space`, `event_date`, `guests`.
Metrics read when present: `capacity_utilisation`, `deposit_paid_rate`, `days_to_event`.
Optional: `notes` (free text), `owner`. See `references/field-guide.md`.

## Run
```bash
python3 scripts/tool.py examples/input.json
python3 scripts/tool.py examples/edge.json --out result.json
python3 -m unittest discover -s tests -v
```

## Output
Structured JSON: skill/domain/entity, records_in, the validate result with
per-record reasons, duplicate `booking_ref` keys where relevant, and the
guardrails. Exit code 2 with a clear error on invalid JSON/shape.

## Domain checks
- `space_vocabulary` — space must be a known bookable space
- `status_vocabulary` — status must be enquiry/provisional/confirmed/completed/cancelled
- `event_date_format` — event_date must be YYYY-MM-DD so the diary sorts
- `capacity_ceiling` — guests above the space capacity is a licensing block, not a squeeze
- `deposit_gate` — confirmed event inside deposit window with deposit below watch rate is unsecured
- `catering_mismatch` — catering count far from guest count means someone pays for wrong covers
- `setup_time` — setup hours below minimum on a confirmed event risks a late doors-open
- `large_event_permit` — large events need permit/insurance recorded before confirmation

## Example
`examples/input.json` holds three realistic event booking records (clean,
watch and blocked) plus a compare set; `examples/edge.json` holds missing
fields, wrong types, an unknown vocabulary value, a non-object row and a
duplicate key. Run both before trusting the skill on real data.

## Limitations
- Rules encode common events venue practice, not your firm's policy:
  tune `config.json` thresholds and re-run tests before production use.
- Risk-phrase detection is literal text matching, not judgement.
- It never sends, publishes, charges or messages; approval stays human.

## Layout
`SKILL.md` (agent instructions), `scripts/tool.py` (CLI),
`scripts/domain.py` (events venue rule pack), `scripts/engine.py`
(validate logic), `references/` (method + field guide), `examples/`
(normal + edge), `tests/` (normal/edge/invalid), `config.json` (thresholds).

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
