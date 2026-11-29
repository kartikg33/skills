#!/usr/bin/env python3
# Copyright 2026 Kartik Gohil
# SPDX-License-Identifier: Apache-2.0
"""Trace every acceptance criterion to a verification method and evidence.

A criterion marked complete without a structured execution or manual
verification record is a failure, not a pass. This script never runs tests.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import odd_common as odd  # noqa: E402

CLAIMED_COMPLETE = {"passed", "pass", "complete", "completed", "done", "verified", "satisfied"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outcome", nargs="?", default="outcome.json")
    parser.add_argument("--evidence", help="evidence bundle JSON")
    odd.add_common_args(parser)
    args = parser.parse_args()

    result = odd.Result("check_acceptance")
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
    criteria = odd.acceptance_criteria(outcome)
    if not criteria:
        result.fail("NO_CRITERIA", "outcome declares no acceptance criteria")

    backed = 0
    seen: set[str] = set()
    for index, criterion in enumerate(criteria):
        cid = str(criterion.get("id", "")).strip() or f"index-{index}"
        if cid in seen:
            result.fail("DUPLICATE_CRITERION_ID", f"duplicate criterion id: {cid}")
        seen.add(cid)

        verification = criterion.get("verification")
        if not verification:
            result.fail("NO_VERIFICATION_METHOD", f"{cid}: no verification method")

        test_ref = criterion.get("test")
        if isinstance(test_ref, str) and test_ref.strip():
            candidate = Path(test_ref)
            if not candidate.is_absolute() and not (base / candidate).exists():
                candidate = Path.cwd() / candidate
            if not candidate.exists():
                result.warn(
                    "TEST_NOT_FOUND",
                    f"{cid}: referenced test does not exist: {test_ref}",
                )

        relevant = [r for r in runs if cid in [str(x) for x in (r.get("ac_ids") or [])]]
        accepted = str(criterion.get("status", "")).lower() in CLAIMED_COMPLETE
        good = [r for r in relevant if odd.evidence_valid(r)[0]]

        if good:
            backed += 1
            artifact_issue = None
            for record in good:
                ok, why = odd.verify_output(record, base)
                if not ok:
                    artifact_issue = why
                    break
            if artifact_issue:
                result.fail("OUTPUT_ARTIFACT_INVALID", f"{cid}: {artifact_issue}")
            else:
                result.ok("AC_EVIDENCED", f"{cid}: verification evidence present")
        elif accepted:
            result.fail(
                "COMPLETE_WITHOUT_EVIDENCE",
                f"{cid}: marked complete but no valid execution or manual record",
            )
        elif relevant:
            bad = odd.evidence_valid(relevant[0])[1]
            result.fail(
                "INVALID_EVIDENCE",
                f"{cid}: evidence record rejected ({bad})",
            )
        elif criterion.get("required", True):
            result.warn(
                "REQUIRED_AC_UNVERIFIED",
                f"{cid}: required criterion has no evidence yet",
            )
        else:
            result.note("OPTIONAL_AC_UNVERIFIED", f"{cid}: optional criterion unverified")

    result.note(
        "COVERAGE",
        f"{backed}/{len(criteria)} acceptance criteria have supporting evidence",
    )
    odd.emit(result, args.human)
    sys.exit(result.exit_code)


if __name__ == "__main__":
    main()
