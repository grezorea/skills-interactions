# Events And Venue Extractor

Extract structured fields from free-text notes for a events and venue (event booking records: event_ref, date, guests, deposit_paid), tracking occupancy, deposit_rate, upsell_value and watching deposit unpaid / capacity breach. Use when a events and venue team needs this extractor done from exported records. Offline, approval-gated, never invents missing data.

Run: `python3 scripts/tool.py examples/input.json` · Tests: `python3 -m unittest discover -s tests`

Provenance: original Grezorea, clean-room. Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
