import csv
import json
import re
from pathlib import Path

from src.metrics import SecurityMetrics
from src.sensitive_detector import SensitiveDetector

BASE = Path(__file__).resolve().parent.parent


def audit_mh01():
    """Schema inspection of TV1's clean sample, not a real ETL or source audit."""
    policy = json.loads((BASE / "config/field_policy.json").read_text(encoding="utf-8"))
    with (BASE / "data/MH01_customers.csv").open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        columns = reader.fieldnames or []
        rows = list(reader)

    normalized_columns = {c.strip().casefold() for c in columns}
    checks = []
    for field_id, aliases in policy["forbidden_fields"].items():
        present = any(alias.casefold() in normalized_columns for alias in aliases)
        checks.append({"field_id": field_id, "forbidden_field": aliases[0],
                       "present_in_mh01": present, "removed_from_ai_schema": not present})
    absent = sum(item["removed_from_ai_schema"] for item in checks)
    detector = SensitiveDetector()
    flagged_rows = sum(any(detector.detect(v or "") for k, v in row.items() if k != "pseudo_id") for row in rows)
    ids = [r["pseudo_id"] for r in rows]
    metrics = {
        "basis": "MH-02/TV2 declared unnecessary groups F07-F12 vs MH-01 clean schema",
        "row_count": len(rows),
        "unnecessary_fields": len(checks),
        "absent_fields": absent,
        "data_minimization_rate": SecurityMetrics.data_minimization_rate(len(checks), absent),
        "column_allowlist_match": set(columns) == set(policy["allowed_columns"]),
        "raw_transformed_fields_present": sorted(set(policy["transformed_original_fields"]) & set(columns)),
        "valid_unique_pseudo_ids": len(ids) == len(set(ids)) and all(re.fullmatch(r"MT_\d{4}", p) for p in ids),
        "regex_flagged_rows": flagged_rows,
        "not_in_mh01": policy["not_in_mh01"],
        "limitation": "Only checks the delivered clean sample and declared source schema; raw source is not provided. Does not establish actual ETL or full privacy compliance."
    }
    return checks, metrics
