import json
from datetime import datetime, timedelta
from pathlib import Path


class RetentionChecker:

    def __init__(self):
        policy_path = (
            Path(__file__).resolve().parent.parent
            / "config"
            / "security_policy.json"
        )

        with open(policy_path, "r", encoding="utf-8") as file:
            policy = json.load(file)

        self.retention_days = policy["retention_days"]

    def check(self, record, current_date=None):

        if current_date is None:
            current_date = datetime.now().date()

        data_type = record["data_type"]

        created_at = datetime.strptime(
            record["created_at"],
            "%Y-%m-%d"
        ).date()

        retention_days = self.retention_days[data_type]

        expiry_date = created_at + timedelta(
            days=retention_days
        )

        age_days = (current_date - created_at).days

        is_expired = current_date >= expiry_date

        overdue_days = max(
            0, (current_date - expiry_date).days
        )

        return {
            "record_id": record["record_id"],
            "data_type": data_type,
            "created_at": created_at.isoformat(),
            "retention_days": retention_days,
            "age_days": age_days,
            "expiry_date": expiry_date.isoformat(),
            "checked_at": current_date.isoformat(),
            "is_expired": is_expired,
            "overdue_days": overdue_days,
            "status": "EXPIRED" if is_expired else "ACTIVE"
        }

    def check_batch(self, records, current_date=None):
        return [
            self.check(record, current_date)
            for record in records
        ]