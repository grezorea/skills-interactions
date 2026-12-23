"""Call Centre Comparator — domain rule pack for call centre agent shift records.

Real domain rules live here, separate from the compare engine: field specs,
thresholds, vocabulary and cross-field consistency checks. Changing a
threshold here changes behaviour everywhere; nothing is hard-coded in the CLI.
"""
import re

SPEC = {'name': 'call-centre-comparator', 'domain': 'call centre', 'entity': 'agent shift', 'required': ['agent_id', 'queue', 'shift_date', 'status'], 'metrics': ['occupancy', 'adherence', 'avg_handle_seconds'], 'risks': ['abandoned spike', 'recording missing'], 'algorithm': 'compare', 'key': 'agent_id', 'group': 'queue'}
THRESHOLDS = {'occupancy_watch': 0.9, 'occupancy_breach': 0.95, 'adherence_watch': 0.9, 'adherence_breach': 0.8, 'aht_watch_seconds': 480, 'aht_breach_seconds': 720, 'qa_floor': 80, 'break_overdue_watch_minutes': 15}
VOCAB = {'queues': ['sales', 'support', 'billing', 'retention', 'technical', 'complaints'], 'statuses': ['scheduled', 'on-shift', 'on-break', 'absent', 'completed'], 'date_pattern': '^\\d{4}-\\d{2}-\\d{2}$'}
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
    """Agent-shift rules: occupancy/adherence bands, QA, break welfare."""
    findings = []
    shift_date = str(record.get("shift_date", ""))
    if shift_date and not re.match(VOCAB["date_pattern"], shift_date):
        findings.append((2, "shift_date is not YYYY-MM-DD, the rota will not sort"))
    queue = str(record.get("queue", "")).strip().lower()
    if queue and queue not in VOCAB["queues"]:
        findings.append((2, f"unknown queue '{queue}' - staffing cannot be planned"))
    status = str(record.get("status", "")).strip().lower()
    if status and status not in VOCAB["statuses"]:
        findings.append((2, f"unknown status '{status}'"))
    occupancy = _rate(record.get("occupancy"))
    if occupancy is not None and status not in ("absent", "scheduled"):
        if occupancy > THRESHOLDS["occupancy_breach"]:
            findings.append((3, f"occupancy {occupancy:.0%} - no recovery time between calls, burnout and errors follow"))
        elif occupancy > THRESHOLDS["occupancy_watch"]:
            findings.append((1, f"occupancy {occupancy:.0%} above watch level"))
    adherence = _rate(record.get("adherence"))
    if adherence is not None and status not in ("absent", "scheduled"):
        if adherence < THRESHOLDS["adherence_breach"]:
            findings.append((3, f"adherence {adherence:.0%} - planned staffing did not happen"))
        elif adherence < THRESHOLDS["adherence_watch"]:
            findings.append((1, f"adherence {adherence:.0%} below watch level"))
    aht = as_number(record.get("avg_handle_seconds"))
    if aht is not None:
        if aht < 0:
            findings.append((2, "avg_handle_seconds is negative - export defect"))
        elif aht > THRESHOLDS["aht_breach_seconds"]:
            findings.append((2, f"average handle time {aht:g}s - listen to calls before pressuring the agent"))
        elif aht > THRESHOLDS["aht_watch_seconds"]:
            findings.append((1, f"average handle time {aht:g}s above watch level"))
    qa = as_number(record.get("qa_score"))
    if qa is not None and status == "completed" and qa < THRESHOLDS["qa_floor"]:
        findings.append((2, f"QA score {qa:g} below floor {THRESHOLDS['qa_floor']} - coaching before solo work"))
    overdue = as_number(record.get("break_overdue_minutes"))
    if overdue is not None and overdue > THRESHOLDS["break_overdue_watch_minutes"]:
        findings.append((2, f"break overdue by {overdue:g} minutes - welfare flag"))
    calls = as_number(record.get("calls_handled"))
    if status == "absent" and calls is not None and calls > 0:
        findings.append((2, "marked absent but calls handled recorded - rota inconsistency"))
    return findings


def verdict_for(metric, value):
    if value is None:
        return "unknown"
    if metric == "occupancy":
        rate = value / 100 if value > 1 else value
        return "breach" if rate > THRESHOLDS["occupancy_breach"] else "watch" if rate > THRESHOLDS["occupancy_watch"] else "ok"
    if metric == "adherence":
        rate = value / 100 if value > 1 else value
        return "breach" if rate < THRESHOLDS["adherence_breach"] else "watch" if rate < THRESHOLDS["adherence_watch"] else "ok"
    if metric == "avg_handle_seconds":
        return "breach" if value > THRESHOLDS["aht_breach_seconds"] else "watch" if value > THRESHOLDS["aht_watch_seconds"] else "ok"
    return "ok"


def assess(record):
    """Return (severity 0-3, reasons) for one agent shift record.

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
        reasons.append("complete record, no call centre rule triggered")
    return severity, reasons


def metric_health(record):
    """Per-metric verdicts using call centre thresholds (ok/watch/breach/unknown)."""
    verdicts = {}
    for metric in SPEC["metrics"]:
        value = as_number(record.get(metric)) if isinstance(record, dict) else None
        verdicts[metric] = {"value": value, "verdict": verdict_for(metric, value)}
    return verdicts
