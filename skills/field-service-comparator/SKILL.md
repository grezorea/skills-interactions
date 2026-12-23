---
name: field-service-comparator
description: Field Service Comparator — compare two record sets and explain differences for a field service (work order records: job_id, site, scheduled_at, technician), tracking travel_minutes, first_time_fix_rate, sla_hours_left and watching parts missing / repeat visit. Use when a field service team needs this compare done from exported records with explained, approval-gated output. Offline, stdlib only, never invents missing data.
---

# Field Service Comparator

Field work fails on logistics: a technician dispatched without parts, an SLA clock already negative, or a completion with no customer signoff each turns one visit into two. This skill compare two record sets and explain differences: key-based added/removed/changed with field-level diffs.

## When to use
- You have an export of work order records (JSON list, or
  `{"records": [...], "compare_records": [...]}`) and need a compare a human
  can review line by line before acting.
- Do not use it to send, publish, charge or message anyone: output is a
  review artefact, and every external step needs explicit human approval.

## Workflow
1. Confirm the export source and lawful basis. Required fields:
   job_id, site, scheduled_at, technician. Metrics read when present:
   travel_minutes, first_time_fix_rate, sla_hours_left.
2. Run `python3 scripts/tool.py examples/input.json` to see the shape, then
   run it on the real export (same JSON shape). Edge behaviour:
   `examples/edge.json`.
3. Review with a human: severities/scores/buckets are explained from the
   field service rules in `scripts/domain.py`; missing stays blank.
4. Approve next actions explicitly. Feed outcomes (corrections, replies,
   opt-outs) back before the next run so thresholds stay honest.

## Domain rules (field service)
- `status_vocabulary`: status must be scheduled/en-route/on-site/completed/cancelled/on-hold.
- `priority_vocabulary`: priority must be low/normal/high/emergency.
- `scheduled_format`: scheduled_at must be an ISO date/datetime so the day board sorts.
- `parts_gate`: en-route/on-site job whose parts are not ready is a wasted visit in motion.
- `sla_clock`: negative SLA hours left means the promise is already broken.
- `travel_band`: travel beyond breach minutes means routing, not the technician, is the problem.
- `first_time_fix_band`: first-time-fix below breach means diagnostics or parts kitting is failing.
- `signoff_gate`: completed job without customer signoff cannot be invoiced cleanly.
- `hazard_permit`: hazardous work without a recorded permit is blocked.
- Thresholds live in `config.json` / `scripts/domain.py` (`THRESHOLDS`);
  tune them per business, then re-run the tests.
- Method detail: [references/method.md](references/method.md);
  field definitions: [references/field-guide.md](references/field-guide.md).

## Failure modes
- Non-object rows, wrong types and blank fields are reported per record,
  never crashed on and never silently repaired.
- Invalid JSON or a wrong top-level shape exits with code 2 and an error.
- Duplicate `job_id` values are surfaced, because they double-count.
- Rates given as percents (>1) are normalised where the domain pack says so;
  ambiguous values stay visible in the output for a human to judge.

## Guardrails
- No invented facts, prices, clients or metrics. No secrets/payment data.
- Personal data stays local; external actions need human approval.
- Quality gate: 8+ files, 300+ lines, domain pack + engine modules,
  normal/edge examples, normal/edge/invalid tests — see README.

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
