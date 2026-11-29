# Validation

The scripts are stdlib-only Python 3. Run the self-check from this directory:

```bash
python3 tests/validate_scripts.py -v
```

It creates temporary fixtures and verifies:

- `validate_spec.py` passes a complete spec and fails a missing objective;
- `check_acceptance.py` rejects a criterion marked complete without evidence
  and accepts a manual record with a named reviewer;
- `check_evidence.py` rejects prose claims and nonzero exit codes as passing
  evidence, while keeping an honest RED run alongside a GREEN run;
- `check_scope.py` detects an explicitly out-of-scope file in a real git diff;
- `check_tdd.py` degrades gracefully without claiming proof;
- `generate_report.py` refuses to promote WARN to PASS.

Syntax check all scripts:

```bash
python3 -m py_compile scripts/*.py tests/*.py
```

No network access, third-party packages or project tooling are required.
