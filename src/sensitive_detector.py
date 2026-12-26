import re


class SensitiveDetector:
    """Pattern-based gate. Pseudonyms are allowed only in approved input context."""

    PATTERNS = {
        "phone_number": r"(?<!\w)(?:\+84[ .-]?|0)(?:\d[ .-]?){8}\d(?!\d)",
        "payment_card": r"(?<![\w\d])(?:\d[ -]?){12,18}\d(?!\d)",
        "customer_id": r"\b(?:KH|CUS|CUSTOMER)[-_]?\d{3,10}\b",
        "pseudo_id": r"\bMT_[A-Za-z0-9]+\b",
        "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
        "citizen_id": r"(?<![\w\d])\d{12}(?!\d)",
        "person_name": r"(?i:ho ten|họ tên|full name|customer name|tên khách hàng)\s*:\s*([^;,.\n]+)",
        "ip_address": r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
        "payment_secret": r"(?i:\bCVV|\bCVC|\bPIN)\s*[:=]\s*(\d{3,6})\b",
    }

    def __init__(self, allow_pseudo_id=False):
        self.allow_pseudo_id = allow_pseudo_id

    def detect(self, text):
        findings = []
        for data_type, pattern in self.PATTERNS.items():
            for match in re.finditer(pattern, text, re.IGNORECASE):
                value = match.group(1) if match.lastindex else match.group()
                start, end = match.span(1) if match.lastindex else match.span()
                if value.strip() == f"[REDACTED_{data_type.upper()}]":
                    continue
                if data_type == "pseudo_id" and self.allow_pseudo_id and re.fullmatch(r"MT_\d{4}", value):
                    continue
                if data_type == "ip_address" and not all(0 <= int(x) <= 255 for x in value.split(".")):
                    continue
                findings.append({"type": data_type, "start": start, "end": end})
        # Prefer the longest complete match when patterns overlap.
        selected = []
        for item in sorted(findings, key=lambda x: (-(x["end"] - x["start"]), x["start"])):
            if not any(item["start"] < other["end"] and other["start"] < item["end"] for other in selected):
                selected.append(item)
        return sorted(selected, key=lambda x: x["start"])

    def is_safe(self, text):
        return not self.detect(text)

    def sanitize(self, text):
        for item in reversed(self.detect(text)):
            text = text[:item["start"]] + f"[REDACTED_{item['type'].upper()}]" + text[item["end"]:]
        return text
