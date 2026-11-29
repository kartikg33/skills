#!/usr/bin/env python3
# Copyright 2026 Kartik Gohil
# SPDX-License-Identifier: Apache-2.0
"""Self-check for the RAID helper script. Stdlib only: python3 -m unittest."""

from __future__ import annotations

import copy
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SCRIPT = SKILL / "scripts" / "raid.py"
AS_OF = "2026-11-29"


def fixture() -> dict:
    return {
        "schema_version": "1.0",
        "name": "Supplier integration RAID",
        "scope": "Integration workstream",
        "version": "1",
        "date": AS_OF,
        "entries": [
            {
                "id": "RSK-1",
                "type": "risk",
                "title": "Supplier integration delivered late",
                "statement": "Supplier may not deliver the integration on time.",
                "status": "open",
                "impact": 4,
                "likelihood": 3,
                "tier": "E",
                "material": True,
                "accountable_owner": "Alex Smith",
                "action_owner": "Jordan Lee",
                "source": "Steering minutes 2026-11-20",
                "label": "Reported",
                "governance_implication": "Review supplier control adequacy and escalation",
                "controls": ["CTL-4"],
                "decisions": ["DEC-2"],
                "actions": ["ACT-1"],
                "due": "2026-12-15",
            },
            {
                "id": "ISS-1",
                "type": "issue",
                "title": "Integration testing delayed",
                "statement": "Integration testing has already been delayed.",
                "status": "open",
                "impact": 3,
                "likelihood": 4,
                "tier": "E",
                "material": True,
                "accountable_owner": "Priya Shah",
                "action_owner": "Jordan Lee",
                "source": "Test report 2026-11-18",
                "label": "Reported",
                "governance_implication": "Trigger corrective action and sponsor decision",
                "decisions": ["DEC-2"],
                "actions": ["ACT-1"],
                "due": "2026-11-20",
            },
            {
                "id": "DEP-1",
                "type": "dependency",
                "title": "Supplier API access",
                "statement": "Supplier API access is required before integration testing.",
                "status": "open",
                "impact": 4,
                "likelihood": 4,
                "tier": "E",
                "material": True,
                "accountable_owner": "Alex Smith",
                "action_owner": "Sam Patel",
                "source": "Dependency tracker",
                "label": "Reported",
                "governance_implication": "Review supplier boundary and contingency",
                "controls": ["CTL-4"],
                "decisions": ["DEC-2"],
                "actions": ["ACT-1"],
                "due": "2026-12-01",
            },
            {
                "id": "ASM-1",
                "type": "assumption",
                "title": "Supplier technical resources",
                "statement": "Supplier will provide technical resources next month.",
                "status": "invalidated",
                "impact": 3,
                "likelihood": 4,
                "tier": "E",
                "material": True,
                "accountable_owner": "Alex Smith",
                "action_owner": "Alex Smith",
                "source": "Steering minutes 2026-11-20",
                "label": "Assumed",
                "governance_implication": "Reassess sponsor decision based on this assumption",
                "decisions": ["DEC-2"],
            },
        ],
        "relationships": [
            {
                "id": "RL-1",
                "from": "DEP-1",
                "to": "ISS-1",
                "kind": "contributes_to",
                "rationale": "API access was outstanding when testing was delayed.",
                "label": "Reported",
            },
            {
                "id": "RL-2",
                "from": "ISS-1",
                "to": "RSK-1",
                "kind": "increases_likelihood",
                "rationale": "Delay reduces the time available for supplier delivery.",
                "label": "Reported",
            },
            {
                "id": "RL-3",
                "from": "RSK-1",
                "to": "ASM-1",
                "kind": "invalidates",
                "rationale": "Late delivery undermines the resource assumption.",
                "label": "Assumed",
            },
            {
                "id": "RL-4",
                "from": "RSK-1",
                "to": "DEP-1",
                "kind": "requires_escalation",
                "rationale": "Supplier boundary needs sponsor challenge.",
                "label": "Reported",
            },
            {
                "id": "RL-5",
                "from": "ISS-1",
                "to": "RSK-1",
                "kind": "requires_decision",
                "rationale": "Sponsor must decide on scope or date.",
                "label": "Reported",
            },
        ],
        "actions": [
            {
                "id": "ACT-1",
                "action": "Obtain supplier API access and re-plan testing.",
                "owner": "Jordan Lee",
                "status": "in_progress",
                "due": "2026-11-25",
            }
        ],
        "decisions": [
            {
                "id": "DEC-2",
                "decision": "Approve revised integration date or reduced scope.",
                "decider": "Morgan Reed",
                "status": "open",
            }
        ],
    }


class RaidScriptTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.dataset = self.root / "raid.json"
        self.write(self.dataset, fixture())

    def write(self, path: Path, data: object) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def run_script(self, *args: object) -> tuple[int, dict, str]:
        proc = subprocess.run(
            ["python3", str(SCRIPT), *map(str, args)],
            cwd=str(self.root),
            capture_output=True,
            text=True,
            check=False,
        )
        try:
            payload = json.loads(proc.stdout)
        except json.JSONDecodeError:
            payload = {}
        return proc.returncode, payload, proc.stderr

    def codes(self, payload: dict) -> set[str]:
        return {f["code"] for f in payload.get("findings", [])}

    def test_valid_dataset_passes(self) -> None:
        code, payload, _ = self.run_script("validate", self.dataset)
        self.assertEqual(code, 0, payload)
        self.assertIn("RAID_READY", self.codes(payload))

    def test_material_entry_needs_governance_implication(self) -> None:
        data = fixture()
        del data["entries"][0]["governance_implication"]
        self.write(self.dataset, data)
        code, payload, _ = self.run_script("validate", self.dataset)
        self.assertEqual(code, 2)
        self.assertIn("MISSING_GOVERNANCE_IMPLICATION", self.codes(payload))

    def test_owner_cannot_be_supplier_or_agent(self) -> None:
        data = fixture()
        data["entries"][0]["accountable_owner"] = "supplier"
        self.write(self.dataset, data)
        code, payload, _ = self.run_script("validate", self.dataset)
        self.assertEqual(code, 2)
        self.assertIn("NO_ACCOUNTABLE_HUMAN", self.codes(payload))

    def test_closed_entry_requires_closure_evidence(self) -> None:
        data = fixture()
        data["entries"][1]["status"] = "closed"
        self.write(self.dataset, data)
        code, payload, _ = self.run_script("validate", self.dataset)
        self.assertEqual(code, 2)
        self.assertIn("UNCLOSED_EVIDENCE", self.codes(payload))

    def test_analysis_detects_relationship_chain(self) -> None:
        code, payload, _ = self.run_script("analyse", self.dataset, "--as-of", AS_OF)
        self.assertEqual(code, 0, payload)
        codes = self.codes(payload)
        self.assertIn("RISK_CHAIN", codes)
        self.assertIn("ASSUMPTION_INVALIDATED", codes)
        self.assertIn("ESCALATION_REQUIRED", codes)
        self.assertIn("DECISION_REQUIRED", codes)
        self.assertIn("OVERDUE_ACTION", codes)

    def test_report_writes_markdown(self) -> None:
        report = self.root / "raid-report.md"
        code, payload, _ = self.run_script(
            "report", self.dataset, "--out", report, "--as-of", AS_OF
        )
        self.assertEqual(code, 0, payload)
        text = report.read_text(encoding="utf-8")
        self.assertIn("# RAID governance report", text)
        self.assertIn("RISK_CHAIN", text)
        self.assertIn("Material exposure", text)

    def test_report_open_count_excludes_closed_entries(self) -> None:
        data = copy.deepcopy(fixture())
        data["entries"][0]["status"] = "closed"
        data["entries"][0]["closure_evidence"] = ["EVD-1"]
        self.write(self.dataset, data)
        report = self.root / "closed-risk-report.md"
        code, payload, _ = self.run_script(
            "report", self.dataset, "--out", report, "--as-of", AS_OF
        )
        self.assertEqual(code, 0, payload)
        self.assertIn("| Open risks | 0 |", report.read_text(encoding="utf-8"))

    def test_csv_round_trip_preserves_relationships(self) -> None:
        csv_dir = self.root / "exchange"
        code, payload, _ = self.run_script("to-csv", self.dataset, "--out-dir", csv_dir)
        self.assertEqual(code, 0, payload)
        self.assertTrue((csv_dir / "relationships.csv").is_file())

        rebuilt = self.root / "rebuilt.json"
        code, payload, _ = self.run_script(
            "from-csv",
            "--entries", csv_dir / "entries.csv",
            "--relationships", csv_dir / "relationships.csv",
            "--actions", csv_dir / "actions.csv",
            "--decisions", csv_dir / "decisions.csv",
            "--out", rebuilt,
        )
        self.assertEqual(code, 0, payload)
        result = json.loads(rebuilt.read_text(encoding="utf-8"))
        self.assertEqual(len(result["entries"]), 4)
        self.assertEqual(len(result["relationships"]), 5)
        self.assertEqual(result["relationships"][0]["kind"], "contributes_to")

    def test_relationship_must_reference_known_entries(self) -> None:
        data = copy.deepcopy(fixture())
        data["relationships"][0]["to"] = "RSK-99"
        self.write(self.dataset, data)
        code, payload, _ = self.run_script("validate", self.dataset)
        self.assertEqual(code, 2)
        self.assertIn("UNKNOWN_RELATIONSHIP_END", self.codes(payload))


if __name__ == "__main__":
    unittest.main()
