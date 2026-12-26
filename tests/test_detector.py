import unittest

from main import evaluate_case, load_json
from src.input_validator import InputValidator
from src.output_validator import OutputValidator
from src.log_validator import LogValidator


class TestSensitiveDetection(unittest.TestCase):
    def test_detection(self):
        for case in load_json("test_cases.json"):
            with self.subTest(test_id=case["test_id"]):
                self.assertEqual(evaluate_case(case)["test_result"], "PASS")

    def test_sanitization(self):
        for case in load_json("test_cases.json"):
            with self.subTest(test_id=case["test_id"]):
                self.assertTrue(evaluate_case(case)["sanitization_pass"])

    def test_id_context(self):
        validator = InputValidator()
        self.assertEqual(validator.validate("MT_0001")["status"], "BLOCKED")
        self.assertEqual(validator.validate("MT_0001", approved_pseudo_id=True)["status"], "APPROVED")
        self.assertEqual(validator.validate("KH_000001", approved_pseudo_id=True)["status"], "BLOCKED")
        self.assertEqual(validator.validate("MT_12345678", approved_pseudo_id=True)["status"], "BLOCKED")
        self.assertEqual(OutputValidator().validate("MT_0001")["status"], "BLOCKED")
        self.assertEqual(LogValidator().validate("MT_0001")["status"], "BLOCKED")
