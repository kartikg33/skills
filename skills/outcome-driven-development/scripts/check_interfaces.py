#!/usr/bin/env python3
# Copyright 2026 Kartik Gohil
# SPDX-License-Identifier: Apache-2.0
"""Check declared interface contracts and detect contract drift.

Validates local artifacts using stdlib parsers, compares optional hashes
against a baseline, and suggests (but does not run) repository tooling.
Commands declared in the specification run only with --allow-commands.
"""

from __future__ import annotations

import argparse
import json
import shlex
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import odd_common as odd  # noqa: E402

PUBLIC_SUFFIXES = (
    ".proto", ".graphql", ".d.ts", ".openapi.json", ".schema.json",
)


def interface_path(entry: dict) -> str:
    for key in ("path", "file", "contract_file", "schema"):
        value = entry.get(key)
        if isinstance(value, str) and value.strip():
            return value
    contract = entry.get("contract")
    if isinstance(contract, str) and ("/" in contract or "." in contract):
        return contract
    return ""


def validate_artifact(path: Path, result: odd.Result, name: str) -> None:
    suffix = path.name.lower()
    if path.suffix.lower() == ".json" or suffix.endswith((".schema.json", ".openapi.json")):
        try:
            with open(path, "r", encoding="utf-8") as handle:
                json.load(handle)
        except json.JSONDecodeError as exc:
            result.fail("INVALID_JSON_CONTRACT", f"{name}: {path}: {exc}")
        except OSError as exc:
            result.fail("UNREADABLE_CONTRACT", f"{name}: {exc}")
        else:
            result.ok("CONTRACT_PARSED", f"{name}: JSON contract parses")
    elif path.suffix.lower() in {".yaml", ".yml"}:
        try:
            import yaml  # type: ignore
        except ImportError:
            result.note(
                "YAML_NOT_VALIDATED",
                f"{name}: PyYAML not installed; validate {path} with repo tooling",
            )
        else:
            try:
                with open(path, "r", encoding="utf-8") as handle:
                    yaml.safe_load(handle)
            except Exception as exc:  # noqa: BLE001 - parser errors vary by version
                result.fail("INVALID_YAML_CONTRACT", f"{name}: {exc}")
            else:
                result.ok("CONTRACT_PARSED", f"{name}: YAML contract parses")


