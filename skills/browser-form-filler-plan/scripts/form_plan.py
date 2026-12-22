#!/usr/bin/env python3
"""Browser form fill PLAN. Stdlib only, offline. Plan-only.

Never opens a browser, fills or submits. Password/payment/OTP/ID fields
are human-only; supplied values for them are refused and redacted.
"""
from __future__ import annotations
import argparse, json, re, sys
from html.parser import HTMLParser
from pathlib import Path

HUMAN_ONLY = ("password", "passwd", "otp", "one-time", "card", "cvv", "cvc",
              "bank", "iban", "ssn", "national-id", "passport", "captcha",
              "date-of-birth", "dob", "pin")
APPROVAL = ("email", "phone", "tel", "address", "company", "consent",
            "agree", "plan", "price", "salary", "budget")


def classify(field: dict) -> str:
    hay = " ".join(str(field.get(k, "")) for k in
                   ("name", "type", "label", "autocomplete", "id")).lower()
    if field.get("type") == "password" or any(t in hay for t in HUMAN_ONLY):
        return "human-only"
    if any(t in hay for t in APPROVAL):
        return "approval"
    return "normal"


class FormParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.fields, self.labels, self.forms = [], {}, []
        self._label_for, self._label_text = None, []
        self._textarea = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "form":
            self.forms.append({"action": a.get("action", ""), "method": a.get("method", "get")})
        elif tag == "label":
            self._label_for, self._label_text = a.get("for"), []
        elif tag in ("input", "select", "textarea"):
            if a.get("type") in ("submit", "button", "hidden", "image", "reset"):
                return
            field = {"name": a.get("name", ""), "id": a.get("id", ""),
                     "type": a.get("type", "text" if tag == "input" else tag),
                     "required": "required" in a,
                     "autocomplete": a.get("autocomplete", ""),
                     "placeholder": a.get("placeholder", ""), "label": ""}
            self.fields.append(field)
            if tag == "textarea":
                self._textarea = field

    def handle_data(self, data):
        if self._label_for is not None or self._label_text is not None:
            self._label_text.append(data)

    def handle_endtag(self, tag):
        if tag == "label":
            text = " ".join("".join(self._label_text).split())
            if self._label_for:
                self.labels[self._label_for] = text
            elif self.fields and not self.fields[-1]["label"]:
                self.fields[-1]["label"] = text
            self._label_for, self._label_text = None, []
        if tag == "textarea":
            self._textarea = None


def parse_html(html: str) -> tuple[list[dict], list[dict]]:
    parser = FormParser(); parser.feed(html)
    for f in parser.fields:
        if not f["label"]:
            f["label"] = parser.labels.get(f["id"], "") or f["placeholder"] or f["name"]
    return parser.fields, parser.forms


def build_plan(fields: list[dict], values: dict | None = None) -> dict:
    values = values or {}
    planned, missing_required, refused = [], [], []
    used = set()
    for f in fields:
        sensitivity = classify(f)
        key = f.get("name") or f.get("id")
        value = values.get(key)
        if value is not None:
            used.add(key)
        if sensitivity == "human-only" and value is not None:
            refused.append(key)
            value = None
        if f.get("required") and value is None and sensitivity != "human-only":
            missing_required.append(key)
        planned.append({**f, "sensitivity": sensitivity,
                        "planned_value": value,
                        "action": ("HUMAN types this themselves; never stored"
                                   if sensitivity == "human-only"
                                   else "fill after approval" if value is not None
                                   else "ask user for value")})
    return {"status": "PLAN ONLY - nothing filled or submitted",
            "fields": planned, "missing_required": missing_required,
            "refused_sensitive_values": refused,
            "unused_values": sorted(set(values) - used),
            "stop_points": ["login", "captcha / bot check", "payment",
                            "identity verification", "final submit (explicit approval)"]}


def to_markdown(plan: dict, forms: list[dict] | None = None) -> str:
    lines = ["# Form fill plan", "", f"**Status:** {plan['status']}", ""]
    for form in forms or []:
        lines.append(f"Form: `{form['method'].upper()} {form['action'] or '(same page)'}`")
    if forms: lines.append("")
    lines += ["| Field | Label | Type | Required | Sensitivity | Planned value | Action |",
              "|---|---|---|---|---|---|---|"]
    for f in plan["fields"]:
        value = f["planned_value"] if f["planned_value"] is not None else "-"
        lines.append(f"| {f.get('name') or f.get('id')} | {f.get('label','')} | {f.get('type','')} "
                     f"| {'yes' if f.get('required') else 'no'} | {f['sensitivity']} | {value} | {f['action']} |")
    lines.append("")
    if plan["missing_required"]:
        lines.append(f"Missing required values (ask the user, never invent): {', '.join(plan['missing_required'])}")
    if plan["refused_sensitive_values"]:
        lines.append(f"Refused sensitive values (redacted, human-only): {', '.join(plan['refused_sensitive_values'])}")
    if plan["unused_values"]:
        lines.append(f"Provided values with no matching field: {', '.join(plan['unused_values'])}")
    lines += ["", "## Stop points - human only", ""]
    lines += [f"- {s}" for s in plan["stop_points"]]
    lines += ["", "Approval gate: the human reviews every value, then fills and submits",
              "themselves (or explicitly approves submit as a separate step)."]
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Build a plan-only form fill plan (offline).")
    ap.add_argument("--html", help="Saved HTML file containing the form")
    ap.add_argument("--fields", help="JSON list of fields [{name,type,label,required}]")
    ap.add_argument("--values", help="JSON object of user-provided values (no secrets)")
    ap.add_argument("--out-md"); ap.add_argument("--out-json")
    args = ap.parse_args(argv)
    if bool(args.html) == bool(args.fields):
        ap.error("give exactly one of --html or --fields")
    forms = []
    if args.html:
        fields, forms = parse_html(Path(args.html).read_text(errors="replace"))
    else:
        fields = json.loads(Path(args.fields).read_text())
    values = json.loads(Path(args.values).read_text()) if args.values else {}
    plan = build_plan(fields, values)
    md = to_markdown(plan, forms)
    if args.out_md: Path(args.out_md).write_text(md + "\n")
    if args.out_json: Path(args.out_json).write_text(json.dumps(plan, indent=2) + "\n")
    if not args.out_md and not args.out_json: print(md)
    else: print(f"{len(plan['fields'])} fields planned, "
                f"{len(plan['missing_required'])} missing required, nothing submitted")
    return 0


if __name__ == "__main__":
    sys.exit(main())
