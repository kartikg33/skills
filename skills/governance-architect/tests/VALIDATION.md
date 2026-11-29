# Validation

Run from the repository root:

```sh
python3 skills/governance-architect/tests/validate_skill.py
```

Checks:

- `SKILL.md` frontmatter: `name` equals directory name, `description` under 1024 characters, `user-invocable` present.
- Required references, workflows and templates all exist.
- Every capability workflow has Purpose, Steps, Outputs, Stop condition and Gate sections. The worked supplier example has seven numbered steps plus a design verification step.
- Every template contains a table.
- Traceability matrix contains all six stages: business objective → governance requirement → architectural control → operational evidence → assurance → improvement.
- Documented versus implemented controls are distinguished in the entry point and quality gates.
- All relative Markdown links resolve.

The validator checks structure and traceability claims only. Quality of governance judgements remains subject to [../references/quality-gates.md](../references/quality-gates.md).
