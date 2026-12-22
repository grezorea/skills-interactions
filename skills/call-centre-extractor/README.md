# Call Centre Extractor

Extract structured fields from free-text notes for a call centre (call campaign records: campaign, calls, answered, callbacks_due), tracking contact_rate, conversion, callback_backlog and watching consent missing / callback overdue. Use when a call centre team needs this extractor done from exported records. Offline, approval-gated, never invents missing data.

Run: `python3 scripts/tool.py examples/input.json` · Tests: `python3 -m unittest discover -s tests`

Provenance: original Grezorea, clean-room. Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
