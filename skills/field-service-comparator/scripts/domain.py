"""Field Service Comparator — domain rule pack for field service work order records.

Real domain rules live here, separate from the compare engine: field specs,
thresholds, vocabulary and cross-field consistency checks. Changing a
threshold here changes behaviour everywhere; nothing is hard-coded in the CLI.
"""
import re

SPEC = {'name': 'field-service-comparator', 'domain': 'field service', 'entity': 'work order', 'required': ['job_id', 'site', 'scheduled_at', 'technician'], 'metrics': ['travel_minutes', 'first_time_fix_rate', 'sla_hours_left'], 'risks': ['parts missing', 'repeat visit'], 'algorithm': 'compare', 'key': 'job_id', 'group': 'technician'}
THRESHOLDS = {'travel_watch_minutes': 90, 'travel_breach_minutes': 150, 'ftf_watch': 0.8, 'ftf_breach': 0.65, 'sla_watch_hours': 8}
VOCAB = {'statuses': ['scheduled', 'en-route', 'on-site', 'completed', 'cancelled', 'on-hold'], 'priorities': ['low', 'normal', 'high', 'emergency'], 'datetime_pattern': '^\\d{4}-\\d{2}-\\d{2}([T ]\\d{2}:\\d{2})?$'}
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
    """Work-order rules: parts gate, SLA clock, signoff, hazard permit."""
    findings = []
    scheduled = str(record.get("scheduled_at", ""))
    if scheduled and not re.match(VOCAB["datetime_pattern"], scheduled):
        findings.append((2, "scheduled_at is not an ISO date/datetime, the day board will not sort"))
    status = str(record.get("status", "")).strip().lower()
    if status and status not in VOCAB["statuses"]:
        findings.append((2, f"unknown status '{status}'"))
    priority = str(record.get("priority", "")).strip().lower()
    if priority and priority not in VOCAB["priorities"]:
        findings.append((2, f"unknown priority '{priority}'"))
    parts = record.get("parts_ready")
    if status in ("en-route", "on-site") and parts not in (True, "yes", "ready", "true"):
        findings.append((3, "technician dispatched without parts ready - a wasted visit in motion"))
    sla = as_number(record.get("sla_hours_left"))
    if sla is not None and status not in ("completed", "cancelled"):
        if sla < 0:
            findings.append((3, f"SLA clock at {sla:g} hours - the promise is already broken"))
        elif sla <= THRESHOLDS["sla_watch_hours"]:
            findings.append((1, f"only {sla:g} SLA hours left"))
    travel = as_number(record.get("travel_minutes"))
    if travel is not None:
        if travel < 0:
            findings.append((2, "travel_minutes is negative - export defect"))
        elif travel > THRESHOLDS["travel_breach_minutes"]:
            findings.append((2, f"{travel:g} travel minutes - routing is the problem, not the technician"))
        elif travel > THRESHOLDS["travel_watch_minutes"]:
            findings.append((1, f"{travel:g} travel minutes above watch level"))
    ftf = _rate(record.get("first_time_fix_rate"))
    if ftf is not None:
        if ftf < THRESHOLDS["ftf_breach"]:
            findings.append((3, f"first-time-fix {ftf:.0%} - diagnostics or parts kitting is failing"))
        elif ftf < THRESHOLDS["ftf_watch"]:
            findings.append((1, f"first-time-fix {ftf:.0%} below watch level"))
    if status == "completed" and record.get("signoff") not in (True, "signed", "yes", "true"):
        findings.append((2, "completed without customer signoff - cannot invoice cleanly"))
    if (record.get("hazard") in (True, "yes", "true")
            and record.get("permit") not in (True, "approved", "yes")):
        findings.append((3, "hazardous work without a recorded permit - blocked"))
    if priority == "emergency" and status == "scheduled":
        findings.append((2, "emergency job still only scheduled - dispatch now or re-triage"))
    return findings


def verdict_for(metric, value):
    if value is None:
        return "unknown"
    if metric == "travel_minutes":
        return "breach" if value > THRESHOLDS["travel_breach_minutes"] else "watch" if value > THRESHOLDS["travel_watch_minutes"] else "ok"
    if metric == "first_time_fix_rate":
        rate = value / 100 if value > 1 else value
        return "breach" if rate < THRESHOLDS["ftf_breach"] else "watch" if rate < THRESHOLDS["ftf_watch"] else "ok"
    if metric == "sla_hours_left":
        return "breach" if value < 0 else "watch" if value <= THRESHOLDS["sla_watch_hours"] else "ok"
    return "ok"


def assess(record):
    """Return (severity 0-3, reasons) for one work order record.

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
        reasons.append("complete record, no field service rule triggered")
    return severity, reasons


def metric_health(record):
    """Per-metric verdicts using field service thresholds (ok/watch/breach/unknown)."""
    verdicts = {}
    for metric in SPEC["metrics"]:
        value = as_number(record.get(metric)) if isinstance(record, dict) else None
        verdicts[metric] = {"value": value, "verdict": verdict_for(metric, value)}
    return verdicts
