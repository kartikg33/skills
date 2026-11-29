#!/usr/bin/env python3
# Copyright 2026 Kartik Gohil
# SPDX-License-Identifier: Apache-2.0

"""Validate the governance-architect skill structure and internal links.

Run from anywhere: python3 skills/governance-architect/tests/validate_skill.py
Exits non-zero on any failure. Standard library only.
"""

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]

EXPECTED_REFERENCES = {
    "assurance.md",
    "control-catalogue.md",
    "efficiency.md",
    "frameworks.md",
    "methodology.md",
    "quality-gates.md",
    "raid.md",
}
EXPECTED_WORKFLOWS = {
    "architecture.md",
    "assurance.md",
    "continuous.md",
    "control-engineering.md",
    "discovery.md",
    "efficiency.md",
    "raid-management.md",
    "supplier-example.md",
}
EXPECTED_TEMPLATES = {
    "accountability-matrix.md",
    "assurance-plan.md",
    "control-catalogue.md",
    "decision-rights-matrix.md",
    "governance-baseline.md",
    "governance-requirements.md",
    "improvement-roadmap.md",
    "operating-model.md",
    "process-governance-map.md",
    "raid-governance-report.md",
    "raid-register.md",
    "supplier-governance-model.md",
    "traceability-matrix.md",
}
WORKFLOW_SECTIONS = ("Purpose", "Steps", "Outputs", "Stop condition", "Gate")
TRACE_STAGES = (
    "Business objective",
    "Governance requirement",
    "Architectural control",
    "Operational evidence",
    "Assurance",
    "Improvement",
)

failures = []


def check(condition, message):
    if not condition:
        failures.append(message)


def frontmatter(text):
    match = re.match(r"\A---\n(.*?)\n---\n", text, re.DOTALL)
    return match.group(1) if match else ""


def validate():
    entry = ROOT / "SKILL.md"
    check(entry.is_file(), "SKILL.md missing")
    if not entry.is_file():
        return

    skill_text = entry.read_text()
    meta = frontmatter(skill_text)
    check(bool(meta), "SKILL.md has no YAML frontmatter")
    name = re.search(r"^name:\s*(\S+)", meta, re.MULTILINE)
    check(name is not None and name.group(1) == ROOT.name,
          "frontmatter name must equal directory name")
    description = re.search(r"^description:\s*(.+)$", meta, re.MULTILINE)
    check(description is not None and len(description.group(1)) < 1024,
          "description missing or >= 1024 characters")
    check("user-invocable" in meta, "user-invocable flag missing")

    for folder, expected in (
        ("references", EXPECTED_REFERENCES),
        ("references/workflows", EXPECTED_WORKFLOWS),
        ("references/templates", EXPECTED_TEMPLATES),
    ):
        actual = {p.name for p in (ROOT / folder).glob("*.md")}
        check(actual == expected,
              f"{folder}: missing {sorted(expected - actual)}, extra {sorted(actual - expected)}")

    for workflow in sorted((ROOT / "references/workflows").glob("*.md")):
        text = workflow.read_text()
        if workflow.name == "supplier-example.md":
            # Worked example: seven numbered steps rather than the capability template.
            check("## Step 1" in text and "## Step 7" in text,
                  "supplier-example.md: missing worked-example steps")
            check("## Step 6 — Verify the design" in text,
                  "supplier-example.md: missing design verification step")
            continue
        for section in WORKFLOW_SECTIONS:
            check(section in text, f"{workflow.name}: missing section '{section}'")

    for template in sorted((ROOT / "references/templates").glob("*.md")):
        check("|" in template.read_text(), f"{template.name}: no table found")

    trace = (ROOT / "references/templates/traceability-matrix.md").read_text()
    for stage in TRACE_STAGES:
        check(stage in trace, f"traceability-matrix.md: missing stage '{stage}'")

    for rules in ("references/quality-gates.md", "SKILL.md"):
        rules_text = (ROOT / rules).read_text()
        check("document" in rules_text.lower() and "implemented" in rules_text.lower(),
              f"{rules}: documented vs implemented distinction missing")

    raid_ref = (ROOT / "references/raid.md").read_text()
    for term in ("Risks", "Assumptions", "Issues", "Dependencies", "contributes_to",
                 "increases_likelihood", "invalidates", "RAID Analyst", "RAID Manager",
                 "RAID Governance Advisor", "enterprise risk management"):
        check(term in raid_ref, f"raid.md: missing RAID capability term '{term}'")

    register = (ROOT / "references/templates/raid-register.md").read_text()
    for term in ("RSK-n", "ASM-n", "ISS-n", "DEP-n", "RL-n", "Closure protocol",
                 "Governance implication register"):
        check(term in register, f"raid-register.md: missing structure '{term}'")

    report = (ROOT / "references/templates/raid-governance-report.md").read_text()
    check("Derived intelligence" in report,
          "raid-governance-report.md: missing derived intelligence section")

    for helper in ("scripts/raid.py", "tests/validate_raid.py"):
        check((ROOT / helper).is_file(), f"{helper}: missing RAID helper")

    for path in ROOT.rglob("*.md"):
        for target in re.findall(r"\]\(([^)]+)\)", path.read_text()):
            if target.startswith(("http://", "https://", "#")):
                continue
            check((path.parent / target).exists(),
                  f"{path.relative_to(ROOT)}: broken link '{target}'")


validate()
if failures:
    print(f"FAIL: {len(failures)} problem(s)")
    for failure in failures:
        print(f"  - {failure}")
    sys.exit(1)
print("PASS: governance-architect skill valid")
