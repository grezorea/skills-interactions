# Field sensitivity classes

- **human-only** — password, OTP/one-time code, card number, CVV, bank
  account, government ID, date of birth, captcha. The human types these
  themselves; they are never stored in a plan or values file.
- **approval** — email, phone, postal address, company details, consent
  checkboxes, plan/pricing choices. Values are shown in the plan and
  approved explicitly before use.
- **normal** — name, website, free-text answers, dropdown choices.
  Still reviewed for typos before submit.

Stop points (always human): login, captcha/bot check, payment,
identity verification, final submit button.
