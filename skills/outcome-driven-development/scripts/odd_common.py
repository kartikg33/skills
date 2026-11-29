#!/usr/bin/env python3
# Copyright 2026 Kartik Gohil
# SPDX-License-Identifier: Apache-2.0
"""Shared helpers for the ODD verification scripts.

Stdlib only. Every script uses the same exit-code vocabulary and writes
JSON to stdout, human diagnostics to stderr.
"""

from __future__ import annotations

import fnmatch
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

PASS, WARN, FAIL, ERROR = 0, 1, 2, 3
LEVELS = {"pass": PASS, "warn": WARN, "fail": FAIL, "error": ERROR}

VAGUE_TERMS = (
    "tbd", "todo", "fixme", "etc.", "as needed", "appropriate",
    "should work", "improve things", "make it better", "various",
    "and so on", "<describe", "<objective", "<criterion",
)

TEST_MARKERS = (
    "test", "tests", "spec", "specs", "__tests__", "testing",
)
TEST_SUFFIXES = (
    ".test.", ".spec.", "_test.", "_spec.", "test_", "spec_",
)


class Result:
    """Collects findings and renders the common output contract."""

    def __init__(self, name: str):
        self.name = name
        self.findings: list[dict] = []

    def add(self, level: str, code: str, message: str, **extra) -> None:
        finding = {"level": level, "code": code, "message": message}
        finding.update(extra)
        self.findings.append(finding)

    def note(self, code: str, message: str, **extra) -> None:
        self.add("info", code, message, **extra)

    def ok(self, code: str, message: str, **extra) -> None:
        self.add("pass", code, message, **extra)

    def warn(self, code: str, message: str, **extra) -> None:
        self.add("warn", code, message, **extra)

    def fail(self, code: str, message: str, **extra) -> None:
        self.add("fail", code, message, **extra)

    def error(self, code: str, message: str, **extra) -> None:
        self.add("error", code, message, **extra)

    @property
    def exit_code(self) -> int:
        levels = {f["level"] for f in self.findings}
        for level in ("error", "fail", "warn"):
            if level in levels:
                return LEVELS[level]
        return PASS

    @property
    def status(self) -> str:
        return {PASS: "PASS", WARN: "WARN", FAIL: "FAIL", ERROR: "ERROR"}[
            self.exit_code
        ]

    def counts(self) -> dict:
        out = {level: 0 for level in LEVELS}
        for finding in self.findings:
            if finding["level"] in out:
                out[finding["level"]] += 1
        return out

    def to_dict(self) -> dict:
        return {
            "check": self.name,
            "status": self.status,
            "exit_code": self.exit_code,
            "counts": self.counts(),
            "findings": self.findings,
        }


def emit(result: Result, human_only: bool = False) -> None:
    """JSON on stdout, human diagnostics on stderr."""
    payload = result.to_dict()
    if human_only:
        lines = [f"[{result.status}] {result.name}"]
        for finding in result.findings:
            level = finding["level"].upper()
            lines.append(f"  {level:5} {finding['code']}: {finding['message']}")
        print("\n".join(lines))
    else:
        print(json.dumps(payload, indent=2, sort_keys=False))
    for finding in result.findings:
        if finding["level"] != "info":
            print(
                f"{finding['level'].upper()} {finding['code']}: {finding['message']}",
                file=sys.stderr,
            )


def load_json_file(path: str | Path) -> tuple[object | None, str | None]:
    try:
        with open(path, "r", encoding="utf-8") as handle:
            return json.load(handle), None
    except FileNotFoundError:
        return None, f"file not found: {path}"
    except json.JSONDecodeError as exc:
        return None, f"invalid JSON in {path}: {exc}"
    except OSError as exc:
        return None, f"cannot read {path}: {exc}"


def load_outcome(path: str | Path) -> tuple[dict | None, str | None]:
    data, error = load_json_file(path)
    if error:
        return None, error
    if not isinstance(data, dict):
        return None, f"outcome spec must be a JSON object: {path}"
    return data, None


def find_repo_root(start: str | Path | None = None) -> Path:
    here = Path(start or os.getcwd()).resolve()
    if here.is_file():
        here = here.parent
    for candidate in (here, *here.parents):
        if (candidate / ".git").exists():
            return candidate
    return here


