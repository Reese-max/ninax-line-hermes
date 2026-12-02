"""Count the historical matrices and rerun selected offline issue #5 fixtures."""

import argparse
import os
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--basetemp", type=Path, help="Create pytest artifacts in a new directory")
    args = parser.parse_args()
    if args.basetemp and args.basetemp.exists():
        parser.error("--basetemp must point to a new directory")
    head = subprocess.check_output(
        ["git", "rev-parse", "origin/main"], cwd=ROOT, text=True
    ).strip()
    print(f"origin/main={head}", flush=True)
    expected = {f"{group}{i:02}" for group in "ABCDEFGHIJ" for i in range(1, 6)}
    for audit in sorted((ROOT / ".github/quality-audits").glob("*-50-persona-audit-round-*.md")):
        report = audit.read_text(encoding="utf-8")
        rows = re.findall(r"^\|\s*([A-J]\d{2})\s*\|", report, re.M)
        sha = re.search(r"^- Inspected(?:/default)? product SHA: `([0-9a-f]{40})`$", report, re.M)[1]
        complete = len(rows) == len(expected) and set(rows) == expected
        print(f"{audit.name}: rows={len(rows)} unique={len(set(rows))} "
              f"complete={complete} inspected_sha={sha} matches_origin_main={sha == head}", flush=True)

    lifecycle = "tests/test_line_input_lifecycle.py"
    cases = [
        "duplicate_webhook_redelivery_creates_one_job",
        "edit_before_work_supersedes_previous_revision",
        "edit_during_work_marks_running_job_superseded",
        "out_of_order_late_event_cannot_overwrite_head",
        "edit_after_delivery_keeps_delivered_receipt",
        "restart_recovers_dedupe_revision_and_delivery_state",
    ]
    env = {
        key: value for key, value in os.environ.items()
        if key.upper() in {"PATH", "SYSTEMROOT", "SYSTEMDRIVE", "TEMP", "TMP", "TMPDIR", "USERPROFILE"}
    }
    env.update(PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1")
    command = ["pytest", "-q", "-ra", "-p", "no:cacheprovider", "tests/test_quality_audits.py",
               *(f"{lifecycle}::test_{name}" for name in cases)]
    if args.basetemp:
        command.extend(["--basetemp", str(args.basetemp.resolve())])
    if os.name == "posix":
        command.append("tests/test_metered_authorization.py")
    else:
        print("metered_fixtures=not_run (POSIX fcntl required)", flush=True)
    result = subprocess.run(command, cwd=ROOT, env=env, check=False)
    print(f"pytest_exit={result.returncode}", flush=True)
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
