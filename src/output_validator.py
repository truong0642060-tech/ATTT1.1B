from src.sensitive_detector import SensitiveDetector


class OutputValidator:

    def __init__(self):
        self.detector = SensitiveDetector()

    def validate(self, response):
        findings = self.detector.detect(response)

        if findings:
            return {
                "status": "BLOCKED",
                "is_safe": False,
                "sensitive_count": len(findings),
                "findings": findings,
                "sanitized_response": self.detector.sanitize(response)
            }

        return {
            "status": "APPROVED",
            "is_safe": True,
            "sensitive_count": 0,
            "findings": [],
            "sanitized_response": response
        }