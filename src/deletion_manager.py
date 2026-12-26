from datetime import datetime
from src.retention_checker import RetentionChecker, as_datetime


class DeletionManager:
    def __init__(self):
        self.checker = RetentionChecker()

    def delete_expired(self, records, current_date=None):
        now = as_datetime(current_date) if current_date is not None else datetime.now()
        checked = self.checker.check_batch(records, now)
        keys = [(row["store"], row["record_id"]) for row in checked]
        if len(keys) != len(set(keys)):
            raise ValueError("Duplicate record within the same store")

        remaining = []
        evidence = []
        for record, result in zip(records, checked):
            if not result["is_expired"]:
                remaining.append(record)
                continue
            evidence.append({
                "evidence_id": f"DEL{len(evidence)+1:03d}",
                "record_id": record["record_id"], "store": result["store"], "data_type": result["data_type"],
                "created_at": result["created_at"], "expiry_date": result["expiry_date"],
                "deleted_at": now.isoformat(), "overdue_days": result["overdue_days"],
                "overdue_seconds": result["overdue_seconds"],
                "deleted_on_time": not result["is_overdue"],
                "deletion_method": "SIMULATED_LIST_REMOVAL",
                "policy_method": result["policy_method"],
                "performed_by": "Simulated retention service",
                "status": "SIMULATED_DELETED",
                "simulation": True
            })
        remaining_keys = {(self.checker.policies[r["data_type"]]["store"], r["record_id"]) for r in remaining}
        for item in evidence:
            item["verified"] = (item["store"], item["record_id"]) not in remaining_keys
        return {
            "total_records": len(records), "deleted_count": len(evidence),
            "remaining_count": len(remaining), "remaining_records": remaining,
            "deletion_evidence": evidence
        }
