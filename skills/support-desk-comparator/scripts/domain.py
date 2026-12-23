"""Support Desk Comparator — domain rule pack for support desk support ticket records.

Real domain rules live here, separate from the compare engine: field specs,
thresholds, vocabulary and cross-field consistency checks. Changing a
threshold here changes behaviour everywhere; nothing is hard-coded in the CLI.
"""
import re

SPEC = {'name': 'support-desk-comparator', 'domain': 'support desk', 'entity': 'support ticket', 'required': ['ticket_id', 'priority', 'status', 'created_at'], 'metrics': ['first_response_hours', 'resolution_hours', 'csat'], 'risks': ['sla breach', 'customer waiting'], 'algorithm': 'compare', 'key': 'ticket_id', 'group': 'priority'}
THRESHOLDS = {'csat_floor': 4.0, 'reopen_watch': 1, 'reopen_breach': 3, 'waiting_watch_days': 3, 'waiting_breach_days': 7}
VOCAB = {'priorities': ['low', 'normal', 'high', 'urgent'], 'statuses': ['new', 'open', 'pending', 'resolved', 'closed'], 'first_response_sla_hours': {'urgent': 1, 'high': 4, 'normal': 8, 'low': 24}, 'datetime_pattern': '^\\d{4}-\\d{2}-\\d{2}([T ]\\d{2}:\\d{2})?$'}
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


def domain_findings(record):
    """Ticket rules: priority SLA, ownership, reopens, CSAT floor."""
    findings = []
    created = str(record.get("created_at", ""))
    if created and not re.match(VOCAB["datetime_pattern"], created):
        findings.append((2, "created_at is not an ISO date/datetime, the queue will not sort by age"))
    priority = str(record.get("priority", "")).strip().lower()
    if priority and priority not in VOCAB["priorities"]:
        findings.append((2, f"unknown priority '{priority}'"))
    status = str(record.get("status", "")).strip().lower()
    if status and status not in VOCAB["statuses"]:
        findings.append((2, f"unknown status '{status}'"))
    first = as_number(record.get("first_response_hours"))
    sla = VOCAB["first_response_sla_hours"].get(priority)
    if first is not None and sla is not None:
        if first < 0:
            findings.append((2, "first_response_hours is negative - export defect"))
        elif first > sla * 2:
            findings.append((3, f"first response {first:g}h against a {sla}h {priority} SLA - promise broken"))
        elif first > sla:
            findings.append((2, f"first response {first:g}h beyond the {sla}h {priority} SLA"))
    if priority in ("urgent", "high") and status in ("new", "open") and not str(record.get("assignee", "")).strip():
        findings.append((3, f"{priority} ticket with no assignee - nobody owns the escalation"))
    reopened = as_number(record.get("reopened_count"))
    if reopened is not None:
        if reopened >= THRESHOLDS["reopen_breach"]:
            findings.append((3, f"reopened {reopened:g} times - fixes are not holding"))
        elif reopened >= THRESHOLDS["reopen_watch"]:
            findings.append((1, f"reopened {reopened:g} time(s)"))
    waiting = as_number(record.get("waiting_days"))
    if waiting is not None and status == "pending":
        if waiting > THRESHOLDS["waiting_breach_days"]:
            findings.append((2, f"pending {waiting:g} days waiting on customer - nudge or closure decision needed"))
        elif waiting > THRESHOLDS["waiting_watch_days"]:
            findings.append((1, f"pending {waiting:g} days waiting on customer"))
    csat = as_number(record.get("csat"))
    if csat is not None and status in ("resolved", "closed") and csat < THRESHOLDS["csat_floor"]:
        findings.append((2, f"CSAT {csat:g} below floor {THRESHOLDS['csat_floor']} - follow up before closing"))
    resolution = as_number(record.get("resolution_hours"))
    if status in ("resolved", "closed") and first is None and resolution is not None:
        findings.append((2, "resolved with resolution time but no first response recorded - inconsistency"))
    return findings


def verdict_for(metric, value):
    if value is None:
        return "unknown"
    if metric == "first_response_hours":
        return "breach" if value > 24 else "watch" if value > 8 else "ok"
    if metric == "resolution_hours":
        return "breach" if value > 168 else "watch" if value > 72 else "ok"
    if metric == "csat":
        return "breach" if value < 3 else "watch" if value < THRESHOLDS["csat_floor"] else "ok"
    return "ok"


def assess(record):
    """Return (severity 0-3, reasons) for one support ticket record.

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
        reasons.append("complete record, no support desk rule triggered")
    return severity, reasons


def metric_health(record):
    """Per-metric verdicts using support desk thresholds (ok/watch/breach/unknown)."""
    verdicts = {}
    for metric in SPEC["metrics"]:
        value = as_number(record.get(metric)) if isinstance(record, dict) else None
        verdicts[metric] = {"value": value, "verdict": verdict_for(metric, value)}
    return verdicts
