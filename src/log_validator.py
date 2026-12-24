from src.sensitive_detector import SensitiveDetector


class LogValidator:

    def __init__(self):
        self.detector = SensitiveDetector()

    def validate(self, log_message):
        findings = self.detector.detect(log_message)

        return {
            "status": "BLOCKED" if findings else "APPROVED",
            "is_safe": not bool(findings),
            "sensitive_count": len(findings),
            "findings": findings,
            "sanitized_log": self.detector.sanitize(log_message)
        }

    def validate_batch(self, logs):
        results = []

        for index, log in enumerate(logs, start=1):
            result = self.validate(log)
            result["log_id"] = f"LOG{index:03d}"
            results.append(result)

        return results