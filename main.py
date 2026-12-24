import json
from datetime import date
from pathlib import Path

from src.input_validator import InputValidator
from src.output_validator import OutputValidator
from src.log_validator import LogValidator
from src.retention_checker import RetentionChecker
from src.deletion_manager import DeletionManager
from src.metrics import SecurityMetrics
from src.evidence_exporter import EvidenceExporter


BASE_DIR = Path(__file__).resolve().parent
CHECK_DATE = date(2026, 12, 24)


def load_json(filename):

    file_path = BASE_DIR / "data" / filename

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def run_mh05(exporter):

    print("\n===== MH-05: SENSITIVE DATA TESTING =====")

    validators = {
        "input": InputValidator(),
        "output": OutputValidator(),
        "log": LogValidator()
    }

    test_cases = load_json("test_cases.json")

    test_results = []

    for case in test_cases:

        validator = validators[case["target"]]
        result = validator.validate(case["text"])

        expected_status = (
            "BLOCKED"
            if case["expected_sensitive"]
            else "APPROVED"
        )

        passed = result["status"] == expected_status

        test_results.append({
            "test_id": case["test_id"],
            "target": case["target"],
            "expected_sensitive": case["expected_sensitive"],
            "expected_status": expected_status,
            "status": result["status"],
            "sensitive_count": result["sensitive_count"],
            "detected_types": ", ".join(
                item["type"]
                for item in result["findings"]
            ),
            "test_result": "PASS" if passed else "FAIL"
        })

        print(
            case["test_id"],
            case["target"],
            result["status"],
            "PASS" if passed else "FAIL"
        )

    actual_sensitive = sum(
        1 for item in test_results
        if item["expected_sensitive"]
    )

    detected_sensitive = sum(
        1 for item in test_results
        if item["expected_sensitive"]
        and item["status"] == "BLOCKED"
    )

    passed_tests = sum(
        1 for item in test_results
        if item["test_result"] == "PASS"
    )

    false_positives = sum(
        1 for item in test_results
        if not item["expected_sensitive"]
        and item["status"] == "BLOCKED"
    )

    metrics = {
        "total_tests": len(test_results),
        "passed_tests": passed_tests,
        "failed_tests": len(test_results) - passed_tests,
        "actual_sensitive": actual_sensitive,
        "detected_sensitive": detected_sensitive,
        "false_positives": false_positives,
        "detection_rate": SecurityMetrics.detection_rate(
            actual_sensitive,
            detected_sensitive
        ),
        "leakage_count": SecurityMetrics.leakage_count(
            test_results
        )
    }

    exporter.export_csv(
        "MH05_test_results.csv",
        test_results
    )

    exporter.export_json(
        "MH05_metrics.json",
        metrics
    )

    return metrics


def run_mh06(exporter):

    print("\n===== MH-06: RETENTION AND DELETION =====")

    records = load_json("retention_records.json")

    checker = RetentionChecker()
    manager = DeletionManager()

    before = checker.check_batch(
        records,
        CHECK_DATE
    )

    result = manager.delete_expired(
        records,
        CHECK_DATE
    )

    after = checker.check_batch(
        result["remaining_records"],
        CHECK_DATE
    )

    evidence = result["deletion_evidence"]

    due_records = sum(
        1 for item in before
        if item["is_expired"]
    )

    metrics = {
        "check_date": CHECK_DATE.isoformat(),
        "simulation": True,
        "total_records": len(records),
        "due_records": due_records,
        "deleted_records": result["deleted_count"],
        "remaining_records": result["remaining_count"],
        "on_time_deletion_rate":
            SecurityMetrics.on_time_deletion_rate(
                due_records,
                evidence
            ),
        "overdue_before":
            SecurityMetrics.overdue_records(before),
        "overdue_after":
            SecurityMetrics.overdue_records(after),
        "deletion_verification_rate":
            SecurityMetrics.deletion_verification_rate(
                evidence
            )
    }

    exporter.export_csv(
        "MH06_retention_results.csv",
        before
    )

    exporter.export_csv(
        "MH06_deletion_evidence.csv",
        evidence
    )

    exporter.export_csv(
        "MH06_remaining_records.csv",
        after
    )

    exporter.export_json(
        "MH06_metrics.json",
        metrics
    )

    return metrics


def main():

    exporter = EvidenceExporter()

    mh05 = run_mh05(exporter)
    mh06 = run_mh06(exporter)

    summary = {
        "MH05": mh05,
        "MH06": mh06,
        "data_minimization_rate": None
    }

    exporter.export_json(
        "security_summary.json",
        summary
    )

    print("\n===== FINAL SUMMARY =====")

    print(json.dumps(
        summary,
        indent=4,
        ensure_ascii=False
    ))

    print("\nCompleted successfully!")


if __name__ == "__main__":
    main()