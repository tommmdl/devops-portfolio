"""Evaluate two AWS controls on a Terraform plan JSON projection."""
import argparse
import ipaddress
import json
from pathlib import Path

S3 = "aws_s3_bucket_public_access_block"
INGRESS = "aws_vpc_security_group_ingress_rule"
FLAGS = ("block_public_acls", "ignore_public_acls",
         "block_public_policy", "restrict_public_buckets")


def public_ssh(rule):
    proto = str(rule["ip_protocol"]).lower()
    if proto in ("tcp", "6"):
        low, high = rule["from_port"], rule["to_port"]
        if type(low) is not int or type(high) is not int or not 0 <= low <= high <= 65535:
            raise ValueError
        if not low <= 22 <= high:
            return False
    elif proto != "-1":
        if proto in ("udp", "17", "icmp", "icmpv6", "1", "58"):
            return False
        raise ValueError
    sources = [(v, rule[k]) for v, k in ((4, "cidr_ipv4"), (6, "cidr_ipv6"))
               if rule.get(k) is not None]
    if len(sources) != 1:
        raise ValueError
    version, cidr = sources[0]
    if not isinstance(cidr, str) or "/" not in cidr:
        raise ValueError
    network = ipaddress.ip_network(cidr)
    if network.version != version:
        raise ValueError
    return network.prefixlen == 0


def evaluate(plan):
    if str(plan["format_version"]).split(".")[0] != "1":
        raise ValueError
    if not isinstance(plan["resource_changes"], list):
        raise ValueError
    if plan.get("errored", False) is not False or plan.get("complete", True) is not True:
        raise ValueError
    checked, ignored, findings = 0, 0, []
    for item in plan["resource_changes"]:
        kind = item["type"]
        change = item["change"]
        if kind not in (S3, INGRESS):
            ignored += 1
            continue
        actions = change["actions"]
        if actions not in (["create"], ["update"], ["no-op"], ["delete"],
                           ["delete", "create"], ["create", "delete"]):
            raise ValueError
        if actions == ["delete"]:
            if change["after"] is not None:
                raise ValueError
            ignored += 1
            continue
        address = item["address"]
        values = change["after"]
        if not isinstance(address, str) or not isinstance(values, dict):
            raise ValueError
        unknown = change.get("after_unknown", {})
        fields = FLAGS if kind == S3 else (
            "ip_protocol", "cidr_ipv4", "cidr_ipv6", "from_port", "to_port")
        if not isinstance(unknown, dict) or any(unknown.get(k) for k in fields):
            raise ValueError
        checked += 1
        if kind == S3:
            if any(type(values[k]) is not bool for k in FLAGS):
                raise ValueError
            disabled = [k for k in FLAGS if not values[k]]
            if disabled:
                findings.append(dict(address=address, rule="S3-001", disabled=disabled))
        elif public_ssh(values):
            findings.append(dict(address=address, rule="NET-001"))
    if not checked:
        raise ValueError
    return dict(status="BLOCK" if findings else "PASS", checked=checked,
                ignored=ignored, findings=findings)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("plan", type=Path)
    args = parser.parse_args()
    try:
        result = evaluate(json.loads(args.plan.read_text(encoding="utf-8-sig")))
    except (OSError, ValueError, TypeError, KeyError):
        print(json.dumps(dict(status="ERROR", reason="Invalid, unknown or out-of-scope input")))
        return 2
    print(json.dumps(result, indent=2))
    return int(bool(result["findings"]))


if __name__ == "__main__":
    raise SystemExit(main())
