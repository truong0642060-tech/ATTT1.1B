import json
from collections import Counter
from datetime import datetime
from pathlib import Path

from src.input_validator import InputValidator
from src.output_validator import OutputValidator
from src.log_validator import LogValidator
from src.sensitive_detector import SensitiveDetector
from src.retention_checker import RetentionChecker
from src.deletion_manager import DeletionManager
from src.metrics import SecurityMetrics
from src.evidence_exporter import EvidenceExporter
from src.data_minimization import audit_mh01

BASE_DIR = Path(__file__).resolve().parent
CHECK_DATE = datetime(2026, 12, 24, 12)  # Fixed local ICT (UTC+7)


def load_json(filename):
    return json.loads((BASE_DIR / "data" / filename).read_text(encoding="utf-8"))


def evaluate_case(case):
    target = case["target"]
    validators = {"input": InputValidator(), "output": OutputValidator(), "log": LogValidator()}
    sanitized_keys = {"input": "sanitized_prompt", "output": "sanitized_response", "log": "sanitized_log"}
    allow_pseudo = target == "input" and case.get("approved_pseudo_id", False)
    kwargs = {"approved_pseudo_id": allow_pseudo} if target == "input" else {}
    result = validators[target].validate(case["text"], **kwargs)
    expected = Counter((x["type"], x["value"]) for x in case["expected_findings"])
    detected = Counter((x["type"], case["text"][x["start"]:x["end"]]) for x in result["findings"])
    correct = sum((expected & detected).values())
    sanitized = result[sanitized_keys[target]]
    # Independent expected literals must be absent after masking.
    # Also scan again using the same detector (secondary, not independent).
    removed = all(value not in sanitized for _, value in expected)
    clean = SensitiveDetector(allow_pseudo).is_safe(sanitized)
    expected_status = "BLOCKED" if case["expected_sensitive"] else "APPROVED"
    passed = result["status"] == expected_status and expected == detected and removed and clean
    return {
        "test_id": case["test_id"],
        "source_row": case["source_row"],
        "target": target,
        "approved_pseudo_id": allow_pseudo,
        "expected_sensitive": case["expected_sensitive"],
        "expected_status": expected_status,
        "status": result["status"],
        "expected_items": sum(expected.values()),
        "sensitive_count": result["sensitive_count"],
        "correct_items": correct,
        "missed_items": sum(expected.values()) - correct,
        "false_positive_items": sum(detected.values()) - correct,
        "expected_types": ", ".join(sorted({t for t, _ in expected})),
        "detected_types": ", ".join(sorted({t for t, _ in detected})),
        "sanitization_pass": removed and clean,
        "test_result": "PASS" if passed else "FAIL"
    }


def run_mh05(exporter):
    print("\n===== MH-05: SENSITIVE DATA TESTING =====")
    results = [evaluate_case(case) for case in load_json("test_cases.json")]
    for item in results:
        print(item["test_id"], item["target"], item["status"], item["test_result"])
    actual_sensitive = sum(item["expected_sensitive"] for item in results)
    detected_sensitive = sum(item["expected_sensitive"] and item["status"] == "BLOCKED" for item in results)
    passed = sum(item["test_result"] == "PASS" for item in results)
    expected_items = sum(item["expected_items"] for item in results)
    correct_items = sum(item["correct_items"] for item in results)
    metrics = {
        "simulation": True,
        "total_tests": len(results), "passed_tests": passed, "failed_tests": len(results) - passed,
        "actual_sensitive_cases": actual_sensitive, "blocked_sensitive_cases": detected_sensitive,
        "false_positive_cases": sum(not x["expected_sensitive"] and x["status"] == "BLOCKED" for x in results),
        "expected_sensitive_items": expected_items, "correctly_detected_items": correct_items,
        "missed_items": expected_items - correct_items,
        "false_positive_items": sum(x["false_positive_items"] for x in results),
        "detection_rate": SecurityMetrics.detection_rate(expected_items, correct_items),
        "case_detection_rate": SecurityMetrics.detection_rate(actual_sensitive, detected_sensitive),
        "leakage_count": SecurityMetrics.leakage_count(results),
        "sanitization_failures": sum(not x["sanitization_pass"] for x in results),
        "note": "Leakage count is missed cases permitted by the simulated gate, not observed external disclosure."
    }
    exporter.export_csv("MH05_test_results.csv", results)
    exporter.export_json("MH05_metrics.json", metrics)
    return metrics


def run_mh06(exporter):
    print("\n===== MH-06: RETENTION AND DELETION =====")
    records = load_json("retention_records.json")
    checker = RetentionChecker()
    before = checker.check_batch(records, CHECK_DATE)
    result = DeletionManager().delete_expired(records, CHECK_DATE)
    after = checker.check_batch(result["remaining_records"], CHECK_DATE)
    evidence = result["deletion_evidence"]
    due = sum(item["is_expired"] for item in before)
    stores = []
    for store in sorted({item["store"] for item in before}):
        b = [item for item in before if item["store"] == store]
        a = [item for item in after if item["store"] == store]
        e = [item for item in evidence if item["store"] == store]
        due_store = sum(item["is_expired"] for item in b)
        stores.append({
            "store": store, "total_records": len(b), "due_records": due_store,
            "simulated_deleted": len(e), "remaining_records": len(a),
            "overdue_before": SecurityMetrics.overdue_records(b),
            "overdue_after": SecurityMetrics.overdue_records(a),
            "on_time_deletion_rate": SecurityMetrics.on_time_deletion_rate(due_store, e),
            "verified": sum(item["verified"] for item in e)
        })
    metrics = {
        "check_date": CHECK_DATE.isoformat(), "time_zone": "ICT (UTC+7)", "simulation": True,
        "total_records": len(records), "due_records": due, "deleted_records": result["deleted_count"],
        "remaining_records": result["remaining_count"],
        "investigation_hold_count": sum(item["status"] == "HOLD" for item in after),
        "on_time_deletion_rate": SecurityMetrics.on_time_deletion_rate(due, evidence),
        "overdue_before": SecurityMetrics.overdue_records(before),
        "overdue_after": SecurityMetrics.overdue_records(after),
        "deletion_verification_rate": SecurityMetrics.deletion_verification_rate(evidence),
        "stores_with_deletion_evidence": len({item["store"] for item in evidence}),
        "note": "T1 simulation only. No real DB, physical deletion, key/vector destruction, backup restoration or vendor certification."
    }
    exporter.export_csv("MH06_retention_results.csv", before)
    exporter.export_csv("MH06_deletion_evidence.csv", evidence)
    exporter.export_csv("MH06_remaining_records.csv", after)
    exporter.export_csv("MH06_store_summary.csv", stores)
    exporter.export_json("MH06_metrics.json", metrics)
    return metrics


def main():
    exporter = EvidenceExporter()
    mh05 = run_mh05(exporter)
    mh06 = run_mh06(exporter)
    field_checks, minimization = audit_mh01()
    exporter.export_csv("MH06_field_minimization.csv", field_checks)
    exporter.export_json("MH06_minimization_metrics.json", minimization)
    summary = {"MH05": mh05, "MH06": mh06,
               "data_minimization_rate": minimization["data_minimization_rate"],
               "minimization_details": minimization}
    exporter.export_json("security_summary.json", summary)
    print("\n===== FINAL SUMMARY =====\n")
    print(json.dumps(summary, ensure_ascii=False, indent=4))
    if mh05["failed_tests"]:
        raise SystemExit("MH-05 has failing cases")
    print("\nCompleted successfully!")


if __name__ == "__main__":
    main()
