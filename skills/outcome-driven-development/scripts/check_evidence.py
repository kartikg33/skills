#!/usr/bin/env python3
# Copyright 2026 Kartik Gohil
# SPDX-License-Identifier: Apache-2.0
"""Verify completion claims against real execution evidence.

A prose statement such as "tests passed" is never accepted as evidence.
Only structured records with a command and an integer exit code, or a manual
record with a named reviewer and pass result, count.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import odd_common as odd  # noqa: E402

CLAIM_KINDS = {
    "tests pass": "tests",
    "test pass": "tests",
    "build succeeds": "build",
    "build passes": "build",
    "api is compatible": "contract",
    "api compatible": "contract",
    "contract compatible": "contract",
    "bug is fixed": "regression",
    "bug fixed": "regression",
    "feature works": "acceptance",
    "no regressions": "regression-suite",
}


def classify(claim: str, explicit: str = "") -> str:
    text = f"{explicit} {claim}".lower()
    for phrase, kind in CLAIM_KINDS.items():
        if phrase in text:
            return kind
    if "test" in text:
        return "tests"
    if "build" in text or "lint" in text or "compil" in text:
        return "build"
    if "contract" in text or "schema" in text or "api" in text:
        return "contract"
    if "regress" in text:
        return "regression-suite"
    return "general"


def record_kind(record: dict) -> str:
    explicit = str(record.get("kind", record.get("type", ""))).lower()
    command = str(record.get("command", "")).lower()
    if "contract" in explicit or record.get("baseline") or record.get("current"):
        return "contract"
    if "regression" in explicit:
        return "regression"
    if re.search(r"\b(pytest|jest|vitest|unittest|tox|go test|cargo test|npm test|make test)\b", command):
        return "tests"
    if re.search(r"\b(build|lint|mypy|eslint|ruff|tsc|compile)\b", command):
        return "build"
    return "general"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outcome", nargs="?", default="outcome.json")
    parser.add_argument("--evidence", help="evidence bundle JSON")
    odd.add_common_args(parser)
    args = parser.parse_args()

    result = odd.Result("check_evidence")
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

    for record in runs:
        ok, why = odd.evidence_valid(record, require_zero=False)
        if not ok and (record.get("command") or record.get("type")):
            result.fail("INVALID_EVIDENCE", f"rejected record: {why}")
            continue
        exit_code = record.get("exit_code")
        if isinstance(exit_code, int) and not isinstance(exit_code, bool) and exit_code != 0:
            result.note(
                "NONZERO_RUN_RECORDED",
                f"run exited {exit_code}; valid reproduction or failure, never passing evidence",
            )
        artifact_ok, artifact_why = odd.verify_output(record, base)
        if not artifact_ok:
            result.fail("OUTPUT_ARTIFACT_INVALID", artifact_why)

    claims: list[dict] = []
    for source in (outcome.get("claims"), bundle.get("claims") if bundle else None):
        if isinstance(source, list):
            claims.extend(c for c in source if isinstance(c, dict))
    if not claims:
        for criterion in odd.acceptance_criteria(outcome):
            status = str(criterion.get("status", "")).lower()
            if status in {"passed", "complete", "done", "verified"}:
                claims.append(
                    {
                        "claim": f"criterion {criterion.get('id')} complete",
                        "kind": "acceptance",
                        "ac_ids": [criterion.get("id")],
                    }
                )

    if not claims:
        result.warn("NO_CLAIMS", "no completion claims declared; nothing can be verified")
        odd.emit(result, args.human)
        sys.exit(result.exit_code)

    for index, claim in enumerate(claims):
        label = str(claim.get("claim", f"claim-{index}"))
        kind = classify(label, str(claim.get("kind", "")))
        wanted_ids = {str(x) for x in (claim.get("ac_ids") or []) if x}

        candidates = []
        for record in runs:
            record_ids = {str(x) for x in (record.get("ac_ids") or []) if x}
            if wanted_ids and not record_ids.intersection(wanted_ids):
                continue
            if wanted_ids and kind in {"tests", "build", "contract", "regression"}:
                candidates.append(record)
            elif record_kind(record) == kind or kind == "general":
                candidates.append(record)

        valid = [
            r for r in candidates
            if odd.evidence_valid(r)[0]
            and odd.verify_output(r, base)[0]
            and (kind != "contract" or record_kind(r) == "contract")
        ]
        if valid:
            commands = sorted({str(r.get("command", r.get("reviewer", "manual"))) for r in valid})
            result.ok(
                "CLAIM_VERIFIED",
                f"{label!r} backed by {len(valid)} record(s): {', '.join(commands)}",
                claim=label,
                kind=kind,
            )
        else:
            result.fail(
                "CLAIM_UNVERIFIED",
                f"{label!r} has no matching execution evidence (required: {kind})",
                claim=label,
                kind=kind,
            )

    result.note("EVIDENCE_POLICY", "agent-written statements are not evidence")
    odd.emit(result, args.human)
    sys.exit(result.exit_code)


if __name__ == "__main__":
    main()
