---
name: call-centre-comparator
description: Call Centre Comparator — compare two record sets and explain differences for a call centre (agent shift records: agent_id, queue, shift_date, status), tracking occupancy, adherence, avg_handle_seconds and watching abandoned spike / recording missing. Use when a call centre team needs this compare done from exported records with explained, approval-gated output. Offline, stdlib only, never invents missing data.
---

# Call Centre Comparator

Occupancy near 100% burns agents out and adherence gaps open queues: a shift can hit its handle-time target while quality and breaks quietly fail. This skill compare two record sets and explain differences: key-based added/removed/changed with field-level diffs.

## When to use
- You have an export of agent shift records (JSON list, or
  `{"records": [...], "compare_records": [...]}`) and need a compare a human
  can review line by line before acting.
- Do not use it to send, publish, charge or message anyone: output is a
  review artefact, and every external step needs explicit human approval.

## Workflow
1. Confirm the export source and lawful basis. Required fields:
   agent_id, queue, shift_date, status. Metrics read when present:
   occupancy, adherence, avg_handle_seconds.
2. Run `python3 scripts/tool.py examples/input.json` to see the shape, then
   run it on the real export (same JSON shape). Edge behaviour:
   `examples/edge.json`.
3. Review with a human: severities/scores/buckets are explained from the
   call centre rules in `scripts/domain.py`; missing stays blank.
4. Approve next actions explicitly. Feed outcomes (corrections, replies,
   opt-outs) back before the next run so thresholds stay honest.

## Domain rules (call centre)
- `queue_vocabulary`: queue must be a known call queue, not free text.
- `status_vocabulary`: status must be scheduled/on-shift/on-break/absent/completed.
- `shift_date_format`: shift_date must be YYYY-MM-DD so rotas sort.
- `occupancy_band`: occupancy above breach leaves no recovery time between calls.
- `adherence_band`: schedule adherence below breach means planned staffing did not happen.
- `handle_time_band`: average handle time beyond breach needs call listening, not pressure.
- `qa_floor`: QA score below floor on a completed shift needs coaching before solo work.
- `break_overdue`: break overdue beyond watch minutes is a welfare and compliance flag.
- `absent_with_calls`: absent status with calls handled recorded is a rota inconsistency.
- Thresholds live in `config.json` / `scripts/domain.py` (`THRESHOLDS`);
  tune them per business, then re-run the tests.
- Method detail: [references/method.md](references/method.md);
  field definitions: [references/field-guide.md](references/field-guide.md).

## Failure modes
- Non-object rows, wrong types and blank fields are reported per record,
  never crashed on and never silently repaired.
- Invalid JSON or a wrong top-level shape exits with code 2 and an error.
- Duplicate `agent_id` values are surfaced, because they double-count.
- Rates given as percents (>1) are normalised where the domain pack says so;
  ambiguous values stay visible in the output for a human to judge.

## Guardrails
- No invented facts, prices, clients or metrics. No secrets/payment data.
- Personal data stays local; external actions need human approval.
- Quality gate: 8+ files, 300+ lines, domain pack + engine modules,
  normal/edge examples, normal/edge/invalid tests — see README.

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
