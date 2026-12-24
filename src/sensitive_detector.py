import re


class SensitiveDetector:

    PATTERNS = {
        "phone_number": (
            r"(?<!\d)(?:\+84|0)"
            r"(?:[ .-]?\d){9}(?!\d)"
        ),

        "payment_card": (
            r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)"
        ),

        "customer_id": r"\b(?:KH|CUS|CUSTOMER)[-_]?\d{3,10}\b",

        "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",

        "citizen_id": r"(?<!\d)\d{12}(?!\d)"
    }

    def detect(self, text):
        findings = []

        for data_type, pattern in self.PATTERNS.items():
            matches = re.finditer(
                pattern,
                text,
                re.IGNORECASE
            )

            for match in matches:
                findings.append({
                    "type": data_type,
                    "start": match.start(),
                    "end": match.end()
                })

        return findings

    def is_safe(self, text):
        return len(self.detect(text)) == 0

    def sanitize(self, text):
        for data_type, pattern in self.PATTERNS.items():
            text = re.sub(
                pattern,
                f"[REDACTED_{data_type.upper()}]",
                text,
                flags=re.IGNORECASE
            )

        return text