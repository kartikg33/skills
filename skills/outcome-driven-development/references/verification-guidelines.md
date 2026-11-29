# Verification and evidence guidelines

## The evidence rule

The definition of done is evidence that the intended outcome was achieved, not
an assertion that implementation finished.

An evidence record is one of:

**Execution record** — a non-empty `command` and an integer `exit_code`:

```json
{
  "id": "RUN-001",
  "command": "python3 -m pytest -q tests/integration/test_customer_cache.py",
  "exit_code": 0,
  "output_file": "artifacts/pytest.txt",
  "output_sha256": "<sha256 of that file>",
  "ac_ids": ["AC-001", "AC-002"],
  "recorded_by": "ci"
}
```

**Manual record** — a named reviewer and a pass result:

```json
{
  "type": "manual",
  "reviewer": "jane@example.com",
  "result": "pass",
  "at": "2026-11-29T10:00:00Z",
  "notes": "Checked the account deletion dialog in staging.",
  "ac_ids": ["AC-004"]
}
```

Never valid: a bare string, a boolean, "tests passed", `exit_code: "0"` as a
string, or a record marked `recorded_by: "agent"` with no command. These are
claims, not evidence.

## Claim to evidence mapping

| Agent claim | Required evidence |
|---|---|
| Tests pass | Test command and integer exit code |
| Build succeeds | Build command and integer exit code |
| API is compatible | Contract comparison or baseline hash result |
| Bug is fixed | Regression test passes, mapped to the bug criterion |
| Feature works | Acceptance verification mapped to its criterion |
| No regressions | Relevant regression suite run |

`scripts/check_evidence.py` applies this mapping. A claim with no matching
structured record is a FAIL, not a WARN.

## Record commands honestly

Run the project's own tooling. Capture stdout and stderr to an artifact, note
the real exit code, and map the run to criterion IDs.

```bash
mkdir -p .odd/checks artifacts
python3 scripts/validate_spec.py outcome.json > .odd/checks/validate_spec.json
python3 scripts/check_acceptance.py outcome.json --evidence .odd/evidence.json \
  > .odd/checks/check_acceptance.json
python3 scripts/check_tdd.py --outcome outcome.json > .odd/checks/check_tdd.json
python3 scripts/check_interfaces.py outcome.json > .odd/checks/check_interfaces.json
python3 scripts/check_scope.py outcome.json > .odd/checks/check_scope.json
python3 scripts/check_evidence.py outcome.json --evidence .odd/evidence.json \
  > .odd/checks/check_evidence.json
```

Redirect writes the JSON report; the human diagnostics still appear on stderr.
A nonzero exit code is not a reason to edit the evidence file. Fix the cause,
re-run, and record the new run.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | PASS — no findings |
| 1 | WARN — heuristic or incomplete; review required |
| 2 | FAIL — required condition unmet |
| 3 | ERROR — input bad or check could not run |

WARN and FAIL never become PASS. ERROR is not a pass either.

## Definition-of-done gate

`generate_report.py` aggregates saved check results and evidence:

- FAIL if any required check failed, or a required criterion is failed or
  claimed-only;
- WARN if checks are incomplete, heuristics warned, or evidence is missing;
- PASS only when all required checks pass and every required criterion is
  evidence-backed.

## Drift review

Before reporting completion, answer:

1. Are we still solving the original problem?
2. Have we introduced work that does not contribute to the outcome?
3. Have requirements silently changed?
4. Are we optimising implementation details instead of user value?

Put the answers in `outcome.json` under `drift_review` as keys `"1"` to `"4"`
so the report records them. Unanswered questions stay visible as "unanswered".

## Limits

No static checker can prove intent, understanding, engineering quality or user
value. These helpers expose gaps. Human acceptance is still required where
judgement matters.