def _run_git(root: Path, args: list[str]) -> tuple[str, str | None]:
    try:
        proc = subprocess.run(
            [
                "git", "-c", "core.quotePath=false", "--no-pager",
                "--no-optional-locks", *args,
            ],
            cwd=str(root),
            capture_output=True,
            text=True,
            check=False,
        )
    except FileNotFoundError:
        return "", "git not installed"
    except OSError as exc:
        return "", f"git failed: {exc}"
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout).strip().splitlines()
        return "", detail[0] if detail else "git command failed"
    return proc.stdout, None


def is_git_repo(root: Path) -> bool:
    _, error = _run_git(root, ["rev-parse", "--is-inside-work-tree"])
    return error is None


def changed_files(root: Path | None = None) -> tuple[list[str] | None, str | None]:
    """Files changed vs HEAD plus untracked files. None means no git."""
    root = root or find_repo_root()
    if not is_git_repo(root):
        return None, "not a git repository"
    files: set[str] = set()
    for args in (
        ["diff", "--name-only", "--no-ext-diff", "--no-textconv", "HEAD"],
        ["diff", "--cached", "--name-only", "--no-ext-diff", "--no-textconv", "HEAD"],
        ["ls-files", "--others", "--exclude-standard"],
    ):
        out, error = _run_git(root, args)
        if error:
            return None, error
        files.update(line.strip() for line in out.splitlines() if line.strip())
    return sorted(files), None


def collect_changes(root: Path | None = None) -> tuple[list[dict] | None, str | None]:
    """Return per-file added/removed lines with a coarse status."""
    root = root or find_repo_root()
    if not is_git_repo(root):
        return None, "not a git repository"

    changes: dict[str, dict] = {}

    def record(path: str, status: str, added: list[str], removed: list[str]) -> None:
        entry = changes.setdefault(
            path,
            {"path": path, "status": status, "added": [], "removed": []},
        )
        entry["added"].extend(added)
        entry["removed"].extend(removed)

    for args in (
        ["diff", "--unified=0", "--no-ext-diff", "--no-textconv", "HEAD"],
    ):
        out, error = _run_git(root, args)
        if error:
            return None, error
        current = None
        for line in out.splitlines():
            if line.startswith("diff --git "):
                current = None
            elif line.startswith("rename to "):
                current = line[len("rename to "):].strip()
            elif line.startswith("+++ "):
                value = line[4:].strip()
                if value.startswith("b/"):
                    value = value[2:]
                current = None if value == "/dev/null" else value
            elif current and line.startswith("+") and not line.startswith("+++"):
                record(current, "modified", [line[1:]], [])
            elif current and line.startswith("-") and not line.startswith("---"):
                record(current, "modified", [], [line[1:]])

    files, error = changed_files(root)
    if error:
        return None, error
    tracked_new = {c["path"] for c in changes.values()}
    for path in files or []:
        if path in tracked_new:
            continue
        full = root / path
        if not full.exists() or not full.is_file():
            if path not in changes:
                record(path, "deleted", [], [])
            continue
        try:
            content = full.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            content = []
        record(path, "added", content, [])

    return [changes[path] for path in sorted(changes)], None


def is_test_path(path: str) -> bool:
    parts = path.replace("\\", "/").lower().split("/")
    name = parts[-1]
    if any(marker in parts for marker in TEST_MARKERS):
        return True
    return any(marker in name for marker in TEST_SUFFIXES)


def _normalize_path(value: str) -> str:
    value = value.replace("\\", "/")
    if value.startswith("./"):
        value = value[2:]
    return value.lstrip("/")


def matches(path: str, patterns: list[str]) -> bool:
    normalized = _normalize_path(path)
    for pattern in patterns:
        pat = _normalize_path(str(pattern))
        if fnmatch.fnmatch(normalized, pat):
            return True
        if pat.endswith("/**"):
            base = pat[:-3]
            if normalized == base or normalized.startswith(base + "/"):
                return True
        if pat.endswith("/") and normalized.startswith(pat):
            return True
    return False


def sha256_file(path: str | Path) -> str | None:
    try:
        digest = hashlib.sha256()
        with open(path, "rb") as handle:
            for chunk in iter(lambda: handle.read(65536), b""):
                digest.update(chunk)
        return digest.hexdigest()
    except OSError:
        return None


