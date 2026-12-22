---
name: browser-form-filler-plan
description: Turn a saved HTML form (or a JSON field list) into a safe fill plan — field inventory with labels, required flags, sensitivity classification (password/payment/OTP fields are human-only), a value-mapping table from user-provided values, and explicit approval gates before any submit. Use when the user wants help preparing to fill a web form, application or signup. Plan-only — it never opens a browser, never fills or submits anything, never handles credentials, and stops at login, captcha, payment and consent steps for a human.
license: Non-commercial use and distribution with attribution to Grezorea; selling is not permitted. See LICENSE.md.
---

# Browser Form Filler — Plan

Prepare everything so filling the form takes the human two careful
minutes, with no surprises and no data going anywhere unapproved.

## When to use

- A long application/signup/booking form the user must submit themselves.
- Checking what a form will ask before starting it (documents to gather).
- Mapping known details (name, company, website) onto form fields.

## Workflow

1. **Get the form safely.** A saved HTML file of the form page, or a JSON
   list of fields the user copied. Never ask for the user's password,
   OTP, card details or session cookies — if the form needs login, the
   human logs in themselves in their own browser.
2. **Build the plan** (Python 3, standard library only, offline):
   ```bash
   python3 scripts/form_plan.py --html form.html --values values.json --out-md plan.md --out-json plan.json
   python3 scripts/form_plan.py --fields fields.json --out-md plan.md
   ```
   Output: every field with label, type, required flag and sensitivity;
   which provided values map where; missing required values; and the
   stop points. Sensitive values in `values.json` are refused and
   redacted, never echoed.
3. **Review the plan with the user field by field.** Confirm spelling of
   names, dates, and anything irreversible (username choice, plan
   selection, consent checkboxes — read what consent actually says).
4. **Approval gate:** the human fills and submits in their own browser,
   or explicitly approves each value if an approved browser tool is
   used. Submitting is always a separate, explicit approval — never
   bundled into "fill it in".
5. **After submit,** the human saves the confirmation/reference number;
   record what was submitted, where, and when (without secrets).

## Human touch

- Forms are where typos become expensive: read back emails, phone
  numbers and dates digit by digit before submit.
- If a field asks for something the user does not have, stop and ask —
  never invent a date of birth, address, ID number or company detail.
- Consent and marketing checkboxes: default to the user's stated
  preference, explain each one, never pre-tick silently.

## Guardrails

- **Plan-only:** no browser is opened, nothing is filled or submitted by
  this skill. Login, captcha, payment and identity-verification steps
  are always human-only stop points.
- **Never handle credentials:** passwords, OTPs, card numbers, CVV and
  government IDs are classified human-only and redacted if supplied.
- Only use values the user provided for this form; do not pull personal
  data from other contexts without asking.
- Respect site terms: no automated submission, no bypassing bot checks,
  rate limits or access controls.
