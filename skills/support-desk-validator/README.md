# Support Desk Validator

Validate records and list every defect for a support desk, from exported support ticket
records. A ticket queue is a promise list: first response slower than the priority SLA, urgent tickets with no assignee, and reopened tickets each say the promise was kept on paper only. Output: type, format, vocabulary and cross-field defects, no fixes invented, with reasons a human can audit.

## Purpose
Turn a raw support ticket export into a decision-ready validate without
inventing data: completeness, support desk domain rules and risk phrases
(sla breach; customer waiting) are checked explicitly, and anything missing is
reported as missing.

## Inputs
JSON file: a list of records, or `{"records": [...],
"compare_records": [...]}` (compare set used by the comparator).
Required per record: `ticket_id`, `priority`, `status`, `created_at`.
Metrics read when present: `first_response_hours`, `resolution_hours`, `csat`.
Optional: `notes` (free text), `owner`. See `references/field-guide.md`.

## Run
```bash
python3 scripts/tool.py examples/input.json
python3 scripts/tool.py examples/edge.json --out result.json
python3 -m unittest discover -s tests -v
```

## Output
Structured JSON: skill/domain/entity, records_in, the validate result with
per-record reasons, duplicate `ticket_id` keys where relevant, and the
guardrails. Exit code 2 with a clear error on invalid JSON/shape.

## Domain checks
- `priority_vocabulary` — priority must be low/normal/high/urgent
- `status_vocabulary` — status must be new/open/pending/resolved/closed
- `created_format` — created_at must be an ISO date/datetime so the queue sorts by age
- `first_response_sla` — first response hours beyond the priority SLA is a broken promise
- `unassigned_urgent` — urgent/high ticket with no assignee has no owner to escalate
- `reopen_band` — reopened count beyond breach means fixes are not holding
- `waiting_band` — days waiting on customer beyond breach needs a nudge or closure decision
- `csat_floor` — CSAT below floor on a resolved ticket needs a follow-up, not a close
- `resolved_without_response` — resolved with no first response recorded is a data inconsistency

## Example
`examples/input.json` holds three realistic support ticket records (clean,
watch and blocked) plus a compare set; `examples/edge.json` holds missing
fields, wrong types, an unknown vocabulary value, a non-object row and a
duplicate key. Run both before trusting the skill on real data.

## Limitations
- Rules encode common support desk practice, not your firm's policy:
  tune `config.json` thresholds and re-run tests before production use.
- Risk-phrase detection is literal text matching, not judgement.
- It never sends, publishes, charges or messages; approval stays human.

## Layout
`SKILL.md` (agent instructions), `scripts/tool.py` (CLI),
`scripts/domain.py` (support desk rule pack), `scripts/engine.py`
(validate logic), `references/` (method + field guide), `examples/`
(normal + edge), `tests/` (normal/edge/invalid), `config.json` (thresholds).

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
