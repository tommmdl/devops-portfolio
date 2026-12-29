import json
import subprocess
import sys
import unittest
from pathlib import Path

from gate import evaluate, FLAGS

ROOT = Path(__file__).resolve().parent


class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads((ROOT / "examples/allowed.json").read_text())
        self.s3, self.net = [r["change"] for r in self.plan["resource_changes"]]
        self.rule = self.net["after"]

    def test_cli_contract(self):
        for name, code, status in [("allowed", 0, "PASS"), ("blocked", 1, "BLOCK"),
                                   ("missing", 2, "ERROR")]:
            run = subprocess.run([sys.executable, "gate.py", f"examples/{name}.json"],
                                 cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(run.returncode, code, run.stderr)
            result = json.loads(run.stdout)
            self.assertEqual(result["status"], status)
            if code == 1:
                self.assertEqual([f["rule"] for f in result["findings"]],
                                 ["S3-001", "NET-001"])

    def test_each_s3_flag(self):
        for flag in FLAGS:
            self.s3["after"][flag] = False
            self.assertEqual(evaluate(self.plan)["findings"][0]["disabled"], [flag])
            self.s3["after"][flag] = True

    def test_ipv6_port_range(self):
        del self.rule["cidr_ipv4"]
        self.rule.update(cidr_ipv6="::/0", from_port=20, to_port=25)
        self.assertEqual(evaluate(self.plan)["status"], "BLOCK")

    def test_all_protocols(self):
        self.net["after"] = dict(ip_protocol="-1", cidr_ipv4="0.0.0.0/0")
        self.assertEqual(evaluate(self.plan)["status"], "BLOCK")

    def test_public_https_outside_ssh_policy(self):
        self.rule.update(cidr_ipv4="0.0.0.0/0", from_port=443, to_port=443)
        self.assertEqual(evaluate(self.plan)["status"], "PASS")

    def test_unknown_source(self):
        self.net["after_unknown"]["cidr_ipv4"] = True
        self.assertRaises(ValueError, evaluate, self.plan)

    def test_invalid_network(self):
        self.rule["cidr_ipv4"] = "invalid"
        self.assertRaises(ValueError, evaluate, self.plan)

    def test_delete_only(self):
        self.net.update(actions=["delete"], after=None)
        self.assertEqual(evaluate(self.plan)["ignored"], 1)
        self.s3.update(actions=["delete"], after=None)
        self.assertRaises(ValueError, evaluate, self.plan)

    def test_no_coverage(self):
        self.plan["resource_changes"] = []
        self.assertRaises(ValueError, evaluate, self.plan)

    def test_missing_flag(self):
        del self.s3["after"][FLAGS[0]]
        self.assertRaises(KeyError, evaluate, self.plan)

    def test_invalid_actions(self):
        for actions in ([], None, "delete", ["unexpected"], ["delete"]):
            with self.subTest(actions=actions):
                self.net["actions"] = actions
                self.assertRaises(ValueError, evaluate, self.plan)

    def test_replacement_still_checked(self):
        self.rule["cidr_ipv4"] = "0.0.0.0/0"
        for actions in (["create", "delete"], ["delete", "create"]):
            self.net["actions"] = actions
            self.assertEqual(evaluate(self.plan)["status"], "BLOCK")

    def test_incomplete_or_errored_plan(self):
        for flag in ({"errored": True}, {"complete": False}):
            self.assertRaises(ValueError, evaluate, {**self.plan, **flag})