def scope_patterns(outcome: dict) -> tuple[list[str], list[str]]:
    """Return (in_scope, out_of_scope) glob patterns."""
    raw = outcome.get("scope", [])
    inside: list[str] = []
    outside: list[str] = []
    if isinstance(raw, dict):
        inside = [str(x) for x in raw.get("in", []) or []]
        outside = [str(x) for x in raw.get("out", []) or []]
    elif isinstance(raw, list):
        inside = [str(x) for x in raw]
    elif isinstance(raw, str) and raw.strip():
        inside = [raw.strip()]
    for extra in outcome.get("out_of_scope", []) or []:
        outside.append(str(extra))
    return inside, outside


def acceptance_criteria(outcome: dict) -> list[dict]:
    criteria = outcome.get("acceptance_criteria", [])
    if not isinstance(criteria, list):
        return []
    return [c for c in criteria if isinstance(c, dict)]


def criterion_ids(outcome: dict) -> list[str]:
    return [str(c.get("id", "")) for c in acceptance_criteria(outcome) if c.get("id")]


def vague(text: object) -> bool:
    if not isinstance(text, str) or not text.strip():
        return True
    lowered = text.lower()
    return any(term in lowered for term in VAGUE_TERMS)


def valid_evidence(record: object, require_zero: bool = True) -> tuple[bool, str]:
    """Structural validation of an execution record.

    Prose assertions, booleans and bare strings are never evidence.
    """
    if not isinstance(record, dict):
        return False, "not a structured execution record"
    command = record.get("command")
    if not isinstance(command, str) or not command.strip():
        return False, "missing command"
    if command.strip().lower() in {"asserted", "n/a", "none", "claimed", "manual"}:
        return False, "command is an assertion placeholder"
    recorded_by = str(record.get("recorded_by", "")).lower()
    if recorded_by in {"agent", "agent-claim", "assertion", "prose"}:
        return False, "record attributed to an agent assertion, not an execution"
    exit_code = record.get("exit_code")
    if isinstance(exit_code, bool) or not isinstance(exit_code, int):
        return False, "exit_code missing or not an integer"
    if require_zero and exit_code != 0:
        return False, f"exit_code is {exit_code}, not 0"
    return True, "ok"


def valid_manual_evidence(record: object) -> tuple[bool, str]:
    """A manual verification record needs a named reviewer and a result."""
    if not isinstance(record, dict):
        return False, "not a structured record"
    if str(record.get("type", "")).lower() != "manual":
        return False, "not a manual verification record"
    reviewer = record.get("reviewer")
    if not isinstance(reviewer, str) or not reviewer.strip():
        return False, "manual record missing reviewer"
    result = str(record.get("result", "")).lower()
    if result not in {"pass", "passed", "ok", "accept", "accepted"}:
        return False, "manual result is not a pass"
    return True, "ok"


def evidence_valid(record: object, require_zero: bool = True) -> tuple[bool, str]:
    execution, why = valid_evidence(record, require_zero=require_zero)
    if execution:
        return True, why
    return valid_manual_evidence(record)


def verify_output(record: dict, base_dir: Path) -> tuple[bool, str]:
    """Check an optional recorded output artifact and its hash."""
    output_file = record.get("output_file")
    if not output_file:
        return True, "no output artifact declared"
    path = Path(str(output_file))
    if not path.is_absolute():
        path = base_dir / path
    digest = sha256_file(path)
    if digest is None:
        return False, f"output artifact missing: {path}"
    expected = record.get("output_sha256")
    if expected and str(expected).lower() != digest:
        return False, f"output artifact hash mismatch: {path}"
    return True, digest


def all_evidence(outcome: dict, bundle: dict | None) -> list[dict]:
    records: list[dict] = []
    for criterion in acceptance_criteria(outcome):
        inline = criterion.get("evidence", [])
        if isinstance(inline, dict):
            inline = [inline]
        for record in inline or []:
            if isinstance(record, dict):
                enriched = dict(record)
                enriched.setdefault("ac_ids", [criterion.get("id")])
                records.append(enriched)
    if bundle:
        runs = bundle.get("runs", [])
        if isinstance(runs, list):
            records.extend(r for r in runs if isinstance(r, dict))
    return records


def load_evidence_bundle(path: str | None) -> tuple[dict | None, str | None]:
    if not path:
        return None, None
    return load_json_file(path)


def add_common_args(parser) -> None:
    parser.add_argument("--human", action="store_true", help="human output only")


def finish(parser, result: Result) -> None:
    emit(result, getattr(parser, "_human", False))
    sys.exit(result.exit_code)
