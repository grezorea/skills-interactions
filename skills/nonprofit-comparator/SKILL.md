---
name: nonprofit-comparator
description: Compare two record sets and explain differences for a nonprofit organisation (donor programme records: programme, donors, raised, spent), tracking donor_retention, cost_per_donor, grant_deadlines and watching grant report due / donor lapse. Use when a nonprofit organisation team needs this comparator done from exported records. Offline, approval-gated, never invents missing data.
---

# Nonprofit Organisation Comparator

## Workflow
1. Confirm the export source and lawful basis; required fields: programme, donors, raised, spent.
2. Run `python3 scripts/tool.py examples/input.json` on the real export (same JSON shape).
3. Review output with a human: every finding/score/plan step is explained; missing stays blank.
4. Approve next actions explicitly — this skill never sends, publishes or spends by itself.
5. Feed outcomes back (replies, corrections, opt-outs) before the next run.

## Domain rules
- Entity: donor programme. Metrics: donor_retention, cost_per_donor, grant_deadlines.
- Risks watched: grant report due; donor lapse.
- Detail: [references/method.md](references/method.md).

## Guardrails
- No invented facts, prices, clients or metrics. No secrets/payment data.
- Personal data stays local; external actions need human approval.

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
