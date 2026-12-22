---
name: screenshot-redactor
description: Redact sensitive regions of a screenshot before sharing — black out user-specified rectangles in a PPM image (stdlib-only, verifiable pixel change), validate redaction regions against any image's dimensions as a plan/checklist, and scan accompanying OCR/text for emails, phone numbers and card-like numbers (reported redacted) to guide where to redact. Use when the user wants to share a screenshot safely for support, docs or a bug report. It never uploads anything, regions are chosen by the human, and the redacted copy must be visually verified before sharing.
license: Non-commercial use and distribution with attribution to Grezorea; selling is not permitted. See LICENSE.md.
---

# Screenshot Redactor

Share the screenshot that proves the bug — not the customer's email,
your balance, or a token in the corner.

## When to use

- Bug reports, support tickets, documentation, social posts with screenshots.
- Before sending any screen capture outside the team.
- Checking a screenshot's accompanying text/OCR for personal data.

## Workflow

1. **Look at the whole screenshot first** (the human, or describe it):
   names, emails, avatars, notifications, browser tabs, bookmarks bar,
   taskbar, file paths, balances, keys. The most-missed leaks are at
   the edges.
2. **Scan any text you have** (OCR output or copied text) for personal
   data patterns; findings are reported redacted:
   ```bash
   python3 scripts/redact.py --scan-text ocr.txt
   ```
3. **Define regions** in a JSON list — `[{"x":10,"y":20,"w":200,"h":30,"label":"email"}]`
   in pixels from the top-left. The human chooses regions; the tool
   never guesses what is sensitive in an image.
4. **Redact.** For PPM images the tool blacks out the regions itself:
   ```bash
   python3 scripts/redact.py --input shot.ppm --regions regions.json --out shot-redacted.ppm
   ```
   (Convert PNG/JPG to PPM with any image tool first, or use plan mode:
   `--plan --width 1920 --height 1080 --regions regions.json` validates
   regions and prints the checklist for redacting in an editor.)
   Solid black fill only — blur/pixelation can sometimes be reversed.
5. **Verify visually before sharing.** Open the redacted copy at 100%,
   confirm every region is fully covered (including partial characters
   at edges), and strip file metadata (EXIF/location) with your image
   tool. Share the redacted copy, keep the original private.

## Human touch

- Redact generously: cover the whole field, not just the characters.
- Consider whether the screenshot is needed at all — a cropped region
  or a written description often proves the point with zero risk.
- If a secret was already shared unredacted, redaction is not enough:
  rotate the secret and tell the owner.

## Guardrails

- Offline and local: nothing is uploaded; originals are never modified
  (output is a new file).
- The tool does not detect sensitive content in images — region choice
  and final visual verification are human responsibilities. Do not
  claim a screenshot is "safe" without that check.
- Text scan is pattern-based (emails, phones, Luhn-valid card-like
  numbers) and reports matches redacted; absence of findings is not
  proof of absence of personal data.
