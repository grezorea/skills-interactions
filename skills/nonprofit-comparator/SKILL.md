---
name: nonprofit-comparator
description: Nonprofit Comparator — compare two record sets and explain differences for a nonprofit (donation record records: donation_id, donor_ref, amount, received_at), tracking retention_rate, admin_cost_rate, days_to_acknowledge and watching restricted fund misuse / consent missing. Use when a nonprofit team needs this compare done from exported records with explained, approval-gated output. Offline, stdlib only, never invents missing data.
---

# Nonprofit Comparator

Donor trust is the asset: a restricted gift without a recorded purpose, a thank-you sent a week late, or contact without consent each spend trust that fundraising cannot buy back. This skill compare two record sets and explain differences: key-based added/removed/changed with field-level diffs.

## When to use
- You have an export of donation record records (JSON list, or
  `{"records": [...], "compare_records": [...]}`) and need a compare a human
  can review line by line before acting.
- Do not use it to send, publish, charge or message anyone: output is a
  review artefact, and every external step needs explicit human approval.

## Workflow
1. Confirm the export source and lawful basis. Required fields:
   donation_id, donor_ref, amount, received_at. Metrics read when present:
   retention_rate, admin_cost_rate, days_to_acknowledge.
2. Run `python3 scripts/tool.py examples/input.json` to see the shape, then
   run it on the real export (same JSON shape). Edge behaviour:
   `examples/edge.json`.
3. Review with a human: severities/scores/buckets are explained from the
   nonprofit rules in `scripts/domain.py`; missing stays blank.
4. Approve next actions explicitly. Feed outcomes (corrections, replies,
   opt-outs) back before the next run so thresholds stay honest.

## Domain rules (nonprofit)
- `fund_type_vocabulary`: fund_type must be unrestricted/restricted/endowment/in-kind.
- `received_format`: received_at must be YYYY-MM-DD so periods reconcile.
- `amount_sanity`: a recorded donation must have a positive amount.
- `restricted_purpose`: restricted gift without a recorded purpose cannot be spent compliantly.
- `acknowledgement_speed`: days to acknowledge beyond breach means the thank-you failed.
- `consent_gate`: donor contact planned without consent recorded is blocked.
- `recurring_failed`: failed recurring gift needs a save attempt before it lapses silently.
- `admin_cost_band`: admin cost rate above breach needs board-level explanation.
- `retention_band`: donor retention below watch means stewardship, not acquisition, is the leak.
- Thresholds live in `config.json` / `scripts/domain.py` (`THRESHOLDS`);
  tune them per business, then re-run the tests.
- Method detail: [references/method.md](references/method.md);
  field definitions: [references/field-guide.md](references/field-guide.md).

## Failure modes
- Non-object rows, wrong types and blank fields are reported per record,
  never crashed on and never silently repaired.
- Invalid JSON or a wrong top-level shape exits with code 2 and an error.
- Duplicate `donation_id` values are surfaced, because they double-count.
- Rates given as percents (>1) are normalised where the domain pack says so;
  ambiguous values stay visible in the output for a human to judge.

## Guardrails
- No invented facts, prices, clients or metrics. No secrets/payment data.
- Personal data stays local; external actions need human approval.
- Quality gate: 8+ files, 300+ lines, domain pack + engine modules,
  normal/edge examples, normal/edge/invalid tests — see README.

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
