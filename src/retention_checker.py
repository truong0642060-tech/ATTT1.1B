import calendar
import json
from datetime import date, datetime, time, timedelta
from pathlib import Path


def as_datetime(value):
    if isinstance(value, datetime):
        return value
    if isinstance(value, date):
        return datetime.combine(value, time.min)
    return datetime.fromisoformat(value)


def add_months(value, months):
    year, month0 = divmod(value.year * 12 + value.month - 1 + months, 12)
    month = month0 + 1
    return value.replace(year=year, month=month, day=min(value.day, calendar.monthrange(year, month)[1]))


class RetentionChecker:
    def __init__(self):
        path = Path(__file__).resolve().parent.parent / "config/security_policy.json"
        self.policies = json.loads(path.read_text(encoding="utf-8"))["policies"]

    def check(self, record, current_date=None):
        # All fixture timestamps are local ICT (UTC+7); no timezone conversions.
        now = as_datetime(current_date) if current_date is not None else datetime.now()
        created = as_datetime(record["created_at"])
        if created > now:
            raise ValueError("Record creation cannot be after check time")
        data_type = record["data_type"]
        policy = self.policies[data_type]
        if "event" in policy:
            event_time = record.get(policy["event"])
            expiry = as_datetime(event_time) if event_time is not None else None
            rule = "Zero retention after response completion"
        elif "months" in policy:
            expiry = add_months(created, policy["months"])
            rule = f'{policy["months"]} calendar months'
        else:
            expiry = created + timedelta(days=policy["days"])
            rule = f'{policy["days"]} days'
            if policy.get("source_limited"):
                source_expiry = as_datetime(record["source_expiry_at"])
                expiry = min(expiry, source_expiry)
                rule += ", no later than source expiry"
        if expiry is not None and expiry < created:
            raise ValueError("Expiry cannot be before record creation")
        # A documented investigation hold is supported for audit log only.
        hold = data_type == "audit_log" and record.get("approved_investigation_hold", False)
        due = expiry is not None and now >= expiry and not hold
        overdue = due and now > expiry
        return {
            "record_id": record["record_id"], "store": policy["store"], "data_type": data_type,
            "created_at": created.isoformat(), "retention_rule": rule,
            "expiry_date": expiry.isoformat() if expiry else None, "checked_at": now.isoformat(),
            "is_expired": due, "is_overdue": overdue,
            "overdue_days": (now - expiry).days if overdue else 0,
            "overdue_seconds": int((now - expiry).total_seconds()) if overdue else 0,
            "status": "HOLD" if hold else "EXPIRED" if due else "ACTIVE",
            "policy_method": policy["method"]
        }

    def check_batch(self, records, current_date=None):
        return [self.check(record, current_date) for record in records]
