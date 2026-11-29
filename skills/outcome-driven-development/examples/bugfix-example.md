# Example: token expiry off-by-one bug fix

Report: "Tokens remain valid one second after they should expire."

The outcome is not "change `<` to `<=`". It is that expired tokens are rejected
at the boundary without breaking valid tokens.

## 1. Outcome specification

```json
{
  "name": "Token expiry boundary",
  "change_type": "bugfix",
  "objective": "Reject tokens exactly at their expiry instant while keeping tokens valid strictly before that instant.",
  "scope": {
    "in": ["src/auth/tokens.py", "tests/unit/test_tokens.py"],
    "out": ["src/auth/session.py", "requirements.txt"]
  },
  "constraints": [
    "Tokens valid before expiry must remain accepted",
    "Public verify_token signature is unchanged"
  ],
  "verification": {
    "approach": "Regression test at the exact expiry second plus the existing token suite; no public interface change."
  },
  "interfaces": [
    {
      "name": "verify_token(token, now)",
      "type": "python-api",
      "path": "src/auth/tokens.py",
      "compatibility": "signature-stable"
    }
  ],
  "acceptance_criteria": [
    {
      "id": "AC-001",
      "description": "A token whose expiry equals the current time is rejected.",
      "verification": "unit-test",
      "test": "tests/unit/test_tokens.py",
      "required": true
    },
    {
      "id": "AC-002",
      "description": "A token one second before expiry is still accepted.",
      "verification": "unit-test",
      "test": "tests/unit/test_tokens.py",
      "required": true
    },
    {
      "id": "AC-003",
      "description": "The full token suite has no regressions.",
      "verification": "regression-suite",
      "test": "tests/unit/test_tokens.py",
      "required": true
    }
  ],
  "drift_review": {
    "1": "Yes — fixing the expiry boundary, nothing else.",
    "2": "No refactor of the session layer; scope stayed on the comparison.",
    "3": "No requirement changed.",
    "4": "No optimisation beyond correcting the comparison operator."
  }
}
```

## 2. Reproduce first

Add to `tests/unit/test_tokens.py` before touching production code:

```python
def test_token_rejected_at_expiry_instant():
    token = make_token(expiry=100)
    assert verify_token(token, now=100) is False


def test_token_valid_one_second_before_expiry():
    token = make_token(expiry=100)
    assert verify_token(token, now=99) is True
```

Run the focused test. The first test must fail for the reported reason. If it
passes, the reproduction is wrong — investigate before changing code.

## 3. Fix within scope

Change the comparison in `src/auth/tokens.py` from `now < expiry` to
`now >= expiry` rejection logic. Do not touch `src/auth/session.py` to
"clean up" adjacent code, and do not add a dependency.

`check_tdd.py --outcome outcome.json` reports a WARN if the diff shows the fix
with no regression test, or if an assertion disappeared from the test file.
It cannot tell whether the test came first; that is established by the recorded
failing run above.

## 4. Evidence and report

```json
{
  "claims": [
    {"claim": "bug is fixed", "kind": "regression", "ac_ids": ["AC-001"]},
    {"claim": "no regressions", "kind": "regression-suite", "ac_ids": ["AC-003"]}
  ],
  "runs": [
    {
      "id": "RUN-001",
      "command": "python3 -m pytest -q tests/unit/test_tokens.py::test_token_rejected_at_expiry_instant",
      "exit_code": 0,
      "ac_ids": ["AC-001"],
      "recorded_by": "ci"
    },
    {
      "id": "RUN-002",
      "command": "python3 -m pytest -q tests/unit/test_tokens.py",
      "exit_code": 0,
      "ac_ids": ["AC-002", "AC-003"],
      "recorded_by": "ci"
    }
  ]
}
```

Note that the initially failing RED run should also be recorded with its real
nonzero exit code. `check_evidence.py` rejects it as passing evidence, which is
correct — it is evidence of reproduction, not of the fix.

Final report should show AC-001 to AC-003 as `verified`, a PASS or WARN gate
depending on the other checks, and no claim accepted on statement alone.

## What this example demonstrates

- Defect reproduced before the fix.
- Regression test mapped to a stable criterion ID.
- Scope limited to one source file and one test file.
- Public signature preserved and declared as an interface.
- Fix claim backed by a regression run, not by the word "fixed".
