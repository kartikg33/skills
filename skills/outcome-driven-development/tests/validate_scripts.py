#!/usr/bin/env python3
# Copyright 2026 Kartik Gohil
# SPDX-License-Identifier: Apache-2.0
"""Self-check for the ODD helper scripts. Stdlib only: python3 -m unittest."""

from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL / "scripts"


def spec() -> dict:
    return {
        "name": "Fixture outcome",
        "objective": "Deliver an observable change without breaking existing behaviour.",
        "scope": {"in": ["src/**", "tests/**"], "out": ["docs/legacy/**"]},
        "constraints": ["No new dependencies"],
        "verification": {"approach": "Run the project test suite and a contract check."},
        "interfaces": [{"name": "public_api", "type": "python", "path": "src/api.py"}],
        "acceptance_criteria": [
            {
                "id": "AC-001",
                "description": "The public API returns the updated value.",
                "verification": "unit-test",
                "test": "tests/test_api.py",
                "required": True,
            }
        ],
    }


class ScriptTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.outcome = self.root / "outcome.json"
        self.write(self.outcome, spec())
        (self.root / "tests").mkdir(exist_ok=True)
        (self.root / "tests" / "test_api.py").write_text(
            "def test_api():\n    assert True\n", encoding="utf-8"
        )

    def write(self, path: Path, data: object) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def run_script(self, name: str, *args: str) -> tuple[int, dict, str]:
        proc = subprocess.run(
            ["python3", str(SCRIPTS / name), *map(str, args)],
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

    def test_validate_spec_requires_intent(self) -> None:
        code, payload, _ = self.run_script("validate_spec.py", self.outcome)
        self.assertEqual(code, 0, payload)
        data = json.loads(self.outcome.read_text())
        del data["objective"]
        self.write(self.outcome, data)
        code, payload, _ = self.run_script("validate_spec.py", self.outcome)
        self.assertEqual(code, 2)
        self.assertIn("MISSING_OBJECTIVE", self.codes(payload))

    def test_acceptance_rejects_claim_without_evidence(self) -> None:
        data = json.loads(self.outcome.read_text())
        data["acceptance_criteria"][0]["status"] = "passed"
        self.write(self.outcome, data)
        code, payload, _ = self.run_script("check_acceptance.py", self.outcome)
        self.assertEqual(code, 2)
        self.assertIn("COMPLETE_WITHOUT_EVIDENCE", self.codes(payload))

    def test_acceptance_accepts_manual_evidence(self) -> None:
        data = json.loads(self.outcome.read_text())
        data["acceptance_criteria"][0]["evidence"] = [
            {
                "type": "manual",
                "reviewer": "reviewer@example.com",
                "result": "pass",
                "ac_ids": ["AC-001"],
            }
        ]
        self.write(self.outcome, data)
        code, payload, _ = self.run_script("check_acceptance.py", self.outcome)
        self.assertEqual(code, 0, payload)
        self.assertIn("AC_EVIDENCED", self.codes(payload))

    def test_evidence_never_accepts_prose_claim(self) -> None:
        bundle = {"claims": [{"claim": "tests pass"}]}
        evidence = self.root / "evidence.json"
        self.write(evidence, bundle)
        code, payload, _ = self.run_script(
            "check_evidence.py", self.outcome, "--evidence", evidence
        )
        self.assertEqual(code, 2)
        self.assertIn("CLAIM_UNVERIFIED", self.codes(payload))

        bundle["runs"] = [
            {"command": "python3 -m pytest -q", "exit_code": 0, "ac_ids": []}
        ]
        self.write(evidence, bundle)
        code, payload, _ = self.run_script(
            "check_evidence.py", self.outcome, "--evidence", evidence
        )
        self.assertEqual(code, 0, payload)
        self.assertIn("CLAIM_VERIFIED", self.codes(payload))

    def test_evidence_rejects_nonzero_exit(self) -> None:
        evidence = self.root / "evidence.json"
        self.write(
            evidence,
            {
                "claims": [{"claim": "tests pass"}],
                "runs": [{"command": "python3 -m pytest -q", "exit_code": 1}],
            },
        )
        code, payload, _ = self.run_script(
            "check_evidence.py", self.outcome, "--evidence", evidence
        )
        self.assertEqual(code, 2)
        self.assertIn("CLAIM_UNVERIFIED", self.codes(payload))

    def test_failing_red_run_does_not_invalidate_green_run(self) -> None:
        evidence = self.root / "evidence.json"
        self.write(
            evidence,
            {
                "claims": [{"claim": "tests pass"}],
                "runs": [
                    {"command": "python3 -m pytest -q", "exit_code": 1},
                    {"command": "python3 -m pytest -q", "exit_code": 0},
                ],
            },
        )
        code, payload, _ = self.run_script(
            "check_evidence.py", self.outcome, "--evidence", evidence
        )
        self.assertEqual(code, 0, payload)
        self.assertIn("NONZERO_RUN_RECORDED", self.codes(payload))

    def test_full_workflow_gate_passes_with_evidence(self) -> None:
        evidence = self.root / "evidence.json"
        self.write(
            evidence,
            {
                "claims": [
                    {"claim": "tests pass", "kind": "tests", "ac_ids": ["AC-001"]}
                ],
                "runs": [
                    {
                        "command": "python3 -m pytest -q",
                        "exit_code": 0,
                        "ac_ids": ["AC-001"],
                        "recorded_by": "ci",
                    }
                ],
            },
        )
        checks_dir = self.root / ".odd" / "checks"
        checks_dir.mkdir(parents=True)
        for name, args in (
            ("validate_spec", ["validate_spec.py", self.outcome]),
            ("check_acceptance", ["check_acceptance.py", self.outcome, "--evidence", evidence]),
            ("check_evidence", ["check_evidence.py", self.outcome, "--evidence", evidence]),
        ):
            code, payload, _ = self.run_script(*args)
            self.assertEqual(code, 0, (name, payload))
            (checks_dir / f"{name}.json").write_text(
                json.dumps(payload), encoding="utf-8"
            )

        code, payload, _ = self.run_script(
            "generate_report.py",
            self.outcome,
            "--evidence",
            evidence,
            "--checks-dir",
            checks_dir,
            "--out",
            self.root / "verification-report.md",
        )
        self.assertEqual(code, 0, payload)
        self.assertEqual(payload["gate"], "PASS")
        self.assertTrue((self.root / "verification-report.md").exists())

    def test_report_gate_is_not_promoted(self) -> None:
        code, payload, _ = self.run_script("generate_report.py", self.outcome)
        self.assertEqual(code, 1)
        self.assertEqual(payload["gate"], "WARN")

    def test_scope_and_tdd_use_git_diff(self) -> None:
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True, capture_output=True)
        (self.root / "src").mkdir(exist_ok=True)
        (self.root / "tests").mkdir(exist_ok=True)
        (self.root / "src" / "api.py").write_text("def old():\n    return 1\n", encoding="utf-8")
        (self.root / "tests" / "test_api.py").write_text(
            "def test_old():\n    assert old() == 1\n", encoding="utf-8"
        )
        subprocess.run(
            ["git", "add", "-A"], cwd=self.root, check=True, capture_output=True
        )
        subprocess.run(
            [
                "git", "-c", "user.email=t@example.com", "-c", "user.name=T",
                "commit", "-q", "-m", "init",
            ],
            cwd=self.root,
            check=True,
            capture_output=True,
        )
        (self.root / "src" / "api.py").write_text(
            "def old():\n    return 1\n\ndef new_feature():\n    return 2\n",
            encoding="utf-8",
        )
        (self.root / "docs" / "legacy").mkdir(parents=True, exist_ok=True)
        (self.root / "docs" / "legacy" / "note.md").write_text(
            "out of scope\n", encoding="utf-8"
        )

        code, payload, _ = self.run_script("check_scope.py", self.outcome)
        self.assertEqual(code, 2, payload)
        self.assertIn("EXPLICITLY_OUT_OF_SCOPE", self.codes(payload))

        data = json.loads(self.outcome.read_text())
        data["change_type"] = "bugfix"
        self.write(self.outcome, data)
        code, payload, _ = self.run_script(
            "check_tdd.py", "--root", self.root, "--outcome", self.outcome
        )
        self.assertIn(code, (0, 1))
        self.assertIn("HEURISTIC_ONLY", self.codes(payload))


if __name__ == "__main__":
    unittest.main()
