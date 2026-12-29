"""Run the two external checks with Docker, without cloud credentials."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CHECKOV = "bridgecrew/checkov:3.2.495"
GITLEAKS = "ghcr.io/gitleaks/gitleaks:v8.30.1"
REQUIRED = {f"CKV_AWS_{n}" for n in range(53, 57)}
TARGET = "aws_s3_bucket_public_access_block.demo"


def run(image, *args):
    return subprocess.run(
        ["docker", "run", "--rm", "--network=none", "--cap-drop=ALL",
         "--security-opt=no-new-privileges", "-v", f"{ROOT}:/lab:ro",
         image, *args],
        capture_output=True, text=True, timeout=240, check=False,
    )


def check_report(result):
    if result.returncode not in (0, 1):
        raise ValueError("scanner error")
    report = json.loads(result.stdout)
    results = report["results"]
    if report["summary"]["parsing_errors"] or results["skipped_checks"]:
        raise ValueError("incomplete scan")
    if results["failed_checks"]:
        return 1
    passed = {row["check_id"] for row in results["passed_checks"]
              if row["resource"] == TARGET}
    if result.returncode or not REQUIRED.issubset(passed):
        raise ValueError("missing evidence")
    return 0


def main():
    try:
        leaks = run(GITLEAKS, "dir", "--redact=100", "--no-banner",
                    "--exit-code=10", "/lab")
        if leaks.returncode == 10:
            print("BLOCK: Gitleaks finding. Review locally with redaction.")
            return 1
        if leaks.returncode:
            raise ValueError("Gitleaks error")
        print("PASS: Gitleaks directory scan")
        result = run(CHECKOV, "--directory", "/lab/fixtures", "--framework",
                     "terraform", "--check", ",".join(sorted(REQUIRED)),
                     "--skip-download", "--output", "json")
        if check_report(result):
            print("BLOCK: Checkov found a policy violation")
            return 1
        print("PASS: all four Checkov S3 controls verified")
        return 0
    except (OSError, subprocess.TimeoutExpired, ValueError, KeyError, TypeError) as exc:
        print(f"ERROR: scan could not be verified ({type(exc).__name__})", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
