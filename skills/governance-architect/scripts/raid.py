#!/usr/bin/env python3
# Copyright 2026 Kartik Gohil
# SPDX-License-Identifier: Apache-2.0
"""Validate, analyse, report and exchange a linked RAID dataset.

RAID is an interconnected dataset: risks, assumptions, issues and dependencies
carry explicit relationships to each other and to governance decisions,
controls, actions and evidence. CSV is an exchange view, not the source of truth.

Stdlib only. JSON goes to stdout; diagnostics go to stderr with --human.
Exit codes: 0 pass, 1 warning, 2 fail, 3 input error.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

PASS, WARN, FAIL, ERROR = 0, 1, 2, 3
LEVEL_EXIT = {"pass": PASS, "info": PASS, "warn": WARN, "fail": FAIL, "error": ERROR}

TYPES = {"risk", "assumption", "issue", "dependency"}
PREFIX = {"risk": "RSK", "assumption": "ASM", "issue": "ISS", "dependency": "DEP"}
ENTRY_STATUSES = {"open", "monitoring", "accepted", "invalidated", "closed"}
OPEN_STATUSES = {"open", "monitoring"}
EXPOSED_STATUSES = {"open", "monitoring", "invalidated"}
ACTION_STATUSES = {"open", "in_progress", "done", "closed"}
DECISION_STATUSES = {"open", "made", "closed"}
LABELS = {"Verified", "Reported", "Assumed"}
TIERS = {"L", "S", "E", "C"}
RELATIONSHIP_KINDS = {
    "contributes_to",
    "increases_likelihood",
    "invalidates",
    "requires_escalation",
    "requires_decision",
    "related_to",
}
GENERIC_OWNERS = {
    "agent", "ai", "supplier", "suppliers", "committee", "management",
    "the business", "department", "team", "tbd", "todo", "unassigned",
    "none", "n/a", "unknown",
}
PLACEHOLDERS = {"", "tbd", "todo", "n/a", "none", "unknown", "<describe>", "fixme"}


class Result:
    """Common finding collector and output contract."""

    def __init__(self, check: str):
        self.check = check
        self.findings: list[dict[str, Any]] = []

    def add(self, level: str, code: str, message: str, **extra: Any) -> None:
        finding: dict[str, Any] = {"level": level, "code": code, "message": message}
        finding.update(extra)
        self.findings.append(finding)

    def info(self, code: str, message: str, **extra: Any) -> None:
        self.add("info", code, message, **extra)

    def ok(self, code: str, message: str, **extra: Any) -> None:
        self.add("pass", code, message, **extra)

    def warn(self, code: str, message: str, **extra: Any) -> None:
        self.add("warn", code, message, **extra)

    def fail(self, code: str, message: str, **extra: Any) -> None:
        self.add("fail", code, message, **extra)

    def error(self, code: str, message: str, **extra: Any) -> None:
        self.add("error", code, message, **extra)

    @property
    def exit_code(self) -> int:
        levels = {f["level"] for f in self.findings}
        return max((LEVEL_EXIT[level] for level in levels if level in LEVEL_EXIT), default=PASS)

    @property
    def status(self) -> str:
        return {PASS: "PASS", WARN: "WARN", FAIL: "FAIL", ERROR: "ERROR"}[self.exit_code]

    def to_dict(self) -> dict[str, Any]:
        return {
            "check": self.check,
            "status": self.status,
            "exit_code": self.exit_code,
            "findings": self.findings,
        }


def emit(result: Result, human: bool = False) -> None:
    if human:
        print(f"[{result.status}] {result.check}")
        for finding in result.findings:
            print(
                f"  {finding['level'].upper():5} {finding['code']}: {finding['message']}"
            )
    else:
        print(json.dumps(result.to_dict(), indent=2, sort_keys=False))
    for finding in result.findings:
        if finding["level"] in {"warn", "fail", "error"}:
            print(
                f"{finding['level'].upper()} {finding['code']}: {finding['message']}",
                file=sys.stderr,
            )


def load_json(path: str | Path) -> tuple[dict[str, Any] | None, str | None]:
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except FileNotFoundError:
        return None, f"file not found: {path}"
    except json.JSONDecodeError as exc:
        return None, f"invalid JSON in {path}: {exc}"
    except OSError as exc:
        return None, f"cannot read {path}: {exc}"
    if not isinstance(data, dict):
        return None, f"RAID dataset must be a JSON object: {path}"
    return data, None


def blank(value: Any) -> bool:
    if not isinstance(value, str):
        return True
    return value.strip().lower() in PLACEHOLDERS


def named_human(value: Any) -> bool:
    return (
        isinstance(value, str)
        and not blank(value)
        and value.strip().lower() not in GENERIC_OWNERS
    )


def valid_date(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    try:
        date.fromisoformat(value)
        return True
    except ValueError:
        return False


def valid_score(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and 1 <= value <= 5


def string_list(value: Any) -> bool:
    return isinstance(value, list) and all(isinstance(item, str) and not blank(item) for item in value)


def split_list(value: str | None) -> list[str]:
    if not value:
        return []
    return [part.strip() for part in value.split("|") if part.strip()]


def parse_bool(value: str | None) -> bool:
    return (value or "").strip().lower() in {"true", "yes", "1"}


def parse_int(value: str | None) -> int | None:
    try:
        return int(value) if value not in (None, "") else None
    except ValueError:
        return None


def validate_dataset(data: dict[str, Any]) -> Result:
    result = Result("validate_raid")
    seen: dict[str, str] = {}

    def claim_id(item_id: Any, kind: str) -> bool:
        if blank(item_id) or not isinstance(item_id, str):
            result.fail("MISSING_ID", f"{kind} has no stable id")
            return False
        if item_id in seen:
            result.fail("DUPLICATE_ID", f"duplicate id: {item_id}")
            return False
        seen[item_id] = kind
        return True

    if data.get("schema_version") != "1.0":
        result.fail("SCHEMA_VERSION", "schema_version must be '1.0'")
    if blank(data.get("name")):
        result.fail("MISSING_NAME", "dataset has no name")

    entries = data.get("entries")
    if not isinstance(entries, list) or not entries:
        result.fail("MISSING_ENTRIES", "entries must be a non-empty list")
        return result

    entry_ids: set[str] = set()

    for index, entry in enumerate(entries):
        label = f"entries[{index}]"
        if not isinstance(entry, dict):
            result.fail("MALFORMED_ENTRY", f"{label} is not an object")
            continue
        entry_id = entry.get("id")
        entry_type = entry.get("type")
        if entry_type not in TYPES:
            result.fail("INVALID_TYPE", f"{label}: invalid type {entry_type!r}")
            continue
        expected = re.compile(rf"^{PREFIX[entry_type]}-\d+$")
        if claim_id(entry_id, "entry") and not expected.fullmatch(str(entry_id)):
            result.fail(
                "BAD_ENTRY_ID",
                f"{entry_id}: expected {PREFIX[entry_type]}-<number>",
            )
        if isinstance(entry_id, str):
            entry_ids.add(entry_id)

        for field in ("title", "statement", "status", "label"):
            if blank(entry.get(field)):
                result.fail("MISSING_FIELD", f"{entry_id or label}: missing {field}")
        if entry.get("status") not in ENTRY_STATUSES:
            result.fail("INVALID_STATUS", f"{entry_id}: invalid status {entry.get('status')!r}")
        if entry.get("label") not in LABELS:
            result.fail("INVALID_LABEL", f"{entry_id}: invalid evidence label {entry.get('label')!r}")
        if not named_human(entry.get("accountable_owner")):
            result.fail("NO_ACCOUNTABLE_HUMAN", f"{entry_id}: accountable_owner is not a named human")
        if not valid_score(entry.get("impact")):
            result.fail("INVALID_IMPACT", f"{entry_id}: impact must be an integer 1-5")
        if not valid_score(entry.get("likelihood")):
            result.fail("INVALID_LIKELIHOOD", f"{entry_id}: likelihood must be an integer 1-5")
        if entry.get("tier") not in TIERS:
            result.fail("INVALID_TIER", f"{entry_id}: tier must be L, S, E or C")
        if not isinstance(entry.get("material"), bool):
            result.fail("INVALID_MATERIAL", f"{entry_id}: material must be true or false")
        if entry.get("material") and blank(entry.get("governance_implication")):
            result.fail(
                "MISSING_GOVERNANCE_IMPLICATION",
                f"{entry_id}: material entry has no governance implication",
            )
        if entry.get("due") and not valid_date(entry.get("due")):
            result.fail("INVALID_DUE_DATE", f"{entry_id}: due must be YYYY-MM-DD")
        for field in (
            "objectives", "requirements", "controls", "decisions",
            "actions", "closure_evidence",
        ):
            links = entry.get(field, [])
            if links and not string_list(links):
                result.fail("INVALID_LINKS", f"{entry_id}: {field} must be a list of ids")
        if entry.get("status") == "closed" and not string_list(entry.get("closure_evidence")):
            result.fail("UNCLOSED_EVIDENCE", f"{entry_id}: closed entry has no closure evidence")

    relationships = data.get("relationships", [])
    if not isinstance(relationships, list):
        result.fail("INVALID_RELATIONSHIPS", "relationships must be a list")
        relationships = []
    relationship_pairs: set[tuple[str, str, str]] = set()
    for index, relationship in enumerate(relationships):
        label = f"relationships[{index}]"
        if not isinstance(relationship, dict):
            result.fail("MALFORMED_RELATIONSHIP", f"{label} is not an object")
            continue
        rel_id = relationship.get("id")
        if claim_id(rel_id, "relationship") and not re.fullmatch(r"RL-\d+", str(rel_id)):
            result.fail("BAD_RELATIONSHIP_ID", f"{rel_id}: expected RL-<number>")
        source = relationship.get("from")
        target = relationship.get("to")
        if source not in entry_ids or target not in entry_ids:
            result.fail("UNKNOWN_RELATIONSHIP_END", f"{rel_id}: from/to must reference RAID entries")
        if source == target:
            result.fail("SELF_RELATIONSHIP", f"{rel_id}: relationship cannot reference itself")
        if relationship.get("kind") not in RELATIONSHIP_KINDS:
            result.fail("INVALID_RELATIONSHIP_KIND", f"{rel_id}: invalid kind {relationship.get('kind')!r}")
        if blank(relationship.get("rationale")):
            result.fail("NO_RATIONALE", f"{rel_id}: relationship has no rationale")
        if relationship.get("label") not in LABELS:
            result.fail("INVALID_LABEL", f"{rel_id}: invalid evidence label {relationship.get('label')!r}")
        pair = (str(source), str(target), str(relationship.get("kind")))
        if pair in relationship_pairs:
            result.fail("DUPLICATE_RELATIONSHIP", f"{rel_id}: duplicate relationship {pair}")
        relationship_pairs.add(pair)

    actions = data.get("actions", [])
    if not isinstance(actions, list):
        result.fail("INVALID_ACTIONS", "actions must be a list")
        actions = []
    for index, action in enumerate(actions):
        label = f"actions[{index}]"
        if not isinstance(action, dict):
            result.fail("MALFORMED_ACTION", f"{label} is not an object")
            continue
        action_id = action.get("id")
        if claim_id(action_id, "action") and not re.fullmatch(r"ACT-\d+", str(action_id)):
            result.fail("BAD_ACTION_ID", f"{action_id}: expected ACT-<number>")
        for field in ("action", "owner", "status"):
            if blank(action.get(field)):
                result.fail("MISSING_FIELD", f"{action_id or label}: missing {field}")
        if not named_human(action.get("owner")):
            result.fail("NO_ACTION_OWNER", f"{action_id}: owner is not a named human")
        if action.get("status") not in ACTION_STATUSES:
            result.fail("INVALID_STATUS", f"{action_id}: invalid status {action.get('status')!r}")
        if action.get("due") and not valid_date(action.get("due")):
            result.fail("INVALID_DUE_DATE", f"{action_id}: due must be YYYY-MM-DD")
        evidence = action.get("evidence", [])
        if evidence and not string_list(evidence):
            result.fail("INVALID_LINKS", f"{action_id}: evidence must be a list of ids")

    decisions = data.get("decisions", [])
    if not isinstance(decisions, list):
        result.fail("INVALID_DECISIONS", "decisions must be a list")
        decisions = []
    for index, decision in enumerate(decisions):
        label = f"decisions[{index}]"
        if not isinstance(decision, dict):
            result.fail("MALFORMED_DECISION", f"{label} is not an object")
            continue
        decision_id = decision.get("id")
        if claim_id(decision_id, "decision") and not re.fullmatch(r"DEC-\d+", str(decision_id)):
            result.fail("BAD_DECISION_ID", f"{decision_id}: expected DEC-<number>")
        for field in ("decision", "decider", "status"):
            if blank(decision.get(field)):
                result.fail("MISSING_FIELD", f"{decision_id or label}: missing {field}")
        if not named_human(decision.get("decider")):
            result.fail("NO_DECIDER", f"{decision_id}: decider is not a named human")
        if decision.get("status") not in DECISION_STATUSES:
            result.fail("INVALID_STATUS", f"{decision_id}: invalid status {decision.get('status')!r}")
        evidence = decision.get("evidence", [])
        if evidence and not string_list(evidence):
            result.fail("INVALID_LINKS", f"{decision_id}: evidence must be a list of ids")

    if not any(f["level"] in {"fail", "error"} for f in result.findings):
        result.ok("RAID_READY", f"{len(entries)} RAID entries validated with linked governance data")
    return result


def analyse_dataset(data: dict[str, Any], as_of: str) -> Result:
    result = Result("analyse_raid")
    validation = validate_dataset(data)
    if validation.exit_code >= FAIL:
        for finding in validation.findings:
            if finding["level"] in {"fail", "error"}:
                result.add(finding["level"], finding["code"], finding["message"])
        return result

    entries = {entry["id"]: entry for entry in data["entries"]}
    relationships = data.get("relationships", [])

    by_kind: dict[str, list[dict[str, Any]]] = {}
    for relationship in relationships:
        by_kind.setdefault(str(relationship.get("kind")), []).append(relationship)

    contributing = {
        rel["from"]: rel for rel in by_kind.get("contributes_to", [])
        if entries[rel["from"]]["type"] == "dependency"
        and entries[rel["to"]]["type"] == "issue"
    }
    escalating = {
        rel["from"] for rel in by_kind.get("increases_likelihood", [])
        if entries[rel["to"]]["type"] == "risk"
    }
    for source, dependency_link in contributing.items():
        issue = dependency_link["to"]
        if issue not in escalating:
            continue
        risk_links = [
            rel["to"] for rel in by_kind.get("increases_likelihood", [])
            if rel["from"] == issue and entries[rel["to"]]["type"] == "risk"
        ]
        for risk in risk_links:
            assumptions = [
                rel["to"] for rel in by_kind.get("invalidates", [])
                if rel["from"] == risk and entries[rel["to"]]["type"] == "assumption"
            ]
            result.info(
                "RISK_CHAIN",
                f"{source} -> {issue} -> {risk} forms a dependency-to-risk chain"
                + (f" invalidating {', '.join(assumptions)}" if assumptions else ""),
                entries=[source, issue, risk, *assumptions],
            )

    for relationship in by_kind.get("invalidates", []):
        if entries[relationship["to"]]["type"] == "assumption":
            result.info(
                "ASSUMPTION_INVALIDATED",
                f"{relationship['from']} invalidates assumption {relationship['to']}",
                entries=[relationship["from"], relationship["to"]],
            )
    for entry in data["entries"]:
        if entry["type"] == "assumption" and entry["status"] == "invalidated":
            result.info(
                "ASSUMPTION_INVALIDATED",
                f"{entry['id']} is marked invalidated; reassess decisions based on it",
                entries=[entry["id"]],
            )

    for relationship in by_kind.get("requires_escalation", []):
        result.info(
            "ESCALATION_REQUIRED",
            f"{relationship['from']} requires escalation via {relationship['to']}",
            entries=[relationship["from"], relationship["to"]],
        )
    for entry in data["entries"]:
        if (
            entry.get("material")
            and entry.get("tier") in {"E", "C"}
            and entry.get("status") not in {"closed", "accepted"}
        ):
            result.info(
                "ESCALATION_CANDIDATE",
                f"{entry['id']} is material Tier {entry['tier']}; confirm escalation authority",
                entries=[entry["id"]],
            )

    for relationship in by_kind.get("requires_decision", []):
        result.info(
            "DECISION_REQUIRED",
            f"{relationship['from']} requires a decision affecting {relationship['to']}",
            entries=[relationship["from"], relationship["to"]],
        )
    open_decisions = {d["id"] for d in data.get("decisions", []) if d["status"] == "open"}
    for entry in data["entries"]:
        for decision_id in entry.get("decisions", []):
            if decision_id in open_decisions:
                result.info(
                    "DECISION_REQUIRED",
                    f"{entry['id']} links to open decision {decision_id}",
                    entries=[entry["id"]],
                    decisions=[decision_id],
                )

    for action in data.get("actions", []):
        due = action.get("due")
        if due and action["status"] not in {"done", "closed"} and due < as_of:
            result.info(
                "OVERDUE_ACTION",
                f"{action['id']} was due {due} and is still {action['status']}",
                actions=[action["id"]],
            )
    for entry in data["entries"]:
        due = entry.get("due")
        if due and entry["status"] in {"open", "monitoring"} and due < as_of:
            result.info(
                "OVERDUE_ENTRY",
                f"{entry['id']} was due {due} and is still {entry['status']}",
                entries=[entry["id"]],
            )

    titles: dict[str, list[str]] = {}
    for entry in data["entries"]:
        key = re.sub(r"\W+", " ", entry["title"].lower()).strip()
        titles.setdefault(key, []).append(entry["id"])
    for ids in titles.values():
        if len(ids) > 1:
            result.info("DUPLICATE_TITLE", f"possible duplicate entries: {', '.join(ids)}", entries=ids)

    if not result.findings:
        result.ok("NO_SIGNALS", "no derived RAID intelligence signals detected")
    else:
        result.ok("ANALYSIS_READY", f"{len(result.findings)} RAID intelligence signal(s) detected")
    return result


def report_markdown(data: dict[str, Any], analysis: Result) -> str:
    counts = {kind: 0 for kind in TYPES}
    material = 0
    for entry in data["entries"]:
        if entry["status"] in OPEN_STATUSES:
            counts[entry["type"]] += 1
        if entry.get("material") and entry["status"] in EXPOSED_STATUSES:
            material += 1

    signals = [f for f in analysis.findings if f["level"] == "info"]
    signals_by_code: dict[str, list[dict[str, Any]]] = {}
    for finding in signals:
        signals_by_code.setdefault(finding["code"], []).append(finding)

    def count(*codes: str) -> int:
        return sum(len(signals_by_code.get(code, [])) for code in codes)

    lines = [
        f"# RAID governance report — {data.get('name', 'unnamed dataset')}",
        "",
        f"**Version:** {data.get('version', 'n/a')} · **Date:** {data.get('date', 'n/a')}",
        "",
        "## Executive view",
        "",
        "| Measure | Value |",
        "|---|---|",
    ]
    for label, value in (
        ("Open risks", counts["risk"]),
        ("Open issues", counts["issue"]),
        ("Open assumptions", counts["assumption"]),
        ("Open dependencies", counts["dependency"]),
        ("Material entries", material),
        ("Escalation signals", count("ESCALATION_REQUIRED", "ESCALATION_CANDIDATE")),
        ("Decision signals", count("DECISION_REQUIRED")),
        ("Overdue signals", count("OVERDUE_ACTION", "OVERDUE_ENTRY")),
    ):
        lines.append(f"| {label} | {value} |")

    lines.extend([
        "",
        "## Material exposure",
        "",
        "| ID | Type | Title | Tier | Accountable (A) | Governance implication | Status |",
        "|---|---|---|---|---|---|---|",
    ])
    material_entries = [
        entry for entry in data["entries"]
        if entry.get("material") and entry["status"] in EXPOSED_STATUSES
    ]
    if not material_entries:
        lines.append("| — | — | No material entries | — | — | — | — |")
    for entry in material_entries:
        lines.append(
            "| {id} | {type} | {title} | {tier} | {owner} | {implication} | {status} |".format(
                id=entry["id"],
                type=entry["type"],
                title=entry["title"],
                tier=entry.get("tier", "—"),
                owner=entry.get("accountable_owner", "Missing"),
                implication=entry.get("governance_implication", "Missing"),
                status=entry["status"],
            )
        )

    lines.extend([
        "",
        "## Derived intelligence",
        "",
        "| Signal | Detail | Entries |",
        "|---|---|---|",
    ])
    if not signals:
        lines.append("| No signals | No derived governance action detected | — |")
    for finding in signals:
        ids = ", ".join(finding.get("entries", finding.get("actions", []))) or "—"
        lines.append(f"| {finding['code']} | {finding['message']} | {ids} |")

    lines.extend([
        "",
        "## Decisions and escalations",
        "",
        "| ID | Trigger | Decider / authority | Status |",
        "|---|---|---|---|",
    ])
    decisions = data.get("decisions", [])
    if not decisions:
        lines.append("| — | — | — | No decision records |")
    for decision in decisions:
        lines.append(
            f"| {decision['id']} | {decision['decision']} | {decision['decider']} | {decision['status']} |"
        )

    lines.extend([
        "",
        "## Gate",
        "",
        "| Check | Result |",
        "|---|---|",
        f"| Validation status | {analysis.status} |",
        "| Material entries have governance implications | "
        + ("yes" if all(e.get("governance_implication") for e in material_entries) else "gaps") + " |",
        "| Material entries have named accountable humans | "
        + ("yes" if all(named_human(e.get("accountable_owner")) for e in material_entries) else "gaps") + " |",
        "| Closed entries have closure evidence | "
        + ("yes" if all(string_list(e.get("closure_evidence")) for e in data["entries"] if e["status"] == "closed") else "gaps") + " |",
        "| RAID is operational, not enterprise risk management | yes |",
        "",
    ])
    return "\n".join(lines)


ENTRY_CSV_FIELDS = [
    "id", "type", "title", "statement", "status", "impact", "likelihood",
    "tier", "material", "accountable_owner", "action_owner", "source",
    "label", "governance_implication", "due", "objectives", "requirements",
    "controls", "decisions", "actions", "closure_evidence",
]
RELATIONSHIP_CSV_FIELDS = ["id", "from", "to", "kind", "rationale", "label"]
ACTION_CSV_FIELDS = ["id", "action", "owner", "due", "status", "evidence"]
DECISION_CSV_FIELDS = ["id", "decision", "decider", "status", "evidence"]


def write_csv(path: Path, fields: list[str], rows: list[dict[str, Any]]) -> None:
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            encoded = {}
            for field in fields:
                value = row.get(field, "")
                if isinstance(value, list):
                    encoded[field] = "|".join(str(item) for item in value)
                elif isinstance(value, bool):
                    encoded[field] = "true" if value else "false"
                else:
                    encoded[field] = "" if value is None else value
            writer.writerow(encoded)


def read_csv(path: str | Path | None, fields: list[str]) -> list[dict[str, str]]:
    if not path:
        return []
    if not Path(path).is_file():
        raise FileNotFoundError(str(path))
    with open(path, "r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError(f"CSV has no header: {path}")
        return [
            {field: (row.get(field) or "") for field in fields}
            for row in reader
            if (row.get("id") or "").strip() and row.get("id") != "id"
        ]


def csv_to_dataset(
    entries_path: str,
    relationships_path: str | None,
    actions_path: str | None,
    decisions_path: str | None,
    name: str,
    scope: str,
    version: str,
    dataset_date: str,
) -> dict[str, Any]:
    def hydrate(row: dict[str, str], fields: list[str]) -> dict[str, Any]:
        clean: dict[str, Any] = {}
        for field in fields:
            value = (row.get(field) or "").strip()
            if not value:
                continue
            if field in {"impact", "likelihood"}:
                clean[field] = parse_int(value)
            elif field == "material":
                clean[field] = parse_bool(value)
            elif field in {
                "objectives", "requirements", "controls", "decisions",
                "actions", "evidence", "closure_evidence",
            }:
                clean[field] = split_list(value)
            else:
                clean[field] = value
        return clean

    entries = [
        hydrate(row, ENTRY_CSV_FIELDS)
        for row in read_csv(entries_path, ENTRY_CSV_FIELDS)
        if (row.get("id") or "").strip()
    ]
    relationships = [
        hydrate(row, RELATIONSHIP_CSV_FIELDS)
        for row in read_csv(relationships_path, RELATIONSHIP_CSV_FIELDS)
        if (row.get("id") or "").strip()
    ]
    actions = [
        hydrate(row, ACTION_CSV_FIELDS)
        for row in read_csv(actions_path, ACTION_CSV_FIELDS)
        if (row.get("id") or "").strip()
    ]
    decisions = [
        hydrate(row, DECISION_CSV_FIELDS)
        for row in read_csv(decisions_path, DECISION_CSV_FIELDS)
        if (row.get("id") or "").strip()
    ]
    return {
        "schema_version": "1.0",
        "name": name,
        "scope": scope,
        "version": version,
        "date": dataset_date,
        "entries": entries,
        "relationships": relationships,
        "actions": actions,
        "decisions": decisions,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    def add_human(command_parser: argparse.ArgumentParser) -> None:
        command_parser.add_argument("--human", action="store_true", help="human-readable output")

    validate_parser = sub.add_parser("validate", help="validate a RAID dataset")
    validate_parser.add_argument("path")
    add_human(validate_parser)

    analyse_parser = sub.add_parser("analyse", help="derive RAID intelligence signals")
    analyse_parser.add_argument("path")
    analyse_parser.add_argument("--as-of", default=date.today().isoformat(), help="YYYY-MM-DD")
    add_human(analyse_parser)

    report_parser = sub.add_parser("report", help="write a Markdown governance report")
    report_parser.add_argument("path")
    report_parser.add_argument("--out", required=True)
    report_parser.add_argument("--as-of", default=date.today().isoformat(), help="YYYY-MM-DD")
    add_human(report_parser)

    to_csv_parser = sub.add_parser("to-csv", help="export CSV exchange view")
    to_csv_parser.add_argument("path")
    to_csv_parser.add_argument("--out-dir", required=True)
    add_human(to_csv_parser)

    from_csv_parser = sub.add_parser("from-csv", help="import CSV exchange view")
    from_csv_parser.add_argument("--entries", required=True)
    from_csv_parser.add_argument("--relationships")
    from_csv_parser.add_argument("--actions")
    from_csv_parser.add_argument("--decisions")
    from_csv_parser.add_argument("--out", required=True)
    from_csv_parser.add_argument("--name", default="RAID dataset")
    from_csv_parser.add_argument("--scope", default="")
    from_csv_parser.add_argument("--version", default="1")
    from_csv_parser.add_argument("--date", dest="dataset_date", default=date.today().isoformat())
    add_human(from_csv_parser)

    args = parser.parse_args()
    result = Result(args.command)

    if args.command == "from-csv":
        try:
            dataset = csv_to_dataset(
                args.entries, args.relationships, args.actions, args.decisions,
                args.name, args.scope, args.version, args.dataset_date,
            )
        except (OSError, FileNotFoundError, ValueError) as exc:
            result.error("CSV_READ_FAILED", str(exc))
            emit(result, args.human)
            sys.exit(result.exit_code)
        result = validate_dataset(dataset)
        if result.exit_code < FAIL:
            try:
                Path(args.out).write_text(
                    json.dumps(dataset, indent=2) + "\n", encoding="utf-8"
                )
                result.ok("DATASET_WRITTEN", f"wrote {args.out}")
            except OSError as exc:
                result.error("WRITE_FAILED", str(exc))
        emit(result, args.human)
        sys.exit(result.exit_code)

    data, error = load_json(args.path)
    if error or data is None:
        result.error("LOAD_FAILED", error or "cannot load dataset")
        emit(result, args.human)
        sys.exit(result.exit_code)

    if args.command == "validate":
        result = validate_dataset(data)
    elif args.command == "analyse":
        if not valid_date(args.as_of):
            result.error("INVALID_AS_OF", "--as-of must be YYYY-MM-DD")
        else:
            result = analyse_dataset(data, args.as_of)
    elif args.command == "report":
        analysis = analyse_dataset(data, args.as_of) if valid_date(args.as_of) else None
        if analysis is None:
            result.error("INVALID_AS_OF", "--as-of must be YYYY-MM-DD")
        elif analysis.exit_code >= FAIL:
            result = analysis
            result.error("REPORT_BLOCKED", "fix validation failures before generating a report")
        else:
            try:
                Path(args.out).write_text(report_markdown(data, analysis), encoding="utf-8")
                result.ok("REPORT_WRITTEN", f"wrote {args.out}")
            except OSError as exc:
                result.error("WRITE_FAILED", str(exc))
    elif args.command == "to-csv":
        out_dir = Path(args.out_dir)
        try:
            out_dir.mkdir(parents=True, exist_ok=True)
            write_csv(out_dir / "entries.csv", ENTRY_CSV_FIELDS, data.get("entries", []))
            write_csv(out_dir / "relationships.csv", RELATIONSHIP_CSV_FIELDS, data.get("relationships", []))
            write_csv(out_dir / "actions.csv", ACTION_CSV_FIELDS, data.get("actions", []))
            write_csv(out_dir / "decisions.csv", DECISION_CSV_FIELDS, data.get("decisions", []))
            result.ok("CSV_WRITTEN", f"wrote RAID CSV files to {out_dir}")
        except OSError as exc:
            result.error("WRITE_FAILED", str(exc))

    emit(result, args.human)
    sys.exit(result.exit_code)


if __name__ == "__main__":
    main()
