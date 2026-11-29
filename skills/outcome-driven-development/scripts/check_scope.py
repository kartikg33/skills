#!/usr/bin/env python3
# Copyright 2026 Kartik Gohil
# SPDX-License-Identifier: Apache-2.0
"""Compare the working-tree diff against the declared scope.

Flags explicitly excluded files, undeclared changes, new dependencies,
public-interface edits, unexplained deletions and destructive edits.
Heuristic findings are warnings; an explicit scope violation fails.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import odd_common as odd  # noqa: E402

MANIFESTS = {
    "package.json", "pyproject.toml", "setup.cfg", "setup.py",
    "requirements.txt", "go.mod", "Cargo.toml", "Gemfile", "pom.xml",
}
DEPENDENCY_LINE = re.compile(
    r"^\s*(?:[\"'][\w@./-]+[\"']|[\w.-]+)\s*(?::|=)\s*[\"']?[<>=~^\d]"
    r"|^\s*[\w.-]+[=<>~]"
)
DESTRUCTIVE = re.compile(
    r"\brm\s+-rf\b|\bDROP\s+TABLE\b|\bDELETE\s+FROM\b|\bTRUNCATE\b"
    r"|\bchmod\s+777\b|\bshutil\.rmtree\b|\bos\.remove\b|\bunlink\s*\("
    r"|\bgit\s+clean\s+-fd\b|\bshell\s*=\s*True\b|:\s*>\s*\/"
)
PUBLIC = re.compile(
    r"\.(?:proto|d\.ts|graphql)$|openapi|/schema[s]?/|\.schema\.json$|/public/"
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outcome", nargs="?", default="outcome.json")
    parser.add_argument("--root", help="repository root (default: inferred)")
    odd.add_common_args(parser)
    args = parser.parse_args()

    result = odd.Result("check_scope")
    outcome, error = odd.load_outcome(args.outcome)
    if error:
        result.error("LOAD_FAILED", error)
        odd.emit(result, args.human)
        sys.exit(result.exit_code)

    root = Path(args.root).resolve() if args.root else odd.find_repo_root(Path(args.outcome).resolve().parent)
    inside, outside = odd.scope_patterns(outcome)
    approved_raw = outcome.get("approved_changes", [])
    if isinstance(approved_raw, dict):
        approved = {
            str(x)
            for values in approved_raw.values()
            for x in (values if isinstance(values, list) else [values])
        }
    else:
        approved = {str(x) for x in approved_raw or []}

    changes, error = odd.collect_changes(root)
    if error:
        result.warn("NO_GIT_HISTORY", f"scope comparison unavailable: {error}")
        odd.emit(result, args.human)
        sys.exit(result.exit_code)

    if not changes:
        result.note("NO_CHANGES", "no working-tree changes found")
        odd.emit(result, args.human)
        sys.exit(result.exit_code)

    in_scope = 0
    for change in changes or []:
        path = change["path"]
        is_test = odd.is_test_path(path)

        if outside and odd.matches(path, outside):
            result.fail(
                "EXPLICITLY_OUT_OF_SCOPE",
                f"{path}: file is listed in out-of-scope",
            )
        elif inside and not odd.matches(path, inside) and path not in approved:
            result.warn(
                "UNDECLARED_FILE_CHANGED",
                f"{path}: changed file is outside the declared scope",
            )
        else:
            in_scope += 1

        if change["status"] == "deleted" and path not in approved:
            result.warn("UNEXPLAINED_DELETION", f"{path}: deleted without approval record")

        if PUBLIC.search(path) and path not in approved:
            result.warn("PUBLIC_INTERFACE_CHANGED", f"{path}: public interface touched")

        if Path(path).name in MANIFESTS or Path(path).name.startswith("requirements"):
            for line in change["added"]:
                stripped = line.strip()
                if not stripped or stripped.startswith("#"):
                    continue
                if DEPENDENCY_LINE.search(stripped):
                    result.warn(
                        "DEPENDENCY_ADDED",
                        f"{path}: possible new dependency: {stripped[:100]}",
                    )

        if not is_test:
            for line in change["added"]:
                if DESTRUCTIVE.search(line):
                    result.warn(
                        "DESTRUCTIVE_CHANGE",
                        f"{path}: potentially destructive edit: {line.strip()[:100]}",
                    )

    if inside and in_scope == len(changes or []):
        result.ok("SCOPE_CLEAN", f"all {in_scope} changed file(s) are inside declared scope")
    elif not inside:
        result.warn("NO_SCOPE_DECLARED", "outcome declares no in-scope paths; cannot bound the change")

    result.note("HEURISTIC_ONLY", "dependency and destructive-change findings need human review")
    odd.emit(result, args.human)
    sys.exit(result.exit_code)


if __name__ == "__main__":
    main()
