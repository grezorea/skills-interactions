"""Nonprofit Comparator — domain rule pack for nonprofit donation record records.

Real domain rules live here, separate from the compare engine: field specs,
thresholds, vocabulary and cross-field consistency checks. Changing a
threshold here changes behaviour everywhere; nothing is hard-coded in the CLI.
"""
import re

SPEC = {'name': 'nonprofit-comparator', 'domain': 'nonprofit', 'entity': 'donation record', 'required': ['donation_id', 'donor_ref', 'amount', 'received_at'], 'metrics': ['retention_rate', 'admin_cost_rate', 'days_to_acknowledge'], 'risks': ['restricted fund misuse', 'consent missing'], 'algorithm': 'compare', 'key': 'donation_id', 'group': 'fund_type'}
THRESHOLDS = {'ack_watch_days': 3, 'ack_breach_days': 7, 'admin_watch': 0.25, 'admin_breach': 0.4, 'retention_watch': 0.45, 'large_gift': 10000}
VOCAB = {'fund_types': ['unrestricted', 'restricted', 'endowment', 'in-kind'], 'recurring_statuses': ['active', 'paused', 'failed', 'cancelled', 'one-off'], 'date_pattern': '^\\d{4}-\\d{2}-\\d{2}$'}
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
    """Donation rules: restricted purpose, acknowledgement, consent."""
    findings = []
    received = str(record.get("received_at", ""))
    if received and not re.match(VOCAB["date_pattern"], received):
        findings.append((2, "received_at is not YYYY-MM-DD, periods will not reconcile"))
    fund = str(record.get("fund_type", "")).strip().lower()
    if fund and fund not in VOCAB["fund_types"]:
        findings.append((2, f"unknown fund_type '{fund}'"))
    recurring = str(record.get("recurring_status", "")).strip().lower()
    if recurring and recurring not in VOCAB["recurring_statuses"]:
        findings.append((2, f"unknown recurring_status '{recurring}'"))
    amount = as_number(record.get("amount"))
    if amount is not None and amount <= 0:
        findings.append((2, "donation amount is zero or negative - not a received gift"))
    if fund == "restricted" and not str(record.get("purpose", "")).strip():
        findings.append((3, "restricted gift with no recorded purpose - cannot be spent compliantly"))
    ack = as_number(record.get("days_to_acknowledge"))
    if ack is not None:
        if ack > THRESHOLDS["ack_breach_days"]:
            findings.append((3, f"thank-you took {ack:g} days - acknowledgement failed"))
        elif ack > THRESHOLDS["ack_watch_days"]:
            findings.append((1, f"thank-you took {ack:g} days"))
    if (record.get("contact_planned") in (True, "yes", "true")
            and record.get("consent") not in (True, "yes", "true", "recorded")):
        findings.append((3, "donor contact planned without consent recorded - blocked"))
    if recurring == "failed":
        findings.append((2, "recurring gift failed - save attempt needed before it lapses"))
    admin = _rate(record.get("admin_cost_rate"))
    if admin is not None:
        if admin > THRESHOLDS["admin_breach"]:
            findings.append((2, f"admin cost rate {admin:.0%} - needs board-level explanation"))
        elif admin > THRESHOLDS["admin_watch"]:
            findings.append((1, f"admin cost rate {admin:.0%} above watch level"))
    retention = _rate(record.get("retention_rate"))
    if retention is not None and retention < THRESHOLDS["retention_watch"]:
        findings.append((1, f"donor retention {retention:.0%} - stewardship is the leak"))
    if amount is not None and amount >= THRESHOLDS["large_gift"] and ack is not None and ack > THRESHOLDS["ack_watch_days"]:
        findings.append((2, "large gift acknowledged slowly - personal stewardship expected"))
    return findings


def verdict_for(metric, value):
    if value is None:
        return "unknown"
    if metric == "retention_rate":
        rate = value / 100 if value > 1 else value
        return "watch" if rate < THRESHOLDS["retention_watch"] else "ok"
    if metric == "admin_cost_rate":
        rate = value / 100 if value > 1 else value
        return "breach" if rate > THRESHOLDS["admin_breach"] else "watch" if rate > THRESHOLDS["admin_watch"] else "ok"
    if metric == "days_to_acknowledge":
        return "breach" if value > THRESHOLDS["ack_breach_days"] else "watch" if value > THRESHOLDS["ack_watch_days"] else "ok"
    return "ok"


def assess(record):
    """Return (severity 0-3, reasons) for one donation record record.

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
        reasons.append("complete record, no nonprofit rule triggered")
    return severity, reasons


def metric_health(record):
    """Per-metric verdicts using nonprofit thresholds (ok/watch/breach/unknown)."""
    verdicts = {}
    for metric in SPEC["metrics"]:
        value = as_number(record.get(metric)) if isinstance(record, dict) else None
        verdicts[metric] = {"value": value, "verdict": verdict_for(metric, value)}
    return verdicts
