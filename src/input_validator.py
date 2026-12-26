from src.sensitive_detector import SensitiveDetector


class InputValidator:

    def __init__(self):
        self.detector = SensitiveDetector()

    def validate(self, prompt, approved_pseudo_id=False):
        detector = SensitiveDetector(allow_pseudo_id=approved_pseudo_id)
        findings = detector.detect(prompt)

        if findings:
            return {
                "status": "BLOCKED",
                "is_safe": False,
                "sensitive_count": len(findings),
                "findings": findings,
                "sanitized_prompt": detector.sanitize(prompt)
            }

        return {
            "status": "APPROVED",
            "is_safe": True,
            "sensitive_count": 0,
            "findings": [],
            "sanitized_prompt": prompt
        }