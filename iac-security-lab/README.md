# DevSecOps · Terraform plan checks for AWS

[Português](README.pt-BR.md) · [Policy](gate.py) · [Tests](test_gate.py)

Can a pipeline distinguish a policy violation from a plan it could not evaluate? Run the same two checks against [allowed](examples/allowed.json) and [blocked](examples/blocked.json) synthetic plan excerpts. Python 3.10+ is enough. No credentials, provider downloads or infrastructure changes.

```bash
cd iac-security-lab
python3 -m unittest -v
python3 gate.py examples/allowed.json
python3 gate.py examples/blocked.json
```

The last command **should exit 1**. Compare the JSON findings with the two changed fields.

| Exit | Decision | Meaning |
| --- | --- | --- |
| 0 | PASS | At least one resource checked and no findings in scope |
| 1 | BLOCK | One or more policy violations |
| 2 | ERROR | Cannot evaluate the input, or no resources in scope |

## What to change

- **S3-001** requires all four flags on an existing `aws_s3_bucket_public_access_block` configuration. Set `block_public_policy` to true in a copy of the blocked example. Only NET-001 should remain.
- **NET-001** rejects a single IPv4 or IPv6 /0 source covering TCP port 22 on `aws_vpc_security_group_ingress_rule`, including ranges and all protocols. Replace the source with the example management subnet and rerun. Both checks should now pass.

## Boundaries

This lab reads Terraform JSON format 1.x `resource_changes[].change.after`. It skips pure deletes and other resource types. It does not detect missing S3 block resources, inline security group rules, combined CIDR coverage or effective permissions. A disabled S3 flag alone does not establish public access. Keep real plan files private. The workflow tests synthetic examples only and never deploys.

[Terraform JSON format](https://developer.hashicorp.com/terraform/internals/json-format) · [Back to portfolio](../README.md)
