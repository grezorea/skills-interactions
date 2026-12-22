#!/usr/bin/env python3
"""Screenshot redactor. Stdlib only, offline.

Blacks out human-specified rectangles in a PPM (P6/P3) image, validates
regions for any image size (plan mode), and scans text for personal-data
patterns (reported redacted). Originals are never modified.
"""
from __future__ import annotations
import argparse, json, re, sys
from pathlib import Path

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE_RE = re.compile(r"(?<!\d)(?:\+\d{1,3}[\s-]?)?(?:\d[\s-]?){9,14}\d(?!\d)")
CARD_RE = re.compile(r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)")


def luhn_ok(digits: str) -> bool:
    total, alt = 0, False
    for ch in reversed(digits):
        d = int(ch)
        if alt:
            d = d * 2 - 9 if d * 2 > 9 else d * 2
        total += d; alt = not alt
    return total % 10 == 0


def scan_text(text: str) -> list[dict]:
    findings = []
    for m in EMAIL_RE.finditer(text):
        local, _, domain = m.group(0).partition("@")
        findings.append({"kind": "email", "redacted": f"{local[:1]}***@{domain}"})
    for m in CARD_RE.finditer(text):
        digits = re.sub(r"\D", "", m.group(0))
        if 13 <= len(digits) <= 19 and luhn_ok(digits):
            findings.append({"kind": "card-like-number",
                             "redacted": f"**** **** **** {digits[-4:]}"})
    covered = [m.span() for m in CARD_RE.finditer(text)]
    for m in PHONE_RE.finditer(text):
        if any(s <= m.start() < e for s, e in covered):
            continue
        digits = re.sub(r"\D", "", m.group(0))
        if 10 <= len(digits) <= 15:
            findings.append({"kind": "phone-like-number",
                             "redacted": f"*** *** {digits[-2:]}"})
    return findings


def read_ppm(data: bytes) -> tuple[int, int, bytearray]:
    tokens, i = [], 0
    while len(tokens) < 4:
        while i < len(data) and chr(data[i]) in " \t\r\n":
            i += 1
        if i < len(data) and data[i:i+1] == b"#":
            while i < len(data) and data[i:i+1] != b"\n":
                i += 1
            continue
        start = i
        while i < len(data) and chr(data[i]) not in " \t\r\n":
            i += 1
        tokens.append(data[start:i].decode())
    magic, width, height, maxval = tokens[0], int(tokens[1]), int(tokens[2]), int(tokens[3])
    if magic not in ("P6", "P3") or maxval != 255:
        raise ValueError(f"unsupported PPM: magic={magic} maxval={maxval} (need P6/P3, maxval 255)")
    if magic == "P6":
        i += 1  # single whitespace after maxval
        pixels = bytearray(data[i:i + width * height * 3])
    else:
        values = data[i:].split()
        pixels = bytearray(int(v) for v in values[:width * height * 3])
    if len(pixels) != width * height * 3:
        raise ValueError("PPM pixel data is truncated")
    return width, height, pixels


def write_ppm(width: int, height: int, pixels: bytearray) -> bytes:
    return f"P6\n{width} {height}\n255\n".encode() + bytes(pixels)


def validate_regions(regions: list[dict], width: int, height: int) -> list[str]:
    problems = []
    for idx, r in enumerate(regions):
        try:
            x, y, w, h = int(r["x"]), int(r["y"]), int(r["w"]), int(r["h"])
        except (KeyError, TypeError, ValueError):
            problems.append(f"region {idx}: needs integer x, y, w, h")
            continue
        if w <= 0 or h <= 0:
            problems.append(f"region {idx} ({r.get('label','')}): w/h must be positive")
        if x < 0 or y < 0 or x + w > width or y + h > height:
            problems.append(f"region {idx} ({r.get('label','')}): "
                            f"({x},{y},{w}x{h}) is outside {width}x{height}")
    return problems


def redact_pixels(width: int, height: int, pixels: bytearray,
                  regions: list[dict], fill=(0, 0, 0)) -> bytearray:
    problems = validate_regions(regions, width, height)
    if problems:
        raise ValueError("; ".join(problems))
    out = bytearray(pixels)
    for r in regions:
        for yy in range(r["y"], r["y"] + r["h"]):
            base = (yy * width + r["x"]) * 3
            for xx in range(r["w"]):
                out[base + xx * 3: base + xx * 3 + 3] = bytes(fill)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Redact screenshot regions / scan text (offline).")
    ap.add_argument("--input", help="Input PPM (P6/P3) image")
    ap.add_argument("--out", help="Output redacted PPM (new file)")
    ap.add_argument("--regions", help="JSON list of {x,y,w,h,label}")
    ap.add_argument("--plan", action="store_true",
                    help="Validate regions only, print checklist (any image format)")
    ap.add_argument("--width", type=int); ap.add_argument("--height", type=int)
    ap.add_argument("--scan-text", help="Text/OCR file to scan for personal data")
    args = ap.parse_args(argv)
    if args.scan_text:
        findings = scan_text(Path(args.scan_text).read_text(errors="replace"))
        for f in findings:
            print(f"{f['kind']}: {f['redacted']}")
        print(f"{len(findings)} finding(s). Absence of findings is not proof of safety.")
        return 0
    if not args.regions:
        ap.error("give --regions, or --scan-text")
    regions = json.loads(Path(args.regions).read_text())
    if args.plan:
        if not args.width or not args.height:
            ap.error("--plan needs --width and --height")
        problems = validate_regions(regions, args.width, args.height)
        for p in problems:
            print(f"problem: {p}")
        print(f"{len(regions)} region(s) for {args.width}x{args.height}; "
              "apply solid black fill in your editor, then verify at 100% zoom "
              "and strip metadata before sharing.")
        return 1 if problems else 0
    if not args.input or not args.out:
        ap.error("redacting needs --input and --out")
    if Path(args.input).resolve() == Path(args.out).resolve():
        ap.error("--out must be a new file; the original is never modified")
    width, height, pixels = read_ppm(Path(args.input).read_bytes())
    redacted = redact_pixels(width, height, pixels, regions)
    Path(args.out).write_bytes(write_ppm(width, height, redacted))
    print(f"redacted {len(regions)} region(s) -> {args.out}. "
          "Open it and verify visually before sharing.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
