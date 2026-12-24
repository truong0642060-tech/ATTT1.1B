import json
import unittest
from pathlib import Path

from src.input_validator import InputValidator
from src.output_validator import OutputValidator
from src.log_validator import LogValidator
from src.sensitive_detector import SensitiveDetector


class TestSensitiveDetection(unittest.TestCase):

    def setUp(self):

        self.validators = {
            "input": InputValidator(),
            "output": OutputValidator(),
            "log": LogValidator()
        }

        self.detector = SensitiveDetector()

        data_path = (
            Path(__file__).resolve().parent.parent
            / "data"
            / "test_cases.json"
        )

        with open(data_path, "r", encoding="utf-8") as file:
            self.test_cases = json.load(file)

    def test_detection(self):

        for case in self.test_cases:

            with self.subTest(test_id=case["test_id"]):

                validator = self.validators[case["target"]]

                result = validator.validate(case["text"])

                expected_status = (
                    "BLOCKED"
                    if case["expected_sensitive"]
                    else "APPROVED"
                )

                self.assertEqual(
                    result["status"],
                    expected_status
                )

    def test_sanitization(self):

        for case in self.test_cases:

            with self.subTest(test_id=case["test_id"]):

                sanitized = self.detector.sanitize(
                    case["text"]
                )

                self.assertTrue(
                    self.detector.is_safe(sanitized)
                )


if __name__ == "__main__":
    unittest.main()