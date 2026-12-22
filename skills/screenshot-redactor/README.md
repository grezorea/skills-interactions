# screenshot-redactor

Black out human-chosen rectangles in a PPM screenshot, validate
redaction regions for any image size (plan mode), and scan OCR/text for
emails/phones/card-like numbers (reported redacted). Solid fill only,
originals untouched, nothing uploaded. Python 3 standard library only.

```bash
python3 scripts/redact.py --scan-text ocr.txt
python3 scripts/redact.py --input shot.ppm --regions examples/regions.json --out shot-redacted.ppm
python3 scripts/redact.py --plan --width 1920 --height 1080 --regions examples/regions.json
python3 -m unittest discover -s tests -v
```

## License

Non-commercial use and distribution only — do not sell this skill.
Attribution required: **Grezorea**. See LICENSE.md.

## Source and clean-room redesign

Redesigned, inspired by public screenshot / image-redaction skill types; original implementation.
Clean-room: only the public behaviour/interface/purpose of that skill
category was studied. All code, wording and examples here are original
Grezorea work — no third-party code, text or assets were copied, and no
restricted-license material was used.

## Version

- v1.0.0 (2026-12-22): first verified release in batch 2026-12-22.
  Working stdlib CLI, tests, examples and references included.
