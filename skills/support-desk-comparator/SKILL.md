---
name: support-desk-comparator
description: Support Desk Comparator — compare two record sets and explain differences for a support desk (support ticket records: ticket_id, priority, status, created_at), tracking first_response_hours, resolution_hours, csat and watching sla breach / customer waiting. Use when a support desk team needs this compare done from exported records with explained, approval-gated output. Offline, stdlib only, never invents missing data.
---

# Support Desk Comparator

A ticket queue is a promise list: first response slower than the priority SLA, urgent tickets with no assignee, and reopened tickets each say the promise was kept on paper only. This skill compare two record sets and explain differences: key-based added/removed/changed with field-level diffs.

## When to use
- You have an export of support ticket records (JSON list, or
  `{"records": [...], "compare_records": [...]}`) and need a compare a human
  can review line by line before acting.
- Do not use it to send, publish, charge or message anyone: output is a
  review artefact, and every external step needs explicit human approval.

## Workflow
1. Confirm the export source and lawful basis. Required fields:
   ticket_id, priority, status, created_at. Metrics read when present:
   first_response_hours, resolution_hours, csat.
2. Run `python3 scripts/tool.py examples/input.json` to see the shape, then
   run it on the real export (same JSON shape). Edge behaviour:
   `examples/edge.json`.
3. Review with a human: severities/scores/buckets are explained from the
   support desk rules in `scripts/domain.py`; missing stays blank.
4. Approve next actions explicitly. Feed outcomes (corrections, replies,
   opt-outs) back before the next run so thresholds stay honest.

## Domain rules (support desk)
- `priority_vocabulary`: priority must be low/normal/high/urgent.
- `status_vocabulary`: status must be new/open/pending/resolved/closed.
- `created_format`: created_at must be an ISO date/datetime so the queue sorts by age.
- `first_response_sla`: first response hours beyond the priority SLA is a broken promise.
- `unassigned_urgent`: urgent/high ticket with no assignee has no owner to escalate.
- `reopen_band`: reopened count beyond breach means fixes are not holding.
- `waiting_band`: days waiting on customer beyond breach needs a nudge or closure decision.
- `csat_floor`: CSAT below floor on a resolved ticket needs a follow-up, not a close.
- `resolved_without_response`: resolved with no first response recorded is a data inconsistency.
- Thresholds live in `config.json` / `scripts/domain.py` (`THRESHOLDS`);
  tune them per business, then re-run the tests.
- Method detail: [references/method.md](references/method.md);
  field definitions: [references/field-guide.md](references/field-guide.md).

## Failure modes
- Non-object rows, wrong types and blank fields are reported per record,
  never crashed on and never silently repaired.
- Invalid JSON or a wrong top-level shape exits with code 2 and an error.
- Duplicate `ticket_id` values are surfaced, because they double-count.
- Rates given as percents (>1) are normalised where the domain pack says so;
  ambiguous values stay visible in the output for a human to judge.

## Guardrails
- No invented facts, prices, clients or metrics. No secrets/payment data.
- Personal data stays local; external actions need human approval.
- Quality gate: 8+ files, 300+ lines, domain pack + engine modules,
  normal/edge examples, normal/edge/invalid tests — see README.

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
