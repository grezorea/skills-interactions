# Field Service Team Extractor

Extract structured fields from free-text notes for a field service team (job visit records: job_ref, site, scheduled_at, engineer), tracking first_fix_rate, travel_minutes, jobs_day and watching parts missing / access not confirmed. Use when a field service team team needs this extractor done from exported records. Offline, approval-gated, never invents missing data.

Run: `python3 scripts/tool.py examples/input.json` · Tests: `python3 -m unittest discover -s tests`

Provenance: original Grezorea, clean-room. Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
