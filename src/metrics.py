class SecurityMetrics:

    @staticmethod
    def percentage(numerator, denominator):
        if denominator == 0:
            return None

        return round(
            numerator / denominator * 100, 2
        )

    @staticmethod
    def data_minimization_rate(
        unnecessary_fields,
        removed_fields
    ):
        return SecurityMetrics.percentage(
            removed_fields,
            unnecessary_fields
        )

    @staticmethod
    def detection_rate(
        actual_sensitive,
        detected_sensitive
    ):
        return SecurityMetrics.percentage(
            detected_sensitive,
            actual_sensitive
        )

    @staticmethod
    def on_time_deletion_rate(
        due_records,
        deletion_evidence
    ):
        on_time = sum(
            1 for item in deletion_evidence
            if item["deleted_on_time"]
            and item["verified"]
        )

        return SecurityMetrics.percentage(
            on_time,
            due_records
        )

    @staticmethod
    def overdue_records(retention_results):
        return sum(
            1 for item in retention_results
            if item["overdue_days"] > 0
        )

    @staticmethod
    def leakage_count(test_results):
        return sum(
            1 for item in test_results
            if item["expected_sensitive"]
            and item["status"] == "APPROVED"
        )

    @staticmethod
    def deletion_verification_rate(
        deletion_evidence
    ):
        verified = sum(
            1 for item in deletion_evidence
            if item["verified"]
        )

        return SecurityMetrics.percentage(
            verified,
            len(deletion_evidence)
        )