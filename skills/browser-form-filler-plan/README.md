# browser-form-filler-plan

Plan-only web-form preparation: field inventory, sensitivity
classification, value mapping and approval gates from a saved HTML form
or JSON field list. Never opens a browser, fills, submits, or handles
credentials. Python 3 standard library only.

```bash
python3 scripts/form_plan.py --html examples/sample-form.html --values examples/values.json --out-md plan.md
python3 -m unittest discover -s tests -v
```

## License

Non-commercial use and distribution only — do not sell this skill.
Attribution required: **Grezorea**. See LICENSE.md.

## Source and clean-room redesign

Redesigned, inspired by public browser-automation / form-filling skill types; original implementation.
Clean-room: only the public behaviour/interface/purpose of that skill
category was studied. All code, wording and examples here are original
Grezorea work — no third-party code, text or assets were copied, and no
restricted-license material was used.

## Version

- v1.0.0 (2026-12-22): first verified release in batch 2026-12-22.
  Working stdlib CLI, tests, examples and references included.
