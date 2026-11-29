#!/usr/bin/env python3
# Copyright 2026 Kartik Gohil
# SPDX-License-Identifier: Apache-2.0
"""Validate that an outcome specification carries the necessary intent.

Checks presence and structure, not quality. Vague or placeholder content is
flagged as a warning; missing required sections fail. Accepts outcome.json
or a Markdown specification with the conventional headings.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import odd_common as odd  # noqa: E402

REQUIRED_JSON = ("objective", "acceptance_criteria", "scope", "verification", "interfaces")
HEADINGS = {
    "objective": r"^#{1,3}\s*objective\b",
    "acceptance_criteria": r"^#{1,3}\s*acceptance criteria\b",
    "scope": r"^#{1,3}\s*(scope|constraints)\b",
    "verification": r"^#{1,3}\s*verification\b",
    "interfaces": r"^#{1,3}\s*interfaces\b",
}


def validate_json(outcome: dict, result: odd.Result) -> None:
    if not str(outcome.get("name", "")).strip():
        result.fail("MISSING_NAME", "specification has no name")

    objective = outcome.get("objective")
    if objective is None or (isinstance(objective, str) and not objective.strip()):
        result.fail("MISSING_OBJECTIVE", "objective is missing or empty")
    elif odd.vague(objective):
        result.warn("VAGUE_OBJECTIVE", "objective contains placeholder or vague wording")

    criteria = outcome.get("acceptance_criteria")
    if not isinstance(criteria, list) or not criteria:
        result.fail("MISSING_CRITERIA", "acceptance_criteria must be a non-empty list")
    else:
        seen: set[str] = set()
        for index, criterion in enumerate(criteria):
            label = f"acceptance_criteria[{index}]"
            if not isinstance(criterion, dict):
                result.fail("MALFORMED_CRITERION", f"{label} is not an object")
                continue
            cid = str(criterion.get("id", "")).strip()
            if not cid:
                result.fail("MISSING_CRITERION_ID", f"{label} has no stable id")
            elif cid in seen:
                result.fail("DUPLICATE_CRITERION_ID", f"duplicate criterion id: {cid}")
            elif not re.fullmatch(r"AC-\d+", cid):
                result.warn("NONSTANDARD_CRITERION_ID", f"{cid}: expected AC-<number>")
            seen.add(cid)
            if odd.vague(criterion.get("description")):
                result.warn(
                    "VAGUE_CRITERION",
                    f"{cid or label}: description missing or vague",
                )
            if not criterion.get("verification"):
                result.warn(
                    "NO_VERIFICATION_METHOD",
                    f"{cid or label}: no verification method declared",
                )

    inside, outside = odd.scope_patterns(outcome)
    if not inside and not outcome.get("constraints"):
        result.fail("MISSING_SCOPE_OR_CONSTRAINTS", "no scope or constraints declared")
    elif not inside:
        result.warn("EMPTY_SCOPE", "no in-scope paths declared")
    if not outside:
        result.note(
            "NO_EXPLICIT_OUT_OF_SCOPE",
            "no explicit out-of-scope list; scope checker will warn on undeclared files",
        )

    verification = outcome.get("verification")
    if verification is None or (
        isinstance(verification, (str, list, dict)) and not verification
    ):
        result.fail("MISSING_VERIFICATION", "no verification approach declared")
    elif isinstance(verification, str) and odd.vague(verification):
        result.warn("VAGUE_VERIFICATION", "verification approach contains vague wording")
    elif isinstance(verification, dict) and odd.vague(verification.get("approach")):
        result.warn("VAGUE_VERIFICATION", "verification.approach contains vague wording")

    interfaces = outcome.get("interfaces")
    if interfaces is None:
        result.fail("MISSING_INTERFACES", "no interface contracts declared")
    elif isinstance(interfaces, list) and not interfaces:
        result.warn(
            "EMPTY_INTERFACES",
            "interfaces is empty; confirm no interface is affected",
        )
    elif not isinstance(interfaces, (list, dict)):
        result.fail("MALFORMED_INTERFACES", "interfaces must be a list or object")

    if "interface_checks" in outcome and not outcome.get("allow_command_execution"):
        result.note(
            "INERT_COMMANDS",
            "interface_checks are inert unless check_interfaces.py --allow-commands is passed",
        )


def validate_markdown(text: str, result: odd.Result) -> None:
    for key, pattern in HEADINGS.items():
        if not re.search(pattern, text, flags=re.IGNORECASE | re.MULTILINE):
            level = "fail" if key != "interfaces" else "warn"
            getattr(result, level)(
                "MISSING_SECTION" if level == "fail" else "NO_INTERFACE_SECTION",
                f"no '{key.replace('_', ' ')}' section found",
            )
    if odd.vague(text):
        result.warn("VAGUE_SPEC", "specification still contains placeholder wording")
    criteria = re.findall(r"^\s*[-*]\s*(?:\[[ xX]\]\s*)?(AC-\d+)\b", text, re.MULTILINE)
    if not criteria:
        result.warn("NO_STABLE_IDS", "no AC-<number> identifiers found in criteria")
    elif len(criteria) != len(set(criteria)):
        result.fail("DUPLICATE_CRITERION_ID", "duplicate criterion ids in specification")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", nargs="?", default="outcome.json")
    odd.add_common_args(parser)
    args = parser.parse_args()

    result = odd.Result("validate_spec")
    path = Path(args.spec)
    if path.suffix.lower() in {".md", ".markdown"}:
        try:
            text = path.read_text(encoding="utf-8")
        except OSError as exc:
            result.error("READ_FAILED", str(exc))
            odd.emit(result, args.human)
            sys.exit(result.exit_code)
        validate_markdown(text, result)
    else:
        outcome, error = odd.load_outcome(path)
        if error:
            result.error("LOAD_FAILED", error)
        else:
            validate_json(outcome, result)
            if result.exit_code == odd.PASS:
                result.ok(
                    "SPEC_READY",
                    f"{outcome.get('name')}: required intent sections present",
                )

    odd.emit(result, args.human)
    sys.exit(result.exit_code)


if __name__ == "__main__":
    main()
