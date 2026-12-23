# Grezorea Skills — Interactions (Agent Interactions)

Advanced AI agent skills by **Grezorea** — not text-only prompts. Every
skill ships with working code (Python, standard library first), references,
examples and tests, so an AI agent can actually do the work, not just talk
about it. Built with a human touch: clear workflows, honest guardrails, and
output a person can review and trust.

## What this category is for

Agent-interaction skills: how an AI agent interacts with the world and with people — browser and screen interaction, forms, file handling, human handoff, approval gates, multi-agent coordination, voice/chat etiquette and recovery when something goes wrong. These are the skills that make other skills safe and usable end to end.

**Who it is for:** Agent builders who need reliable interaction patterns: confirm before committing, show evidence, hand off cleanly, and never act silently on irreversible steps.

Interaction skills carry the strictest guardrails in the family: explicit confirmation before sending/publishing/spending/deleting, visible evidence of what was done, and a clean stop-and-ask path whenever the agent is unsure.

## Skills index

| Skill | What it is for | Code | Provenance | Licence |
|---|---|---|---|---|
| [browser-form-filler-plan](skills/browser-form-filler-plan/) | Safe fill plan for web forms; sensitive fields human-only, approval before submit | `scripts/form_plan.py` | Grezorea (clean-room redesign) | Grezorea non-commercial |
| [screenshot-redactor](skills/screenshot-redactor/) | Redact sensitive screenshot regions and scan text for PII before sharing | `scripts/redact.py` | Grezorea (clean-room redesign) | Grezorea non-commercial |

More skills are added continuously, quality gate first
(see [CONTRIBUTING.md](CONTRIBUTING.md)).

## How to use in an AI agent

1. Copy a skill folder into your agent's skills directory (Claude Skills
   compatible layout: `SKILL.md` + `scripts/` + `references/`). The same
   layout works with other agents that read a `SKILL.md` instruction file.
2. The agent reads the `SKILL.md` frontmatter to decide when the skill
   applies, then follows the workflow and runs the bundled scripts.
3. Or run any script directly:
   `python3 skills/<name>/scripts/<tool>.py --help`
4. Before first use, read the skill's guardrails and licence/provenance
   line. Skills that touch other people stop for your approval first —
   that pause is part of the skill, not a bug.

## Licence

Grezorea-authored skills: **non-commercial use and distribution only** —
use them in AI agents and distribute them free with attribution to
Grezorea; do **not sell** them in any form. Imported/community skills keep
their **original licence and attribution**, which always govern that skill.
See [LICENSE.md](LICENSE.md) — read it before redistributing anything.

## The Grezorea skills family

| Repository | Category |
|---|---|
| [grezorea/skills](https://github.com/grezorea/skills) | Official — Grezorea-authored business-role skills |
| [grezorea/skills-community](https://github.com/grezorea/skills-community) | Community — contributed/curated, original licence + attribution kept |
| [grezorea/skills-developers](https://github.com/grezorea/skills-developers) | Developers — coding, testing, DevOps, API workflows |
| [grezorea/skills-apps](https://github.com/grezorea/skills-apps) | Apps — platform-use skills, one app + one job |
| [grezorea/skills-interactions](https://github.com/grezorea/skills-interactions) | Interactions — browser/screen, handoff, approval, multi-agent |

## About Grezorea

Grezorea implements AI across an organisation's systems and workflows so
work moves at the speed of thought — efficiently and at low cost.
https://grezorea.com · hello@grezorea.com

Skill by Grezorea — https://grezorea.com


## Bulk wave 1 — 2026-12-22 (50 new verified skills)

Domain-specific skills (25 business domains x 10 task algorithms across the family), each with working script, example, references and offline tests; quality gate verified. Full list: `call-centre-audit`, `call-centre-calculator`, `call-centre-classifier`, `call-centre-comparator`, `call-centre-extractor`, `call-centre-planner`, `call-centre-scorer`, `call-centre-sequencer`, `call-centre-summariser`, `call-centre-validator`, `events-venue-audit`, `events-venue-calculator`, `events-venue-classifier`, `events-venue-comparator`, `events-venue-extractor`, `events-venue-planner`, `events-venue-scorer`, `events-venue-sequencer`, `events-venue-summariser`, `events-venue-validator`, `field-service-audit`, `field-service-calculator`, `field-service-classifier`, `field-service-comparator`, `field-service-extractor`, `field-service-planner`, `field-service-scorer`, `field-service-sequencer`, `field-service-summariser`, `field-service-validator`, `nonprofit-audit`, `nonprofit-calculator`, `nonprofit-classifier`, `nonprofit-comparator`, `nonprofit-extractor`, `nonprofit-planner`, `nonprofit-scorer`, `nonprofit-sequencer`, `nonprofit-summariser`, `nonprofit-validator`, `support-desk-audit`, `support-desk-calculator`, `support-desk-classifier`, `support-desk-comparator`, `support-desk-extractor`, `support-desk-planner`, `support-desk-scorer`, `support-desk-sequencer`, `support-desk-summariser`, `support-desk-validator`

## Bulk wave 1 deepening — 2026-12-23 (50 skills, depth-gate verified)

Depth audit 2026-12-22: bulk wave 1 shipped shallow (6 files, ~177 lines) and did not count as verified. All 50 bulk skills in this repo were deepened and depth-gate verified 2026-12-23 evening (681-722 lines each, 350 tests passing). Bulk shallow backlog across all five repos is now zero. Each skill now: 11 files, domain rule pack + algorithm engine + CLI modules, references/method.md 40+ lines, normal + edge examples, tests covering normal/edge/invalid. Full list: `call-centre-audit`, `call-centre-calculator`, `call-centre-classifier`, `call-centre-comparator`, `call-centre-extractor`, `call-centre-planner`, `call-centre-scorer`, `call-centre-sequencer`, `call-centre-summariser`, `call-centre-validator`, `events-venue-audit`, `events-venue-calculator`, `events-venue-classifier`, `events-venue-comparator`, `events-venue-extractor`, `events-venue-planner`, `events-venue-scorer`, `events-venue-sequencer`, `events-venue-summariser`, `events-venue-validator`, `field-service-audit`, `field-service-calculator`, `field-service-classifier`, `field-service-comparator`, `field-service-extractor`, `field-service-planner`, `field-service-scorer`, `field-service-sequencer`, `field-service-summariser`, `field-service-validator`, `nonprofit-audit`, `nonprofit-calculator`, `nonprofit-classifier`, `nonprofit-comparator`, `nonprofit-extractor`, `nonprofit-planner`, `nonprofit-scorer`, `nonprofit-sequencer`, `nonprofit-summariser`, `nonprofit-validator`, `support-desk-audit`, `support-desk-calculator`, `support-desk-classifier`, `support-desk-comparator`, `support-desk-extractor`, `support-desk-planner`, `support-desk-scorer`, `support-desk-sequencer`, `support-desk-summariser`, `support-desk-validator`
