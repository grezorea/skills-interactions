# Field Service Validator

Validate records and list every defect for a field service, from exported work order
records. Field work fails on logistics: a technician dispatched without parts, an SLA clock already negative, or a completion with no customer signoff each turns one visit into two. Output: type, format, vocabulary and cross-field defects, no fixes invented, with reasons a human can audit.

## Purpose
Turn a raw work order export into a decision-ready validate without
inventing data: completeness, field service domain rules and risk phrases
(parts missing; repeat visit) are checked explicitly, and anything missing is
reported as missing.

## Inputs
JSON file: a list of records, or `{"records": [...],
"compare_records": [...]}` (compare set used by the comparator).
Required per record: `job_id`, `site`, `scheduled_at`, `technician`.
Metrics read when present: `travel_minutes`, `first_time_fix_rate`, `sla_hours_left`.
Optional: `notes` (free text), `owner`. See `references/field-guide.md`.

## Run
```bash
python3 scripts/tool.py examples/input.json
python3 scripts/tool.py examples/edge.json --out result.json
python3 -m unittest discover -s tests -v
```

## Output
Structured JSON: skill/domain/entity, records_in, the validate result with
per-record reasons, duplicate `job_id` keys where relevant, and the
guardrails. Exit code 2 with a clear error on invalid JSON/shape.

## Domain checks
- `status_vocabulary` — status must be scheduled/en-route/on-site/completed/cancelled/on-hold
- `priority_vocabulary` — priority must be low/normal/high/emergency
- `scheduled_format` — scheduled_at must be an ISO date/datetime so the day board sorts
- `parts_gate` — en-route/on-site job whose parts are not ready is a wasted visit in motion
- `sla_clock` — negative SLA hours left means the promise is already broken
- `travel_band` — travel beyond breach minutes means routing, not the technician, is the problem
- `first_time_fix_band` — first-time-fix below breach means diagnostics or parts kitting is failing
- `signoff_gate` — completed job without customer signoff cannot be invoiced cleanly
- `hazard_permit` — hazardous work without a recorded permit is blocked

## Example
`examples/input.json` holds three realistic work order records (clean,
watch and blocked) plus a compare set; `examples/edge.json` holds missing
fields, wrong types, an unknown vocabulary value, a non-object row and a
duplicate key. Run both before trusting the skill on real data.

## Limitations
- Rules encode common field service practice, not your firm's policy:
  tune `config.json` thresholds and re-run tests before production use.
- Risk-phrase detection is literal text matching, not judgement.
- It never sends, publishes, charges or messages; approval stays human.

## Layout
`SKILL.md` (agent instructions), `scripts/tool.py` (CLI),
`scripts/domain.py` (field service rule pack), `scripts/engine.py`
(validate logic), `references/` (method + field guide), `examples/`
(normal + edge), `tests/` (normal/edge/invalid), `config.json` (thresholds).

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
