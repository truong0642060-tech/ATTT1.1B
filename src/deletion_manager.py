from datetime import date
from src.retention_checker import RetentionChecker


class DeletionManager:

    def __init__(self):
        self.checker = RetentionChecker()

    def delete_expired(self, records, current_date=None):

        if current_date is None:
            current_date = date.today()

        remaining_records = []
        deletion_evidence = []

        for record in records:

            result = self.checker.check(
                record, current_date
            )

            if result["is_expired"]:

                evidence = {
                    "evidence_id": (
                        f"DEL{len(deletion_evidence) + 1:03d}"
                    ),
                    "record_id": record["record_id"],
                    "data_type": record["data_type"],
                    "created_at": result["created_at"],
                    "expiry_date": result["expiry_date"],
                    "deleted_at": current_date.isoformat(),
                    "overdue_days": result["overdue_days"],
                    "deleted_on_time": (
                        current_date.isoformat()
                        <= result["expiry_date"]
                    ),
                    "deletion_method": "SIMULATED_DELETE",
                    "performed_by": "Retention Service",
                    "status": "DELETED"
                }

                deletion_evidence.append(evidence)

            else:
                remaining_records.append(record)

        remaining_ids = {
            record["record_id"]
            for record in remaining_records
        }

        for evidence in deletion_evidence:
            evidence["verified"] = (
                evidence["record_id"] not in remaining_ids
            )

        return {
            "total_records": len(records),
            "deleted_count": len(deletion_evidence),
            "remaining_count": len(remaining_records),
            "remaining_records": remaining_records,
            "deletion_evidence": deletion_evidence
        }