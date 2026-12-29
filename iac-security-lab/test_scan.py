import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from subprocess import CompletedProcess, TimeoutExpired
from unittest.mock import patch

import scan


def response(code, body=""):
    return CompletedProcess([], code, body, "")


class ScannerTests(unittest.TestCase):
    def setUp(self):
        self.report = {
            "summary": {"parsing_errors": 0},
            "results": {
                "passed_checks": [{"check_id": key, "resource": scan.TARGET}
                                  for key in scan.REQUIRED],
                "failed_checks": [], "skipped_checks": [],
            },
        }

    def exercise(self, *responses):
        log = io.StringIO()
        with patch.object(scan, "run", side_effect=responses), redirect_stdout(log), redirect_stderr(log):
            code = scan.main()
        self.assertNotIn("PRIVATE_MARKER", log.getvalue())
        return code

    def checkov(self, code=0):
        return self.exercise(response(0), response(code, json.dumps(self.report)))

    def test_pass(self):
        self.assertEqual(self.checkov(), 0)

    def test_redacted_block(self):
        self.assertEqual(self.exercise(response(10, "PRIVATE_MARKER")), 1)

    def test_tool_errors(self):
        for item in (response(125), TimeoutExpired("docker", 240), FileNotFoundError()):
            self.assertEqual(self.exercise(item), 2)

    def test_policy_block(self):
        self.report["results"]["failed_checks"] = [{"check_id": "CKV_AWS_54"}]
        self.assertEqual(self.checkov(1), 1)

    def test_missing_coverage(self):
        self.report["results"]["passed_checks"].pop()
        self.assertEqual(self.checkov(), 2)

    def test_invalid_output(self):
        self.assertEqual(self.exercise(response(0), response(0, "PRIVATE_MARKER")), 2)

    def test_skips_and_parse_errors(self):
        self.report["results"]["skipped_checks"] = [{}]
        self.assertEqual(self.checkov(), 2)
        self.report["results"]["skipped_checks"] = []
        self.report["summary"]["parsing_errors"] = 1
        self.assertEqual(self.checkov(), 2)
