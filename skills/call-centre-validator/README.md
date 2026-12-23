# Call Centre Validator

Validate records and list every defect for a call centre, from exported agent shift
records. Occupancy near 100% burns agents out and adherence gaps open queues: a shift can hit its handle-time target while quality and breaks quietly fail. Output: type, format, vocabulary and cross-field defects, no fixes invented, with reasons a human can audit.

## Purpose
Turn a raw agent shift export into a decision-ready validate without
inventing data: completeness, call centre domain rules and risk phrases
(abandoned spike; recording missing) are checked explicitly, and anything missing is
reported as missing.

## Inputs
JSON file: a list of records, or `{"records": [...],
"compare_records": [...]}` (compare set used by the comparator).
Required per record: `agent_id`, `queue`, `shift_date`, `status`.
Metrics read when present: `occupancy`, `adherence`, `avg_handle_seconds`.
Optional: `notes` (free text), `owner`. See `references/field-guide.md`.

## Run
```bash
python3 scripts/tool.py examples/input.json
python3 scripts/tool.py examples/edge.json --out result.json
python3 -m unittest discover -s tests -v
```

## Output
Structured JSON: skill/domain/entity, records_in, the validate result with
per-record reasons, duplicate `agent_id` keys where relevant, and the
guardrails. Exit code 2 with a clear error on invalid JSON/shape.

## Domain checks
- `queue_vocabulary` — queue must be a known call queue, not free text
- `status_vocabulary` — status must be scheduled/on-shift/on-break/absent/completed
- `shift_date_format` — shift_date must be YYYY-MM-DD so rotas sort
- `occupancy_band` — occupancy above breach leaves no recovery time between calls
- `adherence_band` — schedule adherence below breach means planned staffing did not happen
- `handle_time_band` — average handle time beyond breach needs call listening, not pressure
- `qa_floor` — QA score below floor on a completed shift needs coaching before solo work
- `break_overdue` — break overdue beyond watch minutes is a welfare and compliance flag
- `absent_with_calls` — absent status with calls handled recorded is a rota inconsistency

## Example
`examples/input.json` holds three realistic agent shift records (clean,
watch and blocked) plus a compare set; `examples/edge.json` holds missing
fields, wrong types, an unknown vocabulary value, a non-object row and a
duplicate key. Run both before trusting the skill on real data.

## Limitations
- Rules encode common call centre practice, not your firm's policy:
  tune `config.json` thresholds and re-run tests before production use.
- Risk-phrase detection is literal text matching, not judgement.
- It never sends, publishes, charges or messages; approval stays human.

## Layout
`SKILL.md` (agent instructions), `scripts/tool.py` (CLI),
`scripts/domain.py` (call centre rule pack), `scripts/engine.py`
(validate logic), `references/` (method + field guide), `examples/`
(normal + edge), `tests/` (normal/edge/invalid), `config.json` (thresholds).

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
