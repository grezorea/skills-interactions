"""Events Venue Comparator — domain rule pack for events venue event booking records.

Real domain rules live here, separate from the compare engine: field specs,
thresholds, vocabulary and cross-field consistency checks. Changing a
threshold here changes behaviour everywhere; nothing is hard-coded in the CLI.
"""
import re

SPEC = {'name': 'events-venue-comparator', 'domain': 'events venue', 'entity': 'event booking', 'required': ['booking_ref', 'space', 'event_date', 'guests'], 'metrics': ['capacity_utilisation', 'deposit_paid_rate', 'days_to_event'], 'risks': ['double booking', 'deposit unpaid'], 'algorithm': 'compare', 'key': 'booking_ref', 'group': 'space'}
THRESHOLDS = {'capacity_watch': 0.9, 'deposit_watch_rate': 0.5, 'deposit_due_days': 14, 'setup_min_hours': 1, 'large_event_guests': 200}
VOCAB = {'spaces': ['main-hall', 'garden', 'conference-room', 'rooftop', 'studio', 'full-venue'], 'statuses': ['enquiry', 'provisional', 'confirmed', 'completed', 'cancelled'], 'date_pattern': '^\\d{4}-\\d{2}-\\d{2}$'}
# Algorithm-specific weights: the compare task values these signals differently
# from sibling tasks, so scores/severities are not interchangeable.
WEIGHTS = {'completeness': 40, 'metrics': 40, 'risk': 20}
TASK_PROFILE = {'decision': 'key-based diff; unkeyed rows reported, never matched by guess', 'contract': ['added', 'removed', 'changed', 'unchanged'], 'checkpoint': 'reviewer confirms removals are real, not export gaps'}


def is_blank(value):
    return value in (None, "", [], {})


def missing_fields(record):
    """Required fields that are absent/blank. Never invents a value."""
    if not isinstance(record, dict):
        return list(SPEC["required"])
    return [f for f in SPEC["required"] if is_blank(record.get(f))]


def as_number(value):
    """float(value) for real numbers/numeric strings, else None (bool excluded)."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value.strip().replace(",", ""))
        except ValueError:
            return None
    return None


def count_of(value):
    """Count for list-or-number fields (e.g. documents received/missing)."""
    if isinstance(value, list):
        return len(value)
    number = as_number(value)
    return int(number) if number is not None else None


def risk_hits(record):
    text = " ".join(str(v) for v in record.values()).lower() if isinstance(record, dict) else ""
    return [risk for risk in SPEC["risks"] if risk in text]


def _rate(value):
    number = as_number(value)
    if number is None:
        return None
    return number / 100 if number > 1 else number


def domain_findings(record):
    """Event-booking rules: licensed capacity, deposit gate, covers."""
    findings = []
    event_date = str(record.get("event_date", ""))
    if event_date and not re.match(VOCAB["date_pattern"], event_date):
        findings.append((2, "event_date is not YYYY-MM-DD, the diary will not sort"))
    space = str(record.get("space", "")).strip().lower()
    if space and space not in VOCAB["spaces"]:
        findings.append((2, f"unknown space '{space}' - cannot be allocated"))
    status = str(record.get("status", "")).strip().lower()
    if status and status not in VOCAB["statuses"]:
        findings.append((2, f"unknown status '{status}'"))
    guests = as_number(record.get("guests"))
    capacity = as_number(record.get("capacity"))
    if guests is not None:
        if guests <= 0 or guests != int(guests):
            findings.append((2, "guests must be a positive whole number"))
        elif capacity is not None and guests > capacity:
            findings.append((3, f"{guests:g} guests in a space licensed for {capacity:g} - over capacity, cannot confirm"))
    utilisation = _rate(record.get("capacity_utilisation"))
    if utilisation is not None:
        if utilisation > 1:
            findings.append((3, f"capacity utilisation {utilisation:.0%} - more guests sold than the licence allows"))
        elif utilisation > THRESHOLDS["capacity_watch"]:
            findings.append((1, f"capacity utilisation {utilisation:.0%} - little headroom for extra guests"))
    deposit = _rate(record.get("deposit_paid_rate"))
    days = as_number(record.get("days_to_event"))
    if (status == "confirmed" and deposit is not None and days is not None
            and days <= THRESHOLDS["deposit_due_days"]
            and deposit < THRESHOLDS["deposit_watch_rate"]):
        findings.append((3, f"confirmed event in {days:g} days with only {deposit:.0%} deposit paid - date is unsecured"))
    catering = as_number(record.get("catering_count"))
    if catering is not None and guests is not None and guests > 0:
        if abs(catering - guests) > max(5, guests * 0.1):
            findings.append((2, f"catering for {catering:g} but {guests:g} guests expected - covers mismatch"))
    setup = as_number(record.get("setup_hours"))
    if status == "confirmed" and setup is not None and setup < THRESHOLDS["setup_min_hours"]:
        findings.append((2, f"only {setup:g} setup hours booked - doors-open is at risk"))
    if (guests is not None and guests >= THRESHOLDS["large_event_guests"]
            and status == "confirmed"
            and record.get("permit") not in (True, "approved", "yes")):
        findings.append((3, "large confirmed event without permit/insurance recorded"))
    return findings


def verdict_for(metric, value):
    if value is None:
        return "unknown"
    if metric == "capacity_utilisation":
        rate = value / 100 if value > 1 else value
        return "breach" if rate > 1 else "watch" if rate > THRESHOLDS["capacity_watch"] else "ok"
    if metric == "deposit_paid_rate":
        rate = value / 100 if value > 1 else value
        return "watch" if rate < THRESHOLDS["deposit_watch_rate"] else "ok"
    if metric == "days_to_event":
        return "breach" if value < 0 else "watch" if value <= THRESHOLDS["deposit_due_days"] else "ok"
    return "ok"


def assess(record):
    """Return (severity 0-3, reasons) for one event booking record.

    0 clean, 1 watch, 2 at risk, 3 blocked. Reasons are explainable strings
    a human can act on; missing data raises severity, it is never filled in.
    """
    if not isinstance(record, dict):
        return 3, ["record is not an object"]
    severity, reasons = 0, []
    missing = missing_fields(record)
    if missing:
        severity = max(severity, 2)
        reasons.append("missing required: " + ", ".join(missing))
    for level, reason in domain_findings(record):
        severity = max(severity, level)
        reasons.append(reason)
    for risk in risk_hits(record):
        severity = max(severity, 2)
        reasons.append("risk phrase present: " + risk)
    if not reasons:
        reasons.append("complete record, no events venue rule triggered")
    return severity, reasons


def metric_health(record):
    """Per-metric verdicts using events venue thresholds (ok/watch/breach/unknown)."""
    verdicts = {}
    for metric in SPEC["metrics"]:
        value = as_number(record.get(metric)) if isinstance(record, dict) else None
        verdicts[metric] = {"value": value, "verdict": verdict_for(metric, value)}
    return verdicts