def discover_tooling(root: Path, result: odd.Result) -> None:
    found: list[str] = []
    makefile = root / "Makefile"
    if makefile.exists():
        try:
            text = makefile.read_text(encoding="utf-8", errors="replace")
        except OSError:
            text = ""
        for target in ("test", "lint", "validate", "check", "build"):
            if f"{target}:" in text:
                found.append(f"make {target}")
    package = root / "package.json"
    if package.exists():
        data, error = odd.load_json_file(package)
        if not error and isinstance(data, dict):
            scripts = data.get("scripts", {})
            if isinstance(scripts, dict):
                for key in ("test", "lint", "typecheck", "build", "validate"):
                    if key in scripts:
                        found.append(f"npm run {key}")
    if (root / "pyproject.toml").exists() or (root / "tox.ini").exists():
        found.append("python3 -m pytest (or project test command)")
    if found:
        result.note(
            "PROJECT_TOOLING_AVAILABLE",
            "delegate verification to existing tooling: " + ", ".join(sorted(set(found))),
        )
    else:
        result.warn(
            "NO_PROJECT_TOOLING_DETECTED",
            "could not detect test/lint/build tooling; verify manually",
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outcome", nargs="?", default="outcome.json")
    parser.add_argument("--baseline", help="JSON map of interface -> expected sha256")
    parser.add_argument("--root", help="repository root (default: inferred)")
    parser.add_argument(
        "--allow-commands",
        action="store_true",
        help="explicitly authorise commands declared in interface_checks",
    )
    odd.add_common_args(parser)
    args = parser.parse_args()

    result = odd.Result("check_interfaces")
    outcome, error = odd.load_outcome(args.outcome)
    if error:
        result.error("LOAD_FAILED", error)
        odd.emit(result, args.human)
        sys.exit(result.exit_code)

    spec_dir = Path(args.outcome).resolve().parent
    root = Path(args.root).resolve() if args.root else odd.find_repo_root(spec_dir)

    declared = outcome.get("interfaces", [])
    if isinstance(declared, dict):
        declared = [
            {"name": key, **value} if isinstance(value, dict) else {"name": key, "contract": value}
            for key, value in declared.items()
        ]
    if not isinstance(declared, list):
        result.fail("MALFORMED_INTERFACES", "interfaces must be a list or object")
        declared = []
    if not declared:
        result.warn("NO_INTERFACES", "no interfaces declared")

    baseline: dict = {}
    if args.baseline:
        data, error = odd.load_json_file(args.baseline)
        if error:
            result.error("BASELINE_LOAD_FAILED", error)
        elif isinstance(data, dict):
            baseline = data
        else:
            result.error("MALFORMED_BASELINE", "baseline must be a JSON object")

    approved = {str(x) for x in outcome.get("approved_changes", []) or []}
    if isinstance(outcome.get("approved_changes"), dict):
        approved = {
            str(x)
            for key in ("interfaces", "contracts", "deletions")
            for x in (outcome["approved_changes"].get(key) or [])
        }

    for index, entry in enumerate(declared):
        if not isinstance(entry, dict):
            result.fail("MALFORMED_INTERFACE", f"interfaces[{index}] is not an object")
            continue
        name = str(entry.get("name", f"interface-{index}"))
        rel = interface_path(entry)
        if not rel:
            result.warn(
                "NO_CONTRACT_ARTIFACT",
                f"{name}: no contract file declared; compatibility cannot be checked",
            )
            continue
        candidate = Path(rel)
        if not candidate.is_absolute() and not candidate.exists():
            candidate = spec_dir / rel
        if not candidate.is_absolute() and not candidate.exists():
            candidate = root / rel
        if not candidate.exists():
            result.fail("CONTRACT_NOT_FOUND", f"{name}: missing contract artifact: {rel}")
            continue
        result.ok("CONTRACT_FOUND", f"{name}: {candidate}")
        validate_artifact(candidate, result, name)

        expected = baseline.get(name, baseline.get(rel, baseline.get(str(candidate))))
        if isinstance(expected, dict):
            expected = expected.get("sha256")
        if expected:
            digest = odd.sha256_file(candidate)
            if digest == str(expected):
                result.ok("CONTRACT_UNCHANGED", f"{name}: hash matches baseline")
            elif name in approved or rel in approved:
                result.note("APPROVED_CONTRACT_CHANGE", f"{name}: hash changed, change approved")
            else:
                result.fail(
                    "CONTRACT_DRIFT",
                    f"{name}: hash differs from baseline and change is not approved",
                )
        else:
            result.warn(
                "COMPATIBILITY_UNVERIFIED",
                f"{name}: no baseline hash; compatibility not demonstrated",
            )

    files, git_error = odd.changed_files(root)
    if git_error:
        result.warn("NO_GIT_HISTORY", f"git comparison unavailable: {git_error}")
    else:
        touched = [
            path for path in files or []
            if path.endswith(PUBLIC_SUFFIXES)
            or "openapi" in path.lower()
            or "schema" in path.lower()
        ]
        for path in touched:
            result.warn("PUBLIC_CONTRACT_CHANGED", f"interface artifact modified: {path}")

    discover_tooling(root, result)

    checks = outcome.get("interface_checks", [])
    if isinstance(checks, list) and checks:
        if not args.allow_commands:
            result.note(
                "COMMANDS_INERT",
                f"{len(checks)} interface_check(s) declared but not run; "
                "pass --allow-commands to authorise execution",
            )
        else:
            for index, check in enumerate(checks):
                if not isinstance(check, dict):
                    result.warn("MALFORMED_CHECK", f"interface_checks[{index}] ignored")
                    continue
                label = str(check.get("name", f"interface-check-{index}"))
                command = check.get("command")
                if not isinstance(command, str) or not command.strip():
                    result.fail("NO_CHECK_COMMAND", f"{label}: no command")
                    continue
                try:
                    argv = shlex.split(command)
                except ValueError as exc:
                    result.fail("BAD_CHECK_COMMAND", f"{label}: {exc}")
                    continue
                try:
                    proc = subprocess.run(
                        argv, cwd=str(root), capture_output=True, text=True, check=False
                    )
                except OSError as exc:
                    result.fail("CHECK_FAILED_TO_RUN", f"{label}: {exc}")
                    continue
                tail = (proc.stdout + proc.stderr).strip().splitlines()
                detail = tail[-1] if tail else ""
                if proc.returncode == 0:
                    result.ok("INTERFACE_CHECK_PASSED", f"{label}: exit 0 {detail}")
                else:
                    result.fail(
                        "INTERFACE_CHECK_FAILED",
                        f"{label}: exit {proc.returncode} {detail}",
                    )

    odd.emit(result, args.human)
    sys.exit(result.exit_code)


if __name__ == "__main__":
    main()
