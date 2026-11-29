#!/usr/bin/env python3
# Copyright 2026 Kartik Gohil
# SPDX-License-Identifier: Apache-2.0
"""Heuristic TDD discipline scan over the working-tree diff.

Warns about new logic without tests, removed assertions, and bug fixes
without regression tests. Git history cannot prove test-first order; every
finding is a warning, never a verdict.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import odd_common as odd  # noqa: E402

NEW_DEFINITION = re.compile(
    r"\b(?:def|class|function|func)\s+([A-Za-z_]\w*)"
    r"|\b(?:const|let|var|export\s+const)\s+([A-Za-z_]\w*)\s*=\s*(?:\(|function|async)"
)
ASSERTION = re.compile(
    r"\bassert(?:Equals?|True|False|Raises|That|Match)?\b"
    r"|\bexpect\s*\("
    r"|pytest\.raises"
    r"|toBe(?:Equal)?\s*\("
    r"|\.should\.\w"
)


def symbol_names(lines: list[str]) -> set[str]:
    names: set[str] = set()
    for line in lines:
        match = NEW_DEFINITION.search(line)
        if match:
            names.add(next(group for group in match.groups() if group))
    return names


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", help="repository root (default: inferred)")
    parser.add_argument("--outcome", help="outcome.json, for bug-fix classification")
    odd.add_common_args(parser)
    args = parser.parse_args()

    result = odd.Result("check_tdd")
    root = Path(args.root).resolve() if args.root else odd.find_repo_root()
    changes, error = odd.collect_changes(root)
    if error:
        result.warn("NO_GIT_HISTORY", f"TDD heuristics unavailable: {error}")
        odd.emit(result, args.human)
        sys.exit(result.exit_code)

    test_changes = [c for c in changes or [] if odd.is_test_path(c["path"])]
    source_changes = [c for c in changes or [] if not odd.is_test_path(c["path"])]
    implementation = [
        c for c in source_changes
        if c["added"] and not c["path"].lower().endswith(
            (".md", ".json", ".yaml", ".yml", ".toml", ".lock", ".txt")
        )
    ]

    test_text = "\n".join(
        line for change in test_changes for line in change["added"]
    )
    if implementation and not test_changes:
        result.warn(
            "NO_TEST_CHANGES",
            f"implementation changed in {len(implementation)} file(s) with no test changes",
        )

    for change in implementation:
        symbols = symbol_names(change["added"])
        if not symbols:
            continue
        missing = sorted(name for name in symbols if name not in test_text)
        if missing:
            result.warn(
                "NEW_LOGIC_WITHOUT_TEST",
                f"{change['path']}: new symbols not referenced by changed tests: "
                + ", ".join(missing[:8]),
            )

    for change in test_changes:
        removed = [line.strip() for line in change["removed"] if ASSERTION.search(line)]
        if removed:
            result.warn(
                "ASSERTION_REMOVED",
                f"{change['path']}: {len(removed)} assertion(s) removed: "
                + " | ".join(line[:100] for line in removed[:3]),
            )
        if change["added"] and change["removed"]:
            result.warn(
                "TEST_MODIFIED_WITH_IMPL",
                f"{change['path']}: test modified alongside implementation; "
                "verify the change strengthens, not accommodates, behaviour",
            )

    if args.outcome:
        outcome, load_error = odd.load_outcome(args.outcome)
        if load_error:
            result.warn("OUTCOME_UNREADABLE", load_error)
        else:
            kind = str(outcome.get("change_type", outcome.get("type", ""))).lower()
            if kind in {"bug", "bugfix", "fix", "defect"} and not any(
                "regression" in c["path"].lower() or "regress" in c["path"].lower()
                for c in test_changes
            ):
                result.warn(
                    "MISSING_REGRESSION_TEST",
                    "bug fix declared but no regression test appears in the diff",
                )

    result.note(
        "HEURISTIC_ONLY",
        "git history cannot prove red-green-refactor order or test quality; "
        "review findings manually",
    )
    odd.emit(result, args.human)
    sys.exit(result.exit_code)


if __name__ == "__main__":
    main()
