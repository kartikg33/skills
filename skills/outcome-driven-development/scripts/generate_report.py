#!/usr/bin/env python3
# Copyright 2026 Kartik Gohil
# SPDX-License-Identifier: Apache-2.0
"""Build the evidence trail and definition-of-done gate for an outcome.

Aggregates saved check results and evidence records. Separates claimed
completion from evidence-backed completion; WARN and FAIL are never
rendered as PASS.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import odd_common as odd  # noqa: E402
import check_evidence as ce  # noqa: E402

DRIFT_QUESTIONS = (
    "Are we still solving the original problem?",
    "Have we introduced work that does not contribute to the outcome?",
    "Have requirements silently changed?",
    "Are we optimising implementation details instead of user value?",
)


def ac_status(criterion: dict, runs: list[dict], base: Path) -> str:
    cid = str(criterion.get("id", ""))
    relevant = [r for r in runs if cid in [str(x) for x in (r.get("ac_ids") or [])]]
    good = [r for r in relevant if odd.evidence_valid(r)[0]]
    if good and all(odd.verify_output(r, base)[0] for r in good):
        return "verified"
    if relevant:
        return "failed"
    if str(criterion.get("status", "")).lower() in {
        "passed", "pass", "complete", "completed", "done", "verified", "satisfied"
    }:
        return "claimed-only"
    return "unverified" if criterion.get("required", True) else "optional-unverified"


def table(headers: list[str], rows: list[list[str]]) -> str:
    if not rows:
        return "_None recorded._"
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    lines.extend("| " + " | ".join(str(cell) for cell in row) + " |" for row in rows)
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outcome", nargs="?", default="outcome.json")
    parser.add_argument("--evidence", help="evidence bundle JSON")
    parser.add_argument("--checks-dir", help="directory of saved check result JSON files")
    parser.add_argument("--check", action="append", default=[], help="individual check result JSON")
    parser.add_argument("--out", help="write Markdown report to this path")
    odd.add_common_args(parser)
    args = parser.parse_args()

    result = odd.Result("generate_report")
    outcome, error = odd.load_outcome(args.outcome)
    if error:
        result.error("LOAD_FAILED", error)
        odd.emit(result, args.human)
        sys.exit(result.exit_code)

    bundle, error = odd.load_evidence_bundle(args.evidence)
    if error:
        result.error("EVIDENCE_LOAD_FAILED", error)
        odd.emit(result, args.human)
        sys.exit(result.exit_code)

    base = Path(args.outcome).resolve().parent
    runs = odd.all_evidence(outcome, bundle)

    check_paths: list[Path] = [Path(p) for p in args.check]
    if args.checks_dir:
        directory = Path(args.checks_dir)
        if directory.is_dir():
            check_paths.extend(sorted(directory.glob("*.json")))
        else:
            result.warn("CHECKS_DIR_MISSING", f"not a directory: {directory}")
    check_results: list[dict] = []
    for path in check_paths:
        data, load_error = odd.load_json_file(path)
        if load_error:
            result.warn("CHECK_UNREADABLE", f"{path}: {load_error}")
        elif isinstance(data, dict) and "check" in data:
            check_results.append(data)
        else:
            result.warn("NOT_A_CHECK_RESULT", f"{path}: missing 'check' field")
    if not check_results:
        result.warn("NO_CHECK_RESULTS", "no check results supplied; completion cannot be gated")

    criteria = odd.acceptance_criteria(outcome)
    statuses: list[dict] = []
    for criterion in criteria:
        statuses.append(
            {
                "id": str(criterion.get("id", "")),
                "description": str(criterion.get("description", "")),
                "verification": str(criterion.get("verification", "")),
                "status": ac_status(criterion, runs, base),
                "required": bool(criterion.get("required", True)),
            }
        )

    claimed = [
        c for c in outcome.get("claims", []) if isinstance(c, dict)
    ] + [
        c for c in (bundle.get("claims", []) if bundle else []) if isinstance(c, dict)
    ]
    claimed_rows = [
        [str(c.get("claim", "")), str(c.get("status", "asserted"))] for c in claimed
    ]
    backed_rows = [
        [
            str(r.get("command", r.get("reviewer", "manual"))),
            str(r.get("exit_code", "n/a")),
            str(r.get("output_file", "")),
            ", ".join(str(x) for x in (r.get("ac_ids") or [])),
        ]
        for r in runs
        if odd.evidence_valid(r)[0]
    ]

    tests = [r for r in runs if ce.record_kind(r) == "tests" and odd.evidence_valid(r)[0]]
    build = [r for r in runs if ce.record_kind(r) == "build" and odd.evidence_valid(r)[0]]
    contracts = [r for r in runs if ce.record_kind(r) == "contract" and odd.evidence_valid(r)[0]]

    outstanding: list[str] = []
    unverified: list[str] = []
    gate = "PASS"

    for check in check_results:
        status = str(check.get("status", "ERROR")).upper()
        name = str(check.get("check", "unknown"))
        if status in {"FAIL", "ERROR"}:
            outstanding.append(f"{name}: {status}")
            gate = "FAIL"
        elif status == "WARN":
            unverified.append(f"{name}: warnings require review")
            if gate != "FAIL":
                gate = "WARN"
        for finding in check.get("findings", []):
            if finding.get("level") in {"fail", "error"}:
                outstanding.append(f"{name}/{finding.get('code')}: {finding.get('message')}")
                gate = "FAIL"

    for row in statuses:
        cid = row["id"] or "unnamed"
        if row["status"] in {"failed", "claimed-only"}:
            outstanding.append(f"{cid}: {row['status']}")
            gate = "FAIL"
        elif row["status"] == "unverified":
            unverified.append(f"{cid}: required criterion has no evidence")
            if gate != "FAIL":
                gate = "WARN"

    if not runs:
        unverified.append("no execution evidence recorded")
        if gate == "PASS":
            gate = "WARN"

    drift = outcome.get("drift_review", {})
    drift_rows = [
        [question, str(drift.get(str(index), "unanswered"))]
        for index, question in enumerate(DRIFT_QUESTIONS, start=1)
    ]

    check_rows = [
        [
            str(c.get("check")),
            str(c.get("status")),
            str(c.get("counts", {}).get("fail", 0)),
            str(c.get("counts", {}).get("warn", 0)),
        ]
        for c in check_results
    ]

    lines = [
        f"# Verification report: {outcome.get('name', 'unnamed outcome')}",
        "",
        f"**Definition of done:** {gate}",
        "",
        "## Outcome",
        "",
        str(outcome.get("objective", "_No objective declared._")),
        "",
        "## Acceptance criteria",
        "",
        table(
            ["ID", "Criterion", "Verification", "Status"],
            [[s["id"], s["description"], s["verification"], s["status"]] for s in statuses],
        ),
        "",
        "## Claimed versus evidence-backed",
        "",
        "### Claimed completion (statements only)",
        "",
        table(["Claim", "Declared status"], claimed_rows),
        "",
        "### Evidence-backed completion (execution records)",
        "",
        table(["Command or reviewer", "Exit code", "Artifact", "AC"], backed_rows),
        "",
        "## Tests executed",
        "",
        table(
            ["Command", "Exit code", "AC"],
            [
                [
                    str(r.get("command")),
                    str(r.get("exit_code")),
                    ", ".join(str(x) for x in (r.get("ac_ids") or [])),
                ]
                for r in tests
            ],
        ),
        "",
        "## Interface, build and lint checks",
        "",
        table(
            ["Category", "Command", "Exit code"],
            [
                [label, str(r.get("command")), str(r.get("exit_code"))]
                for label, group in (("interface", contracts), ("build/lint", build))
                for r in group
            ],
        ),
        "",
        "## Outstanding failures",
        "",
        table(["Failure"], [[item] for item in outstanding]),
        "",
        "## Unverified requirements",
        "",
        table(["Item"], [[item] for item in unverified]),
        "",
        "## Drift review",
        "",
        table(["Question", "Answer"], drift_rows),
        "",
        "## Check results",
        "",
        table(["Check", "Status", "Fail", "Warn"], check_rows),
        "",
        "## Limitations",
        "",
        "Static checks expose gaps; they cannot prove intent, test-first order, or user value.",
        "Manual verification and human acceptance remain necessary where recorded above.",
        "",
    ]

    report = "\n".join(lines)
    if args.out:
        try:
            Path(args.out).write_text(report, encoding="utf-8")
        except OSError as exc:
            result.error("WRITE_FAILED", str(exc))
            gate = "ERROR"

    if gate == "FAIL":
        result.fail("GATE_FAIL", "required acceptance or verification checks failed")
    elif gate == "WARN":
        result.warn("GATE_WARN", "checks incomplete or manually verified; review required")
    elif gate == "ERROR":
        result.error("GATE_ERROR", "report could not be produced")
    else:
        result.ok("GATE_PASS", "all required checks are evidence-backed")

    payload = result.to_dict()
    payload.update(
        {
            "name": outcome.get("name"),
            "gate": gate,
            "acceptance_criteria": statuses,
            "claimed": claimed_rows,
            "evidence_backed": backed_rows,
            "tests_executed": len(tests),
            "build_lint_executed": len(build),
            "interface_checks_recorded": len(contracts),
            "outstanding_failures": outstanding,
            "unverified_requirements": unverified,
            "report": args.out,
        }
    )

    if args.human:
        print(report)
        print(f"[{result.status}] definition of done")
    else:
        print(json.dumps(payload, indent=2))
    for finding in result.findings:
        print(
            f"{finding['level'].upper()} {finding['code']}: {finding['message']}",
            file=sys.stderr,
        )
    sys.exit(result.exit_code)


if __name__ == "__main__":
    main()
