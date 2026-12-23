---
name: events-venue-comparator
description: Events Venue Comparator — compare two record sets and explain differences for a events venue (event booking records: booking_ref, space, event_date, guests), tracking capacity_utilisation, deposit_paid_rate, days_to_event and watching double booking / deposit unpaid. Use when a events venue team needs this compare done from exported records with explained, approval-gated output. Offline, stdlib only, never invents missing data.
---

# Events Venue Comparator

A venue sells dates, not rooms: guests above licensed capacity, an unpaid deposit inside the due window and catering counts that disagree with guest counts each break the event before it starts. This skill compare two record sets and explain differences: key-based added/removed/changed with field-level diffs.

## When to use
- You have an export of event booking records (JSON list, or
  `{"records": [...], "compare_records": [...]}`) and need a compare a human
  can review line by line before acting.
- Do not use it to send, publish, charge or message anyone: output is a
  review artefact, and every external step needs explicit human approval.

## Workflow
1. Confirm the export source and lawful basis. Required fields:
   booking_ref, space, event_date, guests. Metrics read when present:
   capacity_utilisation, deposit_paid_rate, days_to_event.
2. Run `python3 scripts/tool.py examples/input.json` to see the shape, then
   run it on the real export (same JSON shape). Edge behaviour:
   `examples/edge.json`.
3. Review with a human: severities/scores/buckets are explained from the
   events venue rules in `scripts/domain.py`; missing stays blank.
4. Approve next actions explicitly. Feed outcomes (corrections, replies,
   opt-outs) back before the next run so thresholds stay honest.

## Domain rules (events venue)
- `space_vocabulary`: space must be a known bookable space.
- `status_vocabulary`: status must be enquiry/provisional/confirmed/completed/cancelled.
- `event_date_format`: event_date must be YYYY-MM-DD so the diary sorts.
- `capacity_ceiling`: guests above the space capacity is a licensing block, not a squeeze.
- `deposit_gate`: confirmed event inside deposit window with deposit below watch rate is unsecured.
- `catering_mismatch`: catering count far from guest count means someone pays for wrong covers.
- `setup_time`: setup hours below minimum on a confirmed event risks a late doors-open.
- `large_event_permit`: large events need permit/insurance recorded before confirmation.
- Thresholds live in `config.json` / `scripts/domain.py` (`THRESHOLDS`);
  tune them per business, then re-run the tests.
- Method detail: [references/method.md](references/method.md);
  field definitions: [references/field-guide.md](references/field-guide.md).

## Failure modes
- Non-object rows, wrong types and blank fields are reported per record,
  never crashed on and never silently repaired.
- Invalid JSON or a wrong top-level shape exits with code 2 and an error.
- Duplicate `booking_ref` values are surfaced, because they double-count.
- Rates given as percents (>1) are normalised where the domain pack says so;
  ambiguous values stay visible in the output for a human to judge.

## Guardrails
- No invented facts, prices, clients or metrics. No secrets/payment data.
- Personal data stays local; external actions need human approval.
- Quality gate: 8+ files, 300+ lines, domain pack + engine modules,
  normal/edge examples, normal/edge/invalid tests — see README.

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
